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
        for name in ('STUDIO.md', 'AGENTS.md', 'studio/CONSTITUTION.md', 'studio/BOOTSTRAP.md',
                     'studio/WORKING-METHODS.md', 'studio/INBOX.md', 'studio/selection.json',
                     'studio/history/artist/README.md', 'studio/history/laboratory/README.md',
                     'studio/ARTIST.md', 'studio/LABORATORY.md', 'studio/OVERSEER.md', 'studio/DEVELOPMENT.md'):
            self.write(name, 'Fixture for ' + name)
        self.git('add', 'STUDIO.md', 'AGENTS.md')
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

    def brief(self, role, run):
        output = self.publish(role, '--brief', run)
        self.assertIn('Fixture for STUDIO.md', output)
        self.assertIn(f'Fixture for studio/{role.upper()}.md', output)
        self.assertIn('Fixture for studio/CONSTITUTION.md', output)
        return output

    def choice(self, role, run, decision='improve'):
        note = f'studio/history/{role}/{run}.md'
        self.write(note, f'Decision: {decision}\nWork: test\nReason: fixture comparison\n')
        return note

    def test_brief_and_decision_only(self):
        note = self.choice('artist', 'first')
        self.publish('artist', 'first', note, error='--brief first')
        self.brief('artist', 'first')
        self.brief('laboratory', 'first')
        self.brief('artist', 'parallel')
        self.publish('artist', 'other', note, error='--brief other')
        self.publish('artist', 'first', note)
        self.assertIn(b'Decision: improve', self.git('show', 'origin/main:studio/history/artist/README.md'))
        self.assertIn(b'Studio-brief: ' + self.git('rev-parse', 'HEAD').strip(),
                      self.git('log', '-1', '--format=%B', 'origin/main'))
        self.publish('artist', 'parallel', self.choice('artist', 'parallel'), error='prior decision changed')
        self.publish('laboratory', 'first', self.choice('laboratory', 'first', 'revisit'))
        self.assertIn(b'Decision: revisit', self.git('show', 'origin/main:studio/history/laboratory/README.md'))
        self.assertIn(b'Decision: improve', self.git('show', 'origin/main:studio/history/artist/README.md'))
        self.publish('artist', '--brief', 'second', error='fresh main')

    def test_all_roles_refresh_after_instruction_change(self):
        roles = ['artist', 'development', 'laboratory', 'overseer']
        for role in roles:
            self.brief(role, 'read')
        self.write('STUDIO.md', 'Changed guidance')
        self.git('add', 'STUDIO.md')
        tree = self.git('write-tree').strip().decode()
        commit = self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.invalid',
                          'commit-tree', tree, '-p', 'HEAD', '-m', 'Update guidance').decode().strip()
        self.git('push', '-q', 'origin', commit+':main')
        for role in roles:
            self.publish(role, 'read', self.choice(role, 'read'), error='Instructions or prior decision changed')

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
        self.brief('artist', 'a')
        self.brief('laboratory', 'b')
        self.publish('artist', 'a', slug, error='Decision:')
        note = self.choice('artist', 'a', 'start new')
        self.publish('artist', 'a', slug, note, error='Alternative:')
        with (self.root/note).open('a') as f:
            f.write('Alternative: existing fixture\n')
        self.publish('artist', 'a', slug, note)
        self.assertIn('already on main', self.publish('artist', 'a', slug, note))
        self.assertEqual(initial, self.git('write-tree'))
        self.assertFalse(self.git('ls-tree', 'origin/main', 'private.txt'))
        entries = json.loads(self.git('show', 'origin/main:experiments/gallery.json'))
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]['sha256'], hashlib.sha256(html.encode()).hexdigest())
        self.write(slug+'/preview.html', html+'changed')
        self.publish('laboratory', 'b', slug, self.choice('laboratory', 'b'), error='Concurrent edit')

    def test_selection_belongs_to_artist(self):
        selection = 'studio/selection.json'
        self.write(selection, '[]')
        for role in ('development', 'overseer', 'laboratory'):
            self.brief(role, 'test')
            self.publish(role, 'test', selection, error=selection)
        self.brief('artist', 'test')
        for invalid in ('["missing"]', '["workshop","workshop"]', '"island"'):
            self.write(selection, invalid)
            self.publish('artist', 'test', selection, error='Expected an ordered list')
        self.write(selection, '["new-work", "island"]')
        self.write('experiments/new-work/edition.json', json.dumps(dict(
            title='New work', date='2026-12-31', description='Test', qualification='Test')))
        self.write('experiments/new-work/preview.html', '<html>test</html>')
        self.publish('artist', 'test', selection, 'experiments/new-work', self.choice('artist', 'test'))
        self.assertEqual(json.loads(self.git('show', 'origin/main:' + selection)), ['new-work', 'island'])
        self.git('update-ref', 'HEAD', 'origin/main')
        self.git('read-tree', 'HEAD')
        self.write(selection, '[]')
        self.brief('artist', 'clear')
        self.publish('artist', 'clear', selection)
        self.assertEqual(self.git('show', 'origin/main:' + selection), b'[]')

    def test_linked_edition(self):
        self.brief('artist', 'rev')
        note = self.choice('artist', 'rev', 'continue')
        path = 'experiments/revisit'
        self.write(path+'/preview.html', '<html>revisit</html>')
        meta = dict(title='Study', date='2026-12-31', description='Test',
                    qualification='test', edition_of='missing', edition_label='Second edition')
        self.write(path+'/edition.json', json.dumps(meta))
        self.publish('artist', 'rev', path, note, error='existing gallery card')
        meta['edition_of'] = 'island'
        self.write(path+'/edition.json', json.dumps(meta))
        self.publish('artist', 'rev', path, note)
        entry, = json.loads(self.git('show', 'origin/main:experiments/gallery.json'))
        self.assertEqual(entry['edition_of'], 'island')
        self.assertEqual(entry['edition_label'], 'Second edition')

    def test_rejections(self):
        self.brief('artist', 'test')
        self.brief('overseer', 'test')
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
