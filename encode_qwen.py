from run import *


def encode(src, model, dest):
    import torch
    from transformers import AutoTokenizer, AutoModel

    src = Path(src)
    p = Path(model)
    dest = Path(dest).resolve()
    if ROOT / "knowledge" in [dest, *dest.parents]:
        raise ValueError("Protected archive")
    rows = [json.loads(l) for l in read(src).splitlines()]
    if any(r.get("verification_status") != "verified" for r in rows):
        raise ValueError("Only verified entries can be encoded")
    if not rows:
        raise ValueError("Empty bank")
    tok = AutoTokenizer.from_pretrained(p, local_files_only=True, padding_side="left")
    net = (
        AutoModel.from_pretrained(p, local_files_only=True)
        .to("cuda" if torch.cuda.is_available() else "cpu")
        .eval()
    )
    chunks = []
    with torch.inference_mode():
        for i in range(0, len(rows), 8):
            x = tok(
                [r["knowledge_text"] for r in rows[i : i + 8]],
                padding=True,
                truncation=True,
                max_length=512,
                return_tensors="pt",
            ).to(net.device)
            chunks.append(
                torch.nn.functional.normalize(
                    net(**x).last_hidden_state[:, -1, :].float(), dim=1
                )
                .cpu()
                .numpy()
            )
    a = np.concatenate(chunks)
    if not np.isfinite(a).all():
        raise ValueError("Invalid embeddings")
    dest.mkdir(parents=True, exist_ok=False)
    f = dest / "knowledge_embeddings.npy"
    np.save(f, a)
    dump(
        dest / "embedding_manifest.json",
        dict(
            shape=list(a.shape),
            input_sha256=sha(src),
            embeddings_sha256=sha(f),
            model=p.name,
            ids=[r["knowledge_id"] for r in rows],
            pooling="last token, L2",
            max_length=512,
        ),
    )


if __name__ == "__main__":
    encode(*sys.argv[1:])
