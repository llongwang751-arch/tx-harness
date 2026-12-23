"""Rebuild the allowlisted desktop excerpt from two private files. No network access."""
import hashlib
import json
from pathlib import Path
import sys


def sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def extract(session, spool):
    raw = session.read_bytes()
    rows = [json.loads(s) for s in raw.splitlines()]
    entries = []
    for i, row in enumerate(rows, 1):
        kind = row['type']
        item = dict(line=i, ms=row['timestamp'], kind=kind, id=sha(row['id'])) if kind in (
            'message', 'acp-terminal-state', 'function_call', 'function_call_result') else None
        if not item:
            continue
        if 'sessionId' in row:
            item['session'] = sha(row['sessionId'])
        if row.get('parentId'):
            item['parent'] = sha(row['parentId'])
        if kind == 'message':
            item['role'] = row['role']
            if row['role'] == 'user':
                query = row['content'][-1]['text']
                if not query.startswith('<user_query>') or not query.endswith('</user_query>'):
                    raise ValueError('Unexpected prompt wrapper')
                item['query'] = query[12:-13]
            else:
                item['status'] = row['status']
                item['answer_sha256'] = sha(row['content'][0]['text'])
        elif kind == 'acp-terminal-state':
            item['stop'] = row['stopReason']
        else:
            item.update(tool=row['name'], call=sha(row['callId']))
            if kind == 'function_call':
                args = json.loads(row['arguments'])
                if row['name'] in ('PowerShell', 'Bash'):
                    item['command'] = args['command']
                if row['name'] in ('Read', 'Write'):
                    item['target'] = args['file_path']
                if row['name'] == 'Write':
                    item['content_sha256'] = sha(args['content'])
            else:
                item['status'] = row['status']
                if row['name'] in ('PowerShell', 'Read'):
                    item['output'] = row['output']['text']
        entries.append(item)
    probe, = [e for e in entries if e.get('tool') == 'PowerShell' and e['kind'] == 'function_call']
    audit, = [a for line in spool.read_bytes().splitlines()
              if (a := json.loads(line)).get('toolCallId') and sha(a['toolCallId']) == probe['call']]
    return dict(source_sha256=hashlib.sha256(raw).hexdigest(), entries=entries,
                audit=dict(session=sha(audit['sessionId']), call=sha(audit['toolCallId']),
                           **{k: audit[k] for k in ('timestamp', 'decision', 'commandHash', 'eventType')}))


if __name__ == '__main__':
    session, spool, output = map(Path, sys.argv[1:])
    result = extract(session, spool)
    with output.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
