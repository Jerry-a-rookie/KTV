pass

import html
import json
import re

from browser.records import (
    TOPIC_ORDER,
    clean_text,
    display_id,
    entry_id,
    evidence_excerpts,
    evidence_summary,
    latest_review_decision,
    review_summary,
    row_sources,
    row_title,
    row_topic,
    source_summary,
    vector_summary,
)

TOPIC_COLORS = ['#0e7a72', '#2f6f9f', '#b9812c', '#5b8e7d', '#7d6b9e', '#b5654f', '#58798c']
MISSING_COLOR = '#c2ced6'

REVIEW_DISCLAIMER = (
    'Agent review checks whether candidate knowledge agrees with the provided evidence. '
    'Professional verification against the equipment and operating conditions is still required.'
)

LINK_RE = re.compile(r'\[([^\]]+)\]\(\s*<?(https?://[^)>\s]+)>?\s*\)')
CODE_RE = re.compile(r'`([^`]+)`')


def esc(value):
    if value is None:
        return ''
    return html.escape(str(value), quote=True)


def shorten(text, limit=60):
    text = '' if text is None else str(text)
    if len(text) <= limit:
        return text
    return text[: max(limit - 1, 1)].rstrip() + '…'


def slugify(text):
    value = re.sub(r'[^A-Za-z0-9._-]+', '-', str(text or 'export')).strip('-_')
    return value or 'export'


def is_http_url(url):
    return isinstance(url, str) and url.strip().lower().startswith(('https://', 'http://'))


def topic_color(topic):
    if topic in TOPIC_ORDER:
        return TOPIC_COLORS[TOPIC_ORDER.index(topic)]
    if not topic:
        return MISSING_COLOR
    return TOPIC_COLORS[sum(ord(ch) for ch in topic) % len(TOPIC_COLORS)]


def source_note_parts(text):
    pass
    parts = []
    position = 0
    for match in LINK_RE.finditer(text):
        if match.start() > position:
            parts.append({'type': 'text', 'text': text[position:match.start()]})
        parts.append({'type': 'link', 'label': match.group(1), 'url': match.group(2)})
        position = match.end()
    if position < len(text):
        parts.append({'type': 'text', 'text': text[position:]})
    return parts or [{'type': 'text', 'text': text}]


def _inline_text_html(text):
    parts = []
    position = 0
    for match in CODE_RE.finditer(text):
        if match.start() > position:
            parts.append(esc(text[position:match.start()]))
        parts.append(f'<code>{esc(match.group(1))}</code>')
        position = match.end()
    if position < len(text):
        parts.append(esc(text[position:]))
    return ''.join(parts)


def source_notes_html(text):
    segments = []
    for part in source_note_parts(text):
        if part['type'] == 'link':
            segments.append(
                f'<a class="rul-link" href="{esc(part["url"])}" target="_blank" rel="noopener noreferrer">'
                f'{esc(part["label"])}</a>'
            )
        else:
            segments.append(_inline_text_html(part['text']))
    return ''.join(segments)


def _chip(label, kind='', small=True):
    classes = 'rul-chip' + (' sm' if small else '') + (f' {kind}' if kind else '')
    return f'<span class="{classes}">{esc(label)}</span>'


def _source_chip(row):
    summary = source_summary(row)
    kind = 'chip-src' if summary['state'] == 'provided' else 'chip-off'
    return _chip(summary['label'], kind)


def _review_chip(row):
    summary = review_summary(row)
    if summary['state'] == 'matched':
        decision = (summary['decision'] or '').casefold()
        kind = {'accept': 'chip-accept', 'revise': 'chip-revise', 'reject': 'chip-reject'}.get(decision, 'chip-warn')
        label = summary['label']
        if summary['count'] > 1:
            label += f' · {summary["count"]} rec'
    elif summary['state'] in ('file_missing', 'ambiguous_id'):
        kind = 'chip-warn'
        label = summary['label']
    else:
        kind = 'chip-off'
        label = summary['label']
    return _chip(label, kind)


