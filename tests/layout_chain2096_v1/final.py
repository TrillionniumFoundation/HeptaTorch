#!/usr/bin/env python3
"""Require fresh layout differentials and the original chain regression on exact2096."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
SOURCE_SHA = "b73ee91d5ca1c5a4ad96b64f0967b2ac86eed3659998c2ba7d67b76c7b44ce54"
ELF_SHA = "d0ca69536121550b79bb9745757c9324e00ce00925448053f127b9269603f9c4"
COMPILER_SHA = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER_SHA = "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(path):
    raw = Path(path).read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result


def complete(directory):
    directory = Path(directory).resolve(strict=True)
    def document(name):
        return json.loads((directory / name).read_bytes())
    layout_reader_path = ROOT / "tests/layout_extensions_v1/final.py"
    layout_reader_identity = identity(layout_reader_path)
    layout = load(layout_reader_path, "chain2096_complete_layout_reader").complete(directory)
    need(layout["functions"] == 2096 and layout["units"] == 38
         and layout["compared_native_artifacts"] == 120
         and layout["source_sha256"] == SOURCE_SHA and layout["native_sha256"] == ELF_SHA,
         "exact2096 source, ELF and all120 cold artifacts")
    need(identity(layout_reader_path) == layout_reader_identity, "whole layout admission reader unchanged")

    toolchain, linker = document("toolchain/build.json"), document("linker32/build.json")
    compiler = directory / "toolchain/hepta-stack-budget/native/stack-module-compiler"
    linker_binary = directory / "linker32/generator-session-linker32"
    need(toolchain["status"] == "PASS_NATIVE_TOOLCHAIN_BUILD_ONLY"
         and toolchain["upstream_commit"] == "f33d8da316de8fdf27b504371f1a5310997ff548"
         and toolchain["all_inputs_unchanged"] is True
         and toolchain["tools"]["compiler"]["sha256"] == identity(compiler)["sha256"] == COMPILER_SHA
         and len(toolchain["processes"]) > 0
         and all(row["returncode"] == 0 and row["both_stream_eof"] is True
                 for row in toolchain["processes"]), "complete fresh pinned compiler bootstrap")
    need(linker["status"] == "PASS_NATIVE_INPUT32_LINKER_BUILD_ONLY"
         and linker["all_inputs_unchanged"] is True and linker["input_bytes"] == 33554432
         and linker["native_sha256"] == identity(linker_binary)["sha256"] == LINKER_SHA,
         "fresh pinned32MiB input linker at its actual output path")

    for suffix in ("cold1", "cold2"):
        chain = document("chain-" + suffix + "/report.json")
        expand = document("expand-" + suffix + "/source-admission.json")
        repeat = document("repeat-" + suffix + "/composed/source-admission.json")
        need(chain["status"] == "PASS_EXACT_SOURCE2077_AND_FORMAL_PARTITION"
             and chain["functions"] == 2077 and chain["units"] == 38
             and chain["source"]["sha256"] == "faa0fb25d0625c6fd839c2a434516bc1d6817e942b6d0a8a3e6eb138340d98c8"
             and chain["all_inputs_unchanged"] is True and chain["complete_parent_inverse"] is True,
             "entire exact recovered2077 source reconstruction")
        need(expand["status"] == "PASS_COMPLETE_SOURCE_INVERSE"
             and expand["functions"] == 2088 and expand["parent_functions"] == 2077
             and expand["parent_source_sha256"] == chain["source"]["sha256"]
             and expand["unchanged_expand_helper_bodies"] is True and expand["complete_parent_inverse"] is True,
             "unchanged225 helper bodies over the complete2077 source")
        need(repeat["functions"] == 2096 and repeat["parent_functions"] == 2088
             and repeat["parent_source_sha256"] == expand["source_sha256"]
             and repeat["source_sha256"] == SOURCE_SHA and repeat["complete_parent_inverse"] is True,
             "complete repeat226 composition on the declared chain")

    plan = document("reference-dependencies.json")
    before, after = document("dependency-import-before.json"), document("dependency-import-after.json")
    need(before == after and before["status"] == "PASS_COMPLETE_REFERENCE_DEPENDENCIES_AND_ACTUAL_IMPORT"
         and before["reference_import_executed"] is True and before["torch_numpy_interoperability"] is True
         and before["plan_sha256"] == identity(directory / "reference-dependencies.json")["sha256"]
         and before["wheels"] == plan["wheel_count"] == len(plan["dependencies"]) > 2
         and plan["requirements_sha256"] == identity(directory / "reference-dependencies.lock")["sha256"]
         and plan["resolution_sha256"] == identity(directory / "reference-resolution.json")["sha256"],
         "complete resolved dependency graph, actual private imports and unchanged metadata")
    need(before["torch_version"] == layout["torch_version"]
         and before["torch_git_commit"] == layout["torch_git"],
         "same fixed Torch build throughout actual layout reference execution")

    native = document("chain2077-native/report.json")
    replay = document("chain2077-replay/report.json")
    preflight = document("preflight.json")
    need(native["status"] == "PASS_FRESH_NATIVE44_AGAINST_HISTORICAL_TORCH30"
         and native["profile"] == "layout2096" and native["functions"] == 2096
         and native["elf"]["sha256"] == ELF_SHA and native["source"]["sha256"] == SOURCE_SHA
         and native["child_count"] == len(native["cases"]) == 44
         and all(row["result"]["child_exit"] == 0 for row in native["cases"])
         and native["supported_lifetimes"] == 26 and native["native_control_children"] == 14
         and native["native_domain_refusal_children"] == 4
         and native["domain_refusals_are_not_Torch_rejections"] is True
         and (native["frames"], native["owners"], native["snapshots"]) == (736, 2554, 688)
         and native["native_executed"] is True and native["fresh_Torch_execution"] is False
         and native["historical_native_qualification_transferred"] is False
         and native["original_native_numerical_and_Owner_predicates_unchanged"] is True
         and native["original_qualify_execute_case_unchanged"] is True,
         "all unchanged original44 native children on the selected current2096 image")
    need(replay["status"] == "PASS_CURRENT_FULL44_RAW_CAPTURE_REPLAY"
         and replay["profile"] == "layout2096" and replay["functions"] == 2096
         and replay["selected_current_build"]["native_sha256"] == ELF_SHA
         and replay["selected_current_build"]["source_sha256"] == SOURCE_SHA
         and replay["native_capture_report"]["identity"]["sha256"] ==
             identity(directory / "chain2077-native/report.json")["sha256"]
         and replay["counts"]["children"] == replay["counts"]["complete_gate_replays"] == 44
         and (replay["counts"]["frames"], replay["counts"]["owners"], replay["counts"]["snapshots"])
             == (736, 2554, 688)
         and replay["pure_capture_replay_executed"] is True
         and replay["native_executed_by_replay"] is False and replay["fresh_Torch_execution"] is False
         and replay["complete_original_replay_source_inverse"]["whole_original_source_inverse"] is True
         and replay["complete_original_replay_source_inverse"]["complete_case_loop_and_population_byte_identical"] is True,
         "all original raw capture, numerical, Owner and population predicates replayed")
    need(preflight["status"] == "PASS_COMPLETE_CHECKOUT_INPUTS_AND_HISTORICAL_REFERENCE"
         and native["reference_proof"] == preflight["historical_reference_proof"]
         and native["reference_binding"] == replay["reference_binding"] == preflight["historical_reference_binding"],
         "identical complete historical reference proof across preflight, execution and replay")
    archive = load(ROOT / "tests/typed_chain2077_recovery_v1/archive_reference.py", "chain2096_final_source_custody")
    current = archive.WholeInputs()
    for path, fact in preflight["complete_current_inputs"].items():
        current.read(path, fact["identity"])
        need(current.records[str(Path(path).resolve(strict=True))] == fact,
             "every preflight source body and current physical identity remains unchanged")
    current.recheck()
    need(layout["expand_actual_reference_cases"] == 2676 and layout["repeat_actual_reference_cases"] == 2004,
         "complete current fixed layout reference populations")
    return dict(schema="heptatorch.layout-chain2096.finite-ci.v1",
        status="PASS_LAYOUT2096_FRESH_LAYOUT_DIFFERENTIAL_AND_HISTORICAL_CHAIN_REGRESSION",
        functions=2096, units=38, source_sha256=SOURCE_SHA, native_sha256=ELF_SHA,
        complete_cold_artifacts_compared=120, fresh_toolchain_bootstrap=True,
        fresh_layout_Torch_execution=True, layout_differential=layout,
        historical_chain_reference_rows=30, fresh_chain_Torch_execution=False,
        current_native_chain_children=44, chain_supported_lifetimes=26,
        chain_native_domain_refusal_children=4, domain_refusals_are_not_Torch_rejections=True,
        chain_native_control_children=14, chain_frames=736, chain_owners=2554, chain_snapshots=688,
        chain_full_capture_replay_executed=True, full_dependency_import_check_before_and_after=True,
        historical_native_qualification_transferred=False, original_full_chain_CI_custody_repeated=False,
        complete_original2019_regression_executed=False, general_autograd_qualified=False,
        whole_pytorch_contract_qualified=False, full_pytorch_rewrite_complete=False,
        source_commit=(directory / "source-commit.txt").read_text().strip(),
        bound_reports={name: identity(directory / name) for name in (
            "preflight.json", "cold-pair-before.json", "toolchain/build.json", "linker32/build.json",
            "oracle-before.json", "oracle-after.json", "reference-dependencies.json",
            "dependency-import-before.json", "dependency-import-after.json",
            "chain2077-native/report.json", "chain2077-replay/report.json")})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("directory", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with assertions")
    need(not args.output.exists(), "new final qualification receipt")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    try:
        report = complete(args.directory)
    except BaseException as error:
        args.output.write_text(json.dumps(dict(status="FAIL_LAYOUT_CHAIN2096_FINITE_CI",
            error_type=type(error).__name__, error=str(error)), sort_keys=True, indent=2) + "\n")
        raise
    args.output.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k not in ("layout_differential", "bound_reports")},
                     sort_keys=True))


if __name__ == "__main__":
    main()
