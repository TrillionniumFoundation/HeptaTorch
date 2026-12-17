#!/usr/bin/env python3
"""Join current2757 admission through the whole original131 final CI reader."""
import hashlib
import importlib.util
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/triangle_write_views_generator131_ci_v1/ci_report.py"
ORIGINAL_SHA = "ac83daae5da8a9609710b6d50ee19acf4a26c7d2ffbc5ee0d4326229c9fc55e0"
SOURCE = "3683993a43f03bd068aac6f6fd7dbc2849f0a19e1e85b394204ddd7c1941ecd3"
IMAGE = "27e649da79c37abd600c65ba28c87b45bb1976527edb7db225eaa6cb96ba1a7a"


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
    build = load(HERE / "build.py", "generator2757_final_complete_build")
    original = build.prefix()
    output = application.parent
    actual = build.bind_current(output)
    need(actual == expected, "independent complete current build reader equals every before/after field")
    reader.census(application)
    reader.bind(HERE / "build.py")
    shared = load(ROOT / "tests/common_frontier2757_v1/binding.py", "generator2757_final_shared_reader")
    for path in shared.source_paths():
        reader.bind(path)
    reader.full_map(actual["complete_outer_build"]["inputs"])
    fresh = reader.value(output / "report.json")
    need(fresh["status"] == "PASS_FRESH_COMMON2757_AND_WORKSPACE32_BUILDS_ONLY"
         and fresh["source_sha256"] == SOURCE and fresh["native_sha256"] == IMAGE
         and fresh["native_units"] == 52 and fresh["actual_application_cold_builds"] == [2711, 2757]
         and fresh["workspace32_cold_builds"] == 2 and fresh["all_source_inputs_unchanged"] is True
         and fresh["full_Generator131_qualified"] is False,
         "actual current source and tool producer did not transfer numerical qualification")
    plan = reader.value(output / "plan.json")
    upstream = Path(plan["upstream"]).resolve(strict=True)
    need(plan == build.make_plan(output, upstream), "whole actual eighteen-stage fresh plan reproduces")
    need(len(fresh["processes"]) == len(plan["stages"]) == 18,
         "all actual original and current cold/source stages")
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
         "all original checkout and compiler source physical identities remain unchanged after original131")
    for label, root in (("repository", ROOT), ("upstream", upstream)):
        for relative, pin in before[label].items():
            reader.bind(root / relative, pin)
    for directory, pin in build.COMPONENTS.items():
        reader.bind(output / directory / "aggregate.hepta", dict(sha256=pin))
    need(actual["source_sha256"] == SOURCE and actual["native_sha256"] == IMAGE
         and len(actual["objects"]) == 52, "this complete current application is the actual131 subject")
    return dict(complete_common2757=actual, actual_fresh_build=reader.bind(output / "report.json"),
        full_eighteen_stage_plan=reader.bind(output / "plan.json"), actual_application_cold_builds=[2711, 2757],
        original_workspace32_cold_builds=2, complete_current_source_and_native_objects_rechecked=True,
        historical_ancestor_cold_builds_claimed=False)


def derive():
    raw = ORIGINAL.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == ORIGINAL_SHA, "whole original final131 CI reader")
    helper = load(HERE / "derive.py", "generator2757_complete_final_reader_editor")
    e = helper.editor(ROOT)(raw)
    e.one("2b48bb6dfd8b71a9f0bb8eea3e2b19c95aed34873c42d9a8db4618193688cf2a", SOURCE)
    e.one("f9e3001839932a2938efe893b2e62e23e7bfc0fcaa99dc8d042f2a80fc26896e", IMAGE)
    e.label("2350", "2757")
    e.one("triangle_write_views_generator131_default_ci_v1", "common2757_generator131_generated_v1")
    e.one('"tests/triangle_write_views_generator131_ci_v1/derive.py"',
          '"tests/common2757_generator131_v1/derive.py"')
    first = e.text.index('    image = load(generated / "image.py", "generator131_final_ci_default_image")\n')
    last = e.text.index('    pair_before = reader.value(evidence / "abi-pair-before.json")\n', first)
    e.one(e.text[first:last], '    build_contract = _CURRENT_BUILD(application, after, reader)\n')
    e.one("every actual default ancestor, input, stream and cold product unchanged",
          "every actual complete2757 input, stream and cold product unchanged")
    e.one('pair_after["total_input_files"] == 423',
          'pair_after["total_input_files"] == 425\n'
          '         and pair_after["schema"] == "heptatorch.generator131.abi-linkers-input32-image16-workspace32.pair.v1"\n'
          '         and pair_after["tool_workspace_bytes"] == 33554432')
    e.one("both complete fresh ABI input32/image16 cold builds and same final original whole reader",
          "both complete fresh ABI workspace32/image16 cold builds and the strict original whole reader")
    e.one("PASS_COMPLETE_DEFAULT2757_GENERATOR131_STAGE_ADMISSION_ONLY",
          "PASS_COMPLETE_COMMON2757_GENERATOR131_STAGE_ADMISSION_ONLY")
    e.one("PASS_INDEPENDENT_DEFAULT2757_FRESH_PRIVATE_ORIGINAL131_AND_COMPLETE_PURE_CI",
          "PASS_INDEPENDENT_COMMON2757_FRESH_PRIVATE_ORIGINAL131_AND_COMPLETE_PURE_CI")
    e.one("full_default_build_contract=build_contract", "complete_current_build_contract=build_contract")
    e.one("default_historical_parent_chain_rebuilt=True,",
          "historical_ancestor_cold_builds_claimed=False, actual_application_cold_builds=[2711,2757],")
    e.one("heptatorch.generator2757.default-ci.complete-qualification.v1",
          "heptatorch.common2757.generator131.complete-qualification.v1")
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
    value = types.ModuleType("generator2757_complete_original_final_ci_reader")
    value.__file__ = str(Path(__file__).resolve())
    value.__dict__.update(_CURRENT_BUILD=current_build, _FINAL_INVERSE=proof)
    exec(compile(body, value.__file__ + ":whole-original-final-reader", "exec", dont_inherit=True, optimize=0),
         value.__dict__)
    return value


if __name__ == "__main__":
    raise SystemExit(module().main())
