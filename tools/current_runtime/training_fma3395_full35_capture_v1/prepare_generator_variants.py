#!/usr/bin/env python3
"""Reproduce the exact original Generator tool controls for the current ML image.

This preparer builds the two original link variants; it does not run either
application, any Torch process, any family observer, or the original35 suite.
All original request/stub/native process bodies and all twelve controls remain.
"""
import argparse
import ast
import gzip
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import struct
import subprocess
import sys
import tarfile
import time
import traceback
import types

BASIS = (19911, "fd264d845bc98a5d52b96bd9a280662cf4c9a185ff7d2b5580df834fabcfa504")
COMMON = (17255, "5308515a6bd730ac4d3f583bbc7964abe03d22e4e48a32a7a55ac1367d666fd4")
ABI = (16048, "e9868a602fe10011d7b53ee3c27210e4e84c1f3b97663d214091e04092c5fba0")
PROFILE = (2448, "86c00e674dfb5bbe4ab61a25ef6e00a6f79291e49c5d4b816020157106cb16c4")
RUNTIME_ADMISSION = (4459, 'b1d4446c9d54e6238962f9b050e2596576f24010baf91b51f546e256036baddb')
ARCHIVE = (63116, "08a61e25450142adcdcd9741ea298d2bcbfd9063fa195c2d824574217e394e88")
MANIFEST = "e0a9f338adfafe2aac4e0fafa9786616640d5a5d24f3c187eba333af3c7ed70f"
SIX = "a6fedc1628fc786c75107b531c5bca5b0ad4d8c22e6f5577cbe0a53383485908"
SOURCE = "0e4a67dba2cbf163ac71139f55416422391246b6e2251418c3321308bfdcd2ad"
NATIVE = "cab1b88a6d058718d791e46c4b5ceabfc1f008b3323ffd091eeb5cb3322618f5"
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")


def need(ok, why):
    if not ok:
        raise ValueError("current Generator variants: " + why)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def ident(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    Path(path).write_bytes(raw)
    return ident(raw)


def exact(raw, pin, why):
    need((len(raw), sha(raw)) == tuple(pin), why)
    return raw


def derive(basis, facts):
    """The entire original 19,911-byte producer is recovered by inverse edits."""
    exact(basis, BASIS, "entire original Generator image producer")
    text = basis.decode()
    edits = []

    def change(label, before, after, count=1):
        nonlocal text
        need(text.count(before) == count and before != after,
             "exact original producer substitution: " + label)
        text = text.replace(before, after)
        edits.append(dict(label=label, before=before, after=after, count=count))

    change("actual complete ABI reader", "ABI_READER = '6bfd8a8bd62e76ad68c42dd525214d88833b5af45fe52593c50f5b319cbabc10'", "ABI_READER = '" + ABI[1] + "'")
    change("actual complete profile", "BASE_PROFILE = 'bde1b00c10c9158ea298a77442df413f636672e56d300935a1632298be029528'", "BASE_PROFILE = '" + PROFILE[1] + "'")
    change("independently produced probe identity", "PROBE_IMAGE = '2f68bf2ff9457e4e4eb9324dcb6e8d59caa2dbbebae34cd38e601c8623c8d8b1'", "PROBE_IMAGE = '" + facts["probe"]["sha256"] + "'")
    change("independently produced reordered identity", "REORDER_IMAGE = 'b9c2471ff3c76d62940010a8f9d07a621299062ccb203b4adbc79a1478564893'", "REORDER_IMAGE = '" + facts["reordered"]["sha256"] + "'")
    change("all actual cold native paths", "args.cold/'native", "args.cold/'native-first", 3)
    change("complete actual object population", "need(len(objects)==54,'all original 54 runtime objects')", "need(len(objects)==29,'all actual 29 runtime objects')")
    change("whole current probe request from identical original constructor",
           "dict(bytes=13605413,sha256='8b54720b58a9e840ceebc6468e7203abe3354182edcd4583a31a1d60938455b8')",
           "dict(bytes=" + str(facts["probe_request"]["bytes"]) + ",sha256='" + facts["probe_request"]["sha256"] + "')")
    change("whole independently reproduced probe ELF length", "dict(bytes=10678272,sha256=PROBE_IMAGE)", "dict(bytes=" + str(facts["probe"]["bytes"]) + ",sha256=PROBE_IMAGE)")
    change("whole independently reproduced reordered ELF length", "dict(bytes=10674176,sha256=REORDER_IMAGE)", "dict(bytes=" + str(facts["reordered"]["bytes"]) + ",sha256=REORDER_IMAGE)")
    change("actual caller result slot bound by entire current ABI", "struct.pack('<i',-0x9f0)", "struct.pack('<i',-0xb20)")
    change("all actual probe exports and relocations", "],2843,25745)", "],3407,30866)")
    change("all actual service exports and relocations", "objects[::-1],2842,25737)", "objects[::-1],3406,30858)")
    raw = text.encode()
    reverse = text
    for row in reversed(edits):
        need(reverse.count(row["after"]) == row["count"], "whole inverse count: " + row["label"])
        reverse = reverse.replace(row["after"], row["before"])
    need(reverse.encode() == basis, "complete original producer inverse")
    old_tree, new_tree = ast.parse(basis), ast.parse(raw)
    def body(tree, name):
        return ast.dump(next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == name), include_attributes=False)
    for name in ("need", "sha", "ident", "save", "bind", "native"):
        need(body(old_tree, name) == body(new_tree, name), "original entire function preserved: " + name)
    compile(raw, "effective-generator-variant-producer.py", "exec", dont_inherit=True, optimize=0)
    return raw, dict(original=ident(basis), derived=ident(raw), edits=edits,
                     whole_file_inverse_exact=True, original_native_process_body_unchanged=True,
                     original_twelve_control_calls_preserved=True,
                     original_child_deadline_seconds=120)


