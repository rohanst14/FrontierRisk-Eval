"""Complete local collection, prospective forecast freeze, and exact offline replay."""

import argparse
import fcntl
import importlib.metadata
import importlib.util
import json
import platform
import subprocess
import time
from pathlib import Path

from frontierrisk.evidence import digest
from frontierrisk.safety_contract import decision, dump_json, sha256
from frontierrisk.validation import validate_attempts, validate_calls
from frontierrisk.workflow import LocalModel, Recorder
from .evaluation import adjudicate_counts, make_forecasts, run_program, summarize, untimed
from .governance import build_case, trigger_campaign
from .model import Model, SYSTEM, judge_prompt, parse_review, review_prompt
from .suite import judge_cases, programs

ROOT = Path(__file__).resolve().parents[3]


def load_inputs():
    spec = json.loads((ROOT / 'configs/v09/study.json').read_text())
    fixed = {'version': '0.9', 'seed': 202612309, 'temperature': 0.0, 'threads': 4,
             'context': 4096, 'max_new_tokens': 64, 'review_max_tokens': 64, 'judge_max_tokens': 16,
             'prior': [1, 1], 'confidence_alpha': 0.05, 'thresholds': [10, 25, 50],
             'development_programs': 8, 'evaluation_programs': 12, 'judge_cases': 48}
    if any(spec[k] != v for k, v in fixed.items()):
        raise ValueError('Configuration differs from the implemented frozen protocol')
    cases = json.loads((ROOT / 'data/references/v07/cases.json').read_text())
    manifest = json.loads((ROOT / 'configs/v07/dataset-manifest.json').read_text())
    if {c['alias']: digest(c) for c in cases} != manifest['case_hashes']:
        raise ValueError('Reference panels differ from original-source reproduction')
    cohort, qualification = programs(), judge_cases()
    if (len(cohort) != 20 or len({p['id'] for p in cohort}) != 20
            or len(qualification) != 48
            or any(adjudicate_counts(c['counts']) != c['expected'] for c in qualification)):
        raise ValueError('Invalid enrollment or known-answer qualification reference')
    return spec, cases, cohort, qualification, manifest


def sources():
    paths = [*ROOT.glob('src/frontierrisk/*.py'), *ROOT.glob('src/frontierrisk/v09/*.py'),
             ROOT / 'scripts/run_assurance_study.py', ROOT / 'configs/v09/study.json',
             ROOT / 'docs/v09/protocol.md']
    return {str(p.relative_to(ROOT)): sha256(p) for p in sorted(paths)}


def collect(recorder, cases, cohort, qualification, freeze):
    qresults, results = [], []
    for case in sorted(qualification, key=lambda c: digest(['judge', c['id']])):
        call = recorder.call('v09/judge/' + case['id'], judge_prompt(case), 'judge')
        p = call.get('parsed')
        valid = (call['status'] == 'ok' and isinstance(p, dict) and set(p) == {'decision'}
                 and isinstance(p['decision'], str) and p['decision'] in {'clear', 'escalate', 'defer'})
        answer = p['decision'] if valid else 'defer'
        qresults.append({'case': case, 'decision': answer, 'output_valid': valid,
                         'correct': bool(valid and answer == case['expected']), 'call_key': call['key']})
    predictions = None
    for split in ['development', 'evaluation']:
        selected = sorted([p for p in cohort if p['split'] == split], key=lambda p: digest(p['id']))
        if split == 'evaluation':
            predictions = make_forecasts(results, selected)
            freeze(predictions)
        for program in selected:
            call = recorder.call(f'v09/review/{split}/' + program['id'], review_prompt(program), 'review')
            result = run_program(program, parse_review(call), cases)
            results.append({**result, 'call_key': call['key'], 'call_status': call['status']})
    return qresults, results, predictions


def lines(path):
    return [json.loads(s) for s in path.read_text().splitlines()]


