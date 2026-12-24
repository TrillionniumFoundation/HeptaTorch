#!/usr/bin/env python3
"""Unify complete closed original finite results on one two-cold build; no numerical execution."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

FIXED = json.loads("{\"schema\":\"heptatorch.public4019-reductions-scalar-composition.unified-readback-input.v1\",\"base\":{\"path\":\"tests/public_tensor_training_main3908_v1/common.py\",\"blob_sha\":\"e0977580621dbc7eea905ad0e0aabde87f81ce84\",\"bytes\":5097,\"sha256\":\"ccb6250952a74529adfa2b7683ccbd32d40509f4b017a2d14f36a5969f800ba0\"},\"supervisor\":{\"path\":\"continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py\",\"blob_sha\":\"68fdaa77e091c9357d97de5adb90718eeee4fd92\",\"bytes\":31530,\"sha256\":\"2e364fd0c4bdd03afcd0e41a18f7d619fff21c7d63bd6a83c09b0b77a93d3f9d\"},\"build_fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/common/fixture-input.json\",\"blob_sha\":\"2fe39389649fb7aaab5e65e43f63d18ac1ecd850\",\"bytes\":190214,\"sha256\":\"4bfde5a5539d8549700745680c041fa4ef4a7fd5b65484442b8a4e2873ad2270\"},\"candidate_source\":{\"blob_sha\":\"71227ddd093529ef2ff642cb6550646218dc04dc\",\"bytes\":13396449,\"sha256\":\"14e1d1975333f9586a18204b1ee163d6c0ea9118dc1e79870c718f92b9a2e897\"},\"candidate_component\":{\"path\":\"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/complete-component.json\",\"blob_sha\":\"0b16e21ffcbddcf08bb391baf3e460676bf3abdd\",\"bytes\":476708,\"sha256\":\"e07f420217f0c092853bccb4ec323dfdb3cf02bcca16873354a48194c372b844\"},\"public_source_fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/public-probe-relocations-v1/fixture-input.json\",\"blob_sha\":\"846cf790860b6b3c8423dcbc73e4741c42449689\",\"bytes\":271887,\"sha256\":\"840bd276fddf015a81942c6857da093bb965794f385e747c6f1cf1d6d2212907\"},\"public_runtime\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/public-probe-relocations-v1/candidate-tensors.py\",\"blob_sha\":\"cec6635048eade66b58ea186f505b3bddd78d7de\",\"bytes\":151092,\"sha256\":\"00b0f76029d7285a8aea873c78fb9a48e16291e03191390c577a6a4b9c38e383\"},\"joins\":{\"core\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/join_core_results.py\",\"blob_sha\":\"c562c08f3ebc3a0e57f09d2b53c370f6eb32f73c\",\"bytes\":19787,\"sha256\":\"964434f40c03d010987c5f41240638b9c63402d4d73650c863e8b530e9e418cb\"},\"public\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/join_f64_public_results.py\",\"blob_sha\":\"7dffcca57a502eb879d0fef37d4d39ee801a95f4\",\"bytes\":67423,\"sha256\":\"62d1551c6c993573733b13cc47b3d497e1cf346761df06910c461ee2c128a934\"},\"reductions\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/join_reduction_results.py\",\"blob_sha\":\"13a87a28d1037ab339cc826065f5cab49d4ab12a\",\"bytes\":41299,\"sha256\":\"87cad43a1dd49139ee3fd14b0efcae4bb20c352c05bf12b34aaee5aea55c67ce\"}},\"outer_inputs\":{\"core\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/core-collector-supervision-input.json\",\"blob_sha\":\"278e804c02bc74540baea23ef155f32b3b60c2a3\",\"bytes\":2892,\"sha256\":\"34f0ccfae95889b5f3425b7a6502e997c3da54d8fcd3d3f4ece9dad37d3d6c9e\"},\"public\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/public-collector-supervision-input.json\",\"blob_sha\":\"0da48c59b6eb784e20ab5cf2e17cb7f03636edb6\",\"bytes\":3388,\"sha256\":\"cce29b62cf51e409c0f22d0eaaf611b1f3c46b94ee5b68b9aa492a67149bcba1\"},\"reductions\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/reductions-collector-supervision-input.json\",\"blob_sha\":\"3e032042efc8f614bcd344efab436e71a21bc2cd\",\"bytes\":3533,\"sha256\":\"9e5f3b24423712cf7c0e4a4e3ea6e1ac1d010745ec1861b30030ec4f9e0e32b2\"}},\"collectors\":[{\"key\":\"core_mean\",\"outer\":\"core\",\"selector\":\"union_mean\",\"supervision\":\"mean/collector-supervision\",\"collection\":\"mean/qualification\",\"call_form\":null},{\"key\":\"core_typed\",\"outer\":\"core\",\"selector\":\"union_typed\",\"supervision\":\"typed/collector-supervision\",\"collection\":\"typed/qualification\",\"call_form\":null},{\"key\":\"public_mean_tensor\",\"outer\":\"public\",\"selector\":\"f64_mean_order_union_public_mean\",\"supervision\":\"public-collectors-source/mean/supervision-tensor\",\"collection\":\"public-collectors-source/mean/qualification-tensor\",\"call_form\":\"tensor\"},{\"key\":\"public_mean_functional\",\"outer\":\"public\",\"selector\":\"f64_mean_order_union_public_mean\",\"supervision\":\"public-collectors-source/mean/supervision-functional\",\"collection\":\"public-collectors-source/mean/qualification-functional\",\"call_form\":\"functional\"},{\"key\":\"public_interfaces\",\"outer\":\"public\",\"selector\":\"f64_mean_order_union_public_interfaces\",\"supervision\":\"public-collectors-source/interfaces/collector-supervision\",\"collection\":\"public-collectors-source/interfaces/qualification\",\"call_form\":null},{\"key\":\"f32_mean100\",\"outer\":\"reductions\",\"selector\":\"public4019_f32_mean100\",\"supervision\":\"reduction-collectors-source/f32/collector-supervision\",\"collection\":\"reduction-collectors-source/f32/qualification\",\"call_form\":null},{\"key\":\"arg164_scalar29\",\"outer\":\"reductions\",\"selector\":\"public4019_arg164_scalar29\",\"supervision\":\"reduction-collectors-source/arg/collector-supervision\",\"collection\":\"reduction-collectors-source/arg/qualification\",\"call_form\":null}],\"owner_source\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/owners.hepta\",\"blob_sha\":\"8438302f616cb34c2ff245ce0839422509a3fb73\",\"bytes\":49169,\"sha256\":\"97deafd2dd8161954ac4949247b48346d617e0ac929dc129d30791e6599a145e\"},\"owner_component\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/owner-metadata-component.json\",\"blob_sha\":\"a7f3d5c089fc45af60d4e0cbee08f73a8dc2643f\",\"bytes\":44146,\"sha256\":\"66a44e4573658e7fe42e2b4001cd9bf3e18c488bc4352ce51cbd3ce77902adc1\"},\"complete_unit_inputs\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/complete-64-unit-inputs.json\",\"blob_sha\":\"ef86ee20a394baf1a5fe5c876ca7ede1884b05bf\",\"bytes\":152900,\"sha256\":\"c5be0a8852991322c5891abb1fee2ca344f99bf42aa783232db24e558b568e60\"}}")

def need(value,message):
    if not value:
        raise ValueError("complete union native join: "+message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),
                bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def physical(info):
    return tuple(getattr(info,k) for k in
        ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"))


def whole(path,pin=None):
    path=Path(path).absolute()
    need(path.resolve(strict=True)==path and path.is_file() and not path.is_symlink(),"canonical whole input")
    before=path.stat()
    raw=path.read_bytes()
    need(physical(before)==physical(path.stat()) and len(raw)==before.st_size,"complete stable EOF")
    observed=identity(raw)
    if pin is not None:
        need(all(observed[k]==pin[k] for k in ("bytes","sha256")),"whole pinned identity")
        if "blob_sha" in pin:
            need(observed["blob_sha"]==pin["blob_sha"],"whole Git blob identity")
    return raw,dict(path=str(path),identity=observed)


def fixed(root, pin):
    path = Path(pin["path"])
    need(not path.is_absolute() and path.as_posix() == pin["path"] and ".." not in path.parts,
         "closed fixed repository path")
    return whole(root / path, pin)[0]


def module(root, pin, label):
    raw = fixed(root, pin)
    value = types.ModuleType("unified_4019_" + label)
    value.__file__ = str(root / pin["path"])
    exec(compile(raw, value.__file__, "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(fixed(root, pin) == raw, "whole source module remains unchanged")
    return value


def same_record(left, right):
    return left["path"] == right["path"] and all(
        left["identity"][name] == right["identity"][name] for name in ("bytes", "sha256"))


def validate_structure(root):
    contexts = {name: module(root, pin, name) for name, pin in FIXED["joins"].items()}
    outer = {name: json.loads(fixed(root, pin)) for name, pin in FIXED["outer_inputs"].items()}
    fixed(root, FIXED["build_fixture"])
    fixed(root, FIXED["public_source_fixture"])
    fixed(root, FIXED["public_runtime"])
    for role in ("owner_source","owner_component","complete_unit_inputs"):
        fixed(root,FIXED[role])
        need(contexts["core"].FIXED[role]==FIXED[role],
             "complete current Owner binding in the independently admitted core join")
    base = module(root, FIXED["base"], "physical_common")
    wrapper = module(root, FIXED["supervisor"], "original_outer")
    need(contexts["core"].FIXED["build_fixture"] == FIXED["build_fixture"]
         and contexts["core"].FIXED["candidate_source"] == FIXED["candidate_source"]
         and contexts["core"].FIXED["candidate_component"] == FIXED["candidate_component"]
         and contexts["reductions"].FIXED["build_fixture"] == FIXED["build_fixture"]
         and contexts["reductions"].FIXED["public_source_fixture"] == FIXED["public_source_fixture"],
         "whole core and public reductions remain bound to the same export-closed build")
    for name, value in outer.items():
        need(value["wrapper"] == FIXED["supervisor"]
             and value["limits"] == dict(execution_seconds=3600, cleanup_seconds=30, seal_seconds=60)
             and value["claim_boundary"]["original_child_timeouts_seconds"] == [600,600,600],
             "unchanged actual13-tested outer and all original child deadlines")
        for row in value["collectors"]:
            fixed(root, row["driver"])
            fixture = json.loads(fixed(root, row["fixture"]))
            need(fixture["programs"]["driver"] == row["driver"]
                 and fixture["build_fixture"] == FIXED["build_fixture"],
                 "each exact complete collector retains the common build fixture")
            if name != "core":
                need(fixture["public_source_fixture"] == FIXED["public_source_fixture"]
                     and fixture["candidate"] == FIXED["public_runtime"],
                     "every public finite suite uses the same strict canonical Runtime")
    need(len(FIXED["collectors"]) == 7
         and len({row["key"] for row in FIXED["collectors"]}) == 7
         and len({row["collection"] for row in FIXED["collectors"]}) == 7
         and len({row["supervision"] for row in FIXED["collectors"]}) == 7,
         "seven separate original calls and seven distinct complete output directories")
    for row in FIXED["collectors"]:
        need(sum(item["key"] == row["selector"] for item in outer[row["outer"]]["collectors"]) == 1,
             "exactly one independently fixed collector selector")
    return contexts, outer, base, wrapper


def original_fact(base, path, fact=None):
    raw, current = base.whole(path, None if fact is None else fact["identity"])
    need(fact is None or current == fact, "entire original physical report remains identical")
    return base.decode(raw), current


def verify_outer(root, scope, descriptor, plan, wrapper, base):
    directory = scope / descriptor["supervision"]
    collection = scope / descriptor["collection"]
    raw, fact = wrapper.whole_small(directory / "outer-receipt.json")
    report = json.loads(raw)
    selected = next(row for row in plan["collectors"] if row["key"] == descriptor["selector"])
    context = report["fixed_context"]
    need(report["status"] == "PASS_BOUNDED_ORIGINAL_COLLECTOR_EXECUTION"
         and report["exit_code"] == 0 and report["timed_out"] is False
         and report["complete_cleanup_errors"] == []
         and report["fixed_limits"] == plan["limits"]
         and context["selected_collector"] == selected
         and context["original_collector_output"] == str(collection)
         and context["original_child_timeouts_seconds"] == [600,600,600]
         and context["no_original_case_or_guard_changes"] is True,
         "the entire selected original collector and descendants completed within original bounds")
    for key in ("complete_input","complete_wrapper"):
        source_fact = context[key]
        raw, again = wrapper.whole_small(source_fact["path"], source_fact["identity"])
        need(again == source_fact, "complete physical original supervisor source unchanged")
    need(context["complete_input"]["path"] == str(root / FIXED["outer_inputs"][descriptor["outer"]]["path"])
         and context["complete_wrapper"]["path"] == str(root / FIXED["supervisor"]["path"]),
         "original supervisor used the exact fixed input and wrapper")
    argv = context["original_argv"]
    need(report["argv"] == argv and argv[1:4] == ["-I","-S","-B"]
         and argv[5] == "collect" and (root / argv[4]).resolve(strict=True) == root / selected["driver"]["path"]
         and wrapper.option(argv, "--fixture-sha256") == selected["fixture"]["sha256"]
         and Path(wrapper.option(argv, "--repository")).resolve(strict=True) == root
         and Path(wrapper.option(argv, "--output")).resolve(strict=True) == collection
         and Path(wrapper.option(argv, "--build")).resolve(strict=True) == scope / "native",
         "exact original collect mode, complete fixture and one physical build")
    if descriptor["call_form"] is None:
        need("--call-form" not in argv, "this original collector has no public mean call-form option")
    else:
        need(wrapper.option(argv, "--call-form") == descriptor["call_form"],
             "both original real public mean call forms are retained separately")
    sealed = report["complete_stream_sealing"]
    need(sealed["status"] == "COMPLETE_ORIGINAL_RAW_STREAMS",
         "all original collector raw streams were sealed after process termination")
    saved = sealed["complete_manifest"]
    raw, observed_fact = wrapper.whole_small(directory / "complete-stream-seal.json", saved["fact"]["identity"])
    need(observed_fact == saved["fact"], "entire original physical seal remains identical")
    observed = json.loads(raw)
    need(observed == saved["value"] and set(observed["complete_streams"]) == {"stdout","stderr"},
         "whole original seal and both complete output streams")
    streams = {}
    for name, prior in observed["complete_streams"].items():
        path = directory / ("collector." + name)
        need(prior["path"] == str(path), "exact original complete raw stream")
        streams[name] = wrapper.stream_fact(path, prior["physical"])
        need(streams[name] == prior, "all raw collector bytes reread to EOF after termination")
    return dict(key=descriptor["key"], complete_outer=fact, complete_seal=observed_fact,
                complete_streams=streams, original_output=str(collection),
                exact_original_collector=selected, public_call_form=descriptor["call_form"])


def verify_join_reports(root, scope, base):
    paths = dict(core=scope / "core-joint-qualification.json",
                 public=scope / "public-collectors-source/public-joint-qualification.json",
                 reductions=scope / "reduction-collectors-source/reduction-joint-qualification.json")
    values, facts = {}, {}
    for name, path in paths.items():
        values[name], facts[name] = original_fact(base, path)
    C, P, R = (values[name] for name in ("core","public","reductions"))
    need(C["status"] == "PASS_ACTUAL_UNION_BOTH_ORIGINAL_SUITES_ONLY"
         and C["strict_comparisons"] == 282 and C["native_only_controls"] == 58
         and C["original_empty_Owner_proofs"] == 34 and C["cold_builds"] == 2
         and C["all_original_numerical_predicates_retained"] is True
         and C["production_admission_granted"] is False,
         "both original core finite suites and actual strict admissions completely validated")
    need(P["status"] == "PASS_PUBLIC_MEAN_AND11_INTERFACES_452_STRICT_COMPARISONS_100_CONTROLS_10_EMPTY_OWNERS"
         and P["primary_present"] is False and P["errors"] == []
         and P["all_read_inputs_unchanged_after_join"] is True
         and len(P["complete_comparisons"]) == P["actual_native_paired_cases"] == 452
         and len(P["complete_native_controls"]) == P["actual_native_only_controls"] == 100
         and len(P["complete_empty_Owner_proofs"]) == P["complete_original_empty_Owner_proofs"] == 10,
         "both real public mean forms and all11 interfaces retain whole original validation")
    need(R["status"] == "PASS_ACTUAL_F32_MEAN100_ARG164_AND_SCALAR29_COMPLETE_SUITES_ONLY"
         and R["primary_present"] is False and R["complete_retention_errors"] == []
         and R["original_collector_reexecuted"] is False and R["original_suite_reexecuted"] is False
         and R["original_full_regions_compiled"] == 4 and R["region_statements_executed"] is True
         and R["actual_numeric_execution_qualified"] is True,
         "complete original F32/arg/scalar results independently reread with unchanged comparators")
    for report in (C,P,R):
        need(report["full_PyTorch_qualification"] is False, "finite results cannot register the full contract")
    built, build_fact = original_fact(base, scope / "native/build/result.json")
    need(same_record(C["complete_build"], build_fact)
         and P["common_build_report"] == R["common_build_report"] == build_fact
         and P["common_candidate_profile"] == R["common_profile"]
         and P["common_candidate_profile"]["build"] == str(scope / "native")
         and P["common_candidate_profile"]["fixture"] == FIXED["public_source_fixture"]
         and C["source"] == built["candidate_source"] == FIXED["candidate_source"]
         and C["image"] == P["common_candidate_profile"]["native"] == built["image"]
         and built["fixture_input"] == {key:FIXED["build_fixture"][key] for key in ("bytes","sha256")}
         and built["actual_cold_processes"] == 130 and len(built["cold"]) == 2
         and len(built["private_probe_preparation_processes"]) == 2
         and built["source_qualification"]["union_component"] == FIXED["candidate_component"]
         and built["schema"] == "heptatorch.f64-metadata-owner-preservation.actual-build.v1"
         and built["status"] == "PASS_F64_METADATA_OWNER_SUCCESSOR_TWO_COLD_AND_ORIGINAL_PROBE_PREPARATION"
         and built["original_production_owners_unchanged"] is False
         and built["exact_owner_successor_verified"] is True
         and built["owner_component"] == FIXED["owner_component"]
         and built["source_qualification"]["complete_unit_inputs"] == FIXED["complete_unit_inputs"]
         and built["all63_predecessor_non_owner_units_unchanged"] is True,
         "all seven original calls bind one exact physical two-cold export-closed build")
    for side, cold in zip(("a","b"),built["cold"],strict=True):
        need(len(cold["complete_objects"]) == 64 and cold["image"] == built["image"],
             "both original complete64-unit cold builds")
        base.whole(scope / "native/build/cold" / side / "heptatorch", built["image"])
    t = R["complete_totals"]
    pairs = C["strict_comparisons"] + len(P["complete_comparisons"]) + t["comparisons"]
    controls = C["native_only_controls"] + len(P["complete_native_controls"]) + t["native_controls"]
    owners = C["original_empty_Owner_proofs"] + len(P["complete_empty_Owner_proofs"]) + t["empty_Owner_proofs"]
    natives = C["actual_native_Runtime_processes"] + P["actual_native_Runtime_processes"] + t["native_Runtime_processes"]
    refs = C["actual_Torch_reference_processes"] + P["actual_Torch_reference_processes"] + t["fixed_reference_processes"]
    need((pairs,controls,owners,natives,refs) == (1320,180,74,14,7),
         "finite aggregate populations derive from complete separately validated original rows")
    for name, fact in facts.items():
        original_fact(base, paths[name], fact)
    return dict(complete_original_join_reports=facts, complete_common_build=build_fact,
                common_public_profile=P["common_candidate_profile"], candidate_source=C["source"],
                actual_native_image=C["image"], strict_comparisons=pairs, native_only_controls=controls,
                original_empty_Owner_proofs=owners, actual_native_Runtime_processes=natives,
                actual_Torch_reference_processes=refs, cold_builds=2, complete_units_per_cold=64,
                compiler_and_session_linker_processes=130, original_owner_preparation_processes=2)


def main():
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and __debug__ and not sys.flags.optimize, "actual isolated unoptimized CPython3.12")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("mode", choices=("source","join"))
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--scope", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root, output = args.repository.absolute(), args.output.absolute()
    need(root.resolve(strict=True) == root == Path.cwd().resolve(strict=True)
         and output.resolve() == output and not output.exists(), "exact current repository and fresh receipt")
    output.parent.mkdir(parents=True, exist_ok=True)
    report = dict(schema="heptatorch.public4019-reductions-scalar-composition.unified-readback.v1",
        status="ENTERED", mode=args.mode, actual_CPython=True, actual_native_in_join=False,
        actual_Torch_in_join=False, actual_HIA_compiler_in_join=False, live_process_or_memory_access=False,
        original_collector_reexecuted=False, original_suite_reexecuted=False,
        historical_results_transferred=False, numerical_tolerance_used=False,
        production_admission_granted=False, full_PyTorch_qualification=False,
        complete_fixed_inputs=FIXED, complete_outer_collectors=[], complete_retention_errors=[],
        primary_present=False)
    primary, base = None, None
    try:
        contexts, outer, base, wrapper = validate_structure(root)
        if args.mode == "source":
            report.update(status="PASS_ACTUAL_CPYTHON_UNIFIED_READBACK_SOURCE_ONLY",
                          complete_join_programs_imported=3, actual_original_supervisor_imported=True,
                          exact_collector_invocations=7, exact_finite_suite_families=7,
                          actual_numeric_execution_qualified=False)
        else:
            need(args.scope is not None, "explicit same-execution unified output scope")
            scope = args.scope.absolute()
            need(scope.resolve(strict=True) == scope and scope.is_dir(), "one physical current output scope")
            output.relative_to(scope)
            result = verify_join_reports(root, scope, base)
            for descriptor in FIXED["collectors"]:
                report["complete_outer_collectors"].append(verify_outer(
                    root, scope, descriptor, outer[descriptor["outer"]], wrapper, base))
            need(len(report["complete_outer_collectors"]) == 7,
                 "all seven bounded original collector invocations have complete stopped-output seals")
            report.update(result, status="PASS_ACTUAL_SEVEN_FINITE_SUITES_ONE_TWO_COLD_IMAGE_ONLY",
                          exact_collector_invocations=7, exact_finite_suite_families=7,
                          original_public_mean_call_forms=["tensor","functional"],
                          scalar29_uses_original_arg164_Runtime=True,
                          later_integer_axis_semantic_successor_included=True,
                          old_three_F32_domain_refusals_claimed_passed=False,
                          actual_numeric_execution_qualified=True)
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_COMPLETE_UNIFIED_READBACK"
        report["complete_primary"] = dict(type=type(error).__qualname__, message=str(error),
                                          traceback="".join(traceback.format_exception(error)))
    finally:
        report["primary_present"] = primary is not None
        raw = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False)+"\n").encode("utf-8")
        need(len(raw) <= 2*(1<<20), "complete compact joint receipt with every full evidence file separately retained")
        with output.open("xb") as stream:
            need(stream.write(raw) == len(raw), "whole joint receipt retained")
        need(output.read_bytes() == raw, "entire joint receipt readback")
    if primary is not None:
        raise primary
    print(json.dumps(dict(status=report["status"], mode=args.mode,
                          full_PyTorch_qualification=False, production_admission_granted=False),sort_keys=True),
          flush=True)


if __name__ == "__main__":
    main()
