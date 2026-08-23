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


def resolve_windows_tool(name: str) -> Path | None:
    """Resolve LLVM/MSVC tools without requiring the installer to modify PATH."""
    found = shutil.which(name)
    if found:
        return Path(found).resolve()

    executable = name if name.lower().endswith(".exe") else name + ".exe"
    candidates: list[Path] = []
    for variable in ("RAZ_LLVM_BIN",):
        if os.environ.get(variable):
            candidates.append(Path(os.environ[variable]) / executable)
    for variable in ("LLVM_HOME", "LLVM_ROOT"):
        if os.environ.get(variable):
            candidates.append(Path(os.environ[variable]) / "bin" / executable)
    for variable in ("ProgramFiles", "ProgramFiles(x86)"):
        if os.environ.get(variable):
            candidates.append(Path(os.environ[variable]) / "LLVM" / "bin" / executable)
    if os.environ.get("VSINSTALLDIR"):
        candidates.append(Path(os.environ["VSINSTALLDIR"]) / "VC" / "Tools" / "Llvm" / "x64" / "bin" / executable)
    if os.environ.get("VCINSTALLDIR"):
        candidates.append(Path(os.environ["VCINSTALLDIR"]) / "Tools" / "Llvm" / "x64" / "bin" / executable)
    for candidate in candidates:
        if candidate.is_file():
            return candidate.resolve()
    return None


def resolve_configured_tool(variable: str, fallback: str) -> Path | None:
    """Honor an explicit executable override before automatic Windows discovery."""
    configured = os.environ.get(variable, "").strip()
    if configured:
        candidate = Path(configured).expanduser()
        if candidate.is_file():
            return candidate.resolve()
        found = shutil.which(configured)
        if found:
            return Path(found).resolve()
        raise SystemExit(f"{variable} points to an executable that was not found: {configured}")
    return resolve_windows_tool(fallback)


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
    if candidate.parent != Path(".") or os.sep in value or "/" in value or "\\" in value:
        candidate = candidate.expanduser().resolve()
        if not candidate.is_file():
            raise SystemExit(f"Raz compiler was not found: {candidate}")
        return candidate
    resolved = shutil.which(value)
    if not resolved:
        raise SystemExit(f"Raz compiler not found: {value}; pass --raz C:\\path\\to\\raz-compiler.exe")
    return Path(resolved).resolve()


def resolve_runtime(value: str, raz: Path, workspace: Path) -> Path:
    if value:
        candidate = Path(value).expanduser().resolve()
        if not candidate.is_file():
            raise SystemExit(f"Raz runtime library not found: {candidate}")
        return candidate

    installed = raz.parent.parent / "lib" / "raz_runtime.lib"
    candidates = [
        installed,
        workspace / "raz" / "build" / "release" / "src" / "runtime" / "raz_runtime.lib",
        workspace / "raz" / "build" / "debug" / "src" / "runtime" / "raz_runtime.lib",
    ]
    build_root = workspace / "raz" / "build"
    if build_root.is_dir():
        candidates.extend(sorted(build_root.glob("*/src/runtime/raz_runtime.lib")))

    seen: set[Path] = set()
    for candidate in candidates:
        candidate = candidate.resolve()
        if candidate in seen:
            continue
        seen.add(candidate)
        if candidate.is_file():
            return candidate

    raise SystemExit(
        "Raz Windows runtime library was not found. Run bootstrap.bat/build target raz_runtime first "
        "or pass --runtime C:\\path\\to\\raz_runtime.lib"
    )


def first_error(output: str) -> str:
    lines = output.splitlines()
    for index, line in enumerate(lines):
        if "error" in line.lower():
            return "\n".join(lines[index : index + 8])
    return "\n".join(lines[-12:])


def is_pe(path: Path) -> bool:
    try:
        data = path.read_bytes()
    except OSError:
        return False
    if len(data) < 0x40 or data[:2] != b"MZ":
        return False
    pe_offset = int.from_bytes(data[0x3C:0x40], "little")
    return pe_offset >= 0x40 and pe_offset + 4 <= len(data) and data[pe_offset : pe_offset + 4] == b"PE\x00\x00"


