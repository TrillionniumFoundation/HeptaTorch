#!/usr/bin/env python3
"""Join current2831 admission through the whole original131 final CI reader."""
import hashlib
import importlib.util
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/triangle_write_views_generator131_ci_v1/ci_report.py"
ORIGINAL_SHA = "ac83daae5da8a9609710b6d50ee19acf4a26c7d2ffbc5ee0d4326229c9fc55e0"
SOURCE = "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
IMAGE = "adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"


def need(value, message):
    if not value:
        raise ValueError(message)


def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(path.read_bytes() == raw, "entire original/current reader remains unchanged")
    return module


def current_build(application, expected, reader):
    build = load(HERE / "build.py", "generator2831_final_complete_build")
    original = build.prefix()
    output = application.parent
    need(application == output / "common2831-build",
         "the final full131 application is the current2831 cold product")
    actual = build.bind_current(output)
    need(actual == expected, "independent complete current build equals every before/after field")
    reader.census(application)
    reader.census(output / "common2757-build")
    reader.bind(HERE / "build.py")
    reader.bind(build.BASE, dict(sha256=build.BASE_SHA))
    base = load(build.BASE, "generator2831_retained_original2757_build_producer")
    shared = load(base.SHARED, "generator2831_final_whole_original2757_reader")
    for path in shared.source_paths():
        reader.bind(path)
    reader.full_map(actual["complete_original_common2757"]["complete_outer_build"]["inputs"])
    cold_root = HERE / "cold"
    for path in sorted(cold_root.rglob("*")):
        if path.is_file():
            reader.bind(path)
    reader.full_map(actual["complete_current_common2831"]["actual_external_inputs"])
    fresh = reader.value(output / "report.json")
    need(fresh["status"] == "PASS_FRESH_COMMON2831_AND_WORKSPACE32_BUILDS_ONLY"
         and fresh["source_sha256"] == SOURCE and fresh["native_sha256"] == IMAGE
         and fresh["native_units"] == 54 and fresh["actual_application_cold_builds"] == [2711, 2757, 2831]
         and fresh["workspace32_cold_builds"] == 2 and fresh["all_source_inputs_unchanged"] is True
         and fresh["full_Generator131_qualified"] is False,
         "all actual original and current source/tool producers without qualification transfer")
    plan = reader.value(output / "plan.json")
    upstream = Path(plan["upstream"]).resolve(strict=True)
    need(plan == build.make_plan(output, upstream), "whole actual twenty-stage fresh plan reproduces")
    need(plan["stages"][:18] == base.make_plan(output,upstream)["stages"]
         and len(fresh["processes"]) == len(plan["stages"]) == 20,
         "all eighteen original stages plus the exact source restore and actual cold2831")
    for stage, process in zip(plan["stages"], fresh["processes"]):
        directory = output / "processes" / stage["name"]
        need(reader.value(directory / "request.json") == stage
             and reader.value(directory / "process.json") == process
             and process["name"] == stage["name"] and process["argv"] == stage["argv"]
             and process["cwd"] == stage["cwd"] and process["timeout_seconds"] == stage["timeout_seconds"]
             and process["started"] is True and process["exit_code"] == 0
             and process["stdout_EOF"] is True and process["stderr_EOF"] is True
             and process["timed_out"] is False and "exception" not in process,
             "every actual cold stage, exact argv, terminal, timeout and EOF")
        reader.bind(directory / "stdout.bin", process["stdout"])
        reader.bind(directory / "stderr.bin", process["stderr"])
        need(process["stderr"]["bytes"] == 0, "entire actual cold stage stderr is empty")
    before = reader.value(output / "complete-source-inputs.json")
    need(before == dict(repository=original.inventory(ROOT), upstream=original.inventory(upstream)),
         "all original checkout and compiler source physical identities unchanged after original131")
    for label, root in (("repository", ROOT), ("upstream", upstream)):
        for relative, pin in before[label].items():
            reader.bind(root / relative, pin)
    for directory, pin in base.COMPONENTS.items():
        reader.bind(output / directory / "aggregate.hepta", dict(sha256=pin))
    restored = reader.value(output / "frontier-parent2830/restore-report.json")
    reader.full_map(restored["all_complete_inputs"])
    reader.bind(output / "frontier-parent2830/aggregate.hepta", restored["source"])
    need(restored["status"] == "PASS_COMPLETE_FIXED2830_SOURCE_CAPSULE_ONLY"
         and restored["full_single_XZ_EOF_CRC_and_source_SHA_verified"] is True
         and restored["ELF_or_objects_restored"] is False
         and restored["historical_numerical_qualification_transferred"] is False,
         "entire source-only parent capsule remains the same physical cold input")
    need(actual["source_sha256"] == SOURCE and actual["native_sha256"] == IMAGE
         and len(actual["objects"]) == 54, "this current54-unit application is the actual131 subject")
    return dict(complete_common2831=actual, actual_fresh_build=reader.bind(output / "report.json"),
        full_twenty_stage_plan=reader.bind(output / "plan.json"),
        actual_application_cold_builds=[2711,2757,2831],original_eighteen_stages_retained=True,
        original_workspace32_cold_builds=2,complete_current_source_and_native_objects_rechecked=True,
        historical_ancestor_cold_builds_claimed=False)

