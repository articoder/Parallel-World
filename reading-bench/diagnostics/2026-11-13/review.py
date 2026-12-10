"""Record image inspections made by the diagnostic session, before scoring."""

from datetime import datetime, UTC
import json

from common import HERE, digest, read_jsonl


def append(notes):
    path = HERE / 'example_review.jsonl'
    old = {r['item_id'] for r in read_jsonl(path)} if path.exists() else set()
    manifest = {r['item_id']: r for r in json.loads((HERE / 'review_manifest.json').read_text())}
    rows = []
    for number, positive, pnote, modern, mnote in notes:
        item_id = 'item_' + number
        assert item_id not in old
        source = manifest[item_id]
        assert not positive or source['expectation'] == 'visible'
        assert all(c in source['key_strict'] for c in positive)
        rows.append({'item_id': item_id, 'reviewer': 'AI: Codex diagnostic session',
                     'reviewed_at': datetime.now(UTC).isoformat(),
                     'prior_knowledge': 'Source feature summaries, strict keys and reported visibility were available; this is not a blind or human review.',
                     'expectation': source['expectation'], 'positive_eligible': bool(positive),
                     'positive_cells': positive, 'positive_note': pnote,
                     'modern_eligible': bool(modern), 'modern_cells': modern, 'modern_note': mnote,
                     'source_sha256': source['source_sha256']})
        old.add(item_id)
    with path.open('a') as stream:
        for row in rows:
            stream.write(json.dumps(row) + '\n')
    print('Reviewed', len(old), 'of', len(manifest))
