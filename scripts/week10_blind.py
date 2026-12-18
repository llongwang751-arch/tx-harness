"""Build a private, shuffled five-run review packet or verify its commitment."""
import argparse
import hashlib
import json
from pathlib import Path
import secrets
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'public/week9-common-settlement'
REVIEW = ROOT / 'reports/week10'
PACKET = 'W9-blind.zip'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def check(condition, msg):
    if not condition:
        raise ValueError(msg)


def contents(mapping):
    runs = json.loads((BASE / 'results.json').read_bytes())['results']
    check(set(mapping) == set('ABCDE') and set(mapping.values()) == set(runs), 'Incomplete mapping')
    files = {
        'instructions.md': (REVIEW / 'blind-instructions.md').read_bytes(),
        'prompt.txt': (ROOT / 'supplements/week9-common-settlement/prompt.txt').read_bytes(),
        'settlement-input.txt': (BASE / 'participant-input/settlement-input.txt').read_bytes(),
        'return.csv': ('\ufeff编号,入账与顺序20,明细金额25,排除与优先级20,精确汇总25,三表对账10,总分,依据和差异\n'
                       + ''.join(f'{key},,,,,,,\n' for key in sorted(mapping))).encode()
    }
    for key, product in sorted(mapping.items()):
        run = runs[product]
        for name in ('ledger.csv', 'rejects.csv', 'summary.json'):
            data = (BASE / 'originals' / run['run_id'] / 'outputs' / name).read_bytes()
            check(digest(data) == run['outputs_sha256'][name], 'Original changed')
            files[f'{key}/{name}'] = data
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--verify', action='store_true')
    parser.add_argument('--reserve', action='store_true', help='Verify the separate, reshuffled reserve packet')
    args = parser.parse_args()
    if args.reserve and not args.verify:
        parser.error('--reserve only applies to verification')
    folder = args.folder.resolve()
    check(folder.is_relative_to((ROOT / 'private').resolve()), 'Use private/ for the key and packet')
    packet = folder / PACKET
    key = folder / 'mapping.json'
    if not args.verify:
        folder.mkdir(parents=True, exist_ok=False)
        products = sorted(json.loads((BASE / 'results.json').read_bytes())['results'])
        secrets.SystemRandom().shuffle(products)
        mapping = dict(zip('ABCDE', products))
        key.write_bytes(json.dumps(dict(nonce=secrets.token_hex(32), mapping=mapping)).encode())
        with ZipFile(packet, 'x') as archive:
            for name, data in contents(mapping).items():
                archive.writestr(ZipInfo(name), data)
        commitment = {'packet_sha256': digest(packet.read_bytes()), 'key_sha256': digest(key.read_bytes())}
        (folder / 'commitment.json').write_bytes((json.dumps(commitment, indent=2) + '\n').encode())
    else:
        name = 'reserve-commitment.json' if args.reserve else 'commitment.json'
        commitment = json.loads((REVIEW / name).read_bytes())
        check(digest(key.read_bytes()) == commitment['key_sha256'], 'Key changed')
        check(digest(packet.read_bytes()) == commitment['packet_sha256'], 'Packet changed')
        files = contents(json.loads(key.read_bytes())['mapping'])
        with ZipFile(packet) as archive:
            check(archive.namelist() == list(files), 'Unexpected names or order')
            for name, data in files.items():
                check(archive.read(name) == data, 'Packet mismatch: ' + name)
    print('5 packets / 15 original outputs', commitment)


if __name__ == '__main__':
    main()
