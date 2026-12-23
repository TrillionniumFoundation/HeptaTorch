"""Read back this candidate's real source, objects, ELF and stack before a new Owner.

This module grants only permission to execute the isolated finite candidate.
It never transfers the old image's numerical qualification to this image.
"""
import collections
import hashlib
import json
import os
from pathlib import Path
import struct
import sys
import types

FIXED = json.loads(r'''{"base_source":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/contract.json","blob_sha":"191540daad5585891282fffd02662cdc661b0a61","bytes":252799,"sha256":"8de57c1a1b4e30bb846f90b6539b247959f848c11103aa40dc98ff7fc207dd7c"},"base_native":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/contract.json","blob_sha":"cc4d4d03dbe5f6819a106dcf1a928ae9e6e449f1","bytes":242068,"sha256":"5e0e2cbe56ef25b3b8df551092625f1a8e9505f2a1053759f9f6a7ebe5d92e51"},"base_SOURCE_snapshot":"a24b1caec67232f57cc04624359bfe0aac4e1707","candidate_component":{"path":"continuation/typed_permute_f64_mean_ad_union_v1/complete-component.json","blob_sha":"e5207ffe766aa087ae8cd138072044e3f84db116","bytes":361985,"sha256":"c26841136024b51d834d1e97a53269cfd2c255c9a4ff59248793472ddc62d0ff"},"source_construction":{"path":"continuation/typed_permute_f64_mean_ad_union_v1/construction.json","blob_sha":"ef534450713d07c94f992529bfa833fa79584437","bytes":267518,"sha256":"4cf006ef6f109af2704ce59dc3a947bfeebca41740043780a613759de043bde5"},"prepare":{"path":"continuation/typed_permute_f64_mean_ad_union_v1/native-qualification-v1/prepare.py","blob_sha":"87e19a62bb27e35c049ddee65142b1a61b8efbd4","bytes":22224,"sha256":"9288a47e6d56610533ded09ad368816bafcfb8035e9c2e41edebc9238b61a8a1"},"build":{"path":"continuation/typed_permute_f64_mean_ad_union_v1/native-qualification-v1/build.py","blob_sha":"944ca5f26e5451b651727d7f10e4f345627a525c","bytes":19200,"sha256":"ac6e2fe3338efb8f1b1cb79d52c79e2d302f9440f3c2549d27ff5bf3e59a763b"},"runtime_base":{"path":"tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/tensors.py","blob_sha":"62d744f943d07914be10c18de2b037db9da32a20","bytes":123475,"sha256":"40eb8aa86ff98d33844865965eb48d8f29743fb7724080ea9e1c70c6835cd6b2"},"source_spec":{"path":"tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/profiles/training-source-spec.json","blob_sha":"01feed809f78099c72bc3e1a2440ce8825f97936","bytes":28872,"sha256":"1537fb181e09f0f3b95321210f56a342826367039fcc2e4fd169cb55dbe27dbe"},"public_contract":{"path":"tools/public_tensor_training_f64_mse_reductions_v1/contract.json","blob_sha":"efb834fdccb5c1a2dc2b74e6a41fba536025bbe6","bytes":123710,"sha256":"ac0e20b5a0ccef148c5018ac92c6f265e4f21dc6a979c5a46826c5aba985df83"},"dependencies":{"common":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/common.py","blob_sha":"dff5f44377b2885f8fa7ec3256d3b9281aa877c7","bytes":5155,"sha256":"3f5c43d2c271a51059d29fd159d96da68ab0730be966a6c5efd3e0b68b560605"},"original_native_build":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/build.py","blob_sha":"98a207784c950d1b7a7a4c94b298208226e9644a","bytes":18874,"sha256":"e3cd56079122f0f10642a4d3897943027d6c4176ffcabe5eba98b2a76b225efa"},"portable":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/portable.py","blob_sha":"2c5fc4ea5d306941ad89de7f2f9a0a95659191eb","bytes":18797,"sha256":"9182c60bff15e42343438154b2e771caff311241e57f2286b163d91f9037957d"},"elf":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/elf.py","blob_sha":"7b404252f59eabee931295419c75c4278f75acf4","bytes":7884,"sha256":"2c2379090d65db6bc6671ac0f607ce38e9895141daf72fb514f606a3e0b4af90"},"original_native_run":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/run.py","blob_sha":"da1b592235d3389bb39886530365674717c8e044","bytes":19680,"sha256":"3bf3a0493dad89d421a4a9fa66c20c25359e19a29df450a2681931108947ec9f"},"observer":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/observer.py","blob_sha":"2fa6da932ecff4e0134782bf75b88d13f0554129","bytes":4624,"sha256":"fd7153991c0453d455c222c7bf6d8fb2c517dfe2e06afa4d162d5cc66b2af76b"},"owner_client":{"blob_sha":"be3c2f608bea3971be3e0bd72a1322f5f64f2106","bytes":9780,"path":"tests/differentiable_view_native_review/owner_client.py","sha256":"dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"},"wire":{"blob_sha":"89bae4e52991554e40824eb4abdafe2f6f9a29b7","bytes":4215,"path":"tests/differentiable_view_native_review/protocol.py","sha256":"7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"},"memory_observer":{"blob_sha":"6415e3e76c81a65e166edeacbcdbdfbeb94e8c1e","bytes":6156,"path":"tests/rankn_tensor/observer.py","sha256":"59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547"},"stack_inspector":{"blob_sha":"1212da145674c3dd3f2afcd319d02a38b5cf9bc6","bytes":4962,"path":"tools/stack_budget/inspect_stack.py","sha256":"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"},"supervisor":{"blob_sha":"d4341ebeaea9423433f92b1ea19807445a843724","bytes":9586,"path":"tests/current_runtime_process.py","sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"},"candidate_typed_calls":{"path":"continuation/f64_mean_ad_v1/native-qualification-v1/typed_calls_4012.py","blob_sha":"6ccbe4806fe70214c2f3f5bf6b13ab097bed485a","bytes":3731,"sha256":"26a7fc7ae25f356525fa523b1c69b14fe7f835c1c6fcdb09f64b93525fb2ffce"},"union_source_admission":{"path":"continuation/typed_permute_f64_mean_ad_union_v1/native-qualification-v1/source_admission.py","blob_sha":"0e11b1d33a351f4b68dd7940ccbd7f1366e8d226","bytes":25535,"sha256":"383f744d99ee44a38a062503c3782fe9fc1532591f034c2cb6be6b58ef404a2d"}},"native_tools":{"compiler":{"bytes":729088,"sha256":"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"},"runtime_linker":{"bytes":421888,"sha256":"083667843c5ff479e5a282c0fc5053c75257c696291a4c9baf4f2ad0de2bee89"},"session_linker":{"bytes":450560,"sha256":"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"}},"candidate_source":{"blob_sha":"fb04edb4b5f06e2dd263458b5378da51ca63c7c1","bytes":13364372,"sha256":"412441fae984de865fa50ff3dfa1c28e440b6211ffc46730d5ab88a540fdcda8"},"main":{"core_functions":4012,"native_definitions":4040,"global_exports":4023,"signatures":9763,"external_declarations":5723,"all_calls":45408,"external_calls":31837,"objects":64},"probe":{"all_calls":45416,"external_calls":31844,"native_definitions":4041,"owner_probe":{"blob_sha":"d644a804b8fbf269936b80ca5a434d4832ca6135","bytes":28887,"sha256":"871ca32819110c51542ae339976ca52d6bbc335303ab0d2f7141acdff55a869d"}},"union_source_inputs":{"path":"continuation/typed_permute_f64_mean_ad_union_v1/native-qualification-v1/source-input.json","blob_sha":"b633308523fa71ee0b394da79cfc2a36a05b5f21","bytes":4817,"sha256":"1ddfb18cfd376a065d53c2fd1b8bca636e33ced42b43300c973191a09d411f24"},"build_fixture":{"path":"continuation/typed_permute_f64_mean_ad_union_v1/native-qualification-v1/fixture-input.json","blob_sha":"807a2e17d9597a1a05dcf37f0d5b74f43a68fa75","bytes":97473,"sha256":"282eb8ff36632b3ea47dac4a66caa26e9c16201a728d24392ced7ba419e3166e"},"parent_suites":{"mean":{"plan":{"path":"continuation/f64_mean_ad_v1/native-qualification-v1/case-plan.json","blob_sha":"25672e1bf7ee984e5742c304b9314332e6d68452","bytes":50520,"sha256":"df054336062175aa30fdd3ee8df7a6c855a9cc9c1bb403a190bfc38337ea1033"},"suite":{"path":"continuation/f64_mean_ad_v1/native-qualification-v1/suite.py","blob_sha":"a6328cca962eea610459cc7da4adf4f5d5d81a62","bytes":47754,"sha256":"5266e8357b545790aec1e26d8e7de3ea4b35a5ed4af0d6754295900cb99c2fca"},"native_adapter":{"path":"continuation/f64_permute_gradient_layout_v1/version-native-qualification-v1/native_adapter.py","blob_sha":"d83fbddd6567070bd500fa399cae40b15b319800","bytes":17542,"sha256":"ca054d555bf0ad50439c250f83e7b394f0ff0ee774899decd615ae5ce73c6c77"},"paired_cases":71,"native_only_controls":14},"typed":{"plan":{"path":"continuation/typed_permute_noad_v1/native-qualification-v1/actual-plan.json","blob_sha":"7c78876be41c0f9be3addcc0ebeb4dbb629452d1","bytes":142467,"sha256":"8da2e0dbde58e834e086f8ad6f6c6ca47b70b336daeb7c6a0cc707e2bd9df10f"},"suite":{"path":"continuation/typed_permute_noad_v1/native-qualification-v1/actual_suite.py","blob_sha":"8684405b1b38638dc2acc1e7d7df621bafbe03fa","bytes":26283,"sha256":"54c6c07748de831d38d6ece9209e57ceaafbefa4e6cc3f75eb2c99b48fca918f"},"native_adapter":{"path":"continuation/typed_permute_noad_v1/native-qualification-v1/native_adapter.py","blob_sha":"d27acbc84a946254d4330e04ea0b862b0fa3e4ae","bytes":17524,"sha256":"4170e135343d9d6819c2c1a9baaa63296fa0de47bc463b791115c3c99e5375ec"},"paired_cases":70,"native_only_controls":15}},"parent_fixtures":{"mean":{"path":"continuation/f64_mean_ad_v1/native-qualification-v1/fixture-input.json","blob_sha":"d2a9ed5fb6575077ec785264b37b015a33ec4d11","bytes":68095,"sha256":"c03f2da74e08ff08bb165291caee8164923d98468f5d6a5dd9b9d11ef773ced8"},"typed":{"path":"continuation/typed_permute_noad_v1/native-qualification-v1/fixture-input.json","blob_sha":"a3294e1e1f4d0e8da0d6fc4105470ddc09e78a0d","bytes":43162,"sha256":"c9c20aa3a4906058ce8be33416bed435b3429ad0bd6f72aa13b9468a5d732786"}}}''')
PREFIX = "continuation/typed_permute_f64_mean_ad_union_v1/native-qualification-v1/"


