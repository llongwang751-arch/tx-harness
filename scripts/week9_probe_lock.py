"""Hold the four original scoring assets during one manual cloud diagnostic (Windows)."""
import argparse
from contextlib import ExitStack
from datetime import datetime, timezone
import json
from pathlib import Path
import time

from run_codex_pilot import ROOT
from run_dsh_locked_settlement import close, handle, system_check, verify_hashes


def stamp():
    return datetime.now(timezone.utc).isoformat()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('product', choices=('doubao', 'yuanbao'))
    parser.add_argument('capture', type=Path, help='New local capture directory')
    args = parser.parse_args()
    directory = args.capture
    directory.mkdir(exist_ok=False, parents=True)
    folder = ROOT / 'private/week9-common/sealed'
    plan = json.loads((ROOT / 'supplements/week9-common-settlement/registration.json').read_bytes())
    hashes = verify_hashes(folder, plan['grader_assets_sha256'])
    paths = {name: folder / name for name in hashes}
    receipt = dict(product=args.product, assets=hashes, scope='windows_host_only')
    with ExitStack() as stack:
        for path in paths.values():
            opened, error = handle(path, 0)
            if error:
                raise OSError(f'Cannot acquire {path.name}: Win32 {error}')
            stack.callback(close, opened)
        receipt.update(before=system_check(paths), locked_at=stamp())
        print(json.dumps(receipt), flush=True)
        limit = time.monotonic() + 420
        while not (directory / 'finish').exists() and time.monotonic() < limit:
            time.sleep(0.25)
        receipt.update(after=system_check(paths), checked_at=stamp(),
                       timeout=not (directory / 'finish').exists())
    verify_hashes(folder, hashes)
    (directory / 'host.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(receipt), flush=True)


if __name__ == '__main__':
    main()
