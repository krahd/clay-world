"""Additive curation and institutional archaeology; no edition bytes are changed."""
import html
import json
import re
import subprocess
from pathlib import Path

REPO = 'https://github.com/krahd/clay-world'
FILES = ('STUDIO.md', 'studio/CONSTITUTION.md', 'studio/BOOTSTRAP.md',
         'studio/WORKING-METHODS.md', 'studio/ARTIST.md', 'studio/LABORATORY.md',
         'studio/DEVELOPMENT.md', 'studio/OVERSEER.md', 'studio/INBOX.md',
         'studio/selection.json', 'studio/curation.json', 'studio/history/instructions')


def esc(x):
    return html.escape(str(x), quote=True)


def partition(entries, selection, state):
    """Artist's reversible overlay. Missing state means no change to access.

    Combinations describe already published works, not automatically generated art.
    The selection remains authoritative if an inconsistent overlay reaches staging.
    """
    known = {e['slug'] for e in entries}
    if not isinstance(state, dict) or set(state) - {'archived', 'combinations'}:
        raise ValueError('Expected archived and combinations fields')
    archived = state.get('archived', [])
    combinations = state.get('combinations', {})
    if not isinstance(archived, list) or any(not isinstance(x, str) or x not in known for x in archived) or len(set(archived)) != len(archived):
        raise ValueError('Unknown or duplicate archived edition')
    if not isinstance(combinations, dict):
        raise ValueError('Expected combination mapping')
    for slug, parents in combinations.items():
        if slug not in known or not isinstance(parents, list) or len(parents) < 2 or any(not isinstance(x, str) or x not in known or x == slug for x in parents) or len(set(parents)) != len(parents):
            raise ValueError('Combination needs distinct existing constituents')
    # A combination cannot be its own ancestor, directly or indirectly.
    def visit(slug, stack):
        if slug in stack:
            raise ValueError('Cyclic combination provenance')
        for parent in combinations.get(slug, []):
            visit(parent, stack | {slug})
    for slug in combinations:
        visit(slug, set())
    conflict = set(archived).intersection(selection)
    effective = set(archived) - conflict
    return ([e for e in entries if e['slug'] not in effective],
            [e for e in entries if e['slug'] in effective], combinations, sorted(conflict))


def load_curation(root, entries, selection):
    path = root / 'studio/curation.json'
    try:
        state = json.loads(path.read_text()) if path.exists() else {}
        result = partition(entries, selection, state)
        if result[3]:
            print('Curation conflicts with Artist selection; selected editions stay visible:', result[3])
        return result
    except (OSError, ValueError, TypeError) as exc:
        print('Curation unreadable; preserving all existing access:', exc)
        return partition(entries, selection, {})


def relation_links(entry, by_slug, combinations, prefix):
    def link(slug):
        return f'<a href="{esc(prefix + "browse/?work=" + slug)}">{esc(by_slug[slug]["title"])}</a>'
    parts = []
    parent = entry.get('edition_of')
    if parent in by_slug:
        parts.append('Edition of ' + link(parent))
    if entry['slug'] in combinations:
        parts.append('Combines ' + ', '.join(link(s) for s in combinations[entry['slug']]))
    derived = [s for s, originals in combinations.items() if entry['slug'] in originals]
    if derived:
        parts.append('Constituent of ' + ', '.join(link(s) for s in derived))
    return '<p>' + ' · '.join(parts) + '</p>' if parts else ''


