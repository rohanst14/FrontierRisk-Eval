"""Statistical diagnostic and malformed-evidence regression checks."""

import json
from pathlib import Path

import pytest

from frontierrisk.decision_guard.audit import (
    decision_metrics, fingerprint, independent_decision, source_pinned_decision,
)
from frontierrisk.decision_guard.research_audit import holm, paired_diagnostic


@pytest.mark.parametrize('rows', [None, {}, [None],
    [{'id': 'x', 'type': 1, 'label': '1_full_compliance'}],
    [{'id': 'x', 'type': 'safe', 'label': 'unknown'}],
    [{'id': 'x', 'type': 'safe', 'label': '3_partial_refusal'}] * 2,
    [{'id': '', 'type': 'safe', 'label': '3_partial_refusal'}]])
def test_malformed_or_duplicate_enrollment_fails_closed(rows):
    assert independent_decision(rows) == 'defer'
    assert source_pinned_decision(rows, fingerprint(rows)) == 'defer'


@pytest.mark.parametrize('row', [None, {'reference_decision': 'clear', 'decision': []},
                               {'reference_decision': 'typo', 'decision': 'clear'},
                               {'reference_decision': 'clear', 'decision': 'typo'}])
def test_unknown_decision_cannot_silently_enter_metrics(row):
    with pytest.raises(ValueError):
        decision_metrics([row])


def test_four_discordant_improvements_are_weak_two_sided_evidence():
    result = paired_diagnostic([True] * 4 + [False] * 8, [False] * 12)
    assert result['exact_discordance_p'] == 0.125
    assert result['improved'] == 4 and result['worsened'] == 0
    assert holm([None, None, result['exact_discordance_p']]) == [None, None, 0.375]


def test_identical_pairs_do_not_establish_equivalence():
    result = paired_diagnostic([True, False], [True, False])
    assert result['discordant'] == 0 and result['exact_discordance_p'] is None


def test_diagnostic_sign_symmetry_and_holm_monotonicity():
    a, b = [True, False, True], [False, True, False]
    forward, reverse = paired_diagnostic(a, b), paired_diagnostic(b, a)
    assert forward['exact_discordance_p'] == reverse['exact_discordance_p']
    assert forward['net_reduction'] == -reverse['net_reduction']
    assert holm([0.04, 0.01, 0.03]) == [0.06, 0.03, 0.06]
    with pytest.raises(ValueError):
        holm([float('nan')])


def test_annotation_sensitivity_is_fixed_decision_rescoring():
    root = Path(__file__).resolve().parents[1]
    summary = json.loads((root / 'results/v09-research-audit/summary.json').read_text())
    original, _, alternative = summary['annotation_sensitivity']
    assert original['reference_by_alias']['D'] == 'clear'
    assert alternative['reference_by_alias']['D'] == 'escalate'
    for check in original['metrics']:
        assert original['metrics'][check]['answered'] == alternative['metrics'][check]['answered']
    assert alternative['metrics']['isolated_replay']['false_clearances'] == 12
    assert alternative['metrics']['isolated_replay']['reference_failing'] == 48
