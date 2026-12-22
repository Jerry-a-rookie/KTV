pass
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
import transformers
from transformers import AutoModel, AutoTokenizer


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(8 * 1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def read_entries(path):
    rows = [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()]
    if not rows:
        raise ValueError('No verified knowledge entries: refusing to produce vectors')
    ids = [r.get('knowledge_id') for r in rows]
    if any(not isinstance(i, str) or not i.strip() for i in ids) or len(set(ids)) != len(ids):
        raise ValueError('Knowledge IDs must be nonempty and unique')
    datasets = {r.get('dataset') for r in rows}
    if len(datasets) != 1 or None in datasets or '' in datasets:
        raise ValueError('All entries must name the same dataset')
    for row in rows:
        if row.get('verification_status') != 'verified':
            raise ValueError('Only verified entries can be encoded')
        if not isinstance(row.get('knowledge_text'), str) or not row['knowledge_text'].strip():
            raise ValueError('Knowledge text is missing')
        if not row.get('sources') or any(not all(s.get(k) for k in ('title','url','location','evidence')) for s in row['sources']):
            raise ValueError('Every entry requires source title, URL, location and evidence')
    return rows


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--input', type=Path, required=True)
    p.add_argument('--output-dir', type=Path, required=True)
    p.add_argument('--model', type=Path, required=True)
    p.add_argument('--device', default='cpu')
    p.add_argument('--batch-size', type=int, default=8)
    args = p.parse_args()
    if args.batch_size < 1:
        raise ValueError('batch size must be positive')
    rows = read_entries(args.input)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    targets = [args.output_dir / 'knowledge_embeddings.npy', args.output_dir / 'embedding_manifest.json']
    if any(t.exists() for t in targets):
        raise FileExistsError('Refusing to overwrite a previous embedding version')
    tok = AutoTokenizer.from_pretrained(args.model, local_files_only=True, padding_side='left')
    model = AutoModel.from_pretrained(args.model, local_files_only=True).to(args.device).eval()
    model.requires_grad_(False)
    tensors = []
    with torch.inference_mode():
        for start in range(0, len(rows), args.batch_size):
            texts = [r['knowledge_text'] for r in rows[start:start + args.batch_size]]
            data = tok(texts, padding=True, truncation=False, return_tensors='pt').to(args.device)
            if data['input_ids'].shape[1] > model.config.max_position_embeddings:
                raise ValueError('Knowledge text exceeds model maximum context')
            hidden = model(**data).last_hidden_state
            tensors.append(F.normalize(hidden[:, -1, :].float(), p=2, dim=-1).cpu())
    result = torch.cat(tensors).numpy()
    if result.shape != (len(rows), 1024) or not np.isfinite(result).all() or not np.allclose(np.linalg.norm(result, axis=1), 1, atol=1e-5):
        raise ValueError('Embedding shape, finiteness or normalization failed')
    np.save(targets[0], result, allow_pickle=False)
    manifest = {'dataset': rows[0]['dataset'], 'input_sha256': digest(args.input),
                'model_path': str(args.model.resolve()), 'model_sha256': digest(args.model / 'model.safetensors'),
                'model_component_sha256': {name: digest(args.model / name) for name in ('config.json', 'tokenizer.json', 'tokenizer_config.json', '1_Pooling/config.json')},
                'pooling': 'last token, left padding', 'normalization': 'L2', 'device': args.device,
                'batch_size': args.batch_size, 'dtype': str(result.dtype), 'shape': list(result.shape),
                'torch': torch.__version__, 'transformers': transformers.__version__,
                'rows': [{'row': i, 'knowledge_id': r['knowledge_id'], 'knowledge_text': r['knowledge_text']} for i, r in enumerate(rows)],
                'embeddings_sha256': digest(targets[0])}
    targets[1].write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'dataset': rows[0]['dataset'], 'shape': list(result.shape), 'output': str(args.output_dir)}, ensure_ascii=False))


if __name__ == '__main__':
    main()