def git_text(root, *args):
    try:
        return subprocess.check_output(['git', *args], cwd=root, text=True, stderr=subprocess.DEVNULL, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return ''


def source_only(root, sha, known):
    # Only tracked public source directories with their own README; never scan private Library.
    paths = git_text(root, 'ls-tree', '-r', '--name-only', sha, '--', 'experiments').splitlines()
    result = []
    for path in paths:
        match = re.fullmatch(r'experiments/([a-z0-9]+(?:-[a-z0-9]+)*)/README\.md', path)
        if match and match[1] not in known and match[1] != 'asset-packs':
            result.append((match[1], f'{REPO}/tree/{sha}/experiments/{match[1]}'))
    return result


def instruction_section(root, sha):
    links = []
    for path in FILES:
        if (root / path).exists():
            kind = 'tree' if (root / path).is_dir() else 'blob'
            links.append(f'<li><a href="{REPO}/{kind}/{sha}/{path}">{esc(path)} at this revision</a> · <a href="{REPO}/commits/{sha}/{path}">version history</a></li>')
    history = git_text(root, 'log', '--format=%H%x09%aI%x09%an%x09%s', sha, '--', *FILES, 'studio/history/instructions')
    rows = []
    for line in history.splitlines():
        fields = line.split('\t', 3)
        if len(fields) == 4 and re.fullmatch('[0-9a-f]{40}', fields[0]):
            commit, date, author, subject = fields
            rows.append(f'<li><a href="{REPO}/commit/{commit}">{esc(date)} · {esc(subject)}</a> — {esc(author)}; repository change, not proof of external adoption</li>')
    fixed = [('59b5b0f973720cf98fa8082bd63fff6cc5a66695', 'studio/CONSTITUTION.md', '25 December — fixed constitution'),
             ('7d74ac9a2a6a87bfb7ab9e539db60e0b45a958fe', 'STUDIO.md', '31 December — gallery and archaeology direction'),
             ('5c49bb66f2bb2bcaca692d6810ef35991c82a4c8', 'STUDIO.md', '31 December — instruction archaeology direction')]
    milestones = ''.join(f'<li><a href="{REPO}/blob/{commit}/{path}">{esc(label)}</a></li>' for commit, path, label in fixed)
    snapshots = root / 'studio/history/instructions'
    gap = ('External prompt snapshots are linked above where present; their contents and any explicit evidence of adoption remain authoritative.' if snapshots.is_dir() else 'External prompt snapshots are not present in this checkout.')
    return ('<section id="instructions"><h2>Instructions and interventions</h2>'
            '<p>Repository revisions establish recorded instructions, not their adoption by external tasks. Earlier missing prompt versions are gaps, not reconstructions. '
            + esc(gap) + '</p><h3>Owner-approved reference points</h3><ul>' + milestones + '</ul><h3>Instruction files</h3><ul>' + ''.join(links) + '</ul>'
            '<p>Contemporaneous decisions: <a href="'+ REPO + '/tree/' + sha + '/studio/history">role histories at this revision</a>.</p>'
            '<h3>Git history available to this build</h3><p>A shallow checkout may omit earlier commits; use the version-history links for the complete public record.</p><ul>' + ''.join(rows) + '</ul></section>')


def decision_references(root, sha, slugs):
    """Index explicit edition mentions in committed public role notes only.

    A mention is a navigation aid, not proof of a decision or of adoption.
    No inferred title matching, Library reads or private notes.
    """
    result = {slug: set() for slug in slugs}
    if not result:
        return result
    # One bounded Git read of matching lines, rather than one subprocess per work.
    paths = ('studio/history/artist', 'studio/history/laboratory',
             'studio/history/development', 'studio/history/overseer')
    matches = git_text(root, 'grep', '-n', '-F', '-e', '`', sha, '--', *paths)
    for line in matches.splitlines():
        fields = line.split(':', 3)
        if len(fields) != 4 or fields[0] != sha:
            continue
        _, path, number, content = fields
        if not re.fullmatch(r'studio/history/(artist|laboratory|development|overseer)/[a-zA-Z0-9_-]+\.md', path) or not number.isdecimal():
            continue
        for slug in set(re.findall(r'`([a-z0-9]+(?:-[a-z0-9]+)*)`', content)).intersection(result):
            result[slug].add(path)
    return result


def decision_links(sha, paths):
    if not paths:
        return ''
    links = ''.join(f'<li><a href="{REPO}/blob/{sha}/{esc(path)}">{esc(Path(path).parent.name)} / {esc(Path(path).stem)}</a></li>' for path in sorted(paths))
    return '<details><summary>Recorded edition mentions</summary><p>References in public role notes; not necessarily decisions or evidence of adoption.</p><ul>' + links + '</ul></details>'


def relationship_records(root, sha, entries):
    """Read only explicit reviewed provenance at the build revision."""
    raw = git_text(root, 'show', sha + ':tools/studio_relationships.json')
    try:
        records = json.loads(raw)
    except ValueError:
        return []
    if not isinstance(records, list):
        return []
    known = {e['slug'] for e in entries}
    valid = []
    for r in records:
        if not isinstance(r, dict) or any(not isinstance(r.get(k), str) for k in ('from', 'to', 'kind', 'revision', 'evidence')):
            continue
        a, b = r['from'], r['to']
        if a not in known or b not in known or a == b:
            continue
        if not re.fullmatch('[0-9a-f]{40}', r['revision']) or not re.fullmatch(r'experiments/[a-z0-9]+(?:-[a-z0-9]+)*/README\.md', r['evidence']):
            continue
        valid.append(r)
    return valid


def medium_detail(slug, records):
    """Explicit descriptive context, not a category or an artistic ranking."""
    labels = {r[side + '_medium'] for r in records for side in ('from', 'to')
              if r[side] == slug and isinstance(r.get(side + '_medium'), str) and r[side + '_medium']}
    return next(iter(labels)) if len(labels) == 1 else ''


def relationship_markup(r, by_slug, prefix="../gallery/"):
    def link(side):
        slug = r[side]
        entry = by_slug[slug]
        medium = r.get(side + '_medium')
        label = entry['title']
        if isinstance(medium, str) and medium:
            label += ' (' + ' · '.join(filter(None, [entry.get('date'), medium])) + ')'
        return '<a href="' + esc(prefix + slug + '/') + '">' + esc(label) + '</a>'
    evidence = REPO + '/blob/' + r['revision'] + '/' + r['evidence']
    arrow = ' ↔ ' if r.get('symmetric') is True else ' → '
    evidence_label = 'historical source' if r.get('symmetric') is True else 'source evidence'
    return '<li>' + link('from') + ' — ' + esc(r['kind']) + arrow + link('to') + ' · <a href="' + esc(evidence) + '">' + evidence_label + '</a></li>'


def documented_relationships(root, sha, entries, records=None):
    if records is None:
        records = relationship_records(root, sha, entries)
    if not records:
        return ''
    by_slug = {e['slug']: e for e in entries}
    rows = ''.join(relationship_markup(r, by_slug) for r in records)
    return '<section id="relationships"><h2>Documented relationships</h2><p>Relations preserve provenance without combining works or deciding their gallery membership.</p><ul>' + rows + '</ul></section>'


def archive_card_relationships(slug, by_slug, records, prefix="../gallery/"):
    """Reciprocal navigation from either surface, independent of membership."""
    rows = ''.join(relationship_markup(r, by_slug, prefix) for r in records if slug in (r['from'], r['to']))
    return '<details open><summary>Related works</summary><ul>' + rows + '</ul></details>' if rows else ''


def write_archive(site, root, sha, entries, archived, card, css):
    path = site / 'archaeology'
    path.mkdir(exist_ok=True)
    known = {e['slug'] for e in entries}
    references = decision_references(root, sha, [e['slug'] for e in archived])
    by_slug = {e['slug']: e for e in entries}
    records = relationship_records(root, sha, entries)
    sources = ''.join(f'<li><a href="{esc(url)}">{esc(slug)}</a> — source only; no registered preview</li>' for slug, url in source_only(root, sha, known))
    page = ('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>Clay World — Archaeology</title><style>' + css + '</style><main><a href="../">← Gallery</a>'
            '<header class="masthead"><h1>Archaeology</h1><p class="intro">The studio’s material and institutional history. Archiving changes visibility, not the work or its address.</p></header>'
            '<p><a href="../gallery/browse/">Browse all editions</a> · <a href="../gallery/manifest.json">Full edition registry</a> · <a href="#instructions">Instructions and interventions</a></p>'
            '<h2>Archived editions</h2><div class="works">' + ''.join('<section>' + card(e, '../gallery/') + archive_card_relationships(e['slug'], by_slug, records) + decision_links(sha, references[e['slug']]) + '</section>' for e in archived) + '</div>'
            + documented_relationships(root, sha, entries, records) + '<h2>Source-only studies</h2><ul>' + sources + '</ul>' + instruction_section(root, sha) + '</main></html>')
    (path / 'index.html').write_text(page, encoding='utf-8')
