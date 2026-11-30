"""Build a reproducible portable skill ZIP from tracked, regular source files."""
import argparse
import hashlib
import subprocess
from pathlib import Path, PurePosixPath
from zipfile import ZIP_STORED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
SKILL = 'skills/astrofinancial-sensemaking'


def build(output):
    names = subprocess.check_output(['git', 'ls-files', '-z', '--', SKILL], cwd=ROOT).decode('utf-8').split('\0')
    names = sorted(n for n in names if n)
    if f'{SKILL}/SKILL.md' not in names:
        raise ValueError('missing tracked SKILL.md')
    files = []
    for name in names:
        p = ROOT / name
        rel = PurePosixPath(name).relative_to('skills')
        if p.is_symlink() or not p.is_file() or not p.resolve().is_relative_to((ROOT / SKILL).resolve()):
            raise ValueError(f'unsafe or missing tracked path: {name}')
        if '__pycache__' in rel.parts or p.suffix in {'.pyc', '.pyo'} or any(part.startswith('.') for part in rel.parts):
            raise ValueError(f'nonportable tracked path: {name}')
        files.append((rel.as_posix(), p.read_bytes()))
    output = Path(output).resolve()
    if output.is_relative_to((ROOT / SKILL).resolve()) or output in [(ROOT / n).resolve() for n in names]:
        raise ValueError('archive must not overwrite skill source')
    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(output, 'w') as archive:
        for name, data in files:
            info = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            info.compress_type = ZIP_STORED
            archive.writestr(info, data)
    with ZipFile(output) as archive:
        if archive.namelist() != [name for name, _ in files] or archive.testzip() is not None:
            raise ValueError('archive integrity check failed')
        for name, data in files:
            if archive.read(name) != data:
                raise ValueError(f'archive byte mismatch: {name}')
    return len(files), hashlib.sha256(output.read_bytes()).hexdigest()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', default='dist/skill.zip')
    args = parser.parse_args()
    count, digest = build(args.output)
    print(f'{count} tracked skill files; sha256={digest}')
