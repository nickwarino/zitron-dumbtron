"""Package the completed reading audit and original local source archive."""
import hashlib
import json
import zipfile
from pathlib import Path
from audit_status import AUDIT, ROOT, load_all, validate
from build_audit import main as build


def main():
    manifest, sources, episodes = load_all()
    status, _ = validate(manifest, sources, episodes)
    if status['errors'] or status['episodes_complete'] != len(manifest):
        raise ValueError('Complete, valid review records are required before packaging')
    build()
    paths = [ROOT / name for name in ['README.md', 'inventory.json', 'coverage.csv',
                                     'REPORT.md', 'findings.json']]
    for folder in ['raw', 'transcripts', 'scripts', 'line_audit']:
        paths.extend(p for p in (ROOT / folder).rglob('*') if p.is_file()
                     and '__pycache__' not in p.parts
                     and p.suffix not in ('.zip', '.pyc'))
    paths = sorted(set(paths))
    checksums = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                 for p in paths}
    target = AUDIT / 'full-line-audit.zip'
    with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as archive:
        for p in paths:
            archive.write(p, str(p.relative_to(ROOT)))
        archive.writestr('checksums.json', json.dumps(checksums, indent=2) + '\n')
    with zipfile.ZipFile(target) as archive:
        assert archive.testzip() is None
        for name, expected in checksums.items():
            assert hashlib.sha256(archive.read(name)).hexdigest() == expected, name
    print(f'Packaged and verified {len(paths)} files: {target}')


if __name__ == '__main__':
    main()
