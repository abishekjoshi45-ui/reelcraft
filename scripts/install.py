#!/usr/bin/env python3
"""Copy only the bundled skill directories; never execute their contents."""
import argparse
import shutil
from pathlib import Path

def install(source, target, names):
    source, target = Path(source), Path(target)
    selected = [source / n for n in names] if names else sorted(source.iterdir())
    selected = [s for s in selected if (s / 'SKILL.md').is_file()]
    if not selected or (names and len(selected) != len(names)):
        raise ValueError('No matching skills, or an invalid skill name')
    if any(s.parent != source for s in selected):
        raise ValueError('Invalid skill path')
    conflicts = [str(target / s.name) for s in selected if (target / s.name).exists()]
    if conflicts:
        raise FileExistsError('Refusing to overwrite: ' + ', '.join(conflicts))
    target.mkdir(parents=True, exist_ok=True)
    for s in selected:
        shutil.copytree(s, target / s.name, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    return [target / s.name for s in selected]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--agent', required=True, choices=['claude','codex'])
    p.add_argument('--scope', choices=['project','user'], default='project')
    p.add_argument('--project', type=Path, default=Path.cwd())
    p.add_argument('--skill', action='append', default=[])
    a = p.parse_args()
    if len(set(a.skill)) != len(a.skill) or any(not n or '/' in n or '\\' in n or n in ('.','..') for n in a.skill):
        p.error('Use distinct skill directory names')
    base = a.project.resolve() if a.scope == 'project' else Path.home()
    dst = base / ('.claude' if a.agent == 'claude' else '.agents') / 'skills'
    try:
        paths = install(Path(__file__).resolve().parents[1] / 'skills', dst, a.skill)
    except (ValueError, OSError) as exc:
        p.error(str(exc))
    for path in paths:
        print('Installed:', path)

if __name__ == '__main__':
    main()