def need(ok, message):
    if not ok:
        raise ValueError("Typed permute and F64 mean AD union candidate admission: " + message)


def whole(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def wanted(pin):
    return {key:pin[key] for key in ("blob_sha", "bytes", "sha256")}


def canonical(path, directory=False):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path and not path.is_symlink()
         and (path.is_dir() if directory else path.is_file()), "canonical complete input")
    return path


def admit(build, repository, side, package, dtype_runtime):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and __debug__ and side in ("a", "b"), "original isolated CPython and cold side")
    root, build, package = canonical(repository, True), canonical(build, True), canonical(package, True)
    common_path = root / FIXED["dependencies"]["common"]["path"]
    common_raw = common_path.read_bytes()
    need(whole(common_raw) == wanted(FIXED["dependencies"]["common"]), "entire original native custody source")
    C = types.ModuleType("f64_mean_ad_candidate_custody")
    C.__file__ = str(common_path)
    exec(compile(common_raw, str(common_path), "exec", dont_inherit=True, optimize=0), C.__dict__)
    inputs = C.Inputs()
    inputs.bind(common_path, FIXED["dependencies"]["common"])
    def bind(pin):
        value = inputs.bind(C.relative(root, pin["path"]), pin)
        need(whole(value) == wanted(pin), "whole fixed Git/source identity " + pin["path"])
        return value
    def module(pin, name):
        bind(pin)
        return inputs.module(C.relative(root, pin["path"]), pin, name)
    profile_raw = inputs.bind(package / "profiles/typed-permute-mean-union-runtime.json")
    profile = C.decode(profile_raw)
    need(set(profile) == {"schema", "status", "fixture", "native_repository", "build",
                          "source_directory", "base_source_directory", "original_native_contract",
                          "active_native_sha256", "dtype_runtime_directories", "source", "native",
                          "complete_build_report", "old_image_qualification_transferred"}
         and profile["schema"] == "heptatorch.typed-permute-f64-mean-ad-union.isolated-runtime-profile.v1"
         and profile["status"] == "ACTUAL_CANDIDATE_BUILD_ONLY_PENDING_THIS_PUBLIC_SUITE"
         and profile["native_repository"] == str(root) and profile["build"] == str(build)
         and profile["source"] == FIXED["candidate_source"]
         and profile["old_image_qualification_transferred"] is False,
         "closed explicit candidate-only runtime profile")
    need(profile["fixture"]["path"] in (PREFIX + "mean-fixture-input.json", PREFIX + "typed-fixture-input.json"),
         "fixed original suite fixture roles for the common union image")
    fixture_raw = bind(profile["fixture"])
    I = C.decode(fixture_raw)
    need(I["schema"] == "heptatorch.typed-permute-f64-mean-ad-union.native-suite-fixture-input.v1"
         and I["status"] == "PENDING_ACTUAL_SOURCE_AND_NATIVE"
         and I["base_SOURCE_snapshot"] == FIXED["base_SOURCE_snapshot"], "fixed candidate fixture scope")
    suite_key = "mean" if profile["fixture"]["path"].endswith("/mean-fixture-input.json") else "typed"
    parent = FIXED["parent_suites"][suite_key]
    need(I["suite_key"] == suite_key and I["parent_suite_fixture"] == FIXED["parent_fixtures"][suite_key]
         and I["plan"] == parent["plan"] and I["programs"]["suite"] == parent["suite"]
         and I["programs"]["native_adapter"] == parent["native_adapter"]
         and I["paired_cases"] == parent["paired_cases"]
         and I["native_only_controls"] == parent["native_only_controls"]
         and I["build_fixture"] == FIXED["build_fixture"]
         and I["union_source_inputs"] == FIXED["union_source_inputs"],
         "both original whole suites and separate common build fixture")
    bind(FIXED["parent_fixtures"][suite_key])
    build_fixture_raw = bind(FIXED["build_fixture"])
    build_I = C.decode(build_fixture_raw)
    need(build_I["schema"] == "heptatorch.typed-permute-f64-mean-ad-union.native-fixture-input.v1"
         and build_I["status"] == "PENDING_ACTUAL_SOURCE_AND_NATIVE"
         and build_I["candidate_component"] == FIXED["candidate_component"]
         and build_I["source_construction"] == FIXED["source_construction"]
         and build_I["union_source_inputs"] == FIXED["union_source_inputs"],
         "the common build is explicitly the union source, with both parent routes")
    for key in ("base_source", "base_native", "candidate_component", "source_construction",
                "runtime_base", "source_spec", "public_contract", "native_tools"):
        need(I[key] == FIXED[key], "exact source-owned candidate role " + key)
    for role in ("prepare", "build"):
        need(I["programs"][role] == FIXED[role], "fixed complete candidate producer " + role)
        bind(FIXED[role])
    for role, pin in FIXED["dependencies"].items():
        need(I["dependencies"][role] == pin, "fixed original complete dependency " + role)
        bind(pin)
    helper_raw = inputs.bind(Path(__file__).resolve(strict=True), I["programs"]["qualifier"])
    need(whole(helper_raw) == wanted(I["programs"]["qualifier"]), "this whole candidate qualifier")
    runtime_raw = inputs.bind(package / "tensors.py", I["programs"]["runtime_candidate"])
    runtime_component = C.decode(bind(I["runtime_loading_component"]))
    original_runtime = bind(FIXED["runtime_base"])
    need(runtime_component["schema"] == "heptatorch.typed-permute-f64-mean-ad-union.complete-runtime-loading-component.v1"
         and runtime_component["before"]["source"].encode("utf-8") == original_runtime
         and runtime_component["after"]["source"].encode("utf-8") == runtime_raw
         and runtime_component["changed_methods"] == ["Runtime._load"]
         and runtime_component["qualifier"] == I["programs"]["qualifier"]
         and whole(runtime_raw) == wanted(I["programs"]["runtime_candidate"]),
         "whole isolated loading layer and all original Tensor operations")
    edit = runtime_component["edit"]
    offset = edit["offset"]
    old, new = edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
    need(type(offset) is int and original_runtime[offset:offset+len(old)] == old
         and runtime_raw[offset:offset+len(new)] == new
         and original_runtime[:offset] + new + original_runtime[offset+len(old):] == runtime_raw
         and runtime_raw[:offset] + old + runtime_raw[offset+len(new):] == original_runtime,
         "one complete Runtime loading body forward and inverse")
    spec_raw = inputs.bind(package / "profiles/training-source-spec.json", FIXED["source_spec"])
    need(whole(spec_raw) == wanted(FIXED["source_spec"]), "original helper/spec identity retained separately")
    base_spec = C.decode(spec_raw)
    P = C.decode(bind(FIXED["public_contract"]))
    for rel, pin in P["installed_package"].items():
        original = bind(pin)
        target = package.parent / rel
        if rel == "heptatorch/tensors.py":
            need(inputs.bind(target, I["programs"]["runtime_candidate"]) == runtime_raw,
                 "only loading body differs in the candidate package")
        else:
            need(inputs.bind(target, pin) == original, "all other original package bytes unchanged")
    source = canonical(profile["source_directory"], True)
    base_source = canonical(profile["base_source_directory"], True)
    original_native_path = canonical(profile["original_native_contract"])
    original_native_raw = inputs.bind(original_native_path, FIXED["base_native"])
    need(whole(original_native_raw) == wanted(FIXED["base_native"]), "whole original preactivation contract")
    original_native = C.decode(original_native_raw)
    active_native = C.contract(profile["active_native_sha256"], inputs)
    changed = {"native_execution_enabled", "status", "actual_source_qualification"}
    need({k:v for k,v in active_native.items() if k not in changed}
         == {k:v for k,v in original_native.items() if k not in changed}
         and active_native["source_contract"] == FIXED["base_source"]
         and active_native["tools"] == FIXED["native_tools"],
         "baseline activation only changes the original three SOURCE fields")
    builder = module(FIXED["build"], "f64_mean_ad_fixed_actual_build")
    spec, B, source_admission = builder.admit_candidate(
        build_I, build_fixture_raw, source, base_source, active_native, inputs)
    need(spec["candidate_source"] == FIXED["candidate_source"]
         and source_admission["native_qualification_granted"] is False
         and source_admission["union_component"] == FIXED["candidate_component"]
         and source_admission["union_source_inputs"] == FIXED["union_source_inputs"]
         and type(source_admission["complete_union_parent_SOURCE"]) is dict,
         "current complete candidate SOURCE admission grants no inherited image")
    expected = C.decode(bind(FIXED["source_construction"]))
    need(expected["candidate_source"] == FIXED["candidate_source"]
         and expected["main"] == FIXED["main"] and expected["probe"] == FIXED["probe"],
         "whole reconstructed4012/4040 graph and exact counts")
    build_raw = inputs.bind(build / "build/result.json", profile["complete_build_report"])
    report = C.decode(build_raw)
    need(report["schema"] == "heptatorch.typed-permute-f64-mean-ad-union.actual-build.v1"
         and report["status"] == "PASS_TYPED_PERMUTE_F64_MEAN_AD_UNION_TWO_COLD_AND_ORIGINAL_OWNER_PREPARATION"
         and report["fixture_input"] == C.identity(build_fixture_raw)
         and report["source_qualification"] == source_admission
         and report["candidate_source"] == FIXED["candidate_source"]
         and report["source_directory"] == str(source)
         and report["native_application_executed"] is False
         and report["historical_native_qualification_transferred"] is False
         and report["original_production_owners_unchanged"] is True
         and report["actual_cold_processes"] == 130
         and report["error"] is None and len(report["cold"]) == 2
         and report["complete_inputs_after"] == report["complete_inputs"],
         "complete actual two-cold build terminal and no application claim")
    for path, fact in report["complete_inputs"].items():
        inputs.bind(canonical(path), fact["identity"])
        need(inputs.rows[path] == fact, "all original build inputs still physically identical")
    inspector = module(FIXED["dependencies"]["stack_inspector"], "f64_mean_ad_original_stack")
    elf = module(FIXED["dependencies"]["elf"], "f64_mean_ad_original_ELF")
    audits, object_sets, process_groups = [], [], []
    for index, cold in enumerate(("a", "b")):
        directory = build / "build/cold" / cold
        audit, objects, units = builder.inspect_build(B, inspector, elf, spec, source, directory, inputs)
        need(audit == report["cold"][index], "entire recomputed actual64 object/ELF/stack audit")
        cold_report = C.decode(inputs.bind(directory / "build.json"))
        need(cold_report["objects_reused"] is False
             and cold_report["historical_runtime_executed"] is False
             and cold_report["result_executable_executed"] is False
             and cold_report["runtime_qualified"] is False
             and cold_report["torch_executed"] is False
             and len(cold_report["processes"]) == 65,
             "all original cold process scope flags")
        process_rows = []
        for n, record in enumerate(cold_report["processes"]):
            label = units[n][0]["name"] if n < 64 else "link"
            need(record["name"] == label and record["started"] is True
                 and record["exit_code"] == 0 and record["stdout_EOF"] is True
                 and record["stderr_EOF"] is True and not record.get("timed_out")
                 and "error" not in record,
                 "every actual compiler/linker terminal succeeded without timeout")
            output_path = directory / (label + ".o" if n < 64 else "heptatorch")
            stdout = inputs.bind(output_path, {"bytes":record["stdout_bytes"],
                                               "sha256":record["stdout_sha256"]})
            stderr = inputs.bind(directory / (label + ".stderr"),
                                 {"bytes":record["stderr_bytes"], "sha256":record["stderr_sha256"]})
            payload = units[n][1] if n < 64 else inputs.bind(directory / "link.request.bin")
            need(stderr == b"" and C.identity(payload) ==
                 {"bytes":record["input_bytes"], "sha256":record["input_sha256"]},
                 "whole actual native input/output streams and original empty stderr")
            process_rows.append(dict(record=record, stdout=C.identity(stdout), stderr=C.identity(stderr)))
        for role, filename in (("compiler", "stack-module-compiler"), ("session_linker", "stack-linker-session")):
            inputs.bind(directory / "toolchain" / filename, FIXED["native_tools"][role])
        audits.append(audit); object_sets.append(objects); process_groups.append(process_rows)
    need(object_sets[0] == object_sets[1] and audits[0]["image"] == audits[1]["image"]
         == report["image"] == profile["native"], "both actual64 object sets and fresh executable images equal")
    joint = inputs.bind(source / "qualification/owners_probe.hepta", spec["owners_probe"])
    parsed = B.parse_source(joint, unit=True)
    probe_object = inputs.bind(build / "build/owners_probe.o", report["private_probe"]["object"])
    external = collections.Counter(name.decode("ascii")
        for body in parsed["definitions"].values() for name in B.CALL.findall(body)
        if name.decode("ascii") in parsed["imports"])
    probe_elf = elf.audit_object(probe_object, parsed, external)
    probe_stack = inspector.inspect(joint, probe_object)
    probe_budget = inspector.longest([row["stack"] for row in audits[0]["complete_objects"][:-1]] + [probe_stack])
    relocations = sum(row["ELF"]["actual_relocation_count"]
                      for row in audits[0]["complete_objects"][:-1]) + probe_elf["actual_relocation_count"]
    private = report["private_probe"]
    probe_image = inputs.bind(build / "build/entry-probe", private["image"])
    need(private["source"] == C.identity(joint) and private["ELF"] == probe_elf
         and private["stack"] == probe_budget and private["actual_relocations"] == relocations == 31844
         and relocations < 32768 and probe_budget["maximum_path_bytes"] <= 8384512
         and probe_budget["required_stack_bytes"] <= 8388608
         and probe_budget["reserved_helper_and_startup_bytes"] == 4096
         and probe_image[:6] == b"\x7fELF\x02\x01" and len(probe_image) <= 16777216
         and struct.unpack_from("<H", probe_image, 16)[0] == 2,
         "complete original Owner probe object/ELF/stack and separate new executable")
    probe_rows = report["private_probe_preparation_processes"]
    need(len(probe_rows) == 2, "two exact original Owner preparation processes")
    for row, label, role in zip(probe_rows, ("01-compile-original-owner-probe", "02-link-original-owner-probe"),
                               ("compiler", "runtime_linker")):
        directory = build / "build/probe-preparation" / label
        saved = C.decode(inputs.bind(directory / "terminal.json"))
        request = inputs.bind(directory / "request.bin", row["input"])
        stdout = inputs.bind(directory / "stdout.bin", row["stdout"])
        stderr = inputs.bind(directory / "stderr.bin", row["stderr"])
        need(saved == row and row["name"] == label and row["tool"] == FIXED["native_tools"][role]
             and row["environment"] == {"PATH": ""} and row["deadline_seconds"] == 120
             and row["started"] is True and row["exit_code"] == 0
             and row["stdout_EOF"] is True and row["stderr_EOF"] is True
             and not row.get("timed_out") and "error" not in row and stderr == b"",
             "complete original Owner compiler/linker process and full streams")
        if role == "compiler":
            need(request == joint and stdout == probe_object, "whole original probe compile byte association")
        else:
            objects = object_sets[0][:-1] + [probe_object]
            expected_request = b"HIASTKR1" + struct.pack("<3Q", 64, 5, 0) + b"probe"
            expected_request += b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects)
            need(request == expected_request and stdout == probe_image,
                 "whole original owned-entry link packet and image")
    need(len(profile["dtype_runtime_directories"]) == 2
         and canonical(dtype_runtime, True) == canonical(
             profile["dtype_runtime_directories"][0 if side == "a" else 1], True),
         "explicit independent original qualified dtype cold side")
    after = inputs.recheck()
    need(after == inputs.rows, "all complete candidate loading inputs physically unchanged")
    source_pair = {key:FIXED["candidate_source"][key] for key in ("bytes", "sha256")}
    proof = dict(schema="heptatorch.typed-permute-f64-mean-ad-union.complete-candidate-native-admission.v1",
        status="PASS_ACTUAL_CANDIDATE_BUILD_ONLY_PENDING_PUBLIC_EXECUTION",
        source=source_pair, native=audits[0]["image"], cold_side=side,
        fixture=profile["fixture"], build_fixture=FIXED["build_fixture"],
        suite_key=suite_key, parent_suite_fixture=FIXED["parent_fixtures"][suite_key],
        union_component=FIXED["candidate_component"], union_source_inputs=FIXED["union_source_inputs"],
        source_construction=FIXED["source_construction"],
        complete_candidate_SOURCE_admission=source_admission,
        complete_gate_report=C.identity(build_raw), complete_cold_audits=audits,
        complete_compiler_linker_processes=process_groups,
        complete_original_Owner_probe=private,
        actual_ELF_relocation_rows_per_cold=31837, all_source_call_sites=45408,
        original_strict_global_relocation_limit=32768,
        original_Owner_source_unchanged=True, original_Session_source_unchanged=True,
        original_EventJournal_source_unchanged=True,
        Tensor_operations_unchanged=True, Runtime_loading_layer_derived=True,
        Module_application_qualified=False, Optimizer_application_qualified=False,
        Training_application_qualified=False, mean_application_qualified=False,
        actual_Torch=False, actual_native_application=False,
        old_image_qualification_transferred=False, complete_inputs_after=after)
    return dict(proof=proof, source=source_pair, native=audits[0]["image"])