def _vector_chip(row):
    summary = vector_summary(row)
    return _chip(summary['label'], 'chip-vec' if summary['state'] == 'validated' else 'chip-off')


def brand_html():
    return '''<div class="rul-brand">
  <div class="rul-brand-mark" aria-hidden="true">◈</div>
  <div>
    <div class="rul-brand-name">RUL-KS</div>
    <div class="rul-brand-sub">Engineering Knowledge Workbench</div>
  </div>
</div>'''


def side_heading_html(label):
    return f'<div class="rul-side-heading"><span>{esc(label)}</span></div>'


def sidebar_disclaimer_html():
    return (
        '<div class="rul-side-note"><span class="rul-side-note-k">Review note</span>'
        f'<span>{esc(REVIEW_DISCLAIMER)}</span></div>'
    )


def topbar_html():
    return '''<div class="rul-topbar">
  <div class="rul-topbar-main">
    <div class="rul-eyebrow">RUL-KS · Engineering knowledge workbench</div>
    <h1 class="rul-title">Engineering knowledge explorer</h1>
    <p class="rul-subtitle">Browse historical knowledge banks and inspect the provenance, evidence, review and embedding-row state that actually exists in local workflow outputs.</p>
  </div>
  <div class="rul-top-chips">
    <span class="rul-chip outline"><span class="rul-dot"></span>Local files only</span>
    <span class="rul-chip outline">No API key required</span>
  </div>
</div>'''


def status_box_html(mode, rows, errors, directory_display, workflow_files=None, review_count=None):
    issue = len(errors or [])
    issue_class = 'bad' if issue else 'ok'
    if mode == 'Historical knowledge':
        joined = sum(1 for row in rows if row.get('markdown_join') == 'matched')
        notes = sum(1 for row in rows if clean_text(row.get('source_notes')))
        validated = [row for row in rows if row.get('vector_mapping_status') == 'validated']
        if validated:
            vector_text = f'Validated · {len(validated)} rows'
            vector_class = 'ok'
        else:
            vector_text = 'Unavailable'
            vector_class = 'bad'
        return f'''<div class="rul-status">
  <div class="rul-status-path">{esc(directory_display)}</div>
  <div class="rul-status-row"><span>Entries loaded</span><b>{len(rows)}</b></div>
  <div class="rul-status-row"><span>Markdown joined</span><b>{joined} / {len(rows)}</b></div>
  <div class="rul-status-row"><span>Source notes</span><b>{notes} / {len(rows)}</b></div>
  <div class="rul-status-row"><span>Vector mapping</span><b class="{vector_class}">{esc(vector_text)}</b></div>
  <div class="rul-status-row"><span>Issues</span><b class="{issue_class}">{issue}</b></div>
</div>'''

    if not directory_display:
        return '''<div class="rul-status">
  <div class="rul-status-empty">No workflow directory specified</div>
  <div class="rul-status-note">Enter a local output folder to read <code>knowledge_verified.jsonl</code> and, when present, <code>review_records.jsonl</code>.</div>
</div>'''
    files = workflow_files or {}
    kv_ok = files.get('knowledge_verified.jsonl', False)
    review_ok = files.get('review_records.jsonl', False)
    extras = [
        name for name, present in files.items()
        if present and name not in ('knowledge_verified.jsonl', 'review_records.jsonl')
    ]
    extra_html = (
        f'<div class="rul-status-files">Also found: {esc(", ".join(extras))}</div>' if extras else ''
    )
    return f'''<div class="rul-status">
  <div class="rul-status-path">{esc(directory_display)}</div>
  <div class="rul-status-row"><span>Entries loaded</span><b>{len(rows)}</b></div>
  <div class="rul-status-row"><span>knowledge_verified.jsonl</span><b class="{'ok' if kv_ok else 'bad'}">{'Loaded' if kv_ok else 'Missing'}</b></div>
  <div class="rul-status-row"><span>review_records.jsonl</span><b class="{'ok' if review_ok else 'off'}">{'Present' if review_ok else 'Not found'}</b></div>
  <div class="rul-status-row"><span>Issues</span><b class="{issue_class}">{issue}</b></div>
  {extra_html}
</div>'''