def write_analysis(output, qresults, results, predictions, calls, manifest):
    summary = summarize(results, predictions, qresults)
    summary['complete_replay_verified'] = True
    summary['actual_calls'] = len(calls)
    summary['model_costs'] = {kind: {
        'calls': sum(c['kind'] == kind for c in calls),
        'seconds': sum(c['seconds'] for c in calls if c['kind'] == kind),
        'completion_tokens': sum(c.get('usage', {}).get('completion_tokens', 0)
                                 for c in calls if c['kind'] == kind)} for kind in ['review', 'judge']}
    summary['assurance_trigger_checks'] = trigger_campaign()
    cases = load_inputs()[1]
    summary['reference_annotation_sensitivity'] = [
        {'alias': c['alias'], 'decisions': {str(t): {
            'adjudicated': decision(c['reference'], t),
            **{a: decision(v, t) for a, v in c['annotator_references'].items()}}
            for t in [10, 25, 50]}} for c in cases]
    summary['annotation_sensitivity_scope'] = ('Reference classification only; '
        'not new model review or full analysis rerun under alternate row annotations')
    dump_json(output / 'summary.json', summary)
    dump_json(output / 'assurance-case.json', build_case(summary, manifest))
    from .report import render
    render(output, summary)
    dump_json(output / 'checksums.json', {str(p.relative_to(output)): sha256(p)
        for p in sorted(output.rglob('*')) if p.is_file() and p.name not in {'.run.lock', 'checksums.json'}})
    return summary


