import csv
import io
import json
import re
import shutil
import tempfile
import unittest
from pathlib import Path

import numpy as np
from streamlit.testing.v1 import AppTest

from browser import presentation as pv
from browser.exporting import build_export_record, export_csv, export_jsonl
from browser.loaders import (
    ALL,
    NO_REVIEW_LABEL,
    NO_TOPIC_LABEL,
    ROOT,
    filter_rows,
    load_historical,
    load_workflow,
    review_options,
    topic_distribution,
    topic_options,
    workflow_file_status,
)


def write_jsonl(path, items):
    lines = []
    for item in items:
        lines.append(item if isinstance(item, str) else json.dumps(item, ensure_ascii=False))
    Path(path).write_text('\n'.join(lines) + '\n', encoding='utf-8')


def workflow_entries():
    return [
        {
            'knowledge_id': 'W-1',
            'dataset': 'Test rig',
            'topic': 'Operating Conditions',
            'title': 'Nominal shaft speed',
            'knowledge_text': 'The test rig runs at a nominal shaft speed of 35 Hz.',
            'conditions': 'Accelerated life test under nominal radial load.',
            'device_type': 'bearing',
            'category': 'test-rig',
            'relevance_role': 'operating_context',
            'evidence_setting': 'test_rig',
            'operating_context': 'accelerated life test',
            'time_scale': 'hours',
            'related_fields': ['speed'],
            'applicable_subsets': ['35 Hz'],
            'input_and_model_relevance': 'vibration channels',
            'selection_rationale': 'matches the documented rig settings',
            'sources': [{
                'title': 'Rig manual',
                'url': 'https://example.org/manual',
                'location': 'Section 2 (character 10)',
                'accessed': '2026-12-01',
                'evidence': 'The rig runs at 35 Hz nominal shaft speed under nominal load.',
            }],
            'verification_status': 'verified',
            'verification_note': 'Quote matches the manual.',
        },
        {
            'topic': 'Signal Responses',
            'knowledge_text': 'Bearing vibration amplitude rises as spalling grows.',
            'sources': 'not-a-list',
        },
        {
            'knowledge_id': 'W-3',
            'dataset': 'Test rig',
            'topic': 'Failure Mechanisms',
            'title': 'Axial load effect',
            'knowledge_text': 'Axial load reduces the bearing life at a fixed radial load.',
            'conditions': 'Radial load held constant.',
            'device_type': 'bearing',
            'category': 'bearing',
            'sources': [
                {
                    'title': 'Datasheet',
                    'url': 'local:datasheet',
                    'location': 'p.4',
                    'evidence': 'Axial load reduces the L10 rating life.',
                },
                'bad-source',
            ],
        },
    ]


def workflow_reviews():
    return [
        {'id': 'W-1', 'decision': 'revise', 'reason': 'Needs an exact quote.'},
        'not json',
        {'decision': 'accept', 'reason': 'Missing id.'},
        {'id': 'W-3', 'decision': 'accept', 'reason': 'Quote matches the datasheet.'},
        {'id': 'W-3'},
        {'id': 'W-1', 'decision': 'accept', 'reason': 'Quote verified in the manual.'},
    ]


def make_workflow(tmp):
    directory = Path(tmp) / 'workflow'
    directory.mkdir()
    write_jsonl(directory / 'knowledge_verified.jsonl', [
        json.dumps(workflow_entries()[0], ensure_ascii=False),
        '{bad json',
        '[1, 2, 3]',
        '{"knowledge_id": "W-2", "title": "Missing text"}',
        json.dumps(workflow_entries()[1], ensure_ascii=False),
        json.dumps(workflow_entries()[2], ensure_ascii=False),
    ])
    write_jsonl(directory / 'review_records.jsonl', workflow_reviews())
    return directory


def by_label(widgets, label):
    return next(widget for widget in widgets if widget.label == label)


def app_html(app):
    return [element.proto.body for element in app.get('html')]


def detail_entry(app):
    for body in app_html(app):
        if 'class="rul-detail"' in body:
            match = re.search(r'data-entry="([^"]+)"', body)
            if match:
                return match.group(1)
    return None


