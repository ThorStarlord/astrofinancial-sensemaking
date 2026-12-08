"""Build a reproducible portable skill ZIP from tracked, regular source files."""
import argparse
import subprocess
from pathlib import Path, PurePosixPath

from portable_skill_archive import write_verified_zip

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
        if (any(part.is_symlink() for part in (p, *p.parents) if part != ROOT and part.is_relative_to(ROOT))
                or not p.is_file() or not p.resolve().is_relative_to((ROOT / SKILL).resolve())):
            raise ValueError(f'unsafe or missing tracked path: {name}')
        if '__pycache__' in rel.parts or p.suffix in {'.pyc', '.pyo'} or any(part.startswith('.') for part in rel.parts):
            raise ValueError(f'nonportable tracked path: {name}')
        files.append((rel.as_posix(), p.read_bytes()))
    output = Path(output)
    if output.is_symlink():
        raise ValueError("output archive must not be a symlink")
    output = output.resolve()
    if output.is_relative_to((ROOT / SKILL).resolve()) or output in [(ROOT / n).resolve() for n in names]:
        raise ValueError('archive must not overwrite skill source')
    return write_verified_zip(output, files)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', default='dist/skill.zip')
    args = parser.parse_args()
    count, digest = build(args.output)
    print(f'{count} tracked skill files; sha256={digest}')
