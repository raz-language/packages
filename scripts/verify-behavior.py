#!/usr/bin/env python3
"""Run package behavioral tests as real external Raz consumers.

Unlike `raz test` (which discovers `test_*` functions), the package repository's
`tests/*.rz` programs are executable consumer tests with `main()`.  This runner
materializes a tiny executable project for every such program, preserves the
package's direct path dependencies, carries native-link requirements into the
consumer while compiler-side transitive native propagation is being hardened,
and executes the resulting binary through `raz run`.
"""
from __future__ import annotations

import argparse
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib


def q(value: str) -> str:
    return '"' + value.replace('\\', '\\\\').replace('"', '\\"') + '"'


def load_toml(path: Path) -> dict:
    with path.open('rb') as fh:
        return tomllib.load(fh)


def resolve_dep(manifest_dir: Path, spec) -> Path | None:
    if isinstance(spec, str):
        return (manifest_dir / spec).resolve()
    if isinstance(spec, dict) and isinstance(spec.get('path'), str):
        return (manifest_dir / spec['path']).resolve()
    return None


def collect_native(manifest: Path, seen: set[Path]) -> tuple[set[str], set[str]]:
    manifest = manifest.resolve()
    if manifest in seen or not manifest.is_file():
        return set(), set()
    seen.add(manifest)
    data = load_toml(manifest)
    native = data.get('native', {}) if isinstance(data.get('native', {}), dict) else {}
    libraries = set(x for x in native.get('libraries', []) if isinstance(x, str))
    search = set(x for x in native.get('search', []) if isinstance(x, str))
    for spec in (data.get('dependencies', {}) or {}).values():
        dep = resolve_dep(manifest.parent, spec)
        if dep is not None:
            dep_manifest = dep / 'raz.toml'
            libs, paths = collect_native(dep_manifest, seen)
            libraries |= libs
            search |= paths
    return libraries, search


def render_manifest(name: str, package_dir: Path) -> str:
    source_manifest = load_toml(package_dir / 'raz.toml')
    package_name = source_manifest['package']['name']
    root_alias = package_name.replace('-', '_')
    deps: dict[str, Path] = {root_alias: package_dir.resolve()}
    for alias, spec in (source_manifest.get('dependencies', {}) or {}).items():
        dep = resolve_dep(package_dir, spec)
        if dep is not None:
            deps[alias] = dep

    libraries, search = collect_native(package_dir / 'raz.toml', set())
    lines = [
        '[package]',
        f'name = {q(name)}',
        'version = "0.0.0"',
        'kind = "executable"',
        'entry = "src/main.rz"',
        '',
        '[dependencies]',
    ]
    for alias in sorted(deps):
        lines.append(f'{alias} = {q(str(deps[alias]))}')
    if libraries or search:
        lines.extend(['', '[native]'])
        if libraries:
            lines.append('libraries = [' + ', '.join(q(x) for x in sorted(libraries)) + ']')
        if search:
            lines.append('search = [' + ', '.join(q(x) for x in sorted(search)) + ']')
    lines.append('')
    return '\n'.join(lines)


def run(cmd: list[str], cwd: Path, timeout: int) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=cwd, text=True, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, timeout=timeout)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('--compiler', default=os.environ.get('RAZ_COMPILER', 'raz'))
    parser.add_argument('--package', action='append', default=[])
    parser.add_argument('--timeout', type=int, default=45)
    parser.add_argument('--keep', action='store_true')
    args = parser.parse_args()

    repo = Path(__file__).resolve().parents[1]
    sources = repo / 'sources'
    selected = set(args.package)
    tests: list[tuple[str, Path, Path]] = []
    for package_dir in sorted(p for p in sources.iterdir() if p.is_dir() and (p / 'raz.toml').is_file()):
        package_name = load_toml(package_dir / 'raz.toml')['package']['name']
        if selected and package_name not in selected:
            continue
        for test in sorted((package_dir / 'tests').glob('*.rz')) if (package_dir / 'tests').is_dir() else []:
            tests.append((package_name, package_dir, test))

    root = Path(tempfile.mkdtemp(prefix='raz-package-behavior-'))
    failures: list[tuple[str, str, str]] = []
    try:
        for package_name, package_dir, test in tests:
            case_name = f'{package_name}-{test.stem}'
            case = root / case_name
            (case / 'src').mkdir(parents=True)
            source = test.read_text()
            if re.search(r'\bfn\s+main\s*\(', source) is None:
                legacy = re.findall(r'\bfn\s+(test_[A-Za-z0-9_]+)\s*\(\s*\)\s*->\s*i64\b', source)
                if len(legacy) == 1:
                    # A few older package tests were authored for `raz test` and
                    # expose one zero-argument `test_*() -> i64` entry point.
                    # Behavioral verification runs each file as an external
                    # executable consumer, so give that legacy shape a tiny
                    # main wrapper without changing the package source API.
                    source += f'\nfn main() -> i64 {{\n    return {legacy[0]}();\n}}\n'
            (case / 'src' / 'main.rz').write_text(source)
            (case / 'raz.toml').write_text(render_manifest(case_name + '-behavior', package_dir))
            try:
                result = run([args.compiler, 'run', 'raz.toml'], case, args.timeout)
                ok = result.returncode == 0
                detail = result.stdout
            except subprocess.TimeoutExpired as exc:
                ok = False
                detail = f'timed out after {args.timeout}s\n{exc.stdout or ""}'
            print(f'[{"PASS" if ok else "FAIL"}] {package_name}/{test.name}')
            if not ok:
                failures.append((package_name, test.name, detail))

        integration_root = repo / 'tests'
        if not selected and integration_root.is_dir():
            for suite in sorted(p for p in integration_root.iterdir() if p.is_dir() and (p / 'raz.toml').is_file()):
                try:
                    result = run([args.compiler, 'run', 'raz.toml'], suite, args.timeout)
                    ok = result.returncode == 0
                    detail = result.stdout
                except subprocess.TimeoutExpired as exc:
                    ok = False
                    detail = f'timed out after {args.timeout}s\n{exc.stdout or ""}'
                print(f'[{"PASS" if ok else "FAIL"}] integration/{suite.name}')
                if not ok:
                    failures.append(('integration', suite.name, detail))

        print(f'\nBehavioral verification: {len(tests) + (0 if selected else len([p for p in (repo / "tests").iterdir() if p.is_dir() and (p / "raz.toml").is_file()])) - len(failures)} passed, {len(failures)} failed')
        if failures:
            print('\nFailures:')
            for package, test, detail in failures:
                print(f'\n--- {package}/{test} ---')
                print(detail.rstrip())
            return 1
        return 0
    finally:
        if args.keep:
            print(f'kept work directory: {root}')
        else:
            shutil.rmtree(root, ignore_errors=True)


if __name__ == '__main__':
    raise SystemExit(main())