def derive():
    raw = ORIGINAL.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == ORIGINAL_SHA, "whole original final131 CI reader")
    helper = load(HERE / "derive.py", "generator2831_complete_final_reader_editor")
    e = helper.editor(ROOT)(raw)
    e.one("2b48bb6dfd8b71a9f0bb8eea3e2b19c95aed34873c42d9a8db4618193688cf2a", SOURCE)
    e.one("f9e3001839932a2938efe893b2e62e23e7bfc0fcaa99dc8d042f2a80fc26896e", IMAGE)
    e.label("2350", "2831")
    e.one("triangle_write_views_generator131_default_ci_v1", "common2831_generator131_generated_v1")
    e.one('"tests/triangle_write_views_generator131_ci_v1/derive.py"',
          '"tests/common2831_generator131_v1/derive.py"')
    first = e.text.index('    image = load(generated / "image.py", "generator131_final_ci_default_image")\n')
    last = e.text.index('    pair_before = reader.value(evidence / "abi-pair-before.json")\n', first)
    e.one(e.text[first:last], '    build_contract = _CURRENT_BUILD(application, after, reader)\n')
    e.one("every actual default ancestor, input, stream and cold product unchanged",
          "every actual complete2831 input, stream and cold product unchanged")
    e.one('pair_after["total_input_files"] == 423',
          'pair_after["total_input_files"] == 425\n'
          '         and pair_after["schema"] == "heptatorch.generator131.abi-linkers-input32-image16-workspace32.pair.v1"\n'
          '         and pair_after["tool_workspace_bytes"] == 33554432')
    e.one("both complete fresh ABI input32/image16 cold builds and same final original whole reader",
          "both complete fresh ABI workspace32/image16 cold builds and the strict original whole reader")
    e.one("PASS_COMPLETE_DEFAULT2831_GENERATOR131_STAGE_ADMISSION_ONLY",
          "PASS_COMPLETE_COMMON2831_GENERATOR131_STAGE_ADMISSION_ONLY")
    e.one("PASS_INDEPENDENT_DEFAULT2831_FRESH_PRIVATE_ORIGINAL131_AND_COMPLETE_PURE_CI",
          "PASS_INDEPENDENT_COMMON2831_FRESH_PRIVATE_ORIGINAL131_AND_COMPLETE_PURE_CI")
    e.one("full_default_build_contract=build_contract", "complete_current_build_contract=build_contract")
    e.one("default_historical_parent_chain_rebuilt=True,",
          "historical_ancestor_cold_builds_claimed=False, actual_application_cold_builds=[2711,2757,2831],")
    e.one("heptatorch.generator2831.default-ci.complete-qualification.v1",
          "heptatorch.common2831.generator131.complete-qualification.v1")
    e.one('                          prior_pipeline_status=args.pipeline_status), independent_CI_qualified=False)',
          '                          prior_pipeline_status=args.pipeline_status), independent_CI_qualified=False,\n'
          '        complete_original_final_reader_inverse=_FINAL_INVERSE)')
    body, proof = e.done({"main_check", "main"})
    need(ORIGINAL.read_bytes() == raw, "whole original final CI reader unchanged")
    proof.update(original_Reader_and_full_map_bodies_unchanged=True,
        original_private_check_entire_body_unchanged=True,
        all_original131_4035frame_count_predicates_preserved=True,
        complete_original_pure_evidence_and_physical_identity_join_preserved=True,
        original_install_report_and_every_private_custody_predicate_preserved=True,
        all_original_Saved_field_and_finite_scope_predicates_preserved=True,
        native_executed=False, Torch_executed=False, full_Generator131_qualified=False)
    return body, proof


def module():
    body, proof = derive()
    value = types.ModuleType("generator2831_complete_original_final_ci_reader")
    value.__file__ = str(Path(__file__).resolve())
    value.__dict__.update(_CURRENT_BUILD=current_build, _FINAL_INVERSE=proof)
    exec(compile(body, value.__file__ + ":whole-original-final-reader", "exec", dont_inherit=True, optimize=0),
         value.__dict__)
    return value


if __name__ == "__main__":
    raise SystemExit(module().main())
