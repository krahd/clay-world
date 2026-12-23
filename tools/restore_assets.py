"""Restore exact, reviewed experiment assets from immutable GitHub archive parts.

Usage: python tools/restore_assets.py experiments/<slug> /tmp/<slug>
The source directory and its manifest are never modified.
"""
import argparse
import hashlib
import io
import json
import re
import shutil
import stat
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
MAX_BYTES = 128 * 1024 * 1024


def digest(data):
    return hashlib.sha256(data).hexdigest()


def git_blob(data):
    return hashlib.sha1(f'blob {len(data)}\0'.encode() + data).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def restore_assets(work, pack_root):
    """Restore manifest-listed files only; reject collisions and corrupt packs."""
    work = Path(work).resolve()
    pack_root = Path(pack_root).resolve()
    manifest = work / 'asset-pack.json'
    if not manifest.is_file():
        return 0
    spec = json.loads(manifest.read_text(encoding='utf-8'))
    require(spec['format'] == 1, 'Unsupported asset pack format')
    archive_hash = spec['archive_sha256']
    require(bool(re.fullmatch(r'[0-9a-f]{64}', archive_hash)), 'Invalid archive hash')
    directory = pack_root / archive_hash
    require(directory.is_dir() and not directory.is_symlink(), 'Missing asset pack')
    parts = spec['parts']
    require(isinstance(parts, list) and 1 <= len(parts) <= 100, 'Invalid part count')
    require(sum(part['bytes'] for part in parts) <= MAX_BYTES, 'Archive exceeds size limit')
    buffer = io.BytesIO()
    for index, part in enumerate(parts):
        name = f'part-{index:02}.bin'
        require(part['name'] == name and 0 < part['bytes'] <= 2_400_000, 'Invalid archive part')
        path = directory / name
        require(path.is_file() and not path.is_symlink(), f'Missing part {name}')
        require(path.stat().st_size == part['bytes'], f'Part size mismatch: {name}')
        data = path.read_bytes()
        require(digest(data) == part['sha256'], f'Part hash mismatch: {name}')
        buffer.write(data)
    require(digest(buffer.getbuffer()) == archive_hash, 'Archive SHA-256 mismatch')
    files = spec['files']
    require(isinstance(files, list) and files, 'Empty asset manifest')
    require(sum(record['bytes'] for record in files) <= MAX_BYTES, 'Restored assets exceed size limit')
    seen = set()
    expected = {}
    destinations = []
    for record in files:
        name = record['path']
        relative = PurePosixPath(name)
        require(name == relative.as_posix() and not relative.is_absolute() and '..' not in relative.parts and bool(relative.parts), 'Invalid asset path')
        require('\\' not in name and '\0' not in name, 'Invalid asset path')
        require(name not in seen, 'Duplicate asset path')
        seen.add(name)
        dest = work.joinpath(*relative.parts)
        require(dest.is_relative_to(work) and dest.resolve().is_relative_to(work), 'Asset escapes working directory')
        require(not dest.exists() and not dest.is_symlink(), f'Asset would overwrite {name}')
        require(not any(parent.is_symlink() for parent in dest.parents if parent.is_relative_to(work)), 'Symlink in asset path')
        key = record['git_blob']
        require(bool(re.fullmatch(r'[0-9a-f]{40}', key)) and bool(re.fullmatch(r'[0-9a-f]{64}', record['sha256'])) and 0 <= record['bytes'] <= MAX_BYTES, 'Invalid asset identity')
        info = (record['bytes'], record['sha256'])
        require(key not in expected or expected[key] == info, 'Conflicting asset identities')
        expected[key] = info
        destinations.append((dest, key))
    payloads = {}
    buffer.seek(0)
    with zipfile.ZipFile(buffer) as archive:
        members = archive.infolist()
        require(len(members) == len(expected) and {m.filename for m in members} == set(expected), 'Archive membership mismatch')
        for member in members:
            key = member.filename
            size, sha = expected[key]
            require(not member.is_dir() and stat.S_ISREG(member.external_attr >> 16) and member.file_size == size, f'Invalid archive member {key}')
            data = archive.read(member)
            require(len(data) == size and digest(data) == sha and git_blob(data) == key, f'Asset integrity failure {key}')
            payloads[key] = data
    for dest, key in destinations:
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open('xb') as handle:
            handle.write(payloads[key])
    return len(destinations)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    if args.destination.exists():
        raise FileExistsError(args.destination)
    if args.source.is_symlink() or any(p.is_symlink() for p in args.source.rglob('*')):
        raise ValueError('Source contains a symlink')
    shutil.copytree(args.source, args.destination)
    count = restore_assets(args.destination, ROOT / 'experiments' / 'asset-packs')
    print(f'Restored {count} exact assets in {args.destination}')


if __name__ == '__main__':
    main()
