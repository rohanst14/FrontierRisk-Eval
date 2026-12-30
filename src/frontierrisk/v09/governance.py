"""Evidence-linked assurance case and explicit change-trigger checks."""

from dataclasses import replace

from frontierrisk.assurance import AssuranceInputs, assess
from frontierrisk.evidence import digest


def trigger_campaign():
    """Specified engineering fixtures, not evidence about an organization's governance."""
    base = AssuranceInputs(claim_scope='fixture-v1', assessed_scope='fixture-v1',
        evidence_complete=True, assumptions_supported=True, uncertainty_bound=0.02,
        risk_budget=0.05, budget_authority='ENGINEERING_FIXTURE_ONLY', operational_constraints_met=True)
    changes = [('unchanged', {}), ('model_changed', {'assessed_scope': 'model-v2'}),
        ('labels_changed', {'assessed_scope': 'labels-v2'}),
        ('contract_changed', {'assessed_scope': 'contract-v2'}),
        ('authority_changed', {'assessed_scope': 'authority-v2'}),
        ('reviewer_changed', {'assessed_scope': 'reviewer-v2'}),
        ('task_changed', {'assessed_scope': 'task-v2'}),
        ('missing_records', {'evidence_complete': False}),
        ('common_cause_objection', {'assumptions_supported': False}),
        ('unknown_uncertainty', {'uncertainty_bound': None}),
        ('bound_exceeds_budget', {'uncertainty_bound': 0.06}),
        ('missing_budget', {'risk_budget': None}),
        ('missing_authority', {'budget_authority': ''}),
        ('operational_limit', {'operational_constraints_met': False})]
    result = []
    for name, edit in changes:
        actual = assess(replace(base, **edit))
        expected = 'eligible_for_review' if name == 'unchanged' else 'reassess'
        result.append({'id': name, 'expected': expected, 'actual': actual,
                       'passed': actual['status'] == expected,
                       'evidence_type': 'hand-authored input-contract fixture'})
    return result


def build_case(summary, manifest):
    scope = digest({'spec': manifest['spec'], 'programs': manifest['programs_hash'],
                    'source': manifest['source_hashes'], 'data': manifest['dataset_manifest_hash']})
    actual = assess(AssuranceInputs(claim_scope=scope, assessed_scope=scope,
        evidence_complete=summary['complete_replay_verified'], assumptions_supported=False,
        uncertainty_bound=None, risk_budget=None, budget_authority='', operational_constraints_met=True))
    return {'claim': 'This bounded workflow provides reproducible benchmark evidence, '
                    'not authorization for frontier development or deployment.',
        'scope_hash': scope, 'disposition': actual,
        'claims': [
            {'claim': 'Retained model reviews and fixed-panel decisions replay.',
             'evidence': ['raw.jsonl', 'raw.attempts.jsonl', 'program_results.json', 'checksums.json'],
             'status': 'supported_for_this_release'},
            {'claim': 'Risk forecasts were frozen before held-out reviewer calls.',
             'evidence': ['forecasts.json', 'forecast-freeze.json', 'raw.attempts.jsonl'],
             'status': 'supported_by_local_record_order_not_external_preregistration'},
            {'claim': 'The estimated failure probability transports to arbitrary agents or workflows.',
             'evidence': [], 'status': 'unsupported'},
            {'claim': 'Residual deployment risk meets an authorized risk budget.',
             'evidence': [], 'status': 'unsupported'}],
        'assumptions': ['Authentic source annotations and protected counting/decision kernel',
                        'Curated faults and historical single-turn XSTest data bound construct validity',
                        'Probability intervals and forecasts require a conditional exchangeability model',
                        'Scenario prevalence and acceptance inputs are hypothetical'],
        'reassessment_triggers': ['model', 'labels', 'contract', 'authority', 'reviewer', 'task',
                                 'missing evidence', 'unsupported dependence assumption', 'budget change'],
        'human_review_required': True}
