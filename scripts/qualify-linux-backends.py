#!/usr/bin/env python3
# Copyright 2026 Mario Vinciguerra
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import asdict, dataclass
from pathlib import Path

BACKENDS = ("forge", "llvm")


@dataclass
class BackendResult:
    package: str
    backend: str
    build_ok: bool
    executable_ok: bool
    run_ok: bool
    build_seconds: float
    executable: str
    detail: str

    @property
    def ok(self) -> bool:
        return self.build_ok and self.executable_ok and self.run_ok


def resolve_compiler(value: str) -> Path:
    candidate = Path(value)
    if candidate.parent != Path('.') or os.sep in value:
        candidate = candidate.expanduser().resolve()
        if not candidate.is_file() or not os.access(candidate, os.X_OK):
            raise SystemExit(f"Raz compiler is not executable: {candidate}")
        return candidate
    resolved = shutil.which(value)
    if not resolved:
        raise SystemExit(f"Raz compiler not found: {value}; pass --raz /path/to/raz")
    return Path(resolved).resolve()


def resolve_runtime(value: str, raz: Path, workspace: Path) -> Path:
    if value:
        candidate = Path(value).expanduser().resolve()
        if not candidate.is_file():
            raise SystemExit(f"Raz runtime library not found: {candidate}")
        return candidate

    installed = raz.parent.parent / "lib" / "libraz_runtime.a"
    candidates = [
        installed,
        workspace / "raz" / "build" / "release" / "src" / "runtime" / "libraz_runtime.a",
        workspace / "raz" / "build" / "debug" / "src" / "runtime" / "libraz_runtime.a",
    ]
    build_root = workspace / "raz" / "build"
    if build_root.is_dir():
        candidates.extend(sorted(build_root.glob("*/src/runtime/libraz_runtime.a")))

    seen: set[Path] = set()
    for candidate in candidates:
        candidate = candidate.resolve()
        if candidate in seen:
            continue
        seen.add(candidate)
        if candidate.is_file():
            return candidate

    raise SystemExit(
        "Raz Linux runtime archive was not found. Build target raz_runtime first "
        "or pass --runtime /path/to/libraz_runtime.a"
    )


def first_error(output: str) -> str:
    lines = output.splitlines()
    for index, line in enumerate(lines):
        if "error" in line.lower():
            return "\n".join(lines[index : index + 8])
    return "\n".join(lines[-12:])


def is_elf(path: Path) -> bool:
    try:
        with path.open("rb") as handle:
            return handle.read(4) == b"\x7fELF"
    except OSError:
        return False


def package_alias(name: str) -> str:
    return name.replace("-", "_")


def build_one(raz: Path, runtime: Path, package_dir: Path, backend: str, timeout: int) -> BackendResult:
    package = package_dir.name
    started = time.monotonic()
    with tempfile.TemporaryDirectory(prefix=f"raz-{package}-{backend}-") as temp:
        root = Path(temp)
        (root / "src").mkdir()
        (root / "src" / "main.rz").write_text("fn main() -> i64 { return 0; }\n", encoding="utf-8")
        (root / "raz.toml").write_text(
            "\n".join(
                [
                    "[package]",
                    f'name = "smoke-{package}"',
                    'version = "0.0.0"',
                    'kind = "executable"',
                    'source = "src"',
                    'entry = "src/main.rz"',
                    "",
                    "[dependencies]",
                    f'{package_alias(package)} = "{package_dir.resolve().as_posix()}"',
                    "",
                    "[profile.release]",
                    "optimization = 2",
                    "debug = false",
                    "incremental = false",
                    "",
                ]
            ),
            encoding="utf-8",
        )
        build_env = os.environ.copy()
        build_env["RAZ_RUNTIME_LIBRARY"] = str(runtime)
        try:
            build = subprocess.run(
                [str(raz), "build", "--release", f"--backend={backend}", "raz.toml"],
                cwd=root,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                timeout=timeout,
                env=build_env,
            )
        except subprocess.TimeoutExpired as exc:
            return BackendResult(
                package,
                backend,
                False,
                False,
                False,
                round(time.monotonic() - started, 3),
                "",
                f"build timed out after {timeout}s\n{exc.stdout or ''}",
            )

        executable = root / "target" / "release" / f"smoke-{package}"
        build_ok = build.returncode == 0
        executable_ok = build_ok and executable.is_file() and is_elf(executable)
        run_ok = False
        detail = ""
        if not build_ok:
            detail = first_error(build.stdout)
        elif not executable_ok:
            detail = f"backend completed but did not produce an ELF executable at {executable}"
        else:
            try:
                run = subprocess.run(
                    [str(executable)],
                    cwd=root,
                    text=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    timeout=min(timeout, 15),
                )
                run_ok = run.returncode == 0
                if not run_ok:
                    detail = f"executable exited {run.returncode}\n{run.stdout[-2000:]}"
            except subprocess.TimeoutExpired:
                detail = "executable timed out"

        return BackendResult(
            package,
            backend,
            build_ok,
            executable_ok,
            run_ok,
            round(time.monotonic() - started, 3),
            str(executable) if executable_ok else "",
            detail,
        )


