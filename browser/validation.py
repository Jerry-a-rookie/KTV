pass

import hashlib
import json
from pathlib import Path

import numpy as np


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verify_vector_mapping(directory, rows, jsonl_errors=None):
    pass






    directory = Path(directory)
    manifest_path = directory / 'embedding_manifest.json'
    vector_path = directory / 'knowledge_embeddings.npy'
    jsonl_path = directory / 'knowledge_verified.jsonl'
    reasons = []

    manifest = None
    try:
        manifest = json.loads(manifest_path.read_text(encoding='utf-8-sig'))
        if not isinstance(manifest, dict):
            reasons.append('embedding_manifest.json is not a JSON object')
            manifest = None
    except FileNotFoundError:
        reasons.append('embedding_manifest.json not found')
    except (OSError, UnicodeDecodeError) as exc:
        reasons.append(f'embedding_manifest.json unreadable ({type(exc).__name__})')
    except ValueError as exc:
        reasons.append(f'embedding_manifest.json is not valid JSON ({exc})')

    array = None
    shape = []
    dtype = None
    if not vector_path.exists():
        reasons.append('knowledge_embeddings.npy not found')
    else:
        try:
            array = np.load(vector_path, mmap_mode='r', allow_pickle=False)
            shape = [int(v) for v in array.shape]
            dtype = str(array.dtype)
        except (OSError, ValueError) as exc:
            reasons.append(f'knowledge_embeddings.npy unreadable ({type(exc).__name__})')

    if jsonl_errors:
        reasons.append(f'knowledge_verified.jsonl has {len(jsonl_errors)} parse/format error(s); row order cannot be trusted')

    if manifest is None or array is None:
        return {'validated': False, 'reasons': reasons, 'basis': None, 'checks': []}

    checks = []

    def check(key, label, ok):
        ok = bool(ok)
        checks.append({'key': key, 'label': label, 'ok': ok})
        return ok

    try:
        jsonl_hash = digest(jsonl_path) if jsonl_path.exists() else None
    except OSError:
        jsonl_hash = None
    if not check('jsonl_sha256', 'knowledge_verified.jsonl SHA-256 matches manifest input_sha256',
                 jsonl_hash is not None and jsonl_hash == manifest.get('input_sha256')):
        reasons.append('JSONL SHA-256 does not match manifest input_sha256')

    try:
        embeddings_hash = digest(vector_path)
    except OSError:
        embeddings_hash = None
    if not check('embeddings_sha256', 'knowledge_embeddings.npy SHA-256 matches manifest embeddings_sha256',
                 embeddings_hash is not None and embeddings_hash == manifest.get('embeddings_sha256')):
        reasons.append('embedding SHA-256 does not match manifest embeddings_sha256')

    mshape = manifest.get('shape')
    mrows = manifest.get('rows')
    shape_text = ' × '.join(str(v) for v in shape) if shape else 'unknown'
    counts_ok = (
        isinstance(mshape, list)
        and len(mshape) == 2
        and all(isinstance(v, int) and not isinstance(v, bool) for v in mshape)
        and mshape == shape
        and isinstance(mrows, list)
        and len(rows) == len(mrows) == (shape[0] if shape else -1)
        and len(shape) == 2
        and shape[1] > 0
    )
    if not check('shape', f'Array shape {shape_text} matches manifest shape {mshape} and JSONL row count {len(rows)}', counts_ok):
        reasons.append(f'manifest shape {mshape}, array shape {shape} and JSONL row count {len(rows)} do not agree')

    if not check('dtype', f'Embedding dtype {dtype} matches manifest dtype {manifest.get("dtype")}',
                 manifest.get('dtype') is None or manifest.get('dtype') == dtype):
        reasons.append(f'embedding dtype {dtype} does not match manifest dtype {manifest.get("dtype")}')

    order_ok = ids_ok = texts_ok = counts_ok
    if isinstance(mrows, list):
        for index, item in enumerate(mrows):
            if not isinstance(item, dict) or item.get('row') != index:
                order_ok = False
            if index >= len(rows) or not isinstance(item, dict) or item.get('knowledge_id') != rows[index].get('knowledge_id'):
                ids_ok = False
            if index >= len(rows) or not isinstance(item, dict) or item.get('knowledge_text') != rows[index].get('knowledge_text'):
                texts_ok = False
    if not check('row_order', f'Manifest rows are numbered 0..{max(len(rows) - 1, 0)} in JSONL order', order_ok):
        reasons.append('manifest row numbers are not sequential in JSONL order')
    if not check('ids', 'Manifest knowledge_id values match JSONL rows by position', ids_ok):
        reasons.append('manifest knowledge_id values do not match JSONL positions')
    if not check('texts', 'Manifest knowledge_text values match JSONL rows by position', texts_ok):
        reasons.append('manifest knowledge_text values do not match JSONL positions')

    try:
        finite = bool(np.isfinite(array).all())
    except (TypeError, ValueError):
        finite = False
    if not check('finite', 'Embedding values are all finite', finite):
        reasons.append('embedding array contains non-finite values')

    if reasons or not all(item['ok'] for item in checks):
        return {'validated': False, 'reasons': reasons or ['vector validation failed'], 'basis': None, 'checks': checks}

    basis = {
        'manifest': 'embedding_manifest.json',
        'shape': shape,
        'dtype': dtype,
        'row_count': len(rows),
        'input_sha256': manifest.get('input_sha256'),
        'embeddings_sha256': manifest.get('embeddings_sha256'),
        'pooling': manifest.get('pooling'),
        'normalization': manifest.get('normalization'),
        'max_length': manifest.get('max_length'),
        'model_sha256': manifest.get('model_sha256'),
        'checks': checks,
    }
    return {'validated': True, 'reasons': [], 'basis': basis, 'checks': checks}