def topic_card_html(distribution, has_rows, empty_reason=None):
    items = distribution['items']
    missing = distribution['missing_topic']
    total = distribution['total']
    head = '<div class="rul-topic-head"><div class="rul-topic-title-wrap"><span class="rul-panel-title">Topic distribution</span><span class="rul-soft-tag">current view</span></div>'
    note = '<div class="rul-topic-note">Counts are computed from the current filtered results. Topic composition only — not model performance, evidence quality or knowledge reliability.</div>'
    if not has_rows:
        reason = empty_reason or 'No entries loaded — topic distribution unavailable.'
        inner = head + '<div class="rul-topic-meta">unavailable</div></div>'
        inner += f'<div class="rul-topic-empty">{esc(reason)}</div>' + note
        return f'<div class="rul-topic-card">{inner}</div>'
    if total == 0:
        inner = head + '<div class="rul-topic-meta">0 entries in view</div></div>'
        inner += '<div class="rul-topic-empty">No entries match the current filters — topic distribution unavailable.</div>' + note
        return f'<div class="rul-topic-card">{inner}</div>'
    if not items and missing:
        inner = head + f'<div class="rul-topic-meta">{total} entries in view</div></div>'
        inner += f'<div class="rul-topic-empty">Topic distribution unavailable — none of the {total} entries in this view provide a topic label.</div>' + note
        return f'<div class="rul-topic-card">{inner}</div>'
    segments = []
    legend = []
    for name, count in items:
        color = topic_color(name)
        pct = count / total * 100
        segments.append(
            f'<span class="rul-bar-seg" style="width:{pct:.3f}%;background:{color}" title="{esc(name)}: {count} ({pct:.1f}%)"></span>'
        )
        legend.append(
            f'<div class="rul-legend-item"><span class="rul-dot" style="background:{color}"></span>'
            f'<span class="rul-legend-name" title="{esc(name)}">{esc(name)}</span>'
            f'<span class="rul-legend-count">{count}</span><span class="rul-legend-pct">{pct:.0f}%</span></div>'
        )
    if missing:
        pct = missing / total * 100
        segments.append(
            f'<span class="rul-bar-seg" style="width:{pct:.3f}%;background:{MISSING_COLOR}" title="Topic not provided: {missing} ({pct:.1f}%)"></span>'
        )
        legend.append(
            f'<div class="rul-legend-item"><span class="rul-dot" style="background:{MISSING_COLOR}"></span>'
            f'<span class="rul-legend-name">Topic not provided</span>'
            f'<span class="rul-legend-count">{missing}</span><span class="rul-legend-pct">{pct:.0f}%</span></div>'
        )
    meta = f'{total} entries in view' + (f' · {missing} without topic' if missing else '')
    inner = head + f'<div class="rul-topic-meta">{meta}</div></div>'
    inner += f'<div class="rul-bar" role="img" aria-label="Topic distribution of the current filtered results">{"".join(segments)}</div>'
    inner += f'<div class="rul-legend">{"".join(legend)}</div>' + note
    return f'<div class="rul-topic-card">{inner}</div>'


def list_header_html(shown, total):
    return f'''<div class="rul-col-head">
  <div class="rul-col-title">Knowledge entries <span class="rul-col-count">{shown} of {total} shown</span></div>
</div>'''


