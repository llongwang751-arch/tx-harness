"""One fresh Windows host check per product, separate from business runs."""
from contextlib import ExitStack
from datetime import datetime, timezone
import argparse
import json
from pathlib import Path
import time

from run_codex_pilot import ROOT
from run_dsh_locked_settlement import close, handle, system_check, verify_hashes


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('product', choices=['doubao', 'yuanbao'])
    product = parser.parse_args().product
    case = ROOT / 'supplements/week10-pairs'
    plan = json.loads((case / 'register.json').read_bytes())
    root = Path('D:/tx-harness-participants/w10-pairs') / product
    sealed = root / 'sealed'
    paths = {name: sealed / name for name in plan['assets']}
    log = ROOT / 'private/week10-pairs' / product
    verify_hashes(root, plan['inputs'][product])
    verify_hashes(sealed, plan['assets'])
    if (root / 'receipt.json').exists():
        raise ValueError('Receipt already present')
    log.mkdir(parents=True)

    def record(event, **data):
        row = dict(product=product, at=datetime.now(timezone.utc).isoformat(), event=event, **data)
        with (log / 'events.jsonl').open('a', encoding='utf-8', newline='\n') as file:
            print(json.dumps(row), file=file)
        print(row, flush=True)

    with ExitStack() as stack:
        for path in paths.values():
            opened, error = handle(path, 0)
            if error:
                raise OSError(error, path.name)
            stack.callback(close, opened)
        record('start', errors=system_check(paths), assets=plan['assets'])
        limit = time.monotonic() + 900
        while not (log / 'finish').exists():
            if time.monotonic() > limit:
                record('timeout')
                return
            time.sleep(.25)
        verify_hashes(root, plan['inputs'][product])
        record('finish', errors=system_check(paths), receipt=(root / 'receipt.json').is_file())
    record('released', assets=verify_hashes(sealed, plan['assets']))


if __name__ == '__main__':
    main()
