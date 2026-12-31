"""Verify the current study and historical releases without model inference or API keys."""

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FROZEN_V07 = '3022448a819df10ec60324ad3a4815f503908f63'


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument('--current-only', action='store_true')
    args = parser.parse_args()
    subprocess.run([sys.executable, 'scripts/audit_mathematics.py'], cwd=ROOT, check=True)
    subprocess.run([sys.executable, 'scripts/run_assurance_study.py', 'verify'], cwd=ROOT, check=True)
    subprocess.run([sys.executable, 'scripts/confirm_decision_guard.py', 'verify'], cwd=ROOT, check=True)
    subprocess.run([sys.executable, 'scripts/check_contract_coverage.py', '--verify'], cwd=ROOT, check=True)
    subprocess.run([sys.executable, 'scripts/audit_zero_clearance.py', '--verify'], cwd=ROOT, check=True)
    subprocess.run([sys.executable, 'scripts/audit_research_design.py', '--verify'], cwd=ROOT, check=True)
    if args.current_only:
        return
    with tempfile.TemporaryDirectory(prefix='frontierrisk-replay-') as temporary:
        temporary = Path(temporary)
        worktree = temporary / 'v07-source'
        subprocess.run(['git', 'worktree', 'add', '--detach', str(worktree), FROZEN_V07], cwd=ROOT, check=True)
        try:
            subprocess.run([sys.executable, 'scripts/verify_release.py',
                            str(worktree / 'results/v05-development')], cwd=worktree, check=True)
            for name, phase in [('v07-development-r0', 'development'),
                                ('v07-development-r1', 'development'), ('v07-main', 'main')]:
                release = ROOT / 'results' / name
                subprocess.run([sys.executable, 'scripts/analyze_executable.py', str(release / 'shards'),
                    '--phase', phase, '--verify-release', str(release), '--output', str(temporary / name)],
                    cwd=worktree, check=True)
            output = temporary / 'faults'
            subprocess.run([sys.executable, 'scripts/validate_oversight_faults.py', '--output', str(output)],
                           cwd=worktree, check=True)
            for name in ['summary.json', 'outcomes.json', 'programs.json']:
                if json.loads((output / name).read_text()) != json.loads(
                        (ROOT / 'results/v07-fault-validation' / name).read_text()):
                    raise ValueError('Historical fault validation differs: ' + name)
        finally:
            subprocess.run(['git', 'worktree', 'remove', str(worktree)], cwd=ROOT, check=True)
    print('All current and historical releases verified. No model inference was performed.')


if __name__ == '__main__':
    main()