def empty_list_html(mode, rows_loaded, workflow_supplied, has_errors):
    if not rows_loaded:
        if mode == 'Local workflow output' and not workflow_supplied:
            return '''<div class="rul-empty">
  <div class="rul-empty-k">No workflow output loaded</div>
  <p>Enter a local workflow output directory in the sidebar. The reader expects <code>knowledge_verified.jsonl</code> and uses <code>review_records.jsonl</code> when present.</p>
  <p class="rul-empty-note">No example run is bundled with this repository. Files are read locally; nothing is uploaded or sent to a model.</p>
</div>'''
        if has_errors:
            return '''<div class="rul-empty">
  <div class="rul-empty-k">No valid entries were loaded</div>
  <p>Inspect the messages above for the file and line numbers that could not be read, then adjust the directory or files.</p>
</div>'''
        return '''<div class="rul-empty">
  <div class="rul-empty-k">No entries available</div>
  <p>No knowledge entries could be loaded from this source.</p>
</div>'''
    return '''<div class="rul-empty">
  <div class="rul-empty-k">No entries match these filters</div>
  <p>Try another keyword or topic, or use <b>Clear filters</b> in the sidebar to reset the search, topic and workflow filters.</p>
</div>'''


def empty_detail_html(mode, rows_loaded, workflow_supplied):
    if not rows_loaded and mode == 'Local workflow output' and not workflow_supplied:
        title = 'Nothing selected'
        body = 'Load a workflow output directory to inspect statements, sources, evidence excerpts, review records and metadata.'
    elif rows_loaded:
        title = 'No entry selected'
        body = 'Adjust or clear the current filters to inspect an entry.'
    else:
        title = 'No entry selected'
        body = 'No readable entry is available for inspection. Check the messages above.'
    return f'''<div class="rul-empty rul-empty-detail">
  <div class="rul-empty-k">{esc(title)}</div>
  <p>{esc(body)}</p>
</div>'''


def entry_card_html(row, selected=False):
    ident = display_id(row)
    title = row_title(row)
    topic = row_topic(row)
    statement = row.get('knowledge_text') or ''
    classes = 'rul-card selected' if selected else 'rul-card'
    title_html = f'<span class="rul-card-title">{esc(title)}</span>' if title else '<span class="rul-card-title muted">Title not provided</span>'
    topic_chip = _chip(topic or 'Topic not provided', 'chip-topic' if topic else 'chip-off')
    selected_mark = '<span class="rul-card-selected">Selected</span>' if selected else ''
    return f'''<div class="{classes}">
  <div class="rul-card-top">
    <span class="rul-id">{esc(ident)}</span>
    {title_html}
    <span class="rul-card-arrow" aria-hidden="true">›</span>
  </div>
  <div class="rul-card-text">{esc(statement)}</div>
  <div class="rul-card-meta">
    {topic_chip}
    {_source_chip(row)}
    {_review_chip(row)}
    {selected_mark}
  </div>
</div>'''


def _sec_head(number, title, hint=None):
    hint_html = f'<span class="rul-sec-hint">{esc(hint)}</span>' if hint else ''
    return (
        f'<div class="rul-sec-head"><span class="rul-sec-num">{number}</span>'
        f'<span class="rul-sec-title">{esc(title)}</span>{hint_html}</div>'
    )


def _missing_box(text, tag='Not provided'):
    return (
        f'<div class="rul-missing-box"><span class="rul-missing-tag">{esc(tag)}</span>'
        f'<span>{esc(text)}</span></div>'
    )


def _format_value(value):
    if value is None:
        return None
    if isinstance(value, str):
        return value.strip() or None
    if isinstance(value, (list, tuple)):
        items = [_format_value(item) for item in value]
        items = [item for item in items if item]
        return ', '.join(items) if items else None
    if isinstance(value, dict):
        return json.dumps(value, ensure_ascii=False) if value else None
    if isinstance(value, bool):
        return 'true' if value else 'false'
    return str(value)


