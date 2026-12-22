from pathlib import Path

import streamlit as st

import browser.presentation as pv
from browser.exporting import export_csv, export_jsonl
from browser.loaders import (
    ALL,
    ROOT,
    distinct_values,
    filter_rows,
    load_historical,
    load_workflow,
    review_options,
    topic_distribution,
    topic_options,
    workflow_file_status,
)
from browser.records import display_id, entry_key
from browser.styles import CSS

st.set_page_config(
    page_title='RUL-KS | Engineering Knowledge Workbench',
    page_icon='◈',
    layout='wide',
    initial_sidebar_state='expanded',
)
st.html(f'<style>{CSS}</style>')


def _select_entry(key):
    st.session_state['selected_entry'] = key


def _clear_filters():
    st.session_state['search_text'] = ''
    st.session_state['topic_filter'] = ALL
    st.session_state['device_filter'] = ALL
    st.session_state['category_filter'] = ALL
    st.session_state['review_filter'] = ALL


with st.sidebar:
    st.html(pv.brand_html())
    st.html(pv.side_heading_html('Data source'))
    mode = st.radio(
        'Data source',
        ['Historical knowledge', 'Local workflow output'],
        label_visibility='collapsed',
        key='data_mode',
    )

    dataset = None
    directory = None
    directory_display = ''
    workflow_supplied = False
    workflow_files = None
    rows, errors = [], []

    if mode == 'Historical knowledge':
        dataset = st.selectbox('Knowledge bank', ['C-MAPSS', 'XJTU-SY'], key='dataset_select')
        directory = ROOT / 'knowledge' / ('CMAPSS' if dataset == 'C-MAPSS' else dataset)
        directory_display = f'knowledge/{directory.name}'
        try:
            rows, errors = load_historical(directory)
        except (OSError, ValueError) as exc:
            rows, errors = [], [str(exc)]
    else:
        path_text = st.text_input(
            'Workflow output directory',
            placeholder='e.g. runs/demo',
            key='workflow_path',
        )
        directory_display = path_text.strip()
        if directory_display:
            workflow_supplied = True
            directory = Path(directory_display).expanduser()
            try:
                rows, errors = load_workflow(directory)
            except (OSError, ValueError) as exc:
                rows, errors = [], [str(exc)]
            workflow_files = workflow_file_status(directory)

    signature = f'{mode}|{dataset if mode == "Historical knowledge" else directory_display}'
    if st.session_state.get('_source_signature') != signature:
        st.session_state['_source_signature'] = signature
        _clear_filters()
        st.session_state['selected_entry'] = None

    st.html(pv.side_heading_html('Filters'))
    st.text_input(
        'Search knowledge text',
        placeholder='e.g. temperature, bearing',
        key='search_text',
    )

    topic_choices = topic_options(rows)
    if st.session_state.get('topic_filter') not in topic_choices:
        st.session_state['topic_filter'] = ALL
    st.selectbox('Topic', topic_choices, key='topic_filter')

    device_choices = distinct_values(rows, 'device_type') if mode != 'Historical knowledge' else []
    if device_choices:
        if st.session_state.get('device_filter') not in [ALL] + device_choices:
            st.session_state['device_filter'] = ALL
        st.selectbox('Device type', [ALL] + device_choices, key='device_filter')

    category_choices = distinct_values(rows, 'category') if mode != 'Historical knowledge' else []
    if category_choices:
        if st.session_state.get('category_filter') not in [ALL] + category_choices:
            st.session_state['category_filter'] = ALL
        st.selectbox('Category', [ALL] + category_choices, key='category_filter')

    review_choices = review_options(rows) if mode != 'Historical knowledge' else [ALL]
    show_review_filter = len(review_choices) > 1 and any(row.get('review_record') for row in rows)
    if show_review_filter:
        if st.session_state.get('review_filter') not in review_choices:
            st.session_state['review_filter'] = ALL
        st.selectbox('Review decision', review_choices, key='review_filter')

    st.button('Clear filters', key='clear_filters', on_click=_clear_filters)

    st.html(pv.side_heading_html('Data status'))
    st.html(pv.status_box_html(mode, rows, errors, directory_display, workflow_files=workflow_files))

    st.html(pv.sidebar_disclaimer_html())

