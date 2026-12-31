"""Exercise the direct writer against a disposable bare remote, with no credentials."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class PublicationTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.git('init', '-qb', 'main')
        self.git('init', '-q', '--bare', 'remote.git')
        url = str(self.root / 'remote.git')
        self.git('remote', 'add', 'origin', url)
        self.write('studio/publish.py', (ROOT/'studio/publish.py').read_text().replace(
            'https://github.com/krahd/clay-world.git', url))
        self.write('.github/integrate.py', (ROOT/'.github/integrate.py').read_text())
        self.write('experiments/gallery.json', '[]')
        self.git('add', 'studio', '.github', 'experiments')
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.invalid',
                 'commit', '-qm', 'fixture')
        self.git('push', '-q', 'origin', 'main')

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(text)

    def git(self, *args):
        return subprocess.check_output(['git', *args], cwd=self.root)

    def publish(self, *args, error=None):
        result = subprocess.run([sys.executable, 'studio/publish.py', *args],
                                cwd=self.root, capture_output=True, text=True)
        if error:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(error, result.stderr)
        else:
            self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_all_roles_once_from_same_base(self):
        for role in ['artist', 'laboratory', 'development', 'overseer', 'probe']:
            self.publish(role, '--probe')
            self.assertIn('already on main', self.publish(role, '--probe'))
            self.git('show', f'origin/main:studio/history/{role}/direct-github-v1.md')
        self.assertEqual(self.git('rev-list', '--count', 'HEAD..origin/main').strip(), b'5')

    def test_registration_isolation_and_collision(self):
        self.write('private.txt', 'do not publish')
        self.git('add', 'private.txt')
        initial = self.git('write-tree')
        slug = 'experiments/test'
        html = '<!doctype html><p>test</p>'
        self.write(slug+'/preview.html', html)
        self.write(slug+'/edition.json', json.dumps(dict(title='Test', description='Test',
                                                        date='2026-12-30', qualification='test')))
        self.publish('artist', 'a', slug)
        self.assertIn('already on main', self.publish('artist', 'a', slug))
        self.assertEqual(initial, self.git('write-tree'))
        self.assertFalse(self.git('ls-tree', 'origin/main', 'private.txt'))
        entries = json.loads(self.git('show', 'origin/main:experiments/gallery.json'))
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]['sha256'], hashlib.sha256(html.encode()).hexdigest())
        self.write(slug+'/preview.html', html+'changed')
        self.publish('laboratory', 'b', slug, error='Concurrent edit')

    def test_selection_belongs_to_artist(self):
        selection = 'studio/selection.json'
        self.write(selection, '[]')
        for role in ('development', 'overseer', 'laboratory'):
            self.publish(role, 'test', selection, error=selection)
        for invalid in ('["missing"]', '["workshop","workshop"]', '"island"'):
            self.write(selection, invalid)
            self.publish('artist', 'test', selection, error='Expected an ordered list')
        self.write(selection, '["new-work", "island"]')
        self.write('experiments/new-work/edition.json', json.dumps(dict(
            title='New work', date='2026-12-31', description='Test', qualification='Test')))
        self.write('experiments/new-work/preview.html', '<html>test</html>')
        self.publish('artist', 'test', selection, 'experiments/new-work')
        self.assertEqual(json.loads(self.git('show', 'origin/main:' + selection)), ['new-work', 'island'])
        self.git('update-ref', 'HEAD', 'origin/main')
        self.git('read-tree', 'HEAD')
        self.write(selection, '[]')
        self.publish('artist', 'clear', selection)
        self.assertEqual(self.git('show', 'origin/main:' + selection), b'[]')

    def test_linked_edition(self):
        path = 'experiments/revisit'
        self.write(path+'/preview.html', '<html>revisit</html>')
        meta = dict(title='Study', date='2026-12-31', description='Test',
                    qualification='test', edition_of='missing', edition_label='Second edition')
        self.write(path+'/edition.json', json.dumps(meta))
        self.publish('artist', 'rev', path, error='existing gallery card')
        meta['edition_of'] = 'island'
        self.write(path+'/edition.json', json.dumps(meta))
        self.publish('artist', 'rev', path)
        entry, = json.loads(self.git('show', 'origin/main:experiments/gallery.json'))
        self.assertEqual(entry['edition_of'], 'island')
        self.assertEqual(entry['edition_label'], 'Second edition')

    def test_rejections(self):
        path = 'studio/history/artist/test.md'
        self.write(path, 'version https://git-lfs.github.com/spec/v1\n')
        self.publish('artist', 'test', path, error='Git LFS pointers')
        self.write(path, 'test')
        self.publish('overseer', 'test', path, error=path)
        self.write('.gitattributes', '*.md filter=lfs\n')
        self.publish('artist', 'test', path, error='Filtered files')
        self.git('remote', 'set-url', '--push', 'origin', 'wrong')
        self.publish('artist', '--probe', error='Expected only')
        self.assertEqual(self.git('rev-parse', 'HEAD'), self.git('rev-parse', 'origin/main'))


if __name__ == '__main__':
    unittest.main()
