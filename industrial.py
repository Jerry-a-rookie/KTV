pass

import json, hashlib, os, urllib.request
from datetime import datetime, timezone
from urllib.parse import urlsplit
from pathlib import Path
import numpy as np


def now():
    return datetime.now(timezone.utc).isoformat()


def log(path, row):
    with path.open("a", encoding="utf8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def profile(p, task):
    x = np.load(p, allow_pickle=False, mmap_mode="r")
    if x.ndim != 3 or min(x.shape) < 1:
        raise ValueError("Supply nonempty [window,time,channel] training features")
    seed = task.get("seed", 20261201)
    rng = np.random.default_rng(seed)
    n = min(len(x), task.get("sample_size", 256))
    if n < 1:
        raise ValueError("sample_size")
    groups = np.zeros(len(x), int)
    if task.get("train_groups"):
        groups = np.load(task["train_groups"], allow_pickle=False)
        if groups.shape != (len(x),):
            raise ValueError("Expected one training condition per window")
    names, inv = np.unique(groups, return_inverse=True)
    order = np.argsort(inv)
    counts = np.bincount(inv)
    buckets = [
        rng.permutation(a).tolist() for a in np.split(order, np.cumsum(counts)[:-1])
    ]
    selected = []
    while len(selected) < n:
        for j in rng.permutation(len(buckets)):
            if buckets[j]:
                selected.append(buckets[j].pop())
            if len(selected) == n:
                break
    a = x[selected].astype(float)
    a[~np.isfinite(a)] = np.nan

    def clean(v):
        return [round(float(i), 6) if np.isfinite(i) else None for i in v]

    avg = np.nanmean(a, axis=(0, 1))
    centered = a - np.nanmean(a, axis=1, keepdims=True)
    rms = np.sqrt(np.nanmean(centered**2, axis=1))
    crest = np.nanmax(abs(centered), axis=1) / np.where(rms > 0, rms, np.nan)
    width = max(1, a.shape[1] // 4)
    z = a.reshape(-1, a.shape[-1])
    z = z[np.isfinite(z).all(1)]
    pairs = []
    if len(z) > 1 and 1 < z.shape[1] <= 128:
        corr = np.corrcoef(z.T)
        pairs = sorted(
            [
                (i, j, round(float(corr[i, j]), 5))
                for i in range(len(corr))
                for j in range(i)
                if np.isfinite(corr[i, j])
            ],
            key=lambda t: -abs(t[2]),
        )[:12]
    summary = dict(
        split="training",
        shape=x.shape,
        seed=seed,
        sampling="random without replacement, round-robin by supplied group",
        indices=selected,
        missing_fraction=clean(np.isnan(a).mean((0, 1))),
        channel_mean=clean(avg),
        channel_std=clean(np.nanstd(a, (0, 1))),
        median_crest_factor=clean(np.nanmedian(crest, axis=0)),
        mean_last_minus_first_quarter=clean(
            np.nanmean(a[:, -width:], (0, 1)) - np.nanmean(a[:, :width], (0, 1))
        ),
        strongest_correlations_zero_based=pairs,
        conditions_supplied=bool(task.get("train_groups")),
        total_groups=len(names),
        groups=[],
    )
    for j in np.unique(inv[selected]):
        part = a[inv[selected] == j]
        summary["groups"].append(
            dict(
                group=str(names[j]),
                total=int(counts[j]),
                sampled=len(part),
                mean=clean(np.nanmean(part, (0, 1))),
            )
        )
    if (
        task.get("effective_hz")
        and task.get("uniform_sampling_confirmed")
        and a.shape[1] >= 4
    ):
        hz = float(task["effective_hz"])
        if hz <= 0:
            raise ValueError("effective_hz")
        power = np.nanmean(abs(np.fft.rfft(centered, axis=1)) ** 2, axis=0)[1:]
        summary["effective_hz"] = hz
        summary["peak_non_dc_hz"] = [
            (
                float((np.argmax(v) + 1) * hz / a.shape[1])
                if np.isfinite(v).all() and max(v) > 0
                else None
            )
            for v in power.T
        ]
    return summary


def post(endpoint, payload):
    req = urllib.request.Request(
        "https://api.tavily.com/" + endpoint,
        json.dumps(payload).encode(),
        {
            "Content-Type": "application/json",
            "Authorization": "Bearer " + os.environ["TAVILY_API_KEY"],
        },
    )
    with urllib.request.urlopen(req, timeout=60) as res:
        return json.load(res)


def retrieve(plan, opts, out, known):
    pass
    docs = {}
    for item in plan[: opts.get("queries_per_round", 7)]:
        q = item["query"].strip()
        if (
            not q
            or len(q) > 300
            or q in known
            or any(t in q for t in ("@", "\\", "://", "/"))
        ):
            continue
        known.add(q)
        payload = dict(
            query=q, max_results=opts.get("results_per_query", 3), include_answer=False
        )
        if opts.get("domains"):
            payload["include_domains"] = opts["domains"]
        record = dict(time=now(), topic=item["topic"], query=q)
        try:
            hits = post("search", payload)["results"]
            candidates = {
                h["url"]: h.get("title") or h["url"]
                for h in hits
                if urlsplit(h["url"]).scheme == "https"
            }
            log(out / "search.jsonl", dict(record, hits=candidates))
            urls = [u for u in candidates if u not in known][
                : opts.get("extract_per_query", 1)
            ]
            if not urls:
                continue
            result = post("extract", dict(urls=urls, format="markdown"))
            for hit in result.get("results", []):
                url = hit["url"]
                raw = hit.get("raw_content") or ""
                if url not in urls or not raw.strip():
                    continue
                known.add(url)
                key = "web_" + hashlib.sha256(url.encode()).hexdigest()[:16]
                size = opts.get("chars_per_source", 4500)
                terms = [w.lower() for w in q.split() if len(w) > 3]
                blocks = [raw[i : i + size] for i in range(0, len(raw), size)]
                pos = max(
                    range(len(blocks)),
                    key=lambda i: sum(w in blocks[i].lower() for w in terms),
                )
                docs[key] = dict(
                    title=candidates[url],
                    url=url,
                    accessed=now()[:10],
                    text=blocks[pos],
                    offset=pos * size,
                    sha256=hashlib.sha256(raw.encode()).hexdigest(),
                    kind="extracted",
                )
                log(out / "evidence.jsonl", dict(key=key, **docs[key]))
            for url in urls:
                if url not in known:
                    log(out / "gaps.jsonl", dict(record, inaccessible=url))
        except (OSError, KeyError, ValueError) as e:
            log(
                out / "gaps.jsonl",
                dict(record, error=type(e).__name__, status=getattr(e, "code", None)),
            )
    return docs