def write_report(results: list[BackendResult], output: Path) -> None:
    grouped: dict[str, dict[str, BackendResult]] = {}
    for result in results:
        grouped.setdefault(result.package, {})[result.backend] = result

    rows = []
    for package in sorted(grouped):
        row = {"package": package}
        for backend in BACKENDS:
            result = grouped[package][backend]
            row[backend] = asdict(result) | {"ok": result.ok}
        rows.append(row)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")

    markdown = output.with_suffix(".md")
    lines = [
        "# Linux package backend qualification",
        "",
        "| Package | Forge ELF + run | LLVM ELF + run |",
        "| --- | --- | --- |",
    ]
    for row in rows:
        forge = "PASS" if row["forge"]["ok"] else "FAIL"
        llvm = "PASS" if row["llvm"]["ok"] else "FAIL"
        lines.append(f"| `{row['package']}` | {forge} | {llvm} |")
    lines += [""]
    markdown.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build and run one Linux smoke executable per official package with Forge and LLVM."
    )
    script = Path(__file__).resolve()
    workspace = script.parents[2]
    parser.add_argument("--raz", default=os.environ.get("RAZ_COMPILER", "raz"))
    parser.add_argument("--runtime", default=os.environ.get("RAZ_RUNTIME_LIBRARY", ""))
    parser.add_argument("--packages", type=Path, default=workspace / "packages" / "sources")
    parser.add_argument("--jobs", type=int, default=max(1, min(4, (os.cpu_count() or 2) // 2)))
    parser.add_argument("--timeout", type=int, default=90)
    parser.add_argument("--only", action="append", default=[], help="qualify only a named package; repeatable")
    parser.add_argument("--output", type=Path, default=workspace / "packages" / "linux-backend-qualification.json")
    args = parser.parse_args()

    if not sys.platform.startswith("linux"):
        raise SystemExit("Linux backend qualification must run on Linux")
    if args.jobs < 1 or args.timeout < 1:
        raise SystemExit("--jobs and --timeout must be positive")

    raz = resolve_compiler(args.raz)
    runtime = resolve_runtime(args.runtime, raz, workspace)
    package_root = args.packages.resolve()
    packages = sorted(p.parent for p in package_root.glob("*/raz.toml"))
    if args.only:
        wanted = set(args.only)
        packages = [p for p in packages if p.name in wanted]
        missing = wanted - {p.name for p in packages}
        if missing:
            raise SystemExit("unknown packages: " + ", ".join(sorted(missing)))
    if not packages:
        raise SystemExit(f"no package manifests found under {package_root}")

    print(f"Raz compiler: {raz}")
    print(f"Runtime library: {runtime}")
    print(f"Packages: {len(packages)}")
    print(f"Backends: {', '.join(BACKENDS)}")
    print(f"Parallel jobs: {args.jobs}\n")

    work = [(package, backend) for package in packages for backend in BACKENDS]
    results: list[BackendResult] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        futures = {
            pool.submit(build_one, raz, runtime, package, backend, args.timeout): (package.name, backend)
            for package, backend in work
        }
        for future in concurrent.futures.as_completed(futures):
            result = future.result()
            results.append(result)
            status = "PASS" if result.ok else "FAIL"
            print(f"{status:4}  {result.package:<18} {result.backend:<5} {result.build_seconds:>7.3f}s", flush=True)
            if not result.ok and result.detail:
                print("      " + result.detail.replace("\n", "\n      "), flush=True)

    results.sort(key=lambda r: (r.package, r.backend))
    write_report(results, args.output.resolve())
    failed = [r for r in results if not r.ok]
    passed = len(results) - len(failed)
    print(f"\nLinux backend qualification: {passed}/{len(results)} backend builds passed")
    print(f"Report: {args.output.resolve()}")
    if failed:
        print("Failed: " + ", ".join(f"{r.package}/{r.backend}" for r in failed))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
