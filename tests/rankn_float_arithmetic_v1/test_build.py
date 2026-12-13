#!/usr/bin/env python3
"""Check real cold receipts and rejection of damaged retained copies.

No supplied build is modified. Copied bytes can pass a single-build readback
but cannot establish a second compiler execution. No compiler or HIA runtime
is executed by these controls.
"""
import argparse
import copy
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile


HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--first", required=True, type=Path)
    parser.add_argument("--second", required=True, type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location("arithmetic_build_controls", HERE / "check_build.py")
    reader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    first, second = args.first.absolute(), args.second.absolute()
    pair = reader.check_cold_pair(first, second)
    original = reader.read(first / "build.json")
    receipt = reader.document(original)
    controls = []

    def refuses(label, callback):
        try:
            callback()
        except (AssertionError, ValueError, OSError, KeyError, TypeError) as error:
            controls.append(dict(name=label, status="REJECTED", error=str(error)))
        else:
            raise AssertionError("damaged input was accepted: " + label)

    refuses("same_directory_is_not_two_builds", lambda: reader.check_cold_pair(first, first))
    with tempfile.TemporaryDirectory(prefix="arithmetic1551-build-reader-") as temporary:
        scratch = Path(temporary)
        alias = scratch / "native-alias"
        alias.symlink_to(second, target_is_directory=True)
        refuses("symlink_directory_alias", lambda: reader.check_cold_pair(first, alias))
        restored = scratch / "restored" / "native"
        shutil.copytree(first, restored)
        copy_result = reader.bind_build(restored / "build.json", restored / "heptatorch")
        reader.need(copy_result["native_sha256"] == pair["builds"][0]["native_sha256"],
                    "retained-copy positive control")
        shutil.copytree(first.parent / "source", restored.parent / "source")
        refuses("copied_receipt_is_not_new_execution", lambda: reader.check_cold_pair(first, restored))

        def receipt_control(label, mutate):
            value = copy.deepcopy(receipt)
            mutate(value)
            path = restored / "build.json"
            path.write_text(json.dumps(value, sort_keys=True, allow_nan=False) + "\n")
            refuses(label, lambda: reader.bind_build(path, restored / "heptatorch"))
            path.write_bytes(original)

        receipt_control("compiler_stdout_without_EOF", lambda value: value["processes"][0].update(stdout_EOF=False))
        receipt_control("linker_stderr_without_EOF", lambda value: value["processes"][-1].update(stderr_EOF=False))
        receipt_control("timeout_cannot_be_success", lambda value: value["processes"][-1].update(timed_out=True))
        receipt_control("failed_compiler", lambda value: value["processes"][0].update(exit_code=1))
        receipt_control("reused_objects", lambda value: value.update(objects_reused=True))
        receipt_control("missing_compiler_process", lambda value: value["processes"].pop(0))
        receipt_control("duplicate_compiler_process", lambda value: value["processes"].append(copy.deepcopy(value["processes"][0])))
        receipt_control("missing_elapsed_observation", lambda value: value["processes"][0].pop("elapsed_seconds"))
        receipt_control("zero_elapsed_observation", lambda value: value["processes"][0].update(elapsed_seconds=0))
        receipt_control("false_core_population", lambda value: value.update(complete_core_bodies_matched=1550))
        receipt_control("weakened_link_budget", lambda value: value["limits"].update(link_bytes=1 << 30))
        receipt_control("stack_reserve_omitted", lambda value: value["stack"].update(reserved_helper_and_startup_bytes=0))
        receipt_control("runtime_pass_from_build", lambda value: value.update(runtime_qualified=True))

        duplicate = original.rstrip()
        reader.need(duplicate.endswith(b"}"), "complete original JSON object")
        (restored / "build.json").write_bytes(duplicate[:-1] + b',"status":"PASS_NATIVE_BUILD_ONLY"}\n')
        refuses("duplicate_JSON_member", lambda: reader.bind_build(restored / "build.json", restored / "heptatorch"))
        (restored / "build.json").write_bytes(original)

        def byte_control(label, relative, mutate):
            path = restored / relative
            before, mode = path.read_bytes(), path.stat().st_mode & 0o777
            path.chmod(0o600)
            path.write_bytes(mutate(before))
            refuses(label, lambda: reader.bind_build(restored / "build.json", restored / "heptatorch"))
            path.write_bytes(before)
            path.chmod(mode)

        unit = receipt["units"][1]["name"]
        byte_control("changed_HIA_aggregate", "runtime.hepta", lambda raw: raw + b"\n")
        byte_control("changed_partition", unit + ".hepta", lambda raw: raw + b"\n")
        byte_control("truncated_compiler_object", unit + ".o", lambda raw: raw[:-1])
        byte_control("nonempty_compiler_stderr", unit + ".stderr", lambda raw: raw + b"diagnostic\n")
        byte_control("truncated_link_request", "link.request.bin", lambda raw: raw[:-1])
        byte_control("changed_image", "heptatorch", lambda raw: raw[:-1] + bytes([raw[-1] ^ 1]))
        byte_control("changed_compiler", "toolchain/stack-module-compiler", lambda raw: raw + b"x")
    reader.need(reader.read(first / "build.json") == original, "original first receipt unchanged")
    result = dict(status="PASS_ACTUAL_COLD_BUILD_READER_CONTROLS", pair=pair,
                  retained_copy_byte_binding_passed=True, negative_controls=controls,
                  rejected=len(controls), native_runtime_executed=False, compiler_executed=False,
                  original_builds_modified=False, runtime_qualified=False,
                  full_pytorch_rewrite_complete=False)
    encoded = json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n"
    if args.output is not None:
        with args.output.open("x") as handle:
            handle.write(encoded)
    print(encoded, end="")


if __name__ == "__main__":
    main()