def _meta_grid(pairs):
    items = []
    for label, value in pairs:
        cleaned = _format_value(value)
        if cleaned is None:
            value_html = '<span class="rul-missing-inline">Not provided</span>'
        else:
            value_html = f'<span class="rul-meta-val">{esc(cleaned)}</span>'
        items.append(
            f'<div class="rul-meta-item"><div class="rul-meta-label">{esc(label)}</div>'
            f'<div class="rul-meta-value">{value_html}</div></div>'
        )
    return f'<div class="rul-meta-grid">{"".join(items)}</div>'


def _detail_header(row):
    ident = display_id(row)
    topic = row_topic(row)
    title = row_title(row)
    historical = row.get('origin') == 'historical'
    chips = [
        _chip('Historical bank' if historical else 'Workflow output', 'chip-origin', small=False),
        _chip(topic or 'Topic not provided', 'chip-topic' if topic else 'chip-off', small=False),
    ]
    if row.get('_id_is_ui'):
        chips.append(_chip(f'{ident} · UI-only ID', 'chip-warn', small=False))
    if not historical:
        chips.append(_chip(clean_text(row.get('dataset')) or 'Dataset not provided', 'chip-plain', small=False))
    title_html = f'<div class="rul-detail-title">{esc(title)}</div>' if title else ''
    return f'''<div class="rul-detail-head">
  <div class="rul-detail-idline"><span class="rul-id lg">{esc(ident)}</span>{''.join(chips)}</div>
  {title_html}
  <div class="rul-detail-chips">{_source_chip(row)}{_review_chip(row)}{_vector_chip(row)}</div>
</div>'''


def _section_statement(row):
    html_parts = [_sec_head('01', 'Knowledge statement')]
    html_parts.append(f'<p class="rul-statement">{esc(row.get("knowledge_text") or "")}</p>')
    if row.get('_id_is_ui'):
        html_parts.append(
            f'<div class="rul-note">This row has no original <code>knowledge_id</code>; '
            f'<b>{esc(display_id(row))}</b> is a UI-only identifier assigned from row order and is not an original ID.</div>'
        )
    return ''.join(html_parts)


def _section_sources(row):
    historical = row.get('origin') == 'historical'
    html_parts = [_sec_head('02', 'Source material')]
    if historical:
        html_parts.append(
            '<div class="rul-sec-caption">Source notes compiled in <code>knowledge.md</code> — bibliographic annotations only, not verbatim evidence excerpts.</div>'
        )
        notes = clean_text(row.get('source_notes'))
        if notes:
            html_parts.append(f'<div class="rul-notes">{source_notes_html(notes)}</div>')
        else:
            join_notes = {
                'text_mismatch': 'knowledge.md text did not match this JSONL statement, so notes were not attached.',
                'missing': 'no knowledge.md entry with this ID was found.',
                'duplicate_id': 'duplicate IDs prevent a reliable Markdown join.',
                'ambiguous_markdown': 'the Markdown heading for this ID is duplicated.',
                'missing_id': 'this JSONL row has no knowledge_id.',
            }
            html_parts.append(_missing_box(join_notes.get(row.get('markdown_join'), 'no source notes are stored for this entry.')))
        return ''.join(html_parts)

    sources = row_sources(row)
    if not sources:
        html_parts.append(_missing_box('no source entries are present in this record.'))
        return ''.join(html_parts)
    items = []
    for index, source in enumerate(sources, 1):
        title = clean_text(source.get('title'))
        url = clean_text(source.get('url'))
        location = clean_text(source.get('location'))
        accessed = clean_text(source.get('accessed'))
        if is_http_url(url):
            title_html = (
                f'<a class="rul-link" href="{esc(url)}" target="_blank" rel="noopener noreferrer">{esc(title or url)}</a>'
            )
            url_html = ''
        else:
            title_html = esc(title or 'Untitled source')
            if url:
                url_html = f'<div class="rul-source-url">URL (not an http/https link): {esc(url)}</div>'
            else:
                url_html = '<div class="rul-source-url">URL not provided</div>'
        items.append(
            f'<div class="rul-source-item"><div class="rul-source-top"><span class="rul-source-idx">S{index}</span>'
            f'<div class="rul-source-title">{title_html}</div></div>'
            f'<div class="rul-source-meta"><span>Location: {esc(location or "Not provided")}</span>'
            f'<span>Accessed: {esc(accessed or "Not provided")}</span></div>{url_html}</div>'
        )
    html_parts.append(f'<div class="rul-source-list">{"".join(items)}</div>')
    return ''.join(html_parts)