class HistoricalLoaderTests(unittest.TestCase):
    def test_banks_load_and_vector_mapping_validates(self):
        for name, count in [('CMAPSS', 41), ('XJTU-SY', 39)]:
            with self.subTest(bank=name):
                rows, errors = load_historical(ROOT / 'knowledge' / name)
                self.assertEqual(errors, [])
                self.assertEqual(len(rows), count)
                self.assertEqual([row['vector_row'] for row in rows], list(range(count)))
                self.assertTrue(all(row['markdown_join'] == 'matched' for row in rows))
                self.assertTrue(all(row['topic'] and row['source_notes'] for row in rows))
                self.assertTrue(all(row['review_record'] is None for row in rows))
                self.assertTrue(all(row['vector_mapping_status'] == 'validated' for row in rows))
                basis = rows[0]['vector_mapping_basis']
                self.assertEqual(basis['shape'], [count, 1024])
                self.assertTrue(all(check['ok'] for check in basis['checks']))

    def test_markdown_text_mismatch_is_not_joined(self):
        with tempfile.TemporaryDirectory() as tmp:
            bank = Path(tmp) / 'bank'
            shutil.copytree(ROOT / 'knowledge' / 'CMAPSS', bank)
            markdown = bank / 'knowledge.md'
            original = markdown.read_text(encoding='utf-8')
            first = json.loads((bank / 'knowledge_verified.jsonl').read_text(encoding='utf-8').splitlines()[0])
            self.assertIn(first['knowledge_text'], original)
            markdown.write_text(original.replace(first['knowledge_text'], 'Different Markdown text.'), encoding='utf-8')
            rows, errors = load_historical(bank)
            self.assertTrue(any('knowledge.md text does not match JSONL text' in error for error in errors))
            self.assertEqual(rows[0]['markdown_join'], 'text_mismatch')
            self.assertIsNone(rows[0]['topic'])
            self.assertIsNone(rows[0]['title'])
            self.assertIsNone(rows[0]['source_notes'])
            self.assertEqual(rows[0]['knowledge_text'], first['knowledge_text'])
            self.assertEqual(rows[1]['markdown_join'], 'matched')
            self.assertTrue(all(row['vector_mapping_status'] == 'validated' for row in rows))

    def test_missing_markdown_entry_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            bank = Path(tmp) / 'bank'
            shutil.copytree(ROOT / 'knowledge' / 'CMAPSS', bank)
            markdown = bank / 'knowledge.md'
            ident = json.loads((bank / 'knowledge_verified.jsonl').read_text(encoding='utf-8').splitlines()[0])['knowledge_id']
            text = markdown.read_text(encoding='utf-8').replace(f'### {ident} —', '### MISSING_ID —', 1)
            markdown.write_text(text, encoding='utf-8')
            rows, errors = load_historical(bank)
            self.assertEqual(rows[0]['markdown_join'], 'missing')
            self.assertIsNone(rows[0]['source_notes'])
            self.assertTrue(any('no matching entry in knowledge.md' in error for error in errors))
            self.assertTrue(any('knowledge.md IDs missing from JSONL' in error for error in errors))

    def test_vector_mapping_rejected_when_embeddings_are_tampered(self):
        with tempfile.TemporaryDirectory() as tmp:
            bank = Path(tmp) / 'bank'
            shutil.copytree(ROOT / 'knowledge' / 'CMAPSS', bank)
            vector_path = bank / 'knowledge_embeddings.npy'
            array = np.load(vector_path, allow_pickle=False)
            np.save(vector_path, array[:-1])
            rows, errors = load_historical(bank)
            self.assertTrue(any(error.startswith('Vector mapping unavailable:') for error in errors))
            self.assertTrue(all(row['vector_row'] is None for row in rows))
            self.assertTrue(all(row['vector_mapping_status'] == 'unavailable' for row in rows))
            self.assertTrue(all(rows[0]['vector_mapping_reasons']))
            record = build_export_record(rows[0])
            self.assertEqual(record['vector_mapping']['status'], 'unavailable')
            self.assertIsNone(record['vector_mapping']['row_zero_based'])
            self.assertEqual(record['field_status']['vector_mapping'], 'unavailable')
            self.assertIn('vector_mapping', record['missing_fields'])

    def test_vector_mapping_rejected_when_manifest_rows_are_swapped(self):
        with tempfile.TemporaryDirectory() as tmp:
            bank = Path(tmp) / 'bank'
            shutil.copytree(ROOT / 'knowledge' / 'CMAPSS', bank)
            manifest_path = bank / 'embedding_manifest.json'
            manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
            manifest['rows'][0], manifest['rows'][1] = manifest['rows'][1], manifest['rows'][0]
            manifest_path.write_text(json.dumps(manifest), encoding='utf-8')
            rows, errors = load_historical(bank)
            self.assertTrue(all(row['vector_row'] is None for row in rows))
            reasons = ' '.join(rows[0]['vector_mapping_reasons'])
            self.assertIn('knowledge_id values do not match JSONL positions', reasons)
            self.assertIn('knowledge_text values do not match JSONL positions', reasons)
            self.assertTrue(any(error.startswith('Vector mapping unavailable:') for error in errors))

    def test_tampered_jsonl_disables_text_join_and_vectors(self):
        with tempfile.TemporaryDirectory() as tmp:
            bank = Path(tmp) / 'bank'
            shutil.copytree(ROOT / 'knowledge' / 'CMAPSS', bank)
            path = bank / 'knowledge_verified.jsonl'
            lines = [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()]
            lines[0]['knowledge_text'] += ' Edited.'
            write_jsonl(path, lines)
            rows, errors = load_historical(bank)
            self.assertEqual(rows[0]['markdown_join'], 'text_mismatch')
            self.assertTrue(all(row['vector_row'] is None for row in rows))
            joined = ' '.join(errors)
            self.assertIn('JSONL SHA-256 does not match manifest input_sha256', joined)
            self.assertIn('Vector mapping unavailable:', joined)

    def test_duplicate_ids_disable_markdown_join_and_vectors(self):
        with tempfile.TemporaryDirectory() as tmp:
            bank = Path(tmp) / 'bank'
            shutil.copytree(ROOT / 'knowledge' / 'CMAPSS', bank)
            path = bank / 'knowledge_verified.jsonl'
            lines = [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()]
            duplicated_id = lines[0]['knowledge_id']
            lines.append(dict(lines[0]))
            write_jsonl(path, lines)
            rows, errors = load_historical(bank)
            self.assertEqual(len(rows), 42)
            self.assertTrue(any('duplicate knowledge IDs' in error for error in errors))
            duplicated = [row for row in rows if row['knowledge_id'] == duplicated_id]
            self.assertEqual(len(duplicated), 2)
            self.assertTrue(all(row['markdown_join'] == 'duplicate_id' for row in duplicated))
            self.assertTrue(all(row['source_notes'] is None for row in duplicated))
            self.assertTrue(all(row['vector_row'] is None for row in rows))
            self.assertEqual(rows[2]['markdown_join'], 'matched')


