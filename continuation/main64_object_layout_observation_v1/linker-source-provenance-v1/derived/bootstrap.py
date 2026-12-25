#!/usr/bin/env python3
"""Build the 32 MiB HIA request linker, preserving application and ABI limits."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import struct
import subprocess
import sys
import time
import traceback

ROOT = Path(__file__).resolve().parents[3]
PINS = {
    "compiler": "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",
    "tool_linker": "fa3065b5dc42bfe09fd29cf773c5adc5a9296c125a6a161daecf2fa885ea160b",
    "entropy_source": "7bba866ece4f33fb6b1973e33475d868376f2b804d5ce81116cf206cfff31c34",
    "authoring": "f11ad1ff2e5373c1fa976dbc5590693c196cb923c1734b0950f7fba76790cf90",
    "base_source": "80748b73685af56ee9640760b866612b65ac0c3cca8a383eb45c90e86fb99747",
    "startup": "89e57b1da4b00e239a456595d88d7bd9a83cfad22ff4d2584a5ea584f3cb460a",
    "contract": "8cbf1595eeaef6280621120dd407066ae4f992ff9f9129f3404f8c36965a304c",
    "expected_native": _IMAGE16_EXPECTED_SHA,
}
UPSTREAM = "f33d8da316de8fdf27b504371f1a5310997ff548"
INPUT_BYTES, IMAGE_BYTES, WORK_BYTES, STACK_BYTES = 32 << 20, 16 << 20, 32 << 20, 8 << 20

def need(ok, message):
    if not ok:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("upstream", "stack-build", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    need(__debug__ and sys.flags.dont_write_bytecode, "assertions and -B")
    up, base, out = a.upstream.resolve(strict=True), a.stack_build.resolve(strict=True), a.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    inputs = {}
    report = dict(schema="heptatorch.linker-image16.build.v1", status="FAIL_NATIVE_TOOL_BUILD",
                  inputs=inputs, processes=[], input_bytes=INPUT_BYTES, application_image_limit=IMAGE_BYTES,
                  workspace_bytes=WORK_BYTES, stack_bytes=STACK_BYTES,
                  application_executed=False, acceptance_qualified=False, full_pytorch_rewrite_complete=False)
    def bind(path, pin=None):
        path = Path(path).absolute()
        need(path.resolve(strict=True) == path, "canonical input " + str(path))
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode), "regular input " + str(path))
        raw = path.read_bytes()
        after = path.lstat()
        fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
        need(all(getattr(before, f) == getattr(after, f) for f in fields), "stable entire input")
        row = dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(after.st_mode))
        need(pin is None or row["sha256"] == pin, "fixed input " + str(path))
        need(inputs.setdefault(str(path), row) == row, "unchanged repeated input")
        return raw
    def native(label, tool, raw, executable=False):
        dest = out / label
        dest.mkdir()
        (dest / "input.bin").write_bytes(raw)
        row = dict(name=label, argv=[str(tool)], tool_sha256=sha(tool.read_bytes()),
                   stdin_sha256=sha(raw), stdin_bytes=len(raw), started=False,
                   stdout_EOF=False, stderr_EOF=False, timed_out=False)
        report["processes"].append(row)
        save(out / "build.json", report)
        started, stdout, stderr = time.monotonic(), b"", b""
        try:
            child = subprocess.run([str(tool)], input=raw, capture_output=True, env={"PATH": ""}, timeout=120)
            stdout, stderr = child.stdout, child.stderr
            row.update(started=True, exit_code=child.returncode, stdout_EOF=True, stderr_EOF=True)
        except subprocess.TimeoutExpired as error:
            stdout, stderr = error.stdout or b"", error.stderr or b""
            row.update(started=True, timed_out=True)
            raise
        finally:
            (dest / "stdout.bin").write_bytes(stdout)
            (dest / "stderr.bin").write_bytes(stderr)
            row.update(elapsed_seconds=time.monotonic() - started,
                       stdout_bytes=len(stdout), stdout_sha256=sha(stdout),
                       stderr_bytes=len(stderr), stderr_sha256=sha(stderr))
            save(out / "build.json", report)
        need(row["exit_code"] == 0 and not stderr and stdout.startswith(b"\x7fELF"),
             "successful actual native ELF production " + label)
        product = dest / ("tool" if executable else "object.o")
        product.write_bytes(stdout)
        if executable:
            product.chmod(0o700)
        return product, stdout
    def request(obj):
        return b"HIASTKL1" + struct.pack("<3Q", 1, 2, 0) + b"f0" + struct.pack("<Q", len(obj)) + obj
    try:
        bind(Path(__file__))
        bind(_IMAGE16_DERIVATION_PATH, _IMAGE16_DERIVATION_SHA)
        bind(_IMAGE16_SOURCE_PATH, _IMAGE16_SOURCE_SHA)
        if _IMAGE16_LOCK_PATH is not None:
            bind(_IMAGE16_LOCK_PATH, _IMAGE16_LOCK_SHA)
        head = subprocess.check_output(["git", "-C", str(up), "rev-parse", "HEAD"], text=True).strip()
        need(head == UPSTREAM, "fixed upstream commit")
        contract = json.loads(bind(up / "docs/HIA_SELFHOST_CORE_SUPPORT.json", PINS["contract"]))
        official = contract["source_identity"]["files"]
        compiler, old_linker = base / "native/stack-module-compiler", base / "native/stack-linker-linker"
        bind(compiler, PINS["compiler"])
        bind(old_linker, PINS["tool_linker"])
        authoring = bind(base / "sources/linker-linker/authoring.txt", PINS["authoring"]).decode()
        old_hia = bind(base / "sources/linker-linker/source.hepta", PINS["base_source"])
        entropy = bind(ROOT / "tools/current_runtime/entropy_linker/source/linker.hepta", PINS["entropy_source"])
        path = ROOT / "tools/stack_budget/startup.py"
        startup_raw = bind(path, PINS["startup"])
        spec = importlib.util.spec_from_file_location("input32_fixed_startup", path)
        startup = importlib.util.module_from_spec(spec)
        exec(compile(startup_raw, str(path), "exec"), startup.__dict__)
        for rel, digest in official.items():
            if rel.startswith(("hepta/", "tools/")) and rel.endswith(".py"):
                bind(up / rel, digest)
        sys.path.insert(0, str(up))
        from tools import generate_hia_native_filter as filter_generator
        from tools.generate_hia_selfhost import compact_authoring_cfg, total_scalar_functions
        from tools.generate_hia_elf_linker import LinkerBuilder
        from hepta.hia_agent_assembly import render_assembly, assemble_program
        def render(source):
            nodes = ast.parse(source).body
            names = {n.name: "f" + str(i) for i, n in enumerate(nodes)}
            sigs = {n.name: ([x.annotation.id for x in n.args.args], n.returns.id) for n in nodes}
            total, functions = total_scalar_functions(nodes), []
            for n in nodes:
                builder = LinkerBuilder(n, names, sigs, total)
                builder.statements(n.body)
                functions.append(dict(name=names[n.name], params=[builder.param(v) for v in builder.params],
                                      returns=[builder.returns], effects=["read", "write", "trap"],
                                      entry="b0", blocks=builder.blocks))
            doc = compact_authoring_cfg(dict(schema="hepta.hia.program.v8", module="stack_budget_linker", functions=functions))
            raw = render_assembly(doc).encode()
            need(assemble_program(raw).as_dict() == doc, "complete HIA authoring round trip")
            return raw
        need(render(authoring) == old_hia, "entire original source reproduced")
        old_prefix, _, _, _ = startup.filter_prefix(filter_generator, STACK_BYTES, 16 << 20, 8 << 20)
        need(old_prefix == bind(base / "sources/linker-linker/startup-prefix.bin"), "entire original filter prefix")
        prefix, hole, layout, prefix_authoring = startup.filter_prefix(filter_generator, STACK_BYTES, WORK_BYTES, INPUT_BYTES)
        header = ["def headers(o:mutbuf, w:mutbuf) -> u64:"]
        for at in range(0, len(prefix), 8):
            block = prefix[at:at + 8]
            header.append(f"    write(o, {at}, {int.from_bytes(block, 'little')}, {len(block)})")
        header += ["    put(o, 96, get(w, 64))", "    put(o, 104, get(w, 64))",
                   f"    write(o, {hole}, get(w, 88) - {hole + 4}, 4)", "    return 0"]
        node = next(n for n in ast.parse(authoring).body if n.name == "headers")
        old_header, new_header = ast.get_source_segment(authoring, node), "\n".join(header)
        need(authoring.count(old_header) == 1, "unique original headers")
        changed = authoring.replace(old_header, new_header, 1)
        need(changed.replace(new_header, old_header, 1) == authoring, "whole bootstrap authoring inverse")
        before = {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(authoring).body}
        after = {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(changed).body}
        need(before.keys() == after.keys() and [n for n in before if before[n] != after[n]] == ["headers"],
             "only bootstrap headers change")
        boot = render(changed)
        first, rest = boot.split(b"\n", 1)
        boot = first + b"\nexports(f0)\n" + rest
        wide_entropy, source_admission = _IMAGE16_SOURCE.transform(entropy)
        save(out / "source-admission.json", source_admission)
        (out / "bootstrap-authoring.txt").write_text(changed)
        (out / "bootstrap.hepta").write_bytes(boot)
        (out / "bootstrap-prefix.bin").write_bytes(prefix)
        (out / "bootstrap-startup-authoring.txt").write_text(prefix_authoring)
        (out / "linker.hepta").write_bytes(wide_entropy)
        report.update(complete_bootstrap_authoring_inverse=True, bootstrap_changed_functions=["headers"],
                      complete_entropy_source_inverse=True, entropy_changes=source_admission["changes"],
                      entropy_source_sha256=sha(wide_entropy), bootstrap_source_sha256=sha(boot),
                      application_startup_unchanged=True, all_other_entropy_instructions_unchanged=True,
                      bootstrap_filter_layout=layout)
        _, obj = native("compile-bootstrap", compiler, boot)
        bridge, _ = native("link-bootstrap", old_linker, request(obj), True)
        _, obj = native("compile-entropy", compiler, wide_entropy)
        _, executable = native("link-entropy", bridge, request(obj), True)
        need(PINS["expected_native"] is None or (sha(executable) == PINS["expected_native"]
             and len(executable) == _IMAGE16_EXPECTED_BYTES), "declared independent image16 linker identity")
        product = out / "generator-session-linker-image16"
        product.write_bytes(executable)
        product.chmod(0o700)
        for path, row in list(inputs.items()):
            bind(Path(path), row["sha256"])
        report.update(status=_IMAGE16_SUCCESS_STATUS, native_sha256=sha(executable),
                      native_bytes=len(executable), all_inputs_unchanged=True,
                      candidate_executed=False, upstream_commit=UPSTREAM,
                      native_identity_locked=_IMAGE16_EXPECTED_SHA is not None,
                      native_lock=_IMAGE16_LOCK_RECORD, build_derivation=_IMAGE16_PROOF)
    except BaseException:
        report["error"] = traceback.format_exc()
        save(out / "build.json", report)
        raise
    save(out / "build.json", report)
    print(json.dumps({k: report[k] for k in ("status", "native_sha256", "native_bytes", "entropy_source_sha256", "input_bytes")}))

if __name__ == "__main__":
    main()
