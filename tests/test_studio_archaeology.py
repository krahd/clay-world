import sys
import subprocess
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from studio_archaeology import partition, relation_links, load_curation, write_archive, decision_references, documented_relationships, medium_detail

class ArchaeologyTest(unittest.TestCase):
    entries = [{'slug': x, 'title': x, 'publication': 'available'} for x in ('original','revision','combined')]
    entries[1]['edition_of'] = 'original'
    def test_archive_restore_and_selection(self):
        e = self.entries
        g,a,c,conflict = partition(e, ['revision'], {'archived':['original'], 'combinations':{'combined':['original','revision']}})
        self.assertEqual([x['slug'] for x in g], ['revision','combined'])
        self.assertEqual(a,[e[0]])
        self.assertEqual(conflict,[])
        self.assertEqual(partition(e,[],{})[0],e)
        self.assertEqual(partition(e,['original'],{'archived':['original']})[3],['original'])
        self.assertIn('browse/?work=original',relation_links(e[1],{x['slug']:x for x in e},c,'../gallery/'))
        self.assertIn('browse/?work=combined',relation_links(e[0],{x['slug']:x for x in e},c,'../gallery/'))
    def test_reject_unknown_and_cycle(self):
        for state in [{'archived':['absent']},{'combinations':{'combined':['original','revision'],'original':['combined','revision']}}]:
            with self.assertRaises(ValueError): partition(self.entries,[],state)
    def test_fallback_and_archive(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); (root/'studio').mkdir(); (root/'studio/curation.json').write_text('not JSON')
            self.assertEqual(load_curation(root,self.entries,[])[0],self.entries)
            write_archive(root,root,'a'*40,self.entries,[self.entries[0]],lambda e,p: '<a href="'+p+e['slug']+'/">'+e['title']+'</a>','')
            out=(root/'archaeology/index.html').read_text()
            self.assertIn('../gallery/original/',out)
            self.assertIn('5c49bb66f2bb2bcaca692d6810ef35991c82a4c8',out)
            self.assertIn('not present in this checkout',out)

    def test_committed_exact_mentions_only(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            def git(*args):
                return subprocess.check_output(['git', *args], cwd=root, text=True, stderr=subprocess.DEVNULL).strip()
            git('init','-q')
            note=root/'studio/history/artist/20261231-2200.md'
            note.parent.mkdir(parents=True)
            note.write_text('Archive `original`, retain `revision`. Not `original-other`.')
            other=root/'studio/history/laboratory/20261231-2225.md'
            other.parent.mkdir(parents=True)
            other.write_text('A title mention original is not an exact reference.')
            git('add','studio'); git('-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit','-qm','fixture')
            sha=git('rev-parse','HEAD')
            (note.parent/'untracked.md').write_text('`original`')
            note.write_text('Working tree differs: `combined`.')
            refs=decision_references(root,sha,['original','revision','combined'])
            self.assertEqual(refs,{'original':{'studio/history/artist/20261231-2200.md'},'revision':{'studio/history/artist/20261231-2200.md'},'combined':set()})
            write_archive(root,root,sha,self.entries,[self.entries[0]],lambda e,p: '<a href="'+p+e['slug']+'/">'+e['title']+'</a>','')
            output=(root/'archaeology/index.html').read_text()
            self.assertIn(sha+'/studio/history/artist/20261231-2200.md',output)
            self.assertNotIn('untracked.md',output)
            self.assertNotIn('2225.md',output)

    def test_documented_relationships_are_not_curation(self):
        import json
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            def git(*args):
                return subprocess.check_output(['git', *args], cwd=root, text=True, stderr=subprocess.DEVNULL).strip()
            git('init', '-q')
            path = root/'tools/studio_relationships.json'
            path.parent.mkdir()
            data = json.loads((Path(__file__).resolve().parents[1]/'tools/studio_relationships.json').read_text())
            path.write_text(json.dumps(data))
            git('add', 'tools')
            git('-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit','-qm','fixture')
            sha = git('rev-parse','HEAD')
            entries = [{'slug': s, 'title': s} for s in sorted({r[k] for r in data for k in ('from','to')})]
            path.write_text('[]')  # Uncommitted state is not displayed.
            out = documented_relationships(root, sha, entries)
            for entry in entries:
                self.assertIn('../gallery/' + entry['slug'] + '/', out)
            self.assertIn('Narrative antecedent', out)
            self.assertIn('Same-dialogue presentation comparison', out)
            self.assertIn('Same-photograph presentation comparison', out)
            self.assertIn(data[0]['revision'] + '/' + data[0]['evidence'], out)
            self.assertEqual(documented_relationships(root, sha, entries[:1]), '')
            self.assertEqual(partition(entries, [], {})[0], entries)
            # The archived comparator card links directly to the intact original.
            comparator = next(e for e in entries if e['slug'] == 'the-unfiled-room-20261223')
            write_archive(root, root, sha, entries, [comparator], lambda e,p: '<a href="'+p+e['slug']+'/">'+e['title']+'</a>', '')
            output = (root/'archaeology/index.html').read_text()
            card = output.split('<h2>Archived editions</h2>', 1)[1].split('<section id="relationships">', 1)[0]
            self.assertIn('Related works', card)
            self.assertIn('../gallery/the-photographs-are-in-order-20261223/', card)
            self.assertIn('Same-photograph presentation comparison', card)
            self.assertNotIn('Same-dialogue presentation comparison', card)
            self.assertEqual(partition(entries, [], {'archived':[comparator['slug']]})[1], [comparator])
            self.assertEqual(partition(entries, [], {})[1], [])

    def test_independent_same_title_works(self):
        import json
        from studio_archaeology import relationship_markup, archive_card_relationships
        records = json.loads((Path(__file__).resolve().parents[1]/'tools/studio_relationships.json').read_text())
        records = [r for r in records if r.get('symmetric')]
        dates = {'el-caballo-20261224':'2026-12-24', 'el-caballo-20261229':'2026-12-29', 'el-caballo-20270101-0505':'2027-01-01'}
        entries = [{'slug': slug, 'title':'El caballo', 'date': date} for slug,date in dates.items()]
        by_slug = {e['slug']:e for e in entries}
        child = 'el-caballo-20270101-0505'
        output = archive_card_relationships(child, by_slug, records)
        self.assertIn('2026-12-24 · Prose fiction', output)
        self.assertIn('2026-12-29 · Three-performer play', output)
        self.assertIn('2027-01-01 · Two-performer stage study', output)
        self.assertIn('↔', output)
        self.assertNotIn('Edition of', output)
        self.assertEqual(medium_detail(child, records), 'Two-performer stage study')
        self.assertEqual([e['slug'] for e in partition(entries, [], {'archived':[child]})[0]], list(dates)[:2])
        self.assertEqual(partition(entries, [], {})[0], entries)
        self.assertTrue(all(e['title']=='El caballo' and 'edition_of' not in e for e in entries))

    def test_trace_group_uses_existing_membership_and_unchanged_urls(self):
        import json
        from studio_archaeology import archive_card_relationships
        original = 'the-weight-of-a-trace-20261222'
        correction = 'trace-arc-sampling-20261222'
        single = 'a-single-edition-20261222'
        entries = [{'slug': slug, 'title': title, 'date': '2026-12-22', 'publication': 'available'}
                   for slug, title in [(original, 'The weight of a trace'),
                                       (correction, 'The weight of a trace — fixed-distance control'),
                                       (single, 'A single edition')]]
        by_slug = {e['slug']: e for e in entries}
        records = json.loads((Path(__file__).resolve().parents[1]/'tools/studio_relationships.json').read_text())
        # No artwork or ancestry mutation: the Artist-only overlay is the only membership input.
        visible, archived, combinations, conflicts = partition(entries, [], {'archived': [original]})
        self.assertEqual([e['slug'] for e in visible], [correction, single])
        self.assertEqual([e['slug'] for e in archived], [original])
        self.assertFalse(combinations or conflicts)
        for prefix in ('gallery/', '', '../gallery/'):
            markup = archive_card_relationships(correction, by_slug, records, prefix)
            self.assertIn('href="' + prefix + original + '/"', markup)
            self.assertIn('href="' + prefix + correction + '/"', markup)
            self.assertIn('versions of one work', markup)
            self.assertNotIn(single, markup)
            independent = archive_card_relationships(single, by_slug, records, prefix)
            self.assertIn('href="' + prefix + original + '/"', independent)
            self.assertIn('independent contact-print work', independent)
            self.assertNotIn('versions of one work', independent)
            archived_markup = archive_card_relationships(original, by_slug, records, prefix)
            self.assertIn('href="' + prefix + correction + '/"', archived_markup)
            self.assertIn('href="' + prefix + single + '/"', archived_markup)
        self.assertEqual(partition(entries, [], {})[0], entries)
        self.assertEqual(partition(entries, [original], {'archived':[original]})[3], [original])
        self.assertTrue(all('edition_of' not in e for e in entries))

if __name__ == '__main__': unittest.main()
