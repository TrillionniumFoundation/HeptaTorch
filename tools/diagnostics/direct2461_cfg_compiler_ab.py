#!/usr/bin/env python3
"""Replay the exact rejected compiler unit and isolated unreachable-block corrections."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import struct
import subprocess
import sys
import tarfile
import time
import traceback
import types
import zipfile

HERE = Path(__file__).resolve().parent
READER = HERE / "direct2461_compile49730913966.py"
READER_ID = dict(bytes=22219, sha256="f3c522cfe8cc0c8a7ce8d53489ab99d9b75daf8676f46c16eebbfd55aae2460f")
COMPILER_ID = dict(bytes=729088, sha256="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f")
UNIT_ID = dict(bytes=174343, sha256="f8b4484bed332568190d2cfc409a31173975ce7a02672b1b3317741b558b1f32")
RUNTIME_ID = dict(bytes=7613085, sha256="78e70d3f0b61012d60907f804f0eb89edf9e35b926eebc6f83dd085bf947399f")
TARGETS = {
    "tdl60011_contains": (
        dict(bytes=1740, sha256="780df0bbad49c548b4da72b34ee05ffbef383125c783ab4baca024d4310f7fef"),
        b'block zero()\n  dl40:u64 = const() {"value":0}\n  ret(dl40)\n'),
    "tdl60011_descriptor_valid": (
        dict(bytes=514, sha256="33b1632a176c51bd6fc9c90ebd195f9ee7c3853dbe8c13569a55f13fad13ca74"),
        b'block zero()\n  dl9:u64 = const() {"value":0}\n  ret(dl9)\n'),
}


def need(ok, message):
    if not ok:
        raise ValueError("exact2461 CFG compiler replay: " + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def dump(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")


def stable(path):
    info = path.lstat()
    need(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, "ordinary private unchanged input")
    return tuple(getattr(info, key) for key in
                 ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns", "st_mode", "st_nlink"))


def original_reader():
    raw = READER.read_bytes()
    need(identity(raw) == READER_ID, "whole original read-only artifact verifier")
    spec = importlib.util.spec_from_file_location("exact2461_original_complete_archive_reader", READER)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(READER), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(READER.read_bytes() == raw and module.__name__ != "__main__",
         "unchanged complete reader import does not invoke its entry")
    return module


def compiler_payload(archive, reader, original):
    """After the whole original verifier, read only the fixed compiler payload."""
    before = stable(archive)
    name = reader.ROOT + "toolchain/hepta-stack-budget/native/stack-module-compiler"
    need(original["exact_original_tools"][name] == COMPILER_ID,
         "original whole-manifest readback binds the exact executed compiler")
    with zipfile.ZipFile(archive) as zipped:
        manifest = json.loads(zipped.read("manifest.json"))
        index = {row["path"]: row for row in manifest["members"]}
        need(len(index) == len(manifest["members"]) == reader.TAR["members"],
             "entire original archive index remains fixed")
        chain, at = set(), name
        while True:
            need(at not in chain and at in index and index[at]["kind"] == "file",
                 "compiler hardlink resolves within the exact original archive")
            reader.safe(at)
            chain.add(at)
            row = index[at]
            need(dict(bytes=row["size"], sha256=row["sha256"]) == COMPILER_ID,
                 "every compiler hardlink has the same full fixed identity")
            if "hardlink_to" not in row:
                break
            at = row["hardlink_to"]
        payload = None
        seen = set()
        with zipped.open("native-evidence.tar") as packed:
            full = reader.DigestReader(packed)
            with tarfile.open(fileobj=full, mode="r|") as tar:
                for member in tar:
                    reader.safe(member.name)
                    need(member.name in index and member.name not in seen,
                         "all original members visited once on compiler-only readback")
                    seen.add(member.name)
                    if member.name == at:
                        need(member.isfile() and member.size == COMPILER_ID["bytes"],
                             "selected compiler is an ordinary exact-size original payload")
                        stream = tar.extractfile(member)
                        need(stream is not None, "complete compiler stream")
                        payload = stream.read(COMPILER_ID["bytes"] + 1)
                        need(identity(payload) == COMPILER_ID,
                             "every executable compiler byte equals the original fixed tool")
            while full.read(1 << 20):
                pass
            need(full.size == reader.TAR["bytes"]
                 and full.digest.hexdigest() == reader.TAR["sha256"]
                 and seen == set(index), "entire TAR checksum, padding, EOF and census reread")
    need(stable(archive) == before and payload is not None, "archive stable during compiler selection")
    return payload


def cfg(raw):
    text = raw.decode("utf-8")
    lines = text.splitlines()
    header = re.fullmatch(r"fn ([A-Za-z_][A-Za-z_0-9]*)\(.*\) -> \(.*\) effects\(.*\) entry\(([A-Za-z_][A-Za-z_0-9]*)\)", lines[0])
    need(header is not None, "complete original defined function header")
    entry, graph, order = header.group(2), {}, []
    current = None
    for line in lines[1:]:
        block = re.fullmatch(r"block ([A-Za-z_][A-Za-z_0-9]*)\(.*\)", line)
        if block:
            current = block.group(1)
            need(current not in graph, "unique original complete block")
            graph[current] = []
            order.append(current)
        elif line.startswith(("  jump ", "  branch ")):
            need(current is not None, "branch belongs to an actual block")
            targets = re.findall(r"([A-Za-z_][A-Za-z_0-9]*)\(", line)
            need(len(targets) == (1 if line.startswith("  jump ") else 2),
                 "all and only complete branch targets")
            graph[current].extend(targets)
    need(entry in graph and all(target in graph for edges in graph.values() for target in edges),
         "exact entry and every actual branch target exist")
    queue, reached = [entry], set()
    while queue:
        node = queue.pop()
        if node not in reached:
            reached.add(node)
            queue.extend(graph[node])
    return dict(entry=entry, blocks=len(order), reachable_blocks=len(reached),
                unreachable=[name for name in order if name not in reached])


def compile_one(compiler, raw, label, output):
    path = output / (label + ".hepta")
    path.write_bytes(raw)
    before = stable(compiler)
    started = time.monotonic()
    record = dict(name=label, compiler=COMPILER_ID, input=identity(raw),
                  timeout_seconds=120, environment={"PATH": ""}, started=False,
                  stdout_EOF=False, stderr_EOF=False, runtime_application_executed=False)
    try:
        record["started"] = True
        result = subprocess.run([str(compiler)], input=raw, capture_output=True,
                                cwd=output, env={"PATH": ""}, timeout=120)
        stdout, stderr = result.stdout, result.stderr
        record.update(exit_code=result.returncode, timed_out=False,
                      stdout_EOF=True, stderr_EOF=True)
    except subprocess.TimeoutExpired as error:
        stdout, stderr = error.stdout or b"", error.stderr or b""
        record.update(exit_code=None, timed_out=True)
    record.update(elapsed_seconds=time.monotonic() - started,
                  stdout=identity(stdout), stderr=identity(stderr))
    (output / (label + ".o")).write_bytes(stdout)
    (output / (label + ".stderr")).write_bytes(stderr)
    dump(output / (label + ".receipt.json"), record)
    need(stable(compiler) == before and identity(compiler.read_bytes()) == COMPILER_ID
         and path.read_bytes() == raw, "whole compiler and actual submitted source remain unchanged")
    print(json.dumps(dict(record="exact-original-compiler-CFG-variant", **record),
                     sort_keys=True, allow_nan=False), flush=True)
    need(not record["timed_out"] and record["stdout_EOF"] and record["stderr_EOF"],
         "actual original 120-second compiler process ended with both complete streams")
    return record, stdout, stderr


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("zip", "metadata", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized isolated Python -I -S -B")
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists(), "fresh absolute independent experiment directory")
    output.mkdir()
    original_argv = list(sys.argv)
    own_before = Path(__file__).read_bytes()
    zip_before = stable(args.zip)
    report = dict(schema="heptatorch.direct2461.exact-compiler-CFG-AB.v1", status="RUNNING",
                  original_run=49730913966, original_job=153197656719, original_artifact=16969967216,
                  original_failure_preserved=True, original_failure_reclassified_as_build_pass=False,
                  native_application_executed=False, Torch_executed=False, whole_image_built=False,
                  runtime_qualified=False, compiler_invoked=False, variants=[])
    try:
        reader = original_reader()
        original_output = output / "original-readback"
        try:
            sys.argv = [original_argv[0], "--zip", str(args.zip), "--metadata", str(args.metadata),
                        "--output", str(original_output)]
            reader.main()
        finally:
            sys.argv = original_argv
        original = json.loads((original_output / "diagnostic.json").read_bytes())
        need(original["status"] == "PASS_READ_ONLY_EXACT2461_COMPILER_FAILURE_DIAGNOSTIC"
             and original["all_original_archive_bytes_verified"]
             and original["actual_source"] == RUNTIME_ID
             and original["actual_runtime_functions"] == 2461
             and original["original_failed_compiler_receipt"]["exit_code"] == 2
             and not original["original_complete_compiler_stderr"]["bytes"]
             and not original["original_complete_compiler_stdout"]["bytes"],
             "entire original observed failed compilation and readback retained")
        report["original_complete_readback"] = identity((original_output / "diagnostic.json").read_bytes())
        selected = original_output / "selected"
        unit = (selected / (reader.NATIVE + reader.UNIT + ".hepta")).read_bytes()
        runtime = (selected / (reader.NATIVE + "runtime.hepta")).read_bytes()
        need(identity(unit) == UNIT_ID and identity(runtime) == RUNTIME_ID,
             "complete exact original unit and aggregate, without regeneration")
        parser_path = selected / "workspace/tools/current_runtime/linker_input32_v1/portable.py"
        parser_raw = parser_path.read_bytes()
        need(identity(parser_raw) == original["complete_original_portable_source_parser"],
             "complete original strict import/export/function parser")
        source_parser = types.ModuleType("exact_original_complete_portable_parser_for_CFG_AB")
        source_parser.__file__ = str(parser_path)
        exec(compile(parser_raw, str(parser_path), "exec", dont_inherit=True, optimize=0), source_parser.__dict__)
        original_parsed = source_parser.parse_source(unit, unit=True)
        functions = original_parsed["definitions"]
        entire = source_parser.parse_source(runtime)["definitions"]
        need(len(functions) == 59 and len(entire) == 2461
             and all(entire[name] == body for name, body in functions.items()),
             "all59 actual unit bodies are unchanged members of the original2461 source")
        original_cfg = {name:cfg(body) for name, body in entire.items()}
        bad = {name:value["unreachable"] for name,value in original_cfg.items() if value["unreachable"]}
        need(bad == {name:["zero"] for name in TARGETS},
             "exactly two unreachable blocks across the entire original2461 source")
        dump(output / "original2461-complete-CFG.json", original_cfg)
        report["all_original_functions_checked_for_reachability"] = len(original_cfg)
        report["original_unreachable_blocks"] = bad

        corrected, changes = {}, {}
        for name, (expected, dead) in TARGETS.items():
            before = functions[name]
            need(identity(before) == expected and before.endswith(dead + b"end\n")
                 and before.count(dead) == 1 and cfg(before)["unreachable"] == ["zero"],
                 "whole exact original function and its sole unreachable terminal block")
            after = before[:-len(dead + b"end\n")] + b"end\n"
            need(after[:-4] + dead + b"end\n" == before
                 and not cfg(after)["unreachable"]
                 and cfg(after)["reachable_blocks"] == cfg(before)["reachable_blocks"],
                 "full-function inverse restores the removed dead block; every reachable byte retained")
            corrected[name] = after
            changes[name] = dict(original=identity(before), current=identity(after),
                                 removed_block_utf8=dead.decode(), removed_block=identity(dead),
                                 complete_original_utf8=before.decode(), complete_current_utf8=after.decode(),
                                 complete_inverse=True, all_reachable_instructions_unchanged=True)
        dump(output / "exact-two-dead-block-source-inverses.json", changes)
        variants = [
            ("original", []),
            ("remove-contains-only", ["tdl60011_contains"]),
            ("remove-descriptor-only", ["tdl60011_descriptor_valid"]),
            ("remove-both", list(TARGETS)),
            ("remove-both-repeat", list(TARGETS)),
        ]
        compiler_raw = compiler_payload(args.zip, reader, original)
        compiler = output / "exact-original-stack-module-compiler"
        compiler.write_bytes(compiler_raw)
        compiler.chmod(0o500)
        report["compiler_invoked"] = True
        previous_success = None
        for label, names in variants:
            candidate = unit
            for name in names:
                need(candidate.count(functions[name]) == 1, "one exact original entire function in this unit")
                candidate = candidate.replace(functions[name], corrected[name], 1)
            restored = candidate
            for name in reversed(names):
                need(restored.count(corrected[name]) == 1, "one entire corrected function to invert")
                restored = restored.replace(corrected[name], functions[name], 1)
            need(restored == unit, "complete174343-byte original unit restored for every variant")
            parsed = source_parser.parse_source(candidate, unit=True)
            need(all(parsed[key] == original_parsed[key] for key in
                     ("imports", "signatures", "exports", "calls", "functions"))
                 and list(parsed["definitions"]) == list(functions)
                 and all(body == (corrected[name] if name in names else functions[name])
                         for name, body in parsed["definitions"].items()),
                 "every original whole function, import/export and call ABI preserved")
            remaining = {name:cfg(body)["unreachable"] for name,body in parsed["definitions"].items()
                         if cfg(body)["unreachable"]}
            need(remaining == {name:["zero"] for name in TARGETS if name not in names},
                 "each negative variant preserves exactly its own original unreachable block")
            record, stdout, stderr = compile_one(compiler, candidate, label, output)
            record["removed_blocks"] = names
            record["remaining_unreachable_blocks"] = remaining
            report["variants"].append(record)
            if remaining:
                need(record["exit_code"] == 2 and not stdout and not stderr,
                     "original rejection and each independently retained invalid block reproduce exact exit2")
            else:
                need(record["exit_code"] == 0 and not stderr and len(stdout) >= 64
                     and stdout[:6] == b"\x7fELF\x02\x01"
                     and struct.unpack_from("<H", stdout, 18)[0] == 62,
                     "only both dead-block removals admit a real complete native x86-64 object")
                need(previous_success is None or stdout == previous_success,
                     "two fresh invocations produce identical entire corrected native objects")
                previous_success = stdout
        need(len(report["variants"]) == 5 and previous_success is not None,
             "whole original, both independent negative controls and two fresh corrected compilations")
        need(identity(READER.read_bytes()) == READER_ID
             and Path(__file__).read_bytes() == own_before
             and stable(args.zip) == zip_before and sys.argv == original_argv,
             "complete original reader, experiment source and artifact unchanged")
        report.update(status="PASS_EXACT2461_COMPILER_TWO_UNREACHABLE_BLOCK_AB",
                      compiler=COMPILER_ID, original_unit=UNIT_ID, original_runtime=RUNTIME_ID,
                      complete_original_archive_verified_twice=True,
                      only_two_unreachable_blocks_removed=True,
                      all_original_reachable_HIA_bytes_unchanged=True,
                      complete_unit_inverse_for_all_five_variants=True,
                      corrected_objects_byte_identical=True,
                      original_complete_runtime_built=False,
                      full2461_cold_and_numeric_qualification_still_required=True)
    except BaseException as error:
        report.update(status="FAIL_EXACT2461_COMPILER_CFG_AB",
                      exception_type=type(error).__name__, message=str(error),
                      traceback=traceback.format_exc())
        raise
    finally:
        dump(output / "report.json", report)
        print(json.dumps(report, sort_keys=True, allow_nan=False), flush=True)


if __name__ == "__main__":
    main()
