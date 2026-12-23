"""Single-use WorkBuddy desktop capture. Only the operator sends the two prompts."""
from contextlib import ExitStack
from datetime import datetime, timezone
import json
from pathlib import Path
import time

from run_codex_pilot import ROOT
from run_dsh_locked_settlement import close, handle, system_check, verify_hashes


def main():
    case = ROOT / 'supplements/week10-workbuddy'
    plan = json.loads((case / 'registration.json').read_bytes())
    local = ROOT / 'private/week10-workbuddy'
    folder = local / 'sealed'
    work = Path('D:/tx-harness-participants') / plan['run_id']
    paths = {name: folder / name for name in plan['assets']}
    inputs = {'settlement-input.txt': plan['input_sha256']}
    verify_hashes(case, plan['prompts'])
    verify_hashes(work, inputs)
    verify_hashes(folder, plan['assets'])
    if any((work / 'outputs').iterdir()):
        raise ValueError('Expected empty outputs')
    capture = local / 'lock'
    capture.mkdir()

    def log(event, **data):
        payload = dict(at=datetime.now(timezone.utc).isoformat(), event=event, **data)
        with (capture / 'events.jsonl').open('a', encoding='utf-8', newline='\n') as stream:
            stream.write(json.dumps(payload) + '\n')
        print(payload, flush=True)

    with ExitStack() as stack:
        for path in paths.values():
            opened, error = handle(path, 0)
            if error:
                raise OSError(error, path.name)
            stack.callback(close, opened)
        log('start', errors=system_check(paths), assets=plan['assets'], inputs=inputs)
        limit = time.monotonic() + 900
        for phase in ('before_task', 'finish'):
            while not (capture / phase).is_file():
                if time.monotonic() > limit or (capture / 'abort').exists():
                    log('aborted')
                    return
                time.sleep(.2)
            verify_hashes(work, inputs)
            log(phase, errors=system_check(paths))
    verify_hashes(folder, plan['assets'])
    log('released', assets=plan['assets'])


if __name__ == '__main__':
    main()