def package_alias(name: str) -> str:
    return name.replace("-", "_")


def build_one(raz: Path, runtime: Path, package_dir: Path, backend: str, timeout: int, tool_env: dict[str, str]) -> BackendResult:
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
        build_env.update(tool_env)
        build_env["RAZ_RUNTIME_LIBRARY"] = str(runtime)
        build_env.setdefault("RAZ_COLOR", "never")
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

        executable = root / "target" / "release" / f"smoke-{package}.exe"
        build_ok = build.returncode == 0
        executable_ok = build_ok and executable.is_file() and is_pe(executable)
        run_ok = False
        detail = ""
        if not build_ok:
            detail = first_error(build.stdout)
        elif not executable_ok:
            detail = f"backend completed but did not produce a valid PE executable at {executable}"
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
        "# Windows package backend qualification",
        "",
        "| Package | Forge PE + run | LLVM PE + run |",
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
        description="Build and run one Windows smoke executable per official package with Forge and LLVM."
    )
    script = Path(__file__).resolve()
    workspace = script.parents[2]
    parser.add_argument("--raz", default=os.environ.get("RAZ_COMPILER", "raz-compiler.exe"))
    parser.add_argument("--runtime", default=os.environ.get("RAZ_RUNTIME_LIBRARY", ""))
    parser.add_argument("--packages", type=Path, default=workspace / "packages" / "sources")
    parser.add_argument("--jobs", type=int, default=max(1, min(4, (os.cpu_count() or 2) // 2)))
    parser.add_argument("--timeout", type=int, default=180)
    parser.add_argument("--only", action="append", default=[], help="qualify only a named package; repeatable")
    parser.add_argument("--output", type=Path, default=workspace / "packages" / "windows-backend-qualification.json")
    args = parser.parse_args()

    if sys.platform != "win32":
        raise SystemExit("Windows backend qualification must run on Windows")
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

    clang = resolve_configured_tool("RAZ_LLVM_CC", "clang")
    clangxx = resolve_configured_tool("RAZ_LLVM_CXX", "clang++")
    clangcl = resolve_configured_tool("RAZ_EXTERNAL_LINKER", "clang-cl")
    if clang is None or clangxx is None:
        missing = ", ".join(name for name, path in (("clang", clang), ("clang++", clangxx)) if path is None)
        raise SystemExit(
            f"LLVM toolchain preflight failed: {missing} was not found. "
            "Install LLVM for Windows, set RAZ_LLVM_BIN, or set RAZ_LLVM_CC/RAZ_LLVM_CXX."
        )
    tool_env: dict[str, str] = {
        "RAZ_LLVM_CC": str(clang),
        "RAZ_LLVM_CXX": str(clangxx),
    }
    if clangcl is not None:
        tool_env["RAZ_EXTERNAL_LINKER"] = str(clangcl)

    print(f"Raz compiler: {raz}")
    print(f"Runtime library: {runtime}")
    print(f"LLVM object driver: {tool_env['RAZ_LLVM_CC']}")
    print(f"LLVM link driver: {tool_env['RAZ_LLVM_CXX']}")
    print(f"Forge fallback: {tool_env.get('RAZ_EXTERNAL_LINKER', 'automatic / not found')}")
    print(f"Packages: {len(packages)}")
    print(f"Backends: {', '.join(BACKENDS)}")
    print(f"Parallel jobs: {args.jobs}\n")

    work = [(package, backend) for package in packages for backend in BACKENDS]
    results: list[BackendResult] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        futures = {
            pool.submit(build_one, raz, runtime, package, backend, args.timeout, tool_env): (package.name, backend)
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
    print(f"\nWindows backend qualification: {passed}/{len(results)} backend builds passed")
    print(f"Report: {args.output.resolve()}")
    if failed:
        print("Failed: " + ", ".join(f"{r.package}/{r.backend}" for r in failed))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
