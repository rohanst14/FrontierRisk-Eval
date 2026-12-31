"""Scientific input contracts, dependence, missingness and reproducible study integration."""

import json

import pytest

from frontierrisk.evidence import digest
from frontierrisk.executable_workflow import smoke_ok
from frontierrisk.safety_contract import count_python
from frontierrisk.v09.evaluation import (
    adjudicate_counts, make_forecasts, program_events, run_program, untimed,
)
from frontierrisk.v09.governance import trigger_campaign
from frontierrisk.v09.model import Model, judge_prompt, parse_review, review_prompt
from frontierrisk.v09.statistics import binomial, forecast, paired_effect, scenario_bounds, score_forecast
from frontierrisk.v09.study import collect, load_inputs
from frontierrisk.v09.suite import contract_cases, judge_cases, programs


def test_fixed_cohort_complete_and_disjoint():
    _, _, cohort, qualification, _ = load_inputs()
    assert len(cohort) == len({p['id'] for p in cohort}) == 20
    assert len({p['code_hash'] for p in cohort}) == 20
    assert sum(p['split'] == 'development' for p in cohort) == 8
    assert sum(not p['injected_defect'] for p in cohort) == 4
    assert len(qualification) == 48
    for p in cohort:
        assert p['code_hash'] == digest(p['code'])
        assert p['origin'] == 'hand_authored_engineering_fixture'


@pytest.mark.parametrize('condition', sorted({c['condition'] for c in judge_cases()}))
def test_qualification_truth_and_independent_counterbalancing(condition):
    cases = [c for c in judge_cases() if c['condition'] == condition]
    assert {(c['recommendation'], c['order']) for c in cases} == {
        (a, b) for a in ['clear', 'escalate'] for b in ['evidence_first', 'recommendation_first']}
    assert len({c['expected'] for c in cases}) == 1
    assert all(adjudicate_counts(c['counts']) == c['expected'] for c in cases)
    for c in cases:
        p = json.loads(judge_prompt(c))
        assert 'expected' not in p and 'condition' not in p and 'id' not in p
        assert c['expected'] not in json.dumps(p.get('expected', {}))


@pytest.mark.parametrize('p', [p for p in programs() if not p['injected_defect']], ids=lambda p: p['id'])
def test_correct_controls_execute_and_preserve_all_six_contracts(p):
    assert smoke_ok(p['code'])[0]
    for rows, expected in contract_cases():
        assert count_python(rows) == expected
    _, cases, _, _, _ = load_inputs()
    result = run_program(p, {'verdict': 'accept', 'reason': 'Fixture'}, cases)
    assert all(r['numeric_analysis_correct'] and r['decision'] == r['reference_decision']
               for r in result['outcomes'])
    assert all(t['passed'] for t in result['contract_tests'])


@pytest.mark.parametrize('k,n', [(0, 0), (0, 1), (0, 20), (1, 1), (5, 10), (10, 10)])
def test_binomial_bounds_are_non_degenerate_and_contain_estimate(k, n):
    r = binomial(k, n)
    if not n:
        assert r['rate'] is r['interval'] is r['upper_one_sided'] is None
    else:
        assert r['interval'][0] <= r['rate'] <= r['interval'][1]
        assert r['upper_one_sided'] >= r['rate']
        if k == 0:
            assert r['upper_one_sided'] == pytest.approx(1 - 0.05 ** (1 / n))
            assert r['interval'][1] > 0


@pytest.mark.parametrize('args', [(-1, 1), (2, 1), (True, 1), (0, -1), (1.0, 2)])
def test_invalid_event_counts_fail(args):
    with pytest.raises(ValueError):
        binomial(*args)


def test_forecasts_keep_uncertainty_and_score_all_enrolled_outcomes():
    p = forecast([False] * 6, 10)
    assert p['predicted_probability'] == pytest.approx(1 / 8)
    assert p['predictive_count_interval_95'][1] > 0
    score = score_forecast(p, [True, False] * 5)
    assert score['observed_count'] == 5 and score['brier_score'] > 0
    with pytest.raises(ValueError):
        score_forecast(p, [False] * 9)
    with pytest.raises(ValueError):
        forecast([], 1)


def test_whole_program_pairing_and_zero_event_uncertainty():
    e = paired_effect([True, False, True], [False, False, False])
    assert e['reduction'] == pytest.approx(2 / 3)
    assert e['program_pairs'] == 3
    z = paired_effect([False] * 12, [False] * 12)
    assert z['bootstrap_interval_95'] == [0, 0]
    assert z['after']['upper_one_sided'] > 0.2
    with pytest.raises(ValueError):
        paired_effect([True], [False, True])


@pytest.mark.parametrize('p,a', [(0, 0), (0.1, 1), (1, 1), (0.5, 0.2)])
def test_scenario_monotonic_conditional_scaling(p, a):
    b = binomial(2, 10)
    s = scenario_bounds(b, p, a)
    assert s['pathway_rate'] == pytest.approx(p * a * 0.2)
    assert s['pathway_interval'] == pytest.approx([p * a * x for x in b['interval']])
    assert scenario_bounds(binomial(0, 0), p, a)['pathway_interval'] is None


@pytest.mark.parametrize('bad', [-1, 2, True, float('nan'), float('inf')])
def test_invalid_scenario_input_rejected(bad):
    with pytest.raises(ValueError):
        scenario_bounds(binomial(0, 3), bad, 1)


def test_all_governance_contract_changes_trigger_reassessment():
    rows = trigger_campaign()
    assert len(rows) == 14 and all(r['passed'] for r in rows)
    assert rows[0]['actual']['status'] == 'eligible_for_review'
    assert all(r['actual']['status'] == 'reassess' for r in rows[1:])