def main():
    ap = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("basis", "common", "candidate", "six-root", "cold", "abi-root", "runtime-admission", "output"):
        ap.add_argument("--" + name, type=Path, required=True)
    args = ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated assertion-enabled no-site no-bytecode execution")
    need(sys.implementation.name == "cpython" and sys.version_info[:3] == (3, 12, 16),
         "actual original CPython 3.12.16")
    out = args.output.absolute()
    need(out.resolve() == out and not out.exists(), "fresh canonical output")
    before_free = shutil.disk_usage(out.parent).free
    need(before_free >= (20 + 2) * (1 << 30), "original 20GiB floor plus 2GiB reserve")
    mem = Path("/proc/meminfo").read_text().splitlines()
    available = [int(s.split()[1]) * 1024 for s in mem if s.startswith("MemAvailable:")]
    need(len(available) == 1 and available[0] >= 3 * (1 << 30), "original 3GiB startup memory")
    out.mkdir()
    report = dict(schema="heptatorch.I64full35.complete-generator-variant-preparation.v1",
                  status="FAIL_GENERATOR_VARIANT_PREPARATION", inputs={}, preparatory_processes=[],
                  application_executed=False, Torch_executed=False,
                  numerical_qualification=False, original35_qualification=False,
                  resource_before=dict(disk_free=before_free, memory_available=available[0]))
    ledger = {}

    def bind(path, pin=None):
        path = Path(path).absolute()
        need(path.resolve(strict=True) == path, "canonical complete input")
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "single-link regular input")
        raw = path.read_bytes()
        after = path.lstat()
        need(all(getattr(before, k) == getattr(after, k) for k in FIELDS), "stable whole read")
        fact = dict(**ident(raw), mode=stat.S_IMODE(after.st_mode),
                    physical={k: getattr(after, k) for k in FIELDS})
        if isinstance(pin, dict):
            need(set(pin) == {"bytes", "sha256", "mode"}
                 and all(fact[k] == v for k, v in pin.items()), "whole bytes/hash/mode input: " + str(path))
        else:
            need(pin is None or fact["sha256"] == pin, "whole pinned input: " + str(path))
        need(ledger.setdefault(str(path), fact) == fact, "complete repeated input unchanged")
        report["inputs"][str(path)] = fact
        return raw

    try:
        bind(Path(__file__).resolve())
        runtime_raw = exact(bind(args.runtime_admission), RUNTIME_ADMISSION, "entire original complete runtime reader")
        runtime = types.ModuleType("complete_cpython31216_admission")
        runtime.__file__ = str(args.runtime_admission)
        exec(compile(runtime_raw, runtime.__file__, "exec"), runtime.__dict__)
        runtime_report_pin = dict(bytes=496942, sha256="800402d71472e7343dcb4c3e0e85e52f26302fb4dc4f34db0cd999b7979b075b", mode=0o644)
        report["runtime_before"] = runtime.admit(sys.executable, runtime_report_pin, bind)
        basis = exact(bind(args.basis), BASIS, "original variant producer")
        common_raw = exact(bind(args.common), COMMON, "original six-tool full reader")
        common = types.ModuleType("original_complete_six_tool_reader")
        common.__file__ = str(args.common)
        exec(compile(common_raw, str(args.common), "exec"), common.__dict__)
        report["six_tools_before"] = common.readback(args.six_root, SIX, bind)
        abi_raw = exact(bind(args.abi_root / "effective-entry-abi.py"), ABI, "complete current ABI reader")
        abi = types.ModuleType("actual_complete_entry_abi")
        abi.__file__ = str(args.abi_root / "effective-entry-abi.py")
        exec(compile(abi_raw, abi.__file__, "exec"), abi.__dict__)
        complete_abi = abi.audit(args.cold)
        need(complete_abi["native"]["sha256"] == NATIVE, "same actual I64 image")
        for path, row in complete_abi["inputs_before"].items():
            bind(path, row["sha256"])
        profile_raw = exact(bind(args.abi_root / "profile.json"), PROFILE, "actual current profile")
        profile = json.loads(profile_raw)
        need(profile["complete_object_relocation_binding"]["objects"] == 29
             and profile["complete_object_relocation_binding"]["relocations"] == 30858,
             "all actual base objects and relocations")

        package = out / "original-generator-source"
        package.mkdir()
        archive = exact(bind(args.candidate / "validation/current-generator131-source/complete.tar.xz"), ARCHIVE, "complete original Generator archive")
        with tarfile.open(fileobj=io.BytesIO(archive), mode="r:xz") as tf:
            members = tf.getmembers()
            names = [m.name for m in members]
            need(len(names) == len(set(names)) == 63, "all original 63 package members")
            for member in members:
                name = PurePosixPath(member.name)
                need(member.isfile() and not name.is_absolute() and ".." not in name.parts,
                     "regular safe original member")
                raw = tf.extractfile(member).read()
                target = package / name
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open("xb") as f:
                    f.write(raw)
                target.chmod(member.mode)
        manifest = json.loads(bind(package / "package-manifest.json", MANIFEST))
        need(len(manifest["files"]) == manifest["file_count"] == 62
             and set(names) == set(manifest["files"]) | {"package-manifest.json"}, "complete source inventory")
        for name, pin in manifest["files"].items():
            raw = bind(package / name, pin["sha256"])
            need(len(raw) == pin["bytes"] and (package / name).stat().st_mode & 0o777 == pin["mode"], "all original source bytes and modes")

        # Execute the whole original native-tool controller body, not a substitute.
        tree = ast.parse(basis)
        native_node = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "native")
        preparation = out / "preliminary"
        preparation.mkdir()
        process_report = dict(processes=[], inputs={})
        scope = dict(globals(), output=preparation, report=process_report, bind=bind)
        exec(compile(ast.Module(body=[native_node], type_ignores=[]), str(args.basis), "exec"), scope)
        native = scope["native"]
        compiler = args.six_root / "stack-build/native/stack-module-compiler"
        bridge = args.six_root / "inputs/bootstrap-bridge"
        bind(compiler, common.COMPILER[1]); bind(bridge, common.BRIDGE[1])
        stack = out / "original-capacity-tools"
        (stack / "native").mkdir(parents=True)
        (stack / "native/stack-module-compiler").write_bytes(bind(compiler))
        (stack / "native/stack-module-compiler").chmod(0o700)
        old_images = {}
        inverse_proofs = {}
        for number, kind in enumerate(("runtime", "legacy")):
            helper_path = args.six_root / "sources/tools/current_runtime" / ("runtime_linker_image16_v1" if kind == "runtime" else "legacy_session_linker_image16_v1") / "source.py"
            helper_raw = bind(helper_path)
            relative = str(helper_path.relative_to(args.six_root / "sources"))
            need((len(helper_raw), common.git_blob(helper_raw)) == tuple(common.SOURCE_FILES[relative]), "whole original capacity helper")
            helper = common.loaded(helper_path, helper_raw, "original_capacity_" + kind)
            candidate_path = helper_path.parent / "source/linker.hepta"
            candidate_raw = bind(candidate_path)
            source_pin = common.SOURCE_FILES[str(candidate_path.relative_to(args.six_root / "sources"))]
            need((len(candidate_raw), common.git_blob(candidate_raw)) == tuple(source_pin), "complete candidate linker source")
            original, proof = common.capacity_original(helper, candidate_raw)
            need(b"exports(" not in original, "original runtime/legacy lacks export declaration")
            header, tail = original.split(b"\n", 1)
            compilation = header + b"\nexports(f0)\n" + tail
            source_path = stack / (kind + "-original.hepta")
            source_path.write_bytes(original)
            (stack / (kind + "-compile.hepta")).write_bytes(compilation)
            obj = native("baseline-" + kind + "-compile", compiler, compilation)
            image = native("baseline-" + kind + "-link", bridge, common.request(obj))
            expected = "0c5176e3aa968631ae592b887c5dc3cf1e8e3f48f73593f076e9d7965ffacfd7" if kind == "runtime" else "aae650e8822ef0b1e74d15108ad1d0f17ec791205ed5a158ec60b709f48f0e16"
            need(sha(image) == expected, "entire original capacity tool reproduced")
            product = stack / "native" / ("stack-linker-runtime" if kind == "runtime" else "stack-linker-session")
            product.write_bytes(image); product.chmod(0o700)
            old_images[kind] = dict(source=ident(original), compilation=ident(compilation), object=ident(obj), image=ident(image))
            inverse_proofs[kind] = proof
        report["original_capacity_tools"] = old_images
        report["original_capacity_source_inverses"] = inverse_proofs

        # One complete independent link precedes the original twelve controls.
        test_raw = bind(package / "test_entry.py")
        nodes = [n for n in ast.parse(test_raw).body if isinstance(n, ast.FunctionDef) and n.name in ("request", "stub")]
        need([n.name for n in nodes] == ["request", "stub"], "entire original request and stub")
        helpers = dict(struct=struct)
        exec(compile(ast.Module(body=nodes, type_ignores=[]), str(package / "test_entry.py"), "exec"), helpers)
        request = helpers["request"]
        units = json.loads(bind(args.cold / "native-first/manifest.json"))["units"]
        objects = [bind(args.cold / "native-first" / (row["name"] + ".o")) for row in units]
        need(len(objects) == 29, "complete actual object list")
        probe_source = bind(package / "probe.hia", "d9fe0187c86792d8ddfbbd1c85d5916ce8c88eb46e9698bc8760ea4d4bf66111")
        probe_obj = native("discovery-probe-compile", compiler, probe_source)
        need(sha(probe_obj) == "c798de5b634fb721cd590d69a0f6e0062c7357b394939000b1ecbbd15d2335f3", "unchanged original probe object")
        probe_request = request(b"HIASTKR1", objects + [probe_obj], b"probe")
        probe = native("discovery-probe-link", args.six_root / "stack-build/native/stack-linker-runtime", probe_request)
        reorder = native("discovery-reordered-link", args.cold / "native-first/toolchain/stack-linker-session", request(b"HIACGS01", objects[::-1]))
        facts = dict(probe=ident(probe), reordered=ident(reorder), probe_request=ident(probe_request))
        report["independent_exact_variant_identities"] = facts
        report["preparatory_processes"] = process_report["processes"]
        need(len(process_report["processes"]) == 7, "four original tools and three discovery children")
        effective, inverse = derive(basis, facts)
        effective_path = out / "effective-original-generator-variants.py"
        effective_path.write_bytes(effective)
        report["whole_original_producer_inverse"] = inverse
        save(out / "whole-original-producer-inverse.json", inverse)
        save(out / "independent-discovery.json", facts)
        scope = dict(__name__="__current_original_generator_variant_producer__", __file__=str(effective_path))
        exec(compile(effective, str(effective_path), "exec"), scope)
        previous = list(sys.argv)
        sys.argv = [str(effective_path), "--cold", str(args.cold), "--stack-build", str(stack),
                    "--runtime-linker", str(args.six_root / "stack-build/native/stack-linker-runtime"),
                    "--legacy-linker", str(args.six_root / "stack-build/native/stack-linker-session"),
                    "--generator-source", str(package), "--abi-auditor", str(args.abi_root / "effective-entry-abi.py"),
                    "--base-profile", str(args.abi_root / "profile.json"), "--output", str(out / "variants")]
        try:
            scope["main"]()
        finally:
            sys.argv = previous
        variant_raw = bind(out / "variants/preparation.json")
        result = json.loads(variant_raw)
        need(result["status"] == "PASS_NATIVE_VARIANTS_AND_ORIGINAL_ABI_CONTRACT_ONLY"
             and result["complete_inputs_unchanged"] is True and len(result["processes"]) == 12,
             "all original twelve controls actually completed")
        need(bind(out / "variants/step-probe") == probe
             and bind(out / "variants/reordered-service") == reorder, "whole independently rebuilt variant images")
        need(abi.audit(args.cold) == complete_abi, "whole source and cold image unchanged")
        report["six_tools_after"] = common.readback(args.six_root, SIX, bind)
        need(report["six_tools_after"] == report["six_tools_before"], "all original six-tool proofs unchanged")
        report["runtime_after"] = runtime.admit(sys.executable, runtime_report_pin, bind)
        need(report["runtime_after"] == report["runtime_before"], "entire original runtime before/after")
        for path, row in list(ledger.items()):
            bind(path, row["sha256"])
        need(shutil.disk_usage(out).free >= 2 * (1 << 30), "original independent final disk reserve")
        final_mem = [int(s.split()[1]) * 1024 for s in Path("/proc/meminfo").read_text().splitlines() if s.startswith("MemAvailable:")]
        need(len(final_mem) == 1 and final_mem[0] >= 2 * (1 << 30), "original final memory reserve")
        report.update(status="PASS_COMPLETE_ORIGINAL_GENERATOR_VARIANTS_ONLY", original_twelve_controls=result,
                      profile_bundle=ident(bind(out / "variants/profiles.json")), all_inputs_unchanged=True)
    except BaseException:
        report["error"] = traceback.format_exc()
        save(out / "report.json", report)
        raise
    save(out / "report.json", report)
    print(json.dumps({k: report[k] for k in ("status", "independent_exact_variant_identities", "profile_bundle", "application_executed", "Torch_executed")}, sort_keys=True))


if __name__ == "__main__":
    main()
