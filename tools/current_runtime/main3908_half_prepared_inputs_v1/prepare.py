#!/usr/bin/env python3
"""Recover exactly three retained inputs and compose fixed858; never execute a native tool."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import traceback

HERE = Path(__file__).resolve().parent
NAMESPACE = "tools/current_runtime/main3908_half_prepared_inputs_v1"
INDEX_PATH = "validation/unified-round-arg-20261204/archive.json"
MEMBERS_PATH = "validation/unified-round-arg-20261204/members.json"
INDEX_SHA = "54f5a87d4f215242d07809c12024c82cb0a9334d8a2b1b3198e196a0cdd0476d"
PARENT_SHA = "7c694aa22f70e7d9ed4f044fce73ad0e56d730b37fd8a38b3c5a3cd4a8165157"
FIXED_SHA = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
SOURCE_PATHS = [
    "tools/current_runtime/unified_autograd/prepare.py",
    "tools/current_runtime/unified_autograd/fixed.py",
    "tools/current_runtime/unified_autograd/expanded.py",
    "tools/current_runtime/unified_autograd/compose.py",
    "tools/current_runtime/unified_round_arg/compose.py",
    "tools/current_runtime/opt_in_f32_add_bits/project.py",
    "tools/current_runtime/opt_in_f32_incoming_bits/project.py",
    "tools/current_runtime/opt_in_round_rne/project.py",
    "tools/current_runtime/opt_in_round_autograd/project.py",
    "tools/current_runtime/opt_in_round_strided/project.py",
    "tools/current_runtime/round_strided_autograd/project.py",
    "tools/current_runtime/opt_in_rounding_autograd/project.py",
    "tools/current_runtime/opt_in_abs_f32_autograd/project.py",
    "tools/current_runtime/opt_in_f64_unary_strided/project.py",
    "tools/current_runtime/opt_in_floating_arg_axis/project.py",
    "tools/current_runtime/opt_in_round_rne/round.hepta",
    "tools/current_runtime/opt_in_round_autograd/backward.hepta",
    "tools/current_runtime/opt_in_round_strided/source-contract.json",
    "tools/current_runtime/opt_in_round_strided/round.hepta",
    "tools/current_runtime/opt_in_rounding_autograd/source-contract.json",
    "tools/current_runtime/opt_in_rounding_autograd/backward.hepta",
    "tools/current_runtime/opt_in_abs_f32_autograd/abs.hepta",
    "tools/current_runtime/opt_in_abs_f32_autograd/backward.hepta",
    "tools/current_runtime/opt_in_f64_unary_strided/source-contract.json",
    "tools/current_runtime/opt_in_f64_unary_strided/unary.hepta",
    "tools/current_runtime/opt_in_floating_arg_axis/source-contract.json",
    "tools/current_runtime/opt_in_floating_arg_axis/axis.hepta",
    "tools/current_runtime/opt_in_floating_arg_axis/compare.hepta",
    "tools/current_runtime/opt_in_floating_arg_axis/command.hepta",
    "tools/current_runtime/opt_in_floating_arg_axis/kernel-transition.json",
    "tools/current_runtime/integral_axis_extension.py",
    "validation/unified-round-arg-20261204/archive.json",
    "validation/unified-round-arg-20261204/members.json"
]

def need(value, message):
    if not value:
        raise ValueError(message)

def identity(raw):
    need(type(raw) is bytes, "complete bytes")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def decode(raw):
    def pairs(rows):
        value = {}
        for key, item in rows:
            need(key not in value, "duplicate JSON key")
            value[key] = item
        return value
    return json.loads(raw, object_pairs_hook=pairs,
        parse_constant=lambda token: (_ for _ in ()).throw(ValueError(token)))

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False)

def physical(value):
    return [value.st_dev, value.st_ino, value.st_mode, value.st_nlink,
            value.st_size, value.st_mtime_ns, value.st_ctime_ns]

def read(path, wanted=None, mode=None):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path, "canonical input path without symlinks")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "single-link regular input")
    if mode is not None:
        need(stat.S_IMODE(before.st_mode) == mode, "exact original recovered file mode")
    raw = path.read_bytes()
    after = path.lstat()
    need(physical(before) == physical(after), "all seven physical fields unchanged through read")
    got = identity(raw)
    if wanted is not None:
        need(got == wanted, "complete fixed byte identity")
    return raw, dict(path=str(path), identity=got, physical=physical(after))

def write(path, raw, mode=0o600):
    path = Path(path)
    need(type(raw) is bytes and not path.exists(), "new complete output only")
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    path.chmod(mode)
    got, row = read(path, identity(raw), mode)
    need(got == raw, "entire output readback")
    return row

def save(path, value):
    return write(path, (json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+"\n").encode())

def environment():
    need(sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and __debug__ and not sys.flags.optimize,
         "isolated CPython3.12 -I -S -B with assertions")

def validate_manifest(value):
    need(type(value) is dict and value["schema"] ==
         "heptatorch.main3908.fixed858.retained-input-preparation.v1"
         and value["namespace"] == NAMESPACE, "exact preparation manifest")
    need(set(value["source_inputs"]) == set(SOURCE_PATHS)
         and len(value["source_inputs"]) == len(SOURCE_PATHS)
         and set(value["local_inputs"]) == {"prepare.py", "check_source.py", "README.md"},
         "complete source and local population")
    for mapping in (value["source_inputs"], value["local_inputs"]):
        for name, pin in mapping.items():
            need(type(name) is str and not PurePosixPath(name).is_absolute()
                 and ".." not in PurePosixPath(name).parts
                 and set(pin) == {"bytes", "sha256"} and type(pin["bytes"]) is int
                 and pin["bytes"] >= 0 and type(pin["sha256"]) is str
                 and len(pin["sha256"]) == 64
                 and all(c in "0123456789abcdef" for c in pin["sha256"]),
                 "bounded relative source and complete identity")
    need(value["parent848_sha256"] == PARENT_SHA and value["fixed858_sha256"] == FIXED_SHA
         and value["functions"] == 858 and value["archive_parts"] == 12
         and value["archive_members"] == 258
         and value["native_tools_executed"] is False
         and value["historical_runtime_qualified"] is False
         and value["current_runtime_qualified"] is False,
         "original input scope and no native qualification")
    return value

def validate_archive_index(index, manifest):
    need(canonical(index) == canonical(manifest["complete_archive_index"]), "every original archive index field and type")
    need(index["format"] == "concatenated xz tar parts" and index["members"] == 258
         and index["bytes"] == 35435528
         and index["sha256"] == "eed1d21d0201ac57f7f3fdaf4f5778132a053312d289e1ef31c8f98c5e68a912",
         "entire fixed original archive")
    names = ["evidence.tar.xz.part"+str(i).zfill(3) for i in range(12)]
    need([row["path"] for row in index["parts"]] == names
         and sum(row["bytes"] for row in index["parts"]) == index["bytes"],
         "all twelve ordered archive parts with exact total")
    return index

def validate_recovery(value, manifest):
    expected = dict(schema="heptatorch.unified-autograd-retained-inputs.v1",
        inputs=manifest["recovered_inputs"], archive_index_sha256=INDEX_SHA,
        archive_sha256=manifest["complete_archive_index"]["sha256"],
        toolchain_bootstrap_performed=False, native_tools_recovered_at_their_fixed_identities=True,
        runtime_qualified=False)
    need(canonical(value) == canonical(expected), "complete original three-input recovery receipt and types")
    need(len(value["inputs"]) == 3 and
         {r["path"] for r in value["inputs"].values()} ==
         {"parent848.hepta", "stack-module-compiler", "generator-session-linker"},
         "only exact parent source and original two tools")
    return value

def validate_composition(raw, report):
    need(type(raw) is bytes and identity(raw)["sha256"] == FIXED_SHA,
         "whole unchanged fixed858 composition")
    need(report["schema"] == "heptatorch.unified-fixed-autograd-source.v1"
         and report["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN"
         and report["source_sha256"] == FIXED_SHA
         and report["parent_source_sha256"] == report["parent848_source_sha256"] == PARENT_SHA
         and report["functions"] == 858 and report["native_executed"] is False
         and report["exact_inverse_to_expanded858_verified"] is True
         and report["exact_inverse_to_common854_verified"] is True
         and report["exact_inverse_to_pre_f64_verified"] is True
         and report["all_845_unrelated_parent_functions_unchanged"] is True
         and report["global_addf_unchanged"] is True and report["incoming_gadd_unchanged"] is True,
         "complete original composition and all original inverse predicates")
    return report

def bind_sources(repository, manifest):
    rows = {}
    for name, pin in manifest["local_inputs"].items():
        _, rows[str(HERE/name)] = read(HERE/name, pin)
    for name, pin in manifest["source_inputs"].items():
        _, rows[str(repository/name)] = read(repository/name, pin)
    return rows

def recheck(rows):
    for path, expected in rows.items():
        _, actual = read(path, expected["identity"])
        need(actual == expected, "complete physical and byte custody after preparation")
    return rows

def module(repository, name, wanted):
    path = repository/name
    raw, _ = read(path, wanted)
    spec = importlib.util.spec_from_file_location("fixed858_"+path.stem, path)
    result = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    need(read(path, wanted)[0] == raw, "entire original imported source unchanged")
    return result

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--manifest-sha256", required=True)
    args = parser.parse_args()
    environment()
    repository, output = args.repository.absolute(), args.output.absolute()
    need(repository.resolve(strict=True) == repository and HERE == repository/NAMESPACE,
         "exact new helper namespace in producer checkout")
    need(not output.exists() and not output.is_relative_to(repository)
         and not repository.is_relative_to(output), "fresh separate preparation output")
    output.mkdir(parents=True)
    report = dict(schema="heptatorch.main3908.fixed858.retained-input-preparation-result.v1",
        status="FAIL", native_tools_executed=False, runtime_qualified=False,
        original_all_six_native_builds_invoked=False, historical_refusals_qualified=False,
        current_Half_qualified=False, current_F64_qualified=False, source_inputs={},
        archive_inputs={}, recovered_files={}, output_files={})
    try:
        raw, mf = read(HERE/"inputs.json")
        need(identity(raw)["sha256"] == args.manifest_sha256, "workflow-pinned entire preparation manifest")
        manifest = validate_manifest(decode(raw))
        rows = bind_sources(repository, manifest)
        rows[str(HERE/"inputs.json")] = mf
        report["source_inputs"] = rows
        index = validate_archive_index(decode(read(repository/INDEX_PATH,
            manifest["source_inputs"][INDEX_PATH])[0]), manifest)
        members = decode(read(repository/MEMBERS_PATH, manifest["source_inputs"][MEMBERS_PATH])[0])
        need(len(members) == 258 and len({r["path"] for r in members}) == 258,
             "all original member identities")
        for name, pin in manifest["recovered_inputs"].items():
            row = next(r for r in members if r["path"] == name)
            need({k:row[k] for k in ("bytes","sha256")} ==
                 {k:pin[k] for k in ("bytes","sha256")}, "exact retained member inventory join")
        for pin in index["parts"]:
            path = repository/Path(INDEX_PATH).parent/pin["path"]
            _, row = read(path, {k:pin[k] for k in ("bytes","sha256")})
            report["archive_inputs"][str(path)] = row
        original = module(repository, "tools/current_runtime/unified_autograd/prepare.py",
                          manifest["source_inputs"]["tools/current_runtime/unified_autograd/prepare.py"])
        actual_members = {name: dict(path=row[0],bytes=row[1],sha256=row[2],mode=row[3])
                          for name,row in original.INPUTS.items()}
        need(actual_members == manifest["recovered_inputs"] and original.ARCHIVE_INDEX == INDEX_SHA,
             "untouched original recover function and all three exact destinations")
        original_recovery = original.recover(repository, output/"inputs")
        validate_recovery(original_recovery, manifest)
        report["complete_original_recovery"] = original_recovery
        for name, pin in manifest["recovered_inputs"].items():
            _, row = read(output/"inputs"/pin["path"],
                          {k:pin[k] for k in ("bytes","sha256")}, pin["mode"])
            report["recovered_files"][name] = row
        report["original_recovery_file"] = read(output/"inputs/recovery.json")[1]
        need(decode(read(output/"inputs/recovery.json")[0]) == original_recovery,
             "whole original recovery JSON after readback")
        fixed = module(repository, "tools/current_runtime/unified_autograd/fixed.py",
                       manifest["source_inputs"]["tools/current_runtime/unified_autograd/fixed.py"])
        parent, _ = read(output/"inputs/parent848.hepta",
                        dict(bytes=2824316,sha256=PARENT_SHA), 0o600)
        source, complete_projection = fixed.compose(parent)
        validate_composition(source, complete_projection)
        candidate = output/"candidate"
        candidate.mkdir()
        report["output_files"]["candidate/aggregate.hepta"] = write(candidate/"aggregate.hepta",source)
        report["output_files"]["candidate/projection.json"] = save(candidate/"projection.json",complete_projection)
        report["complete_original_projection"] = complete_projection
        need(not (output/"inputs/inputs.tar.xz").exists(), "original temporary archive removed")
        recheck(report["archive_inputs"])
        recheck(rows)
        for row in report["recovered_files"].values():
            need(read(row["path"], row["identity"])[1] == row, "all three outputs retained unchanged")
        report.update(status="PASS_EXACT_FIXED858_AND_TWO_ORIGINAL_TOOLS_PREPARED_ONLY",
                      archive_inputs_unchanged=True, source_inputs_unchanged=True,
                      recovered_tools_not_executed=True, current_image_not_rebuilt=True)
        code = 0
    except BaseException as error:
        report["complete_failure"] = dict(type=type(error).__name__,message=str(error),
                                         traceback=traceback.format_exc())
        code = 1
    save(output/"preparation.json", report)
    print(json.dumps({k:report.get(k) for k in
        ("schema","status","native_tools_executed","runtime_qualified","complete_failure")},sort_keys=True),flush=True)
    return code

if __name__ == "__main__":
    raise SystemExit(main())