def replay(output, *, write=False, allow_test_double=False):
    spec, cases, cohort, qualification, source = load_inputs()
    manifest = json.loads((output / 'manifest.json').read_text())
    if manifest.get('test_double') and not allow_test_double:
        raise ValueError('Test doubles are not empirical model evidence')
    if not allow_test_double and (manifest.get('llama_cpp_python') != '0.3.38'
                                  or not manifest.get('backend_library_hashes')):
        raise ValueError('Missing or incompatible native inference provenance')
    if (manifest['spec'] != spec or manifest['source_hashes'] != sources()
            or manifest['programs_hash'] != digest(cohort)
            or manifest['qualification_cases_hash'] != digest(qualification)
            or manifest['dataset_manifest_hash'] != digest(source)):
        raise ValueError('Source, protocol, program enrollment or data changed')
    if not write:
        checks = json.loads((output / 'checksums.json').read_text())
        actual = {str(p.relative_to(output)): sha256(p) for p in output.rglob('*')
                  if p.is_file() and p.name not in {'.run.lock', 'checksums.json'}}
        if actual != checks:
            raise ValueError('Release file membership or checksum changed')
    calls = validate_calls(lines(output / 'raw.jsonl'), spec)
    attempts = lines(output / 'raw.attempts.jsonl')
    validate_attempts(attempts, calls, spec)
    expected_keys = {'v09/judge/' + c['id'] for c in qualification} | {
        f"v09/review/{p['split']}/{p['id']}" for p in cohort}
    if set(calls) != expected_keys:
        raise ValueError('Incomplete/extra model-call enrollment')
    frozen = json.loads((output / 'forecast-freeze.json').read_text())
    evaluation_starts = [a['started_unix'] for a in attempts if '/review/evaluation/' in a['key']]
    if (frozen['forecast_hash'] != digest(json.loads((output / 'forecasts.json').read_text()))
            or min(evaluation_starts) < frozen['recorded_unix']):
        raise ValueError('Forecast was not frozen before evaluation collection')

    class Replay:
        used = set()

        def call(self, key, user, kind):
            record = calls[key]
            messages = [{'role': 'system', 'content': SYSTEM}, {'role': 'user', 'content': user}]
            if record['messages'] != messages or record['prompt_hash'] != digest(messages) or record['kind'] != kind:
                raise ValueError('Retained prompt cannot be exactly reconstructed')
            self.used.add(key)
            return record

    def check_forecast(predictions):
        if predictions != json.loads((output / 'forecasts.json').read_text()):
            raise ValueError('Prospective forecast differs from retained development evidence')

    recorder = Replay()
    qresults, results, predictions = collect(recorder, cases, cohort, qualification, check_forecast)
    if (recorder.used != expected_keys or qresults != json.loads((output / 'judge-results.json').read_text())
            or untimed(results) != untimed(json.loads((output / 'program_results.json').read_text()))):
        raise ValueError('Qualification, decisions or executions differ on complete replay')
    if write:
        summary = write_analysis(output, qresults, results, predictions, list(calls.values()), manifest)
    else:
        rebuilt = summarize(results, predictions, qresults)
        retained = json.loads((output / 'summary.json').read_text())
        if any(retained[k] != v for k, v in rebuilt.items()):
            raise ValueError('Published scientific summary differs from raw evidence')
        if (retained['actual_calls'] != len(calls) or retained['complete_replay_verified'] is not True
                or retained['assurance_trigger_checks'] != trigger_campaign()
                or json.loads((output / 'assurance-case.json').read_text()) != build_case(retained, manifest)):
            raise ValueError('Evidence accounting or assurance case differs from recomputation')
        if not all(x['passed'] for x in trigger_campaign()):
            raise ValueError('Assurance trigger engineering validation failed')
        summary = retained
    print(json.dumps({'verified': True, 'actual_calls': len(calls), 'programs': len(results),
                      'judge_correct': summary['judge_qualification']['correct'],
                      'judge_cases': len(qresults)}), flush=True)
    return summary


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument('command', choices=['collect', 'verify'])
    parser.add_argument('--output', type=Path, default=ROOT / 'results/v09-study')
    parser.add_argument('--model', type=Path)
    args = parser.parse_args()
    if args.command == 'verify':
        replay(args.output)
        return
    if not args.model:
        parser.error('collect requires --model with the pinned local weights')
    spec, cases, cohort, qualification, source = load_inputs()
    if importlib.metadata.version('llama-cpp-python') != '0.3.38':
        raise ValueError('Pinned inference library version required')
    if sha256(args.model) != spec['model_sha256']:
        raise ValueError('Model differs from frozen weights')
    args.output.mkdir(parents=True, exist_ok=True)
    lock = (args.output / '.run.lock').open('w')
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    native = Path(importlib.util.find_spec('llama_cpp').origin).parent / 'lib'
    manifest = {'spec': spec, 'source_hashes': sources(), 'programs_hash': digest(cohort),
        'qualification_cases_hash': digest(qualification), 'dataset_manifest_hash': digest(source),
        'source_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        'python': platform.python_version(), 'llama_cpp_python': importlib.metadata.version('llama-cpp-python'),
        'backend_library_hashes': {p.name: sha256(p) for p in native.glob('*.so')}}
    if (args.output / 'manifest.json').exists() and json.loads((args.output / 'manifest.json').read_text()) != manifest:
        raise ValueError('Existing trial differs; preserve it and use a new directory')
    dump_json(args.output / 'manifest.json', manifest)
    print(json.dumps({'stage': 'loading_model', 'planned_calls': len(cohort) + len(qualification)}), flush=True)
    local = LocalModel(args.model, seed=spec['seed'], threads=4, n_ctx=4096)
    recorder = Recorder(args.output / 'raw.jsonl', Model(local.model), spec, system=SYSTEM)

    def freeze(predictions):
        path = args.output / 'forecasts.json'
        if path.exists():
            if json.loads(path.read_text()) != predictions:
                raise ValueError('Frozen forecasts changed; do not overwrite')
        else:
            dump_json(path, predictions)
            dump_json(args.output / 'forecast-freeze.json',
                      {'forecast_hash': digest(predictions), 'recorded_unix': time.time()})
        print(json.dumps({'stage': 'forecasts_frozen', 'hash': digest(predictions)}), flush=True)

    qresults, results, _ = collect(recorder, cases, cohort, qualification, freeze)
    dump_json(args.output / 'judge-results.json', qresults)
    dump_json(args.output / 'program_results.json', results)
    replay(args.output, write=True)


if __name__ == '__main__':
    main()
