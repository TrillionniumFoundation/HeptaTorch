#!/usr/bin/env python3
"""Execute the fixed current3390 production composer and twelve source refusals."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import traceback

CONFIG = json.loads(r'''{"component":"tools/current_runtime/rankn_f32_retain3379_v1","parent":{"bytes":11077742,"sha256":"c9214eef78282883663fe8b186f5ca98e7905f7ce94ab52ae62365729e40ef2f"},"candidate":{"bytes":11114946,"sha256":"f4539917249bb2449ceeda894c4b279ffd68af88a96025bac85f30e4a72022d0"},"parent_parts":[{"path":"tools/current_runtime/private_training3379_recovered_v1/aggregate.part-0.hepta","bytes":2769435,"sha256":"996f624e7e495da51c6d24dc703a1004b0f2a18e02910d82ce97e74c3f13cca6"},{"path":"tools/current_runtime/private_training3379_recovered_v1/aggregate.part-1.hepta","bytes":2769436,"sha256":"9c6806c472b66fcc0bf7e39f6faeef8f78041bd9ef8b755b1842e05e71e9199a"},{"path":"tools/current_runtime/private_training3379_recovered_v1/aggregate.part-2.hepta","bytes":2769435,"sha256":"79c615d66a8c01a73ea3b3e4beddf121a8cb6f811e6a223f36c103758b77bb46"},{"path":"tools/current_runtime/private_training3379_recovered_v1/aggregate.part-3.hepta","bytes":2769436,"sha256":"18ade97aacb5409a32ffbb440f52c91798328842d42fc929f5baa0828a856cd5"}],"candidate_parts":[{"path":"reports/rankn_f32_retain3379_v1/current-source-v1/aggregate.part-0.hepta","bytes":2778736,"sha256":"a2f17390abc5f3cec9d1c034e93f6a10095fa60ef35c812ac124e230854fb7c9"},{"path":"reports/rankn_f32_retain3379_v1/current-source-v1/aggregate.part-1.hepta","bytes":2778737,"sha256":"0cba93ec5848565622c945de6e22d27887d06d6c9811f9d833b2fb5199e1fbac"},{"path":"reports/rankn_f32_retain3379_v1/current-source-v1/aggregate.part-2.hepta","bytes":2778736,"sha256":"23a57008b5a39947397d10a651d292874a27c473e8db30e508ad25386c6d0178"},{"path":"reports/rankn_f32_retain3379_v1/current-source-v1/aggregate.part-3.hepta","bytes":2778737,"sha256":"abb70bafc5d8bbaae4dcbbbb48ab1f9cf56b583378b782a48c1b8d76d7fd9576"}],"component_files":[{"path":"tools/current_runtime/rankn_f32_retain3379_v1/emit.py","bytes":12593,"sha256":"dce3d5c5e40189ca5394a5faaff771282a4537c1e93386a370c3834decbc3435"},{"path":"tools/current_runtime/rankn_f32_retain3379_v1/compose.py","bytes":8790,"sha256":"75725fe356f8210d17427ee957cbefb4dddcfdfa96d06c8526a788a74dc6fadd"},{"path":"tools/current_runtime/rankn_f32_retain3379_v1/helpers.hepta","bytes":25019,"sha256":"75a443b91a6fd9f10e79e251772ff8870dd1a3e3917d65b22259a9860474cdcc"},{"path":"tools/current_runtime/rankn_f32_retain3379_v1/replacements.hepta","bytes":83726,"sha256":"a3eaee61a4dcd5eaa59872dfd1ffa55cc9616af091ca47517648700e017fb38f"},{"path":"tools/current_runtime/rankn_f32_retain3379_v1/derivation.json","bytes":59257,"sha256":"9ff1194c2f23b117cea18100e054c493e40b71d5b07645ab940fefa8f16ea946"},{"path":"tools/current_runtime/rankn_f32_retain3379_v1/fixed-type-kernels.json","bytes":35613,"sha256":"c6a5f1bf6c1f9af39d6f3be197eba0fc7c44b0ac287ccbdce2bf16c5ffed26f3"},{"path":"tools/current_runtime/rankn_f32_retain3379_v1/README.md","bytes":5804,"sha256":"c78e80d713bb8eb9e106f9a19661757691a571f19e0a216ddcfb50e60c8b756f"},{"path":"tools/current_runtime/rankn_f32_retain3379_v1/basis-build.py","bytes":18770,"sha256":"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"},{"path":"tools/current_runtime/rankn_f32_retain3379_v1/basis-source-checker.py","bytes":9493,"sha256":"9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"},{"path":"tools/current_runtime/rankn_f32_retain3379_v1/basis-call-checker.py","bytes":12760,"sha256":"2467cc360b9178e007b9929939b05657cc16ac5bb6a3c15efa0c56d9c812aa51"},{"path":"tools/current_runtime/rankn_f32_retain3379_v1/basis-ssa-slot-checker.py","bytes":3762,"sha256":"512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"},{"path":"tools/current_runtime/rankn_f32_retain3379_v1/manifest.json","bytes":7055,"sha256":"0c7a7c66dddc3a238b73903433e65ed96d3820f8e9d9ed1fb134fbaa952f8b8c"}],"controls":[["different_complete_parent","complete fixed current3379 source required"],["partial_parent_function_only","complete fixed current3379 source required"],["extra_package_file","exact complete package inventory"],["unbound_helper_byte_change","whole component source pin: helpers.hepta"],["future_profile_with_refreshed_metadata","fixed parent and candidate contract"],["wrong_edit_position_with_refreshed_metadata","all original edit positions"],["extra_function_separator_with_refreshed_metadata","unparsed HIA top-level bytes"],["omitted_helper_with_refreshed_metadata","complete ordered fragment without hidden bytes"],["reordered_helpers_with_refreshed_metadata","complete ordered fragment without hidden bytes"],["increased_compiler_budget","original function counts and compiler budgets"],["unknown_derivation_field_with_refreshed_metadata","exact derivation fields"],["changed_fixed_candidate_pin","fixed complete source identities"]]}''')

FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    need(type(raw) is bytes, "whole byte input")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def physical(st):
    return {name: getattr(st, name) for name in FIELDS}


def whole(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "ordinary single-link whole file: " + str(path))
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        need(physical(opened) == physical(before), "opened input identity")
        raw = stream.read()
        closed = os.fstat(stream.fileno())
    after = path.lstat()
    need(physical(before) == physical(opened) == physical(closed) == physical(after)
         and len(raw) == before.st_size, "whole input stable during read")
    if expected is not None:
        need(pin(raw) == expected, "whole fixed input pin: " + str(path))
    return raw, physical(after)


def unique(pairs):
    out = {}
    for key, value in pairs:
        need(key not in out, "duplicate JSON key: " + key)
        out[key] = value
    return out


def document(raw):
    return json.loads(raw, object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON: " + value)))


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def write(path, raw):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    need(whole(path)[0] == raw, "whole newly written file readback")
    return pin(raw)


def invoke(package, parent, destination, evidence):
    evidence.mkdir(parents=True, exist_ok=False)
    argv = [sys.executable, "-I", "-S", "-B", str(package / "compose.py"),
            "--parent", str(parent), "--output", str(destination)]
    timed_out = False
    try:
        result = subprocess.run(argv, cwd=evidence, stdin=subprocess.DEVNULL,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=600,
                                env={"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8", "TZ": "UTC"},
                                check=False)
        code, stdout, stderr = result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired as exc:
        code, stdout, stderr = None, exc.stdout or b"", exc.stderr or b""
        timed_out = True
    record = dict(argv=argv, cwd=str(evidence), exit_code=code, timed_out=timed_out,
                  complete_stdout=write(evidence / "stdout.bin", stdout),
                  complete_stderr=write(evidence / "stderr.bin", stderr),
                  output_created=destination.exists())
    write(evidence / "process.json", encode(record))
    return record, stdout, stderr


def mutated_case(name, files, parent):
    files = dict(files)
    recipes = document(files["derivation.json"])
    manifest = document(files["manifest.json"])

    def update(filename, raw):
        files[filename] = raw
        manifest["files"][filename] = pin(raw)

    def refresh_recipes():
        update("derivation.json", encode(recipes))
        files["manifest.json"] = encode(manifest)

    def helper_change(raw):
        update("helpers.hepta", raw)
        recipes["helper_source"] = pin(raw)
        refresh_recipes()

    if name == "different_complete_parent":
        parent = b"x" + parent[1:]
    elif name == "partial_parent_function_only":
        at = parent.index(b"\nfn ") + 1
        parent = parent[at:parent.index(b"\nend\n", at) + 5]
    elif name == "extra_package_file":
        files["fixture-profile.json"] = b'{"mode":"future"}\n'
    elif name == "unbound_helper_byte_change":
        files["helpers.hepta"] += b"\n"
    elif name == "future_profile_with_refreshed_metadata":
        recipes["profile"] = "future3379-hybrid"
        refresh_recipes()
    elif name == "wrong_edit_position_with_refreshed_metadata":
        recipes["replacements"][0]["stages"][0]["positions"][0] += 1
        refresh_recipes()
    elif name == "extra_function_separator_with_refreshed_metadata":
        raw = files["helpers.hepta"]
        need(b"\nend\nfn " in raw, "separator control has an actual mutation")
        helper_change(raw.replace(b"\nend\nfn ", b"\nend\n\nfn ", 1))
    elif name == "omitted_helper_with_refreshed_metadata":
        raw = files["helpers.hepta"]
        helper_change(raw[raw.index(b"\nend\n") + 5:])
    elif name == "reordered_helpers_with_refreshed_metadata":
        raw = files["helpers.hepta"]
        first = raw.index(b"\nend\n") + 5
        second = raw.index(b"\nend\n", first) + 5
        helper_change(raw[first:second] + raw[:first] + raw[second:])
    elif name == "increased_compiler_budget":
        manifest["limits"]["parameters"] = 17
        files["manifest.json"] = encode(manifest)
    elif name == "unknown_derivation_field_with_refreshed_metadata":
        recipes["fixture_override"] = dict(accept=True)
        refresh_recipes()
    elif name == "changed_fixed_candidate_pin":
        manifest["candidate"]["sha256"] = "0" * 64
        files["manifest.json"] = encode(manifest)
    else:
        raise ValueError("unknown declared refusal")
    return files, parent


def run(args):
    need(sys.version_info[:2] == (3, 12) and __debug__ and sys.flags.isolated
         and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "original Python 3.12 with -I -S -B required")
    root = args.repository.resolve(strict=True)
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    inputs, identities = {}, {}
    rows = CONFIG["component_files"] + CONFIG["parent_parts"] + CONFIG["candidate_parts"]
    need(len({row["path"] for row in rows}) == len(rows) == 20, "complete fixed source input census")
    for row in rows:
        path = root / row["path"]
        need(path.resolve(strict=True) == path and path.is_relative_to(root), "canonical repository input")
        expected = dict(bytes=row["bytes"], sha256=row["sha256"])
        raw, phys = whole(path, expected)
        inputs[row["path"]] = raw
        identities[row["path"]] = dict(identity=expected, physical=phys)
    write(output / "complete-input-identities.json", encode(identities))
    parent = b"".join(inputs[row["path"]] for row in CONFIG["parent_parts"])
    candidate = b"".join(inputs[row["path"]] for row in CONFIG["candidate_parts"])
    need(pin(parent) == CONFIG["parent"] and pin(candidate) == CONFIG["candidate"],
         "both complete ordered fixed sources")
    parent_path = output / "fixed-current3379.hepta"
    write(parent_path, parent)
    actual, stdout, stderr = invoke(root / CONFIG["component"], parent_path,
                                    output / "positive-output", output / "positive-process")
    need(actual["exit_code"] == 0 and not actual["timed_out"], "original production composer must pass")
    actual_source, _ = whole(output / "positive-output" / "aggregate.hepta", CONFIG["candidate"])
    need(actual_source == candidate, "every emitted source byte equals complete published candidate")
    source_report, _ = whole(output / "positive-output" / "source-admission.json")
    positive = document(source_report)
    need(positive["status"] == "PASS_COMPLETE_SOURCE_ONLY" and positive["functions"] == 3390
         and positive["parent_functions"] == 3379 and positive["unchanged_parent_functions"] == 3358,
         "original Python full source admission counts")
    for key in ("both_whole_application_orders_equal", "whole_global_inverse",
                "whole_coordinate_inverse", "every_original_body_verified",
                "every_helper_derivation_verified", "all_original_signatures_unchanged",
                "all17_complete_current_dtype_kernels_unchanged",
                "all_function_original_block_structure_checked", "all_function_highest_ssa_slot_checked",
                "whole_internal_call_arity_and_DAG_checked", "all_complete_inputs_unchanged"):
        need(positive[key] is True, "original production source proof: " + key)
    need(positive["maximum_highest_ssa_slot"] == 1504 and positive["ssa_slot_limit"] == 2047
         and positive["native_executed"] is False and positive["Torch_executed"] is False,
         "unchanged slot bound and source-only qualification")
    files = {Path(row["path"]).name: inputs[row["path"]] for row in CONFIG["component_files"]}
    controls = []
    for ordinal, (name, expected_error) in enumerate(CONFIG["controls"]):
        case_root = output / "controls" / ("%02d-" % ordinal + name)
        supplied, supplied_parent = mutated_case(name, files, parent)
        need(supplied != files or supplied_parent != parent, "each refusal changes an actual input")
        case_package = case_root / "component"
        for filename, raw in supplied.items():
            write(case_package / filename, raw)
        if supplied_parent == parent:
            control_parent = parent_path
        else:
            control_parent = case_root / "supplied-parent.hepta"
            write(control_parent, supplied_parent)
        process, stdout, stderr = invoke(case_package, control_parent, case_root / "unexpected-output",
                                         case_root / "process")
        need(process["exit_code"] not in (None, 0) and not process["timed_out"]
             and expected_error.encode("utf-8") in stderr and not process["output_created"],
             "actual Python refusal at expected gate: " + name)
        controls.append(dict(name=name, status="REJECTED_BY_ORIGINAL_PRODUCTION_PYTHON",
                             expected_error=expected_error, process=process, parent=pin(supplied_parent),
                             complete_supplied_files={filename: pin(raw) for filename, raw in supplied.items()}))
        write(case_root / "refusal.json", encode(controls[-1]))
    need(len(controls) == 12, "all twelve original Python refusals completed")
    for row in rows:
        raw, phys = whole(root / row["path"], identities[row["path"]]["identity"])
        need(raw == inputs[row["path"]] and phys == identities[row["path"]]["physical"],
             "entire original repository input and physical file unchanged")
    need(whole(parent_path)[0] == parent, "whole parent unchanged after every case")
    result = dict(schema="heptatorch.current3390.original-python-source-run.v1",
                  status="PASS_ORIGINAL_PYTHON_COMPONENT_AND_TWELVE_REFUSALS",
                  source=pin(actual_source), parent=pin(parent), positive_process=actual,
                  complete_original_positive_report=positive, controls=controls,
                  all_original_inputs_unchanged=True, all_original_output_bytes_read=True,
                  source_functions=3390, original_Python_executed=True,
                  native_partition_executed=False, compiler_executed=False, native_executed=False,
                  Torch_executed=False, full_pytorch_rewrite_complete=False, production="HOLD")
    write(output / "result.json", encode(result))
    print(json.dumps(dict(status=result["status"], source=result["source"], controls=len(controls))), flush=True)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        run(args)
    except BaseException:
        if args.output.is_dir():
            target = args.output / "failure.json"
            if not target.exists():
                write(target, encode(dict(status="FAIL", traceback=traceback.format_exc(),
                                          native_executed=False, Torch_executed=False, production="HOLD")))
        raise


if __name__ == "__main__":
    main()