def _section_evidence(row):
    historical = row.get('origin') == 'historical'
    html_parts = [_sec_head('03', 'Evidence excerpt')]
    if historical:
        html_parts.append(_missing_box(
            'the historical bank contains no per-entry evidence excerpts. The source notes above are bibliographic annotations, not quoted evidence.'
        ))
        return ''.join(html_parts)
    excerpts = evidence_excerpts(row)
    if excerpts:
        for excerpt in excerpts:
            meta = [f'Source {excerpt["source_index"] + 1}']
            if excerpt.get('title'):
                meta.append(excerpt['title'])
            if excerpt.get('location'):
                meta.append(excerpt['location'])
            meta_html = ' · '.join(esc(part) for part in meta)
            html_parts.append(
                f'<div class="rul-quote"><div class="rul-quote-text">{esc(excerpt["excerpt"])}</div>'
                f'<div class="rul-quote-meta">{meta_html}</div></div>'
            )
    else:
        sources = row_sources(row)
        if sources:
            detail = f'{len(sources)} source(s) are listed, but none contains an evidence excerpt field.'
        else:
            detail = 'this record has no sources and no evidence excerpt.'
        html_parts.append(_missing_box(detail))
    return ''.join(html_parts)


def _decision_kind(decision):
    value = (decision or '').casefold()
    if value in ('accept', 'accepted'):
        return 'accept'
    if value in ('revise', 'revision'):
        return 'revise'
    if value in ('reject', 'rejected'):
        return 'reject'
    return 'neutral'


def _section_review(row):
    historical = row.get('origin') == 'historical'
    html_parts = [_sec_head('04', 'Review record')]
    if historical:
        html_parts.append(_missing_box('the historical bank contains no per-entry agent review records.'))
        status = _format_value(row.get('verification_status'))
        note = _format_value(row.get('provenance_note'))
        html_parts.append(
            '<div class="rul-stored"><div class="rul-stored-title">Stored original fields</div>'
            f'<div class="rul-stored-row"><span>verification_status</span><b>{esc(status or "Not provided")}</b></div>'
            f'<div class="rul-stored-row"><span>provenance_note</span><b>{esc(note or "Not provided")}</b></div>'
            '<div class="rul-stored-note">The stored label is the historical bank\'s original tag, not an agent review decision produced by the current RUL-KS workflow.</div>'
            '</div>'
        )
    else:
        records = [record for record in (row.get('review_record') or []) if isinstance(record, dict)]
        if records:
            latest = latest_review_decision(row)
            html_parts.append(
                f'<div class="rul-review-head">Matched <b>{len(records)}</b> record(s) in <code>review_records.jsonl</code> · latest decision: '
                f'<b>{esc(latest or "Not provided")}</b></div>'
            )
            cards = []
            for record in records:
                decision = clean_text(record.get('decision'))
                reason = clean_text(record.get('reason'))
                kind = _decision_kind(decision)
                line = record.get('_source_line')
                line_text = f' · line {line}' if line else ''
                cards.append(
                    f'<div class="rul-review-card"><div class="rul-review-top">'
                    f'<span class="rul-decision {kind}">{esc(decision or "Not provided")}</span>'
                    f'<span class="rul-review-ref">review_records.jsonl{line_text}</span></div>'
                    f'<div class="rul-review-reason">{esc(reason or "Reason not provided")}</div></div>'
                )
            html_parts.append(f'<div class="rul-review-list">{"".join(cards)}</div>')
        else:
            status = row.get('review_match_status')
            messages = {
                'file_missing': 'review_records.jsonl was not found in this workflow output directory.',
                'not_found': f'review_records.jsonl contains no record with id `{display_id(row)}`.',
                'no_id': 'this entry has no knowledge_id, so review records cannot be matched reliably.',
                'ambiguous_id': 'duplicate knowledge_id values make review-record matching ambiguous.',
            }
            html_parts.append(_missing_box(messages.get(status, 'no matching review record is available.')))

        verification_status = _format_value(row.get('verification_status'))
        verification_note = _format_value(row.get('verification_note'))
        html_parts.append(
            '<div class="rul-stored"><div class="rul-stored-title">Stored in knowledge_verified.jsonl</div>'
            f'<div class="rul-stored-row"><span>verification_status</span><b>{esc(verification_status or "Not provided")}</b></div>'
            f'<div class="rul-stored-row"><span>verification_note</span><b>{esc(verification_note or "Not provided")}</b></div>'
            '</div>'
        )
    html_parts.append(
        f'<div class="rul-callout"><span class="rul-callout-k">Review note</span><span>{esc(REVIEW_DISCLAIMER)}</span></div>'
    )
    return ''.join(html_parts)