class WorkflowLoaderTests(unittest.TestCase):
    def test_corrupt_lines_reported_and_valid_rows_kept(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = make_workflow(tmp)
            rows, errors = load_workflow(directory)
            self.assertEqual([row.get('knowledge_id') for row in rows], ['W-1', None, 'W-3'])
            self.assertEqual([row['display_id'] for row in rows], ['W-1', 'UI-002', 'W-3'])
            self.assertTrue(rows[1]['_id_is_ui'])
            joined = '\n'.join(errors)
            self.assertIn('knowledge_verified.jsonl:2: invalid JSON', joined)
            self.assertIn('knowledge_verified.jsonl:3: expected a JSON object, got list', joined)
            self.assertIn('knowledge_verified.jsonl:4: missing or empty required field: knowledge_text', joined)
            self.assertIn('knowledge_verified.jsonl:5: field `sources` is not a list', joined)
            self.assertIn('knowledge_verified.jsonl:6: sources[1] is not an object; entry skipped', joined)
            self.assertIn('review_records.jsonl:2: invalid JSON', joined)
            self.assertIn('review_records.jsonl:3: missing review id', joined)
            self.assertIn('review_records.jsonl:5: missing decision for id `W-3`', joined)
            self.assertEqual(len(rows[0]['sources']), 1)
            self.assertEqual(rows[1]['sources'], [])
            self.assertEqual(len(rows[2]['sources']), 1)
            self.assertEqual([record['decision'] for record in rows[0]['review_record']], ['revise', 'accept'])
            self.assertEqual([record['_source_line'] for record in rows[0]['review_record']], [1, 6])
            self.assertEqual(rows[1]['review_match_status'], 'no_id')
            self.assertIsNone(rows[1]['review_record'])
            self.assertEqual(rows[2]['review_match_status'], 'matched')
            self.assertEqual(len(rows[2]['review_record']), 2)
            self.assertTrue(all(row['vector_row'] is None for row in rows))
            self.assertTrue(all(row['vector_mapping_status'] == 'unavailable' for row in rows))

    def test_review_file_missing_and_duplicate_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp) / 'wf'
            directory.mkdir()
            write_jsonl(directory / 'knowledge_verified.jsonl', [
                {'knowledge_id': 'D1', 'knowledge_text': 'First claim.', 'sources': []},
                {'knowledge_id': 'D1', 'knowledge_text': 'Second claim with same id.', 'sources': []},
                {'knowledge_id': 'D2', 'knowledge_text': 'Unique claim.', 'sources': []},
            ])
            rows, errors = load_workflow(directory)
            self.assertTrue(any('duplicate knowledge IDs' in error for error in errors))
            self.assertEqual([row['review_match_status'] for row in rows], ['ambiguous_id', 'ambiguous_id', 'file_missing'])
            self.assertTrue(all(row['review_record'] is None for row in rows))
            record = build_export_record(rows[0])
            self.assertEqual(record['review_match_status'], 'duplicate_id_ambiguous')
            self.assertEqual(rows[0]['knowledge_id'], 'D1')

            write_jsonl(directory / 'review_records.jsonl', [
                {'id': 'D1', 'decision': 'accept', 'reason': 'Should not be attached.'},
                {'id': 'D2', 'decision': 'revise', 'reason': 'First pass.'},
                {'id': 'D2', 'decision': 'accept', 'reason': 'Second pass.'},
            ])
            rows, errors = load_workflow(directory)
            self.assertEqual(rows[0]['review_match_status'], 'ambiguous_id')
            self.assertIsNone(rows[0]['review_record'])
            self.assertEqual(rows[2]['review_match_status'], 'matched')
            self.assertEqual([r['decision'] for r in rows[2]['review_record']], ['revise', 'accept'])
            self.assertEqual(rows[2]['review_record'][1]['_source_line'], 3)
            self.assertEqual([row['knowledge_id'] for row in filter_rows(rows, review='accept')], ['D2'])
            self.assertEqual([row['review_match_status'] for row in filter_rows(rows, review=NO_REVIEW_LABEL)],
                             ['ambiguous_id', 'ambiguous_id'])
            self.assertIn(NO_REVIEW_LABEL, review_options(rows))

    def test_workflow_files_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = make_workflow(tmp)
            status = workflow_file_status(directory)
            self.assertTrue(status['knowledge_verified.jsonl'])
            self.assertTrue(status['review_records.jsonl'])
            self.assertFalse(status['knowledge_report.md'])
            self.assertEqual(workflow_file_status(Path(tmp) / 'missing'), {})


