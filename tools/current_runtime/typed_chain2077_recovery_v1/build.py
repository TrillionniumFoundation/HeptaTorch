#!/usr/bin/env python3
"""Recover exact2077 using unchanged upstream constructors and a fresh cold build."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
COMMIT = "89917308c0df1b0de215e500de9d4cfbadfd5d58"
PROFILE = "typed_chain2077_add_layout_v1"
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTION = re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'"function"\s*:\s*"(\w+)"')
PINS = {
    "parent2019": (6327497, "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6", 2019),
    "original1572": (5143093, "50a3589caf4fac22f33144dd6fa6f7f1f62ed78c78aeae7bf6d03250fb2da102", 1572),
    "autograd2037": (6387054, "9c6e8f14272484bba69dbb8c4a3b414d387399892e7081b5b165f0bef26bef7d", 2037),
    "transpose2026": (6350899, "1c397db2248bdaa0ad0520dd4081dae5dd6e687f53581610553e4eac01aaab11", 2026),
    "combined2044": (6410456, "2280f308744eca43f5901f0143dbdd088b1c30b016bd49705a7fbdb2c5a1cf08", 2044),
    "version2044": (6412437, "c068b18d6ac8c921d5b596874ce5d4e85b27cee13084cb6b2655931f76e6ba26", 2044),
    "bool2044": (6413558, "7658d895045f6e1ea2b57c6814a1defffacb865be81cb7f939bc58c187ee069a", 2044),
    "chain2073": (6508671, "1f25e2e588c9d136295ef92b8051f201d18e145d171c9d0596e6c45286fdd00c", 2073),
    "gradient2075v1": (6515068, "abb998b392c60fa8b9207a040ce479dc0e2576e833657c2ba22002c0e44ab236", 2075),
    "gradient2075v2": (6515895, "fc6fbb572ec66b837271e9db32a145eb4b8a0d01a8c3f3f5003257eec2b1b3ba", 2075),
    "add2077": (6533180, "faa0fb25d0625c6fd839c2a434516bc1d6817e942b6d0a8a3e6eb138340d98c8", 2077),
}
TOOLS = {
    "compiler": "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",
    "linker": "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417",
}
ELF = dict(bytes=7999488, sha256="93f4d05212de0845c09437a7fbc7babfe8405677c80189af24b4d8e28e220e56")
CHANGED = {"command", "tensor_row_release", "private_tensor", "gradient_shape_matches",
           "scalar_previous_dtype_audit", "rankn_descriptor_valid", "u1542_rankn_adview_base_valid",
           "u1542_rankn_adview_descriptor_valid", "u1542_rankn_adview_public_state_valid"}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())


def identity(path):
    path = Path(path)
    sha256 = hashlib.sha256()
    git_blob = hashlib.sha1()
    total = 0
    stable = lambda stat: (stat.st_dev, stat.st_ino, stat.st_size,
                           stat.st_mtime_ns, stat.st_ctime_ns)
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        git_blob.update(b"blob " + str(before.st_size).encode() + b"\0")
        while True:
            block = stream.read(1024 * 1024)
            if not block:
                break
            total += len(block)
            sha256.update(block)
            git_blob.update(block)
        after = os.fstat(stream.fileno())
        need(total == before.st_size and stable(before) == stable(after)
             and stable(after) == stable(path.stat()),
             "complete file unchanged during identity read: " + str(path))
    return dict(bytes=total, sha256=sha256.hexdigest(),
                git_blob_sha1=git_blob.hexdigest())


def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    need(path.read_bytes() == raw, "whole exclusive output readback")


def dump(path, value):
    write(path, (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode())


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    bodies = {match[1].decode(): match[0] for match in matches}
    need(len(matches) == len(bodies) and raw == HEADER + b"".join(bodies.values()), "whole unique source")
    return bodies


def check(path, role):
    raw = Path(path).read_bytes()
    size, sha, count = PINS[role]
    need(len(raw) == size and hashlib.sha256(raw).hexdigest() == sha
         and len(functions(raw)) == count, "exact source endpoint: " + role)
    return raw


def compare_sources(parent, candidate):
    old, new = functions(parent), functions(candidate)
    changed = [name for name in old if old[name] != new[name]]
    added = [name for name in new if name not in old]
    unchanged = [name for name in old if old[name] == new[name]]
    need(set(changed) == CHANGED and len(added) == 58 and len(unchanged) == 2010, "complete2019 delta census")
    need([name for name in new if name in old] == list(old), "original2019 order retained")
    need(HEADER + b"".join(old[n] if n in CHANGED else new[n] for n in old) == parent, "whole2019 inverse")
    headers = {}
    def abi(body):
        m = re.fullmatch(rb"fn (\w+)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\((\w+)\)", body.splitlines()[0])
        need(m is not None, "complete function declaration")
        return m[1], tuple(x.split(b":")[1] for x in m[2].split(b",") if x), m[3], m[4]
    for name in old:
        need(abi(old[name]) == abi(new[name]), "callable ABI preserved: " + name)
        if old[name].splitlines()[0] != new[name].splitlines()[0]:
            headers[name] = dict(before=old[name].splitlines()[0].decode(), after=new[name].splitlines()[0].decode())
    external = lambda b: sorted({m[1].decode() for body in b.values() for m in CALL.finditer(body)} - set(b))
    need(external(old) == external(new), "no new external runtime dependency")
    return dict(parent=pin(parent), candidate=pin(candidate), functions=2077, parent_functions=2019,
        changed_parent_functions=changed, added_functions=added, unchanged_parent_functions=2010,
        all_parent_callable_abis_preserved=True, renamed_parameters_or_entry_blocks=headers,
        external_bindings=external(new), complete_parent_inverse=True,
        changed_body_pins={n: dict(before=pin(old[n]), after=pin(new[n])) for n in changed},
        added_body_pins={n: pin(new[n]) for n in added},
        unchanged_body_pins={n: pin(old[n]) for n in unchanged})


def caller_repair(parent_path, output):
    parent = check(parent_path, "combined2044")
    package = ROOT / "tools/current_runtime/typed_autograd217_version_layout_v1"
    review = json.loads((package / "source-review.json").read_bytes())
    old, new = review["old_caller"]["text"].encode(), (package / "backward.hepta").read_bytes()
    need(pin(parent) == review["parent_source"], "upstream caller repair parent")
    for raw, name in ((old, "old_caller"), (new, "new_caller")):
        need(pin(raw) == {k: review[name][k] for k in ("bytes", "sha256", "git_blob_sha1")}
             and raw == review[name]["text"].encode(), "complete upstream caller")
    edit = review["whole_edit"]
    need(old.count(edit["before"].encode()) == 1
         and old.replace(edit["before"].encode(), edit["after"].encode(), 1) == new, "exact upstream whole edit")
    need(parent.count(old) == 1, "one complete original caller")
    candidate = parent.replace(old, new, 1)
    need(candidate.count(new) == 1 and candidate.replace(new, old, 1) == parent, "caller repair whole inverse")
    a, b = functions(parent), functions(candidate)
    need(list(a) == list(b) and [n for n in a if a[n] != b[n]] == ["typed_autograd217_backward"],
         "all2043 other bodies unchanged")
    write(output / "aggregate.hepta", candidate)
    check(output / "aggregate.hepta", "version2044")
    dump(output / "source-report.json", dict(status="PASS_EXACT_UPSTREAM_CALLER_REPAIR_ONLY",
         parent=pin(parent), candidate=pin(candidate), complete_parent_inverse=True,
         changed_functions=["typed_autograd217_backward"], unchanged_functions=2043, native_executed=False))
    return output / "aggregate.hepta"



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent", "original1572", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    for name in ("compiler", "linker"):
        parser.add_argument("--" + name, type=Path)
    parser.add_argument("--node", type=Path, default=shutil.which("node"))
    parser.add_argument("--source-only", action="store_true")
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
         "use Python -I -S -B without -O")
    need(args.node is not None, "Node required for original source constructors")
    node = args.node.resolve(strict=True)
    if not args.source_only:
        need(args.compiler is not None and args.linker is not None, "fixed compiler and linker required")
        for name, sha in TOOLS.items():
            need(identity(getattr(args, name))["sha256"] == sha, "fixed native tool: " + name)
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    started, inputs = time.monotonic(), {}
    report = dict(schema="heptatorch.typed-chain2077.recovery.v1", status="RUNNING",
                  recovered_commit=COMMIT, historical_ci_run=49476072020, source_constructors_modified=False,
                  historical_qualification_transferred=False, native_toolchain_rebuilt=False,
                  native_application_executed=False, runtime_qualified=False, torch_executed=False,
                  default_runtime_changed=False, full_pytorch_rewrite_complete=False, stages=[])
    try:
        lock_path = HERE / "upstream-source-lock.json"
        lock = json.loads(lock_path.read_bytes())
        need(lock["schema"] == "heptatorch.typed-chain2077.recovered-source.v1"
             and lock["commit"] == COMMIT and lock["qualification_transferred"] is False, "exact source recovery lock")
        for row in lock["files"]:
            path = ROOT / row["path"]
            inputs[str(path)] = identity(path)
            need(inputs[str(path)] == {k: row[k] for k in ("bytes", "sha256", "git_blob_sha1")},
                 "complete upstream file: " + row["path"])
        base, historical = args.parent.resolve(strict=True), args.original1572.resolve(strict=True)
        parent = check(base, "parent2019")
        check(historical, "original1572")
        for path in (base, historical, node, lock_path, Path(__file__).resolve()):
            inputs[str(path)] = identity(path)
        if not args.source_only:
            for path in (args.compiler.resolve(strict=True), args.linker.resolve(strict=True)):
                inputs[str(path)] = identity(path)

        def run(label, command, timeout=120):
            folder = output / "processes" / label
            folder.mkdir(parents=True, exist_ok=False)
            start = time.monotonic()
            with (folder / "stdout.bin").open("xb") as stdout, (folder / "stderr.bin").open("xb") as stderr:
                result = subprocess.run(list(map(str, command)), cwd=ROOT, stdin=subprocess.DEVNULL,
                                        stdout=stdout, stderr=stderr, timeout=timeout)
            row = dict(label=label, argv=list(map(str, command)), exit_code=result.returncode,
                       elapsed_seconds=time.monotonic() - start,
                       stdout=identity(folder / "stdout.bin"), stderr=identity(folder / "stderr.bin"))
            dump(folder / "process.json", row)
            report["stages"].append(row)
            need(result.returncode == 0, "stage failed: " + label + "; see " + str(folder))
            print(json.dumps(dict(stage=label, exit_code=0), sort_keys=True), flush=True)

        py = [sys.executable, "-I", "-S", "-B"]
        runtime = ROOT / "tools/current_runtime"
        stage = output / "autograd2037"
        stage.mkdir()
        write(stage / "generate217.py", (runtime / "typed_autograd217_v1/generate217.py").read_bytes())
        write(stage / "parent2019.hepta", parent)
        run("autograd2037", [*py, stage / "generate217.py"])
        auto = stage / "candidate217.hepta"
        check(auto, "autograd2037")
        trans = output / "transpose2026"
        run("transpose2026", [*py, runtime / "transpose_copy168_common2019_v1/compose.py",
            "--parent", base, "--original1572", historical, "--output", trans])
        check(trans / "aggregate.hepta", "transpose2026")
        combined = output / "combined2044"
        run("combined2044", [*py, runtime / "combined_transpose_autograd2044_v1/compose.py",
            "--base", base, "--autograd", auto, "--transpose", trans / "aggregate.hepta", "--output", combined])
        check(combined / "aggregate.hepta", "combined2044")
        repaired = caller_repair(combined / "aggregate.hepta", output / "version2044")
        boolean = output / "bool2044"
        boolean.mkdir()
        run("bool2044", [*py, runtime / "transpose_copy168_bool2044_v1/compose.py",
            "--parent", repaired, "--output", boolean / "aggregate.hepta",
            "--report", boolean / "source-report.json"])
        current = boolean / "aggregate.hepta"
        check(current, "bool2044")
        chain = runtime / "typed_view_chain218_v1"
        for name, script in (("chain2073", chain / "compose.js"),
                             ("gradient2075v1", chain / "gradient_state2075_v1/compose.js"),
                             ("gradient2075v2", chain / "gradient_state2075_v2/compose.js"),
                             ("add2077", chain / "add_layout2077_v1/compose.js")):
            destination = output / name
            run(name, [node, script, current, destination])
            current = destination / "aggregate.hepta"
            check(current, name)
        candidate = check(current, "add2077")
        delta = compare_sources(parent, candidate)
        dump(output / "complete2019-delta.json", delta)
        report.update(source=pin(candidate), parent=pin(parent), functions=2077, source_path=str(current),
                      source_delta=identity(output / "complete2019-delta.json"),
                      changed_parent_functions=delta["changed_parent_functions"], added_functions=delta["added_functions"],
                      unchanged_parent_functions=2010, complete_parent_inverse=True,
                      reconstructed_source_stages={k: dict(bytes=v[0], sha256=v[1], functions=v[2]) for k, v in PINS.items()})
        partition = runtime / "integrated_is_set_to1317_v1"
        for path in (partition / "partition_portable.py", partition / "build_portable.py",
                     partition / "rng03.hepta", partition / "owners.hepta",
                     runtime / "linker_input32_v1/portable.py", ROOT / "tools/stack_budget/inspect_stack.py"):
            inputs[str(path)] = identity(path)
        run("partition", [*py, partition / "partition_portable.py", "--runtime", current,
            "--rng", partition / "rng03.hepta", "--owners", partition / "owners.hepta",
            "--name", PROFILE, "--prefix", PROFILE, "--output", output / "partition"])
        parsed = json.loads((output / "partition/partition.json").read_bytes())
        manifest = json.loads((output / "partition/manifest.json").read_bytes())
        need(parsed["functions"] == 2077 and parsed["blocks"] == 22721
             and parsed["instructions"] == 89254 and len(manifest["units"]) == 38, "complete formal parser/38-unit partition")
        report.update(status="PASS_EXACT_SOURCE2077_AND_FORMAL_PARTITION", formal_parser_executed=True,
                      blocks=parsed["blocks"], instructions=parsed["instructions"], units=38,
                      partition_report=identity(output / "partition/partition.json"))
        if not args.source_only:
            run("cold-native", [*py, runtime / "linker_input32_v1/portable.py",
                "--manifest", output / "partition/manifest.json", "--source-root", output / "partition",
                "--compiler", args.compiler.resolve(), "--linker", args.linker.resolve(),
                "--output", output / "native"], timeout=1800)
            build = json.loads((output / "native/build.json").read_bytes())
            native = identity(output / "native/heptatorch")
            need(build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["functions"] == 2077
                 and build["source_sha256"] == PINS["add2077"][1] and build["units_planned"] == 38
                 and build["objects_reused"] is False and build["all_inputs_unchanged"] is True, "complete fresh2077 build")
            need({k: native[k] for k in ELF} == ELF, "fresh source/tools reproduce exact historical ELF bytes")
            report.update(status="PASS_EXACT_SOURCE2077_AND_FRESH_NATIVE_BUILD_ONLY", native=native,
                          native_path=str(output / "native/heptatorch"), native_build_report=identity(output / "native/build.json"),
                          fresh_compile_link_processes=39, objects_reused=False,
                          historical_elf_bytes_reproduced=True, native_application_built=True)
        need(inputs == {path: identity(path) for path in inputs}, "whole source/tool inputs unchanged")
        report.update(inputs=inputs, all_inputs_unchanged=True, elapsed_seconds=time.monotonic() - started)
        dump(output / "report.json", report)
        print(json.dumps({k: report[k] for k in ("status", "source", "functions", "units",
            "unchanged_parent_functions", "runtime_qualified", "historical_qualification_transferred")}, sort_keys=True))
    except BaseException as exc:
        report.update(status="FAIL_TYPED_CHAIN2077_RECOVERY", exception_type=type(exc).__name__,
                      message=str(exc), traceback=traceback.format_exc(), partial_outputs_preserved=True,
                      elapsed_seconds=time.monotonic() - started)
        dump(output / "failure.json", report)
        raise


if __name__ == "__main__":
    main()

