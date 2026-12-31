"""Use AnyCell's external ledger writer with this release's tree checker."""
from pathlib import Path
import sys
import emit
import boxcheck

if __name__ == '__main__':
    if len(sys.argv) != 5:
        raise SystemExit('export_rows.py fresh.lean input.sp claim.json certificate.json')
    emit.check = boxcheck.replay
    with Path(sys.argv[1]).open('x') as output:
        emit.write(output, [sys.argv[2:]])