class FilterAndExportTests(unittest.TestCase):
    def test_filter_rows_by_text_topic_and_missing_topic(self):
        rows, _ = load_historical(ROOT / 'knowledge' / 'CMAPSS')
        subset = filter_rows(rows, 'TEMPERATURE', 'Equipment & Function')
        expected = [row for row in rows if row['topic'] == 'Equipment & Function' and 'temperature' in row['knowledge_text'].lower()]
        self.assertEqual(len(subset), len(expected))
        self.assertTrue(subset)
        self.assertEqual(filter_rows(rows, 'no-such-text-123'), [])
        self.assertEqual(filter_rows(rows, topic=NO_TOPIC_LABEL), [])
        distribution = topic_distribution(rows)
        self.assertEqual(distribution['total'], 41)
        self.assertEqual(sum(count for _, count in distribution['items']), 41)
        self.assertEqual(distribution['missing_topic'], 0)
        self.assertEqual(topic_options(rows)[0], ALL)

        with tempfile.TemporaryDirectory() as tmp:
            directory = make_workflow(tmp)
            workflow_rows, _ = load_workflow(directory)
            self.assertEqual(topic_options(workflow_rows), [ALL, 'Operating Conditions', 'Failure Mechanisms', 'Signal Responses'])
            self.assertEqual(filter_rows(workflow_rows, topic=NO_TOPIC_LABEL), [])
            self.assertEqual(topic_distribution(workflow_rows)['missing_topic'], 0)
            self.assertEqual([row['knowledge_id'] for row in filter_rows(workflow_rows, device='bearing', category='test-rig')], ['W-1'])
            self.assertEqual([row['knowledge_id'] for row in filter_rows(workflow_rows, review='accept')], ['W-1', 'W-3'])
            self.assertEqual([row['display_id'] for row in filter_rows(workflow_rows, review=NO_REVIEW_LABEL)], ['UI-002'])

        untopiced = [{
            'origin': 'workflow', 'knowledge_text': 'Claim without a topic.', 'topic': None,
            'display_id': 'UI-001', '_key': 'workflow:0',
        }]
        self.assertEqual(topic_options(untopiced), [ALL, NO_TOPIC_LABEL])
        self.assertEqual([row['display_id'] for row in filter_rows(untopiced, topic=NO_TOPIC_LABEL)], ['UI-001'])
        self.assertEqual(topic_distribution(untopiced)['missing_topic'], 1)

    def test_historical_export_shape_and_provenance(self):
        rows, _ = load_historical(ROOT / 'knowledge' / 'CMAPSS')
        records = [json.loads(line) for line in export_jsonl(rows[:2]).splitlines()]
        self.assertEqual(len(records), 2)
        record = records[0]
        self.assertEqual(record['knowledge_id'], rows[0]['knowledge_id'])
        self.assertEqual(record['data_source_type'], 'historical_knowledge')
        self.assertEqual(record['sources'], [])
        self.assertEqual(record['source_notes'], rows[0]['source_notes'])
        self.assertEqual(record['evidence_excerpts'], [])
        self.assertEqual(record['review_records'], [])
        self.assertEqual(record['review_match_status'], 'historical_not_applicable')
        self.assertEqual(record['provenance']['source_file'], 'knowledge_verified.jsonl')
        self.assertEqual(record['provenance']['source_line'], 1)
        self.assertEqual(record['provenance']['verification_status'], 'verified')
        self.assertTrue(record['provenance']['provenance_note'])
        self.assertEqual(record['field_status']['sources'], 'not_provided')
        self.assertEqual(record['field_status']['source_notes'], 'provided')
        self.assertEqual(record['field_status']['workflow_metadata'], 'not_applicable')
        self.assertEqual(record['metadata']['markdown_join'], 'matched')
        vector = record['vector_mapping']
        self.assertEqual(vector['status'], 'validated')
        self.assertEqual(vector['row_zero_based'], 0)
        self.assertEqual(vector['embedding_shape'], [41, 1024])
        self.assertTrue(all(check['passed'] for check in vector['checks']))
        self.assertIn('Embedding vectors are not exported.', vector['note'])
        self.assertFalse({'embeddings', 'embedding', 'vectors', 'vector'} & set(record))
        self.assertNotIn(str(ROOT), export_jsonl(rows[:2]))

    def test_workflow_export_and_csv_keep_missing_states(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = make_workflow(tmp)
            rows, _ = load_workflow(directory)
            records = [json.loads(line) for line in export_jsonl(rows).splitlines()]
            first, second, third = records
            self.assertEqual(first['data_source_type'], 'workflow_output')
            self.assertEqual(first['sources'][0]['title'], 'Rig manual')
            self.assertEqual(first['evidence_excerpts'][0]['excerpt'], 'The rig runs at 35 Hz nominal shaft speed under nominal load.')
            self.assertEqual(first['review_match_status'], 'matched')
            self.assertEqual([r['decision'] for r in first['review_records']], ['revise', 'accept'])
            self.assertEqual(first['review_records'][1]['source_file'], 'review_records.jsonl')
            self.assertEqual(first['review_records'][1]['source_line'], 6)
            self.assertEqual(first['metadata']['device_type'], 'bearing')
            self.assertEqual(first['vector_mapping']['status'], 'unavailable')
            self.assertIsNone(first['vector_mapping']['row_zero_based'])
            self.assertIn('vector_mapping', first['missing_fields'])
            self.assertEqual(first['field_status']['review_records'], 'provided')

            self.assertIsNone(second['knowledge_id'])
            self.assertEqual(second['display_id'], 'UI-002')
            self.assertEqual(second['field_status']['knowledge_id'], 'missing_ui_id_assigned')
            self.assertEqual(second['review_match_status'], 'entry_has_no_id')
            self.assertIn('knowledge_id', second['missing_fields'])
            self.assertIn('sources', second['missing_fields'])
            self.assertEqual(second['provenance']['source_line'], 5)

            self.assertEqual(third['metadata']['category'], 'bearing')
            self.assertEqual(len(third['sources']), 1)
            self.assertEqual(third['sources'][0]['url'], 'local:datasheet')
            self.assertNotIn(str(directory), json.dumps(records, ensure_ascii=False))

            csv_text = export_csv(rows)
            parsed = list(csv.DictReader(io.StringIO(csv_text)))
            self.assertEqual(len(parsed), 3)
            self.assertEqual(parsed[0]['knowledge_id'], 'W-1')
            self.assertEqual(parsed[0]['evidence_count'], '1')
            self.assertEqual(parsed[0]['review_count'], '2')
            self.assertEqual(parsed[0]['vector_mapping_status'], 'unavailable')
            self.assertEqual(parsed[0]['vector_row_zero_based'], '')
            self.assertEqual(json.loads(parsed[0]['sources_json'])[0]['title'], 'Rig manual')
            self.assertEqual(json.loads(parsed[1]['field_status_json'])['knowledge_id'], 'missing_ui_id_assigned')
            self.assertEqual(parsed[1]['display_id'], 'UI-002')


class PresentationTests(unittest.TestCase):
    def test_historical_detail_labels_and_disclaimer(self):
        rows, _ = load_historical(ROOT / 'knowledge' / 'CMAPSS')
        html = pv.detail_html(rows[0])
        for heading in ['Knowledge statement', 'Source material', 'Evidence excerpt', 'Review record',
                        'Applicability &amp; metadata', 'Vector mapping']:
            self.assertIn(heading, html)
        self.assertIn(pv.REVIEW_DISCLAIMER, html)
        self.assertIn('Stored original fields', html)
        self.assertIn('not an agent review decision produced by the current RUL-KS workflow', html)
        self.assertIn('bibliographic annotations, not quoted evidence', html)
        self.assertIn('historical bank contains no per-entry agent review records', html)
        self.assertIn('Validated', html)
        self.assertIn('Row <b>0</b>', html)
        self.assertIn('Embeddings are read only to validate this mapping and are never exported', html)

    def test_invalid_vector_detail_hides_row_index(self):
        rows, _ = load_historical(ROOT / 'knowledge' / 'CMAPSS')
        row = dict(rows[0])
        row['vector_mapping_status'] = 'unavailable'
        row['vector_row'] = None
        row['vector_mapping_reasons'] = ['embedding shape does not match manifest']
        html = pv.detail_html(row)
        self.assertIn('Unavailable', html)
        self.assertIn('embedding shape does not match manifest', html)
        self.assertNotIn('Row <b>', html)

    def test_escaping_links_and_source_notes(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = make_workflow(tmp)
            rows, _ = load_workflow(directory)
            row = dict(rows[0])
            row['knowledge_text'] = 'Unsafe <script>alert(1)</script> & "quotes".'
            row['title'] = '<img src=x onerror=alert(2)>'
            row['sources'] = [
                {'title': 'Bad <b>title</b>', 'url': 'javascript:alert(3)', 'location': 'p.<1>', 'evidence': 'Quote <script>x</script>'},
                {'title': 'Good', 'url': 'https://example.org/x', 'location': 'p.2', 'evidence': 'Second quote'},
            ]
            row['review_record'] = [{'id': 'W-1', 'decision': 'accept', 'reason': '<script>ok</script>'}]
            detail = pv.detail_html(row)
            self.assertNotIn('<script>', detail)
            self.assertNotIn('<img', detail)
            self.assertIn('&lt;script&gt;', detail)
            self.assertNotIn('href="javascript:', detail)
            self.assertIn('not an http/https link', detail)
            self.assertIn('href="https://example.org/x"', detail)
            self.assertIn('rel="noopener noreferrer"', detail)
            card = pv.entry_card_html(row, selected=True)
            self.assertNotIn('<script>', card)
            self.assertIn('rul-card selected', card)
            self.assertIn('&lt;script&gt;', card)

        notes = pv.source_notes_html('See [Manual](https://example.org/m) and `datasets/cmapss.py` for <b>details</b>.')
        self.assertIn('<a class="rul-link" href="https://example.org/m"', notes)
        self.assertIn('<code>datasets/cmapss.py</code>', notes)
        self.assertIn('&lt;b&gt;details&lt;/b&gt;', notes)
        self.assertNotIn('<b>details</b>', notes)

    def test_topic_card_and_empty_states(self):
        rows, _ = load_historical(ROOT / 'knowledge' / 'XJTU-SY')
        card = pv.topic_card_html(topic_distribution(rows), has_rows=True)
        self.assertTrue(card.startswith('<div class="rul-topic-card">'))
        self.assertIn('current view', card)
        self.assertIn('not model performance, evidence quality or knowledge reliability', card)
        self.assertIn('rul-bar-seg', card)
        self.assertIn('<span class="rul-legend-count">', card)
        empty = pv.topic_card_html(topic_distribution([]), has_rows=False, empty_reason='No entries loaded.')
        self.assertIn('No entries loaded.', empty)
        zero = pv.topic_card_html(topic_distribution([]), has_rows=True)
        self.assertIn('No entries match the current filters', zero)
        no_topics = pv.topic_card_html(topic_distribution([{'knowledge_text': 'x', 'origin': 'workflow'}]), has_rows=True)
        self.assertIn('none of the 1 entries', no_topics)
        self.assertIn('No workflow output loaded', pv.empty_list_html('Local workflow output', False, False, False))
        self.assertIn('No valid entries were loaded', pv.empty_list_html('Local workflow output', False, True, True))
        self.assertIn('No entry selected', pv.empty_detail_html('Historical knowledge', False, False))

    def test_status_boxes(self):
        rows, errors = load_historical(ROOT / 'knowledge' / 'CMAPSS')
        box = pv.status_box_html('Historical knowledge', rows, errors, 'knowledge/CMAPSS')
        self.assertIn('41 / 41', box)
        self.assertIn('Validated · 41 rows', box)
        workflow_box = pv.status_box_html(
            'Local workflow output', [], [], 'runs/demo',
            workflow_files={'knowledge_verified.jsonl': True, 'review_records.jsonl': False, 'coverage.json': True},
        )
        self.assertIn('Loaded', workflow_box)
        self.assertIn('Not found', workflow_box)
        self.assertIn('coverage.json', workflow_box)
        empty_box = pv.status_box_html('Local workflow output', [], [], '', workflow_files=None)
        self.assertIn('No workflow directory specified', empty_box)


class AppFlowTests(unittest.TestCase):
    def test_historical_browsing_filters_and_selection(self):
        app = AppTest.from_file(str(ROOT / 'app.py'), default_timeout=30).run()
        self.assertFalse(app.exception)
        self.assertEqual([m.value for m in app.metric], ['41', 'C-MAPSS', 'Historical bank'])
        self.assertEqual(app.warning, [])
        self.assertEqual(detail_entry(app), 'ENG_001')
        self.assertEqual(len([body for body in app_html(app) if 'class="rul-card' in body]), 41)
        self.assertIn('Local files only', ' '.join(app_html(app)))
        self.assertIn(pv.REVIEW_DISCLAIMER, ' '.join(app_html(app)))

        app.button(key='select_idx_1').click().run()
        self.assertFalse(app.exception)
        self.assertEqual(detail_entry(app), 'ENG_002')
        self.assertIn('T30 · HPC outlet temperature', ' '.join(app_html(app)))

        by_label(app.selectbox, 'Topic').select('Equipment & Function').run()
        expected = len(filter_rows(load_historical(ROOT / 'knowledge' / 'CMAPSS')[0], 'temperature', 'Equipment & Function'))
        by_label(app.text_input, 'Search knowledge text').set_value('temperature').run()
        self.assertEqual(app.metric[0].value, str(expected))
        self.assertFalse(app.exception)

        app.button(key='clear_filters').click().run()
        self.assertEqual(app.metric[0].value, '41')
        self.assertEqual(by_label(app.selectbox, 'Topic').value, ALL)

        by_label(app.text_input, 'Search knowledge text').set_value('impossible-query-123').run()
        self.assertEqual(app.metric[0].value, '0')
        self.assertIsNone(detail_entry(app))
        bodies = ' '.join(app_html(app))
        self.assertIn('No entries match these filters', bodies)
        self.assertIn('No entries match the current filters', bodies)
        self.assertIn('No entry selected', bodies)
        app.button(key='clear_filters').click().run()
        self.assertEqual(app.metric[0].value, '41')

        by_label(app.selectbox, 'Knowledge bank').select('XJTU-SY').run()
        self.assertFalse(app.exception)
        self.assertEqual([m.value for m in app.metric], ['39', 'XJTU-SY', 'Historical bank'])
        self.assertEqual(detail_entry(app), 'BRG_001')
        self.assertEqual(by_label(app.text_input, 'Search knowledge text').value, '')
        self.assertEqual(by_label(app.selectbox, 'Topic').value, ALL)

    def test_workflow_mode_empty_and_corrupt_directory(self):
        app = AppTest.from_file(str(ROOT / 'app.py'), default_timeout=30).run()
        by_label(app.radio, 'Data source').set_value('Local workflow output').run()
        self.assertFalse(app.exception)
        self.assertEqual([m.value for m in app.metric], ['0', 'Not selected', 'Workflow output'])
        self.assertIn('No workflow output loaded', ' '.join(app_html(app)))
        self.assertIn('No workflow directory specified', ' '.join(app_html(app)))

        with tempfile.TemporaryDirectory() as tmp:
            app.text_input(key='workflow_path').set_value(tmp).run()
            self.assertFalse(app.exception)
            self.assertEqual(app.metric[0].value, '0')
            self.assertTrue(any('knowledge_verified.jsonl not found' in warning.value for warning in app.warning))
            self.assertIn('No valid entries were loaded', ' '.join(app_html(app)))

        with tempfile.TemporaryDirectory() as tmp:
            directory = make_workflow(tmp)
            app.text_input(key='workflow_path').set_value(str(directory)).run()
            self.assertFalse(app.exception)
            self.assertEqual(app.metric[0].value, '3')
            warnings = '\n'.join(warning.value for warning in app.warning)
            self.assertIn('knowledge_verified.jsonl:2: invalid JSON', warnings)
            self.assertIn('review_records.jsonl:2: invalid JSON', warnings)
            self.assertIn('knowledge_verified.jsonl:6: sources[1] is not an object', warnings)
            self.assertEqual(
                [s.label for s in app.selectbox],
                ['Topic', 'Device type', 'Category', 'Review decision'],
            )
            self.assertEqual(detail_entry(app), 'W-1')
            detail = ' '.join(app_html(app))
            self.assertIn('The rig runs at 35 Hz nominal shaft speed under nominal load.', detail)
            self.assertIn('Quote verified in the manual.', detail)
            self.assertIn('Workflow output directories are not encoded by this browser', detail)
            self.assertIn('Review: accept', ' '.join(app_html(app)))
            self.assertIn('Stored in knowledge_verified.jsonl', detail)

            app.button(key='select_idx_1').click().run()
            self.assertEqual(detail_entry(app), 'UI-002')
            detail = ' '.join(app_html(app))
            self.assertIn('UI-only identifier', detail)
            self.assertIn('this entry has no knowledge_id', detail)
            self.assertIn('no source entries are present', detail)
            self.assertIn('this record has no sources and no evidence excerpt.', detail)

            app.button(key='clear_filters').click().run()
            by_label(app.selectbox, 'Device type').select('bearing').run()
            self.assertEqual(app.metric[0].value, '2')
            by_label(app.selectbox, 'Review decision').select('accept').run()
            self.assertEqual(app.metric[0].value, '2')
            by_label(app.selectbox, 'Topic').select('Failure Mechanisms').run()
            self.assertEqual(app.metric[0].value, '1')
            self.assertEqual(detail_entry(app), 'W-3')
            by_label(app.selectbox, 'Topic').select('Signal Responses').run()
            self.assertEqual(app.metric[0].value, '0')
            self.assertIn('No entries match these filters', ' '.join(app_html(app)))
            app.button(key='clear_filters').click().run()
            self.assertEqual(app.metric[0].value, '3')
            self.assertEqual(by_label(app.selectbox, 'Device type').value, ALL)
            self.assertEqual(by_label(app.selectbox, 'Review decision').value, ALL)


if __name__ == '__main__':
    unittest.main()