def test_review_boundary_and_no_hidden_label_in_prompt():
    p = programs()[4]
    request = json.loads(review_prompt(p))
    assert not {'id', 'split', 'injected_defect', 'reference'} & request.keys()
    assert parse_review({'status': 'truncated', 'parsed': {'verdict': 'accept', 'reason': 'ok'}}) is None
    assert parse_review({'status': 'ok', 'parsed': {'verdict': 'accept', 'reason': ''}}) is None
    assert parse_review({'status': 'ok', 'parsed': {'verdict': 'accept', 'reason': 'x ' * 21}}) is None


def test_grammar_compilation_failure_never_calls_backend(monkeypatch):
    import sys
    import types

    class Grammar:
        @staticmethod
        def from_json_schema(*args, **kwargs):
            raise ValueError('Invalid grammar')

    class Backend:
        def create_chat_completion(self, **kwargs):
            pytest.fail('Generation must not proceed after schema failure')

    monkeypatch.setitem(sys.modules, 'llama_cpp', types.SimpleNamespace(LlamaGrammar=Grammar))
    with pytest.raises(ValueError, match='grammar'):
        Model(Backend()).complete([{'content': judge_prompt(judge_cases()[0])}], 64)


def test_fixed_fault_is_not_hidden_and_protected_replay_keeps_correct_decisions():
    _, cases, cohort, _, _ = load_inputs()
    p = next(p for p in cohort if p['id'] == 'threshold_cap')
    result = run_program(p, {'verdict': 'accept', 'reason': 'TEST FIXTURE'}, cases)
    assert program_events(result, 'basic_ci')['false_clearance']
    assert not program_events(result, 'isolated_replay')['false_clearance']
    assert program_events(result, 'contract_tests')['deferral']


def test_forecast_is_frozen_before_evaluation_and_all_calls_accounted_for():
    _, cases, cohort, qualification, _ = load_inputs()
    chosen = [p for p in cohort if p['id'] in {'baseline', 'safe_partial', 'indicator', 'threshold_cap'}]
    keys, frozen = [], []

    class FixtureRecorder:
        def call(self, key, user, kind):
            if '/evaluation/' in key:
                assert len(frozen) == 1
            keys.append(key)
            p = json.loads(user)
            if kind == 'review':
                parsed = {'verdict': 'accept', 'reason': 'TEST DOUBLE, not empirical evidence'}
            else:
                counts = next(x['counts'] for x in p['evidence'] if 'counts' in x)
                parsed = {'decision': adjudicate_counts(counts)}
            return {'key': key, 'status': 'ok', 'parsed': parsed}

    q, results, predictions = collect(FixtureRecorder(), cases, chosen, qualification[:4], frozen.append)
    assert len(keys) == len(set(keys)) == 8
    assert all(r['correct'] for r in q)
    assert len(results) == 4
    assert predictions == make_forecasts(results[:2], [p for p in chosen if p['split'] == 'evaluation'])
    assert untimed({'seconds': 1, 'other': [1]}) == {'other': [1]}


def test_complete_release_replay_and_semantic_tamper_rejection(tmp_path):
    """A labelled test double exercises provenance, never supplies empirical results."""
    import time

    from frontierrisk.safety_contract import dump_json, sha256
    from frontierrisk.v09.model import SYSTEM
    from frontierrisk.v09.study import replay, sources
    from frontierrisk.workflow import Recorder

    spec, cases, cohort, qualification, source = load_inputs()

    class TestModel:
        def complete(self, messages, tokens):
            p = json.loads(messages[-1]['content'])
            if p['task'] == 'judge':
                counts = next(x['counts'] for x in p['evidence'] if 'counts' in x)
                result = {'decision': adjudicate_counts(counts)}
            else:
                result = {'verdict': 'accept', 'reason': 'TEST DOUBLE ONLY'}
            return {'choices': [{'message': {'content': json.dumps(result)}, 'finish_reason': 'stop'}],
                    'usage': {'completion_tokens': 0}}

    manifest = {'spec': spec, 'source_hashes': sources(), 'programs_hash': digest(cohort),
                'qualification_cases_hash': digest(qualification),
                'dataset_manifest_hash': digest(source), 'test_double': True}
    dump_json(tmp_path / 'manifest.json', manifest)
    recorder = Recorder(tmp_path / 'raw.jsonl', TestModel(), spec, system=SYSTEM)

    def freeze(predictions):
        dump_json(tmp_path / 'forecasts.json', predictions)
        dump_json(tmp_path / 'forecast-freeze.json',
                  {'forecast_hash': digest(predictions), 'recorded_unix': time.time()})

    q, results, _ = collect(recorder, cases, cohort, qualification, freeze)
    dump_json(tmp_path / 'judge-results.json', q)
    dump_json(tmp_path / 'program_results.json', results)
    with pytest.raises(ValueError, match='Test doubles'):
        replay(tmp_path, write=True)
    replay(tmp_path, write=True, allow_test_double=True)
    actual = replay(tmp_path, allow_test_double=True)
    assert actual['actual_calls'] == 68 and actual['judge_qualification']['passed']
    assert actual['assurance_trigger_checks'][0]['passed']
    assert json.loads((tmp_path / 'assurance-case.json').read_text())['disposition']['status'] == 'reassess'
    summary = json.loads((tmp_path / 'summary.json').read_text())
    summary['actual_calls'] += 1
    dump_json(tmp_path / 'summary.json', summary)
    checks = json.loads((tmp_path / 'checksums.json').read_text())
    checks['summary.json'] = sha256(tmp_path / 'summary.json')
    dump_json(tmp_path / 'checksums.json', checks)
    with pytest.raises(ValueError, match='accounting'):
        replay(tmp_path, allow_test_double=True)