query = st.session_state.get('search_text', '')
topic = st.session_state.get('topic_filter', ALL)
device = st.session_state.get('device_filter', ALL) if device_choices else ALL
category = st.session_state.get('category_filter', ALL) if category_choices else ALL
review = st.session_state.get('review_filter', ALL) if show_review_filter else ALL
filtered = filter_rows(rows, query=query, topic=topic, device=device, category=category, review=review)

filtered_keys = [entry_key(row) for row in filtered]
selected_key = st.session_state.get('selected_entry')
if selected_key not in filtered_keys:
    selected_key = filtered_keys[0] if filtered_keys else None
if selected_key != st.session_state.get('selected_entry'):
    st.session_state['selected_entry'] = selected_key
selected_row = next((row for row in filtered if entry_key(row) == selected_key), None)

st.html(pv.topbar_html())
for error in errors:
    st.warning(error)

if errors:
    status_delta = f'{len(errors)} issue(s) — see messages above'
elif workflow_supplied or mode == 'Historical knowledge':
    status_delta = 'No issues reported'
else:
    status_delta = 'No directory loaded'

if mode == 'Historical knowledge':
    source_value = dataset
    source_delta = directory_display
else:
    source_value = 'Workflow output' if workflow_supplied else 'Not selected'
    source_delta = directory_display or 'Enter a local directory'

m1, m2, m3 = st.columns(3)
m1.metric('Entries in view', len(filtered), delta=f'of {len(rows)} loaded', delta_color='off')
m2.metric('Knowledge source', source_value, delta=source_delta, delta_color='off')
m3.metric(
    'Data type',
    'Historical bank' if mode == 'Historical knowledge' else 'Workflow output',
    delta=status_delta,
    delta_color='off',
)

if not rows:
    if mode == 'Historical knowledge':
        empty_reason = 'No entries could be loaded from this knowledge bank.'
    elif not workflow_supplied:
        empty_reason = 'Load a local workflow output directory to compute the topic distribution.'
    else:
        empty_reason = 'No readable workflow entries were loaded.'
elif not filtered:
    empty_reason = 'No entries match the current filters.'
else:
    empty_reason = None
st.html(pv.topic_card_html(topic_distribution(filtered), has_rows=bool(rows), empty_reason=empty_reason))

source_slug = pv.slugify(dataset.lower()) if mode == 'Historical knowledge' else 'workflow'

left, right = st.columns([0.92, 1.32], gap='medium')
with left:
    st.html(pv.list_header_html(len(filtered), len(rows)))
    exp_a, exp_b = st.columns(2)
    with exp_a:
        st.download_button(
            'Export filtered JSONL',
            data=export_jsonl(filtered),
            file_name=f'rul-ks-{source_slug}-filtered.jsonl',
            mime='application/jsonl',
            key='export_filtered_jsonl',
            disabled=not filtered,
        )
    with exp_b:
        st.download_button(
            'Export filtered CSV',
            data=export_csv(filtered),
            file_name=f'rul-ks-{source_slug}-filtered.csv',
            mime='text/csv',
            key='export_filtered_csv',
            disabled=not filtered,
        )
    st.caption('CSV: nested fields as JSON strings; embeddings excluded.')
    if not filtered:
        st.html(pv.empty_list_html(mode, bool(rows), workflow_supplied, bool(errors)))
    else:
        with st.container(key='entry_list_scroll'):
            for index, row in enumerate(filtered):
                key = entry_key(row)
                with st.container(key=f'entry_card_{index}'):
                    st.html(pv.entry_card_html(row, selected=(key == selected_key)))
                    st.button(
                        f'Inspect {display_id(row)}',
                        key=f'select_idx_{index}',
                        on_click=_select_entry,
                        args=(key,),
                    )

with right:
    with st.container(key='detail_panel'):
        if selected_row is None:
            st.html(pv.empty_detail_html(mode, bool(rows), workflow_supplied))
        else:
            st.html(pv.detail_html(selected_row))
            st.download_button(
                'Export this entry (JSONL)',
                data=export_jsonl([selected_row]),
                file_name=f'rul-ks-entry-{pv.slugify(display_id(selected_row))}.jsonl',
                mime='application/jsonl',
                key='export_entry_jsonl',
            )
