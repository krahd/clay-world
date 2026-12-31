"""Regression test: a broken historical preview cannot suppress a qualified release."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import stage_gallery as gallery
import studio_gallery

class StagingTest(unittest.TestCase):
    def test_independent_previews(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            qualified = root / 'qualified'
            (qualified / 'dist').mkdir(parents=True)
            current = b'<!doctype html>' + b'x' * 100001
            (qualified / 'dist/clay-world.html').write_bytes(current)
            vendor = root / 'vendor/three'
            vendor.mkdir(parents=True)
            (vendor / 'LICENSE').write_text('test')
            experiments = root / 'experiments'
            experiments.mkdir()
            preview = b'<!doctype html><p>test</p>'
            digest = hashlib.sha256(preview).hexdigest()
            entries = []
            for slug in ['good', 'failed-test', 'wrong-hash', 'the-weight-of-a-trace-20261222', 'after-failure']:
                work = experiments / slug
                (work / 'tools').mkdir(parents=True)
                (work / 'tests').mkdir()
                (work / 'tools/build.py').write_text(
                    'import sys; from pathlib import Path; Path(sys.argv[1]).write_bytes(' + repr(preview) + ')')
                if slug == 'failed-test':
                    (work / 'tests/model.cjs').write_text('process.exit(1)')
                if slug == 'the-weight-of-a-trace-20261222':
                    (work / 'tests/render.cjs').write_text(
                        "require('fs').mkdirSync(process.argv[2], {recursive:true})")
                entries.append(dict(slug=slug, title=slug, date='test', description='test',
                                    qualification='test', sha256='0'*64 if slug=='wrong-hash' else digest))
            entries[1].update(edition_of='good', edition_label='Original edition')
            work = experiments / 'root-builder'
            work.mkdir()
            (work / 'build.py').write_text('import sys; from pathlib import Path; Path(sys.argv[1]).write_bytes(' + repr(preview) + '); Path(sys.argv[2]).write_text("extra")')
            (work / 'test_model.py').write_text('import sys; from pathlib import Path; assert Path(sys.argv[2]).read_text() == "extra"')
            entries.append(dict(slug='root-builder', title='root-builder', date='test', description='test',
                                qualification='test', sha256=digest, build_path='build.py',
                                build_recipe='preview.svg', model_args=['html', 'extra']))
            (experiments / 'gallery.json').write_text(json.dumps(entries))
            site = root / 'site'
            with patch.object(studio_gallery, 'read_selection', return_value=['a-world-without-instructions']), patch.object(gallery, 'ROOT', root), patch.object(gallery, 'ARCHIVES',
                {'missing-archive': ('Missing', digest)}), patch.object(gallery, 'restore_assets'):
                gallery.stage(qualified, site, 'a'*40, 'test')
            self.assertEqual((site/'current/index.html').read_bytes(), current)
            home = (site/'index.html').read_text()
            self.assertIn('href="current/"', home)
            self.assertIn('href="gallery/browse/?work=failed-test">Original edition</a>', home)
            self.assertNotIn('<h3><a href="gallery/browse/?work=failed-test"', home)
            records = {x['slug']: x for x in json.loads((site/'gallery/manifest.json').read_text())['entries']}
            for slug in ['good', 'failed-test', 'the-weight-of-a-trace-20261222', 'after-failure', 'root-builder']:
                self.assertEqual(records[slug]['publication'], 'available')
                self.assertEqual((site/'gallery'/slug/'index.html').read_bytes(), preview)
            for slug in ['missing-archive']:
                self.assertEqual(records[slug]['publication'], 'unavailable')
                self.assertFalse((site/'gallery'/slug/'index.html').exists())
            index = (site/'gallery/index.html').read_text()
            self.assertIn('href="browse/?work=failed-test">Original edition</a>', index)
            self.assertNotIn('<h3><a href="browse/?work=failed-test"', index)
            rebuilt = records['wrong-hash']
            self.assertEqual(rebuilt['publication'], 'available')
            self.assertEqual(rebuilt['served_sha256'], digest)
            self.assertTrue(rebuilt['preview_href'].startswith('wrong-hash/reconstructed-'))
            self.assertEqual((site/'gallery'/rebuilt['preview_href']/'index.html').read_bytes(), preview)
            self.assertFalse((site/'gallery/wrong-hash/index.html').exists())

            original = site/'gallery/a-world-without-instructions/index.html'
            self.assertEqual(original.read_bytes(), current)
            for choices in ([], ['good'], ['failed-test', 'good']):
                studio_gallery.render_gallery(site, 'a'*40, list(records.values()), choices)
                home = (site/'index.html').read_text()
                route = (site/'current/index.html').read_bytes()
                self.assertEqual(json.loads((site/'build.json').read_text())['displayed'], choices)
                self.assertEqual('Artist’s selection' in home, bool(choices))
                self.assertEqual(original.read_bytes(), current)
                if len(choices) == 1:
                    self.assertEqual(route, preview)
                elif choices:
                    self.assertLess(route.index(b'../gallery/failed-test/'), route.index(b'../gallery/good/'))
                else:
                    self.assertIn(b'url=../', route)

if __name__ == '__main__':
    unittest.main()
