import copy
import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

from jsonschema import Draft202012Validator
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / 'plugins/ew-obsidian-knowledge-forge'
SKILL = PLUGIN / 'skills/mcp-knowledge-forge'
FIXTURES = SKILL / 'assets/fixtures-2.0.0'
SOURCES = ROOT / 'tests/fixtures/visual-knowledge'
sys.path.insert(0, str(SKILL / 'scripts'))

from knowledge_package import (MAX_VISUAL_BYTES, SCHEMA, VISUAL_SCHEMA, build, export,
                               load_json, validate, validate_file)
from render_figures import render


class VisualKnowledgeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.example_path = FIXTURES / 'synthetic-diagrams.json'
        cls.example = load_json(cls.example_path)
        schema = load_json(VISUAL_SCHEMA)
        Draft202012Validator.check_schema(schema)
        cls.schema = Draft202012Validator(schema)

    def test_official_schema_and_semantic_validation(self):
        for filename in ('synthetic-diagrams.json', 'synthetic-no-figures.json'):
            example = load_json(FIXTURES / filename)
            self.schema.validate(example)
            self.assertTrue(validate(example)['valid'])
        self.assertEqual(validate(self.example)['figure_status_counts'],
                         {'complete': 3, 'partial': 2, 'unsupported': 1})
        bad = load_json(FIXTURES / 'invalid-payload.json')
        self.assertFalse(self.schema.is_valid(bad))
        self.assertFalse(validate(bad)['valid'])
        refs = load_json(FIXTURES / 'invalid-references.json')
        self.assertTrue(self.schema.is_valid(refs))
        self.assert_problem(refs, 'missing figure')
        self.assert_problem(refs, 'unknown target node')

    def assert_problem(self, example, expected):
        result = validate(example)
        self.assertFalse(result['valid'])
        self.assertIn(expected, '\n'.join(result['errors']))

    def test_duplicate_and_missing_references(self):
        for key, error in [('sources', 'too many items'), ('records', 'duplicate knowledge ID'),
                           ('figures', 'duplicate figure_id')]:
            with self.subTest(key=key):
                example = copy.deepcopy(self.example)
                example[key].append(example[key][0])
                self.assert_problem(example, error)
        example = copy.deepcopy(self.example)
        example['figures'][0]['source_refs'][0]['source_id'] = 'SRC-999'
        self.assert_problem(example, 'missing source')
        example['records'][0]['source_refs'][0]['source_id'] = 'SRC-999'
        self.assert_problem(example, 'KN-001: missing source')

    def test_geometry_and_estimation(self):
        example = copy.deepcopy(self.example)
        example['figures'][0]['drawing']['nodes'][0]['box']['x'] = 675
        self.assert_problem(example, 'outside canvas')
        example = copy.deepcopy(self.example)
        example['figures'][1]['drawing']['groups'][0]['node_ids'].append('review')
        self.assert_problem(example, 'invalid group member')
        example = copy.deepcopy(self.example)
        example['figures'][2]['warnings'] = []
        self.assert_problem(example, 'concrete warning required')
        example['figures'][4]['status'] = 'complete'
        self.assert_problem(example, 'visually estimated chart')
        example['figures'][3]['chart']['series'][0]['points'][0]['x'] = 'unknown'
        self.assert_problem(example, 'outside declared axis')

    def test_limits_and_reserved_payload(self):
        for payload in ('<svg xmlns="http://example.com"></svg>', 'https://example.com/t.gif',
                        'data:image/png;base64,bW9jaw==', 'password: testfixture5432',
                        'document.createElement("script")',
                        '```python\nexec("synthetic")\n```'):
            with self.subTest(payload=payload):
                example = copy.deepcopy(self.example)
                example['figures'][0]['title'] = payload
                self.assert_problem(example, 'active content')
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'too-big.json'
            with path.open('wb') as file:
                file.truncate(MAX_VISUAL_BYTES+1)
            with self.assertRaisesRegex(ValueError, '8 MiB'):
                validate_file(path, visual_only=True)
            path.write_text('{"figures":[],"figures":[]}')
            with self.assertRaisesRegex(ValueError, 'duplicate JSON key'):
                validate_file(path, visual_only=True)
        example = copy.deepcopy(self.example)
        example['figures'][3]['chart']['series'][0]['points'][0]['y'] = float('inf')
        self.assert_problem(example, 'expected')

    def test_legacy_output_and_schema_unchanged(self):
        example = load_json(SKILL / 'assets/example.knowledge.json')
        self.assertTrue(validate(example)['valid'])
        self.assertFalse(self.schema.is_valid(example))
        self.assertEqual(load_json(SCHEMA)['properties']['schema_version']['const'], '1.0.0')
        with TemporaryDirectory() as tmp:
            output = Path(tmp) / 'legacy.zip'
            build(SKILL / 'assets/example.knowledge.json', output)
            self.assertTrue(output.is_file())
            with self.assertRaisesRegex(ValueError, 'single JSON'):
                build(self.example_path, Path(tmp) / 'v2.zip')

    def test_export_preserves_governance_and_basename(self):
        example = copy.deepcopy(self.example)
        example['sources'][0]['filename'] = '繁中.文件.pdf'
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            staging = root / 'staging.json'
            staging.write_text(json.dumps(example, ensure_ascii=False), encoding='utf-8')
            report = export(staging, root / 'delivery')
            output = Path(report['output'])
            self.assertEqual(output.name, '繁中.文件.json')
            self.assertEqual(load_json(output), example)
            self.assertEqual(list(output.parent.iterdir()), [output])
            self.assertEqual(report['index_count'], 0)
            with self.assertRaises(FileExistsError):
                export(staging, root / 'delivery')

    def test_renderer_and_independent_pdf_comparisons(self):
        with TemporaryDirectory() as tmp:
            output = Path(tmp) / 'comparisons'
            result = render(self.example_path, output, source=SOURCES / 'synthetic-diagrams.pdf')
            self.assertEqual(result['visual_validation'], 'UNVERIFIED')
            self.assertEqual(len(list(output.glob('*.png'))), 12)
            self.assertEqual([f['rendering'] for f in result['figures']],
                             ['RENDERED'] * 5 + ['UNSUPPORTED_PLACEHOLDER'])
            for file in output.glob('*.png'):
                with Image.open(file) as image:
                    self.assertEqual(image.format, 'PNG')
                    image.verify()
            plain = FIXTURES / 'synthetic-no-figures.json'
            self.assertEqual(render(plain, Path(tmp) / 'none')['visual_validation'],
                             'NOT_APPLICABLE')

    def test_existing_brand_image_and_local_crop_route(self):
        source = ROOT / 'assets/embodied-worker-logo.jpeg'
        example = copy.deepcopy(self.example)
        example['figures'] = [example['figures'][-1]]
        fig = example['figures'][0]
        ref = {'source_id': 'SRC-001', 'locator': {'kind': 'heading', 'value': 'Whole image'}}
        fig.update(title='Embodied Worker logo', description='Embodied Worker elephant mark.',
                   warnings=['Brand artwork is retained as source evidence only.'], source_refs=[ref])
        record = example['records'][0]
        record.update(title='Embodied Worker logo', body='Embodied Worker elephant mark.',
                      figure_refs=[fig['figure_id']], source_refs=[ref])
        example['sources'][0].update(filename=source.name, media_type='image/jpeg',
                                     sha256=hashlib.sha256(source.read_bytes()).hexdigest())
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            staging = root / 'logo.json'
            staging.write_text(json.dumps(example))
            result = render(staging, root / 'real', source=source)
            self.assertEqual(result['figures'][0]['rendering'], 'UNSUPPORTED_PLACEHOLDER')
            crops = root / 'crops'
            crops.mkdir()
            with Image.open(source) as image:
                image.save(crops / (fig['figure_id'] + '.png'))
            crops_result = render(staging, root / 'derived', source_crops=crops)
            self.assertIsNotNone(crops_result['figures'][0]['comparison'])
            with self.assertRaisesRegex(ValueError, 'basename'):
                render(staging, root / 'invalid', source=SOURCES / 'synthetic-diagrams.pdf')

    def test_mirrored_skill_ships_identical_files(self):
        original = ROOT / 'skills/mcp-knowledge-forge'
        for path in original.rglob('*'):
            if path.is_file() and path.suffix != '.pyc':
                self.assertEqual(path.read_bytes(), (SKILL / path.relative_to(original)).read_bytes(),
                                 str(path))


if __name__ == '__main__':
    unittest.main()