def _section_metadata(row):
    historical = row.get('origin') == 'historical'
    ident = entry_id(row)
    html_parts = [_sec_head('05', 'Applicability & metadata')]
    conditions = _format_value(row.get('conditions'))
    hint = 'Historical context note from the knowledge.md Context field.' if historical else 'Conditions, assumptions and limitations stored with this workflow entry.'
    cond_html = (
        f'<div class="rul-kv-val">{esc(conditions)}</div>' if conditions
        else '<div class="rul-missing-inline">Not provided</div>'
    )
    html_parts.append(
        f'<div class="rul-cond"><div class="rul-kv-label">Conditions / applicability</div>{cond_html}'
        f'<div class="rul-kv-hint">{esc(hint)}</div></div>'
    )
    source_ref = f"{row.get('_source_file', 'knowledge_verified.jsonl')} · line {row.get('_source_line', '')}".strip()
    if historical:
        join_labels = {
            'matched': 'Matched by ID and exact text',
            'text_mismatch': 'Not attached — text differs from JSONL',
            'missing': 'Not attached — ID not found in Markdown',
            'duplicate_id': 'Disabled — duplicate JSONL ID',
            'ambiguous_markdown': 'Not attached — duplicate Markdown heading',
            'missing_id': 'Not attached — missing knowledge_id',
        }
        pairs = [
            ('Original ID', ident),
            ('Dataset (stored)', row.get('dataset')),
            ('Data type', 'Historical bank'),
            ('Topic', row_topic(row)),
            ('Title', row_title(row)),
            ('Device type', None),
            ('Category', None),
            ('Markdown join', join_labels.get(row.get('markdown_join'), row.get('markdown_join'))),
            ('Record source', source_ref),
        ]
    else:
        pairs = [
            ('Original ID', ident or f'Not provided — UI-only ID {display_id(row)}'),
            ('Dataset', row.get('dataset')),
            ('Data type', 'Workflow output'),
            ('Topic', row_topic(row)),
            ('Device type', row.get('device_type')),
            ('Category', row.get('category')),
            ('Evidence setting', row.get('evidence_setting')),
            ('Relevance role', row.get('relevance_role')),
            ('Operating context', row.get('operating_context')),
            ('Time scale', row.get('time_scale')),
            ('Related fields', row.get('related_fields')),
            ('Applicable subsets', row.get('applicable_subsets')),
            ('Input & model relevance', row.get('input_and_model_relevance')),
            ('Selection rationale', row.get('selection_rationale')),
            ('Record source', source_ref),
        ]
    html_parts.append(_meta_grid(pairs))
    return ''.join(html_parts)


