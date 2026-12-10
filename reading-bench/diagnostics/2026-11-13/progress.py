"""Print progress without exposing partial archaeological scores or answers."""

from collections import Counter
from datetime import datetime, UTC
import json

from common import HERE, read_jsonl


status_path = HERE / 'status.json'
status = json.loads(status_path.read_text()) if status_path.exists() else {'status': 'not started'}
print(json.dumps({'checked_at': datetime.now(UTC).isoformat(), 'status': status}, ensure_ascii=False))
for path in sorted((HERE / 'runs').glob('*/records.jsonl')):
    if path.parent.name == 'cnn':
        print('cnn', len(read_jsonl(path)), 'predictions')
        continue
    records = read_jsonl(path)
    attempts = read_jsonl(path.parent / 'attempts.jsonl')
    counts = Counter((r['stage'], r['valid']) for r in records)
    print(path.parent.name, {'completed_jobs': len(records), 'valid_jobs': sum(r['valid'] for r in records),
          'actual_calls': sum(a['event'] == 'started' for a in attempts),
          'forbidden_tool_events': sum(bool(a.get('tool_used')) for a in attempts),
          'by_stage': {str(k): v for k, v in counts.items()},
          'last_finished': records[-1]['finished_at'] if records else None})