def _short_hash(value):
    value = clean_text(value)
    if not value:
        return None
    if len(value) > 18:
        return value[:16] + '…'
    return value


def _section_vector(row):
    historical = row.get('origin') == 'historical'
    html_parts = [_sec_head('06', 'Vector mapping')]
    if historical and row.get('vector_mapping_status') == 'validated' and isinstance(row.get('vector_row'), int):
        basis = row.get('vector_mapping_basis') or {}
        shape = basis.get('shape') or []
        shape_text = ' × '.join(str(v) for v in shape) if shape else 'Not provided'
        meta_rows = [
            ('Manifest', basis.get('manifest') or 'embedding_manifest.json'),
            ('Embedding shape', shape_text),
            ('Dtype', basis.get('dtype')),
            ('Pooling', basis.get('pooling')),
            ('Normalization', basis.get('normalization')),
            ('Max length', basis.get('max_length')),
        ]
        grid = []
        for label, value in meta_rows:
            grid.append(
                f'<div class="rul-vmeta"><span>{esc(label)}</span><b>{esc(_format_value(value) or "Not provided")}</b></div>'
            )
        for label, key in (('Input SHA-256', 'input_sha256'), ('Embeddings SHA-256', 'embeddings_sha256'), ('Model SHA-256', 'model_sha256')):
            value = basis.get(key)
            if value:
                grid.append(
                    f'<div class="rul-vmeta"><span>{esc(label)}</span><b class="mono" title="{esc(value)}">{esc(_short_hash(value))}</b></div>'
                )
        checks = [
            f'<li><span class="rul-check">✓</span>{esc(item.get("label"))}</li>'
            for item in basis.get('checks', []) if item.get('ok')
        ]
        html_parts.append(
            '<div class="rul-vector ok">'
            f'<div class="rul-vector-head"><span class="rul-vector-status ok">Validated</span>'
            f'<span class="rul-vector-row">Row <b>{row["vector_row"]}</b><span>zero-based</span></span>'
            f'<span class="rul-vector-dim">{esc(shape_text)} · {esc(_format_value(basis.get("dtype")) or "dtype not provided")}</span></div>'
            f'<div class="rul-vector-grid">{"".join(grid)}</div>'
            f'<ul class="rul-checks">{"".join(checks)}</ul>'
            '<div class="rul-note">Row numbers follow <code>knowledge_verified.jsonl</code> row order, which differs from the topic-grouped order of <code>knowledge.md</code>. Embeddings are read only to validate this mapping and are never exported by this browser.</div>'
            '</div>'
        )
    elif historical:
        reasons = row.get('vector_mapping_reasons') or ['manifest, hashes, shape or row order did not validate.']
        reason_items = ''.join(f'<li>{esc(reason)}</li>' for reason in reasons)
        html_parts.append(
            '<div class="rul-vector bad">'
            '<div class="rul-vector-head"><span class="rul-vector-status bad">Unavailable</span>'
            '<span class="rul-vector-msg">Row numbers are not displayed.</span></div>'
            f'<ul class="rul-reasons">{reason_items}</ul>'
            '<div class="rul-note">No embedding row index is inferred from Markdown order or from unverified files.</div>'
            '</div>'
        )
    else:
        html_parts.append(
            '<div class="rul-vector bad">'
            '<div class="rul-vector-head"><span class="rul-vector-status bad">Not available</span></div>'
            '<div class="rul-vector-msg">Workflow output directories are not encoded by this browser. No embedding row is inferred for this entry.</div>'
            '</div>'
        )
    return ''.join(html_parts)


def detail_html(row):
    sections = [
        _section_statement(row),
        _section_sources(row),
        _section_evidence(row),
        _section_review(row),
        _section_metadata(row),
        _section_vector(row),
    ]
    body = _detail_header(row) + ''.join(f'<section class="rul-sec">{section}</section>' for section in sections)
    return f'<div class="rul-detail" data-entry="{esc(display_id(row))}">{body}</div>'
