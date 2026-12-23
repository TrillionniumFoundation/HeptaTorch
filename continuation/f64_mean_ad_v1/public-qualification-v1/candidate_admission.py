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

FIXED = json.loads(r'''{"base_source":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/contract.json","blob_sha":"191540daad5585891282fffd02662cdc661b0a61","bytes":252799,"sha256":"8de57c1a1b4e30bb846f90b6539b247959f848c11103aa40dc98ff7fc207dd7c"},"base_native":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/contract.json","blob_sha":"cc4d4d03dbe5f6819a106dcf1a928ae9e6e449f1","bytes":242068,"sha256":"5e0e2cbe56ef25b3b8df551092625f1a8e9505f2a1053759f9f6a7ebe5d92e51"},"base_SOURCE_snapshot":"a24b1caec67232f57cc04624359bfe0aac4e1707","candidate_component":{"path":"continuation/f64_mean_ad_v1/hia-candidate-v1/complete-composed-component.json","blob_sha":"cc3f518454bf4cbcf490d745e65acddaa7f123dd","bytes":341803,"sha256":"70a9f65b10563824c8ba980fe5928a2982d8ade62c378c0c0d5a10800691fecb"},"source_construction":{"path":"continuation/f64_mean_ad_v1/complete-source-v1/construction.json","blob_sha":"b2bdec8e081d03fa3db6f951cf0e66ce6e650615","bytes":120032,"sha256":"d18a080bf39cf55abe9864bbd51a6929023fe96e331cb3469146bc03a0a2b5ba"},"prepare":{"path":"continuation/f64_mean_ad_v1/native-qualification-v1/prepare.py","blob_sha":"ea7e87052b5d05e3b98296b43844208110bc6c06","bytes":21500,"sha256":"6e2b056ece5bf62df81c29ac48a22d158387e60b7d1f08bd766642e3f2e4138b"},"build":{"path":"continuation/f64_mean_ad_v1/native-qualification-v1/build.py","blob_sha":"61bd45927430a1916d433f6f62d6ba45ad638588","bytes":18386,"sha256":"c4e1f07603dbfab803fadd5e512bcca1f19acf207a12cc479ec9a3313416aae1"},"runtime_base":{"path":"tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/tensors.py","blob_sha":"62d744f943d07914be10c18de2b037db9da32a20","bytes":123475,"sha256":"40eb8aa86ff98d33844865965eb48d8f29743fb7724080ea9e1c70c6835cd6b2"},"source_spec":{"path":"tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/profiles/training-source-spec.json","blob_sha":"01feed809f78099c72bc3e1a2440ce8825f97936","bytes":28872,"sha256":"1537fb181e09f0f3b95321210f56a342826367039fcc2e4fd169cb55dbe27dbe"},"public_contract":{"path":"tools/public_tensor_training_f64_mse_reductions_v1/contract.json","blob_sha":"efb834fdccb5c1a2dc2b74e6a41fba536025bbe6","bytes":123710,"sha256":"ac0e20b5a0ccef148c5018ac92c6f265e4f21dc6a979c5a46826c5aba985df83"},"dependencies":{"common":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/common.py","blob_sha":"dff5f44377b2885f8fa7ec3256d3b9281aa877c7","bytes":5155,"sha256":"3f5c43d2c271a51059d29fd159d96da68ab0730be966a6c5efd3e0b68b560605"},"original_native_build":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/build.py","blob_sha":"98a207784c950d1b7a7a4c94b298208226e9644a","bytes":18874,"sha256":"e3cd56079122f0f10642a4d3897943027d6c4176ffcabe5eba98b2a76b225efa"},"portable":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/portable.py","blob_sha":"2c5fc4ea5d306941ad89de7f2f9a0a95659191eb","bytes":18797,"sha256":"9182c60bff15e42343438154b2e771caff311241e57f2286b163d91f9037957d"},"elf":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/elf.py","blob_sha":"7b404252f59eabee931295419c75c4278f75acf4","bytes":7884,"sha256":"2c2379090d65db6bc6671ac0f607ce38e9895141daf72fb514f606a3e0b4af90"},"stack_inspector":{"blob_sha":"1212da145674c3dd3f2afcd319d02a38b5cf9bc6","bytes":4962,"path":"tools/stack_budget/inspect_stack.py","sha256":"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"},"candidate_typed_calls":{"path":"continuation/f64_mean_ad_v1/native-qualification-v1/typed_calls_4012.py","blob_sha":"6ccbe4806fe70214c2f3f5bf6b13ab097bed485a","bytes":3731,"sha256":"26a7fc7ae25f356525fa523b1c69b14fe7f835c1c6fcdb09f64b93525fb2ffce"}},"native_tools":{"compiler":{"bytes":729088,"sha256":"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"},"runtime_linker":{"bytes":421888,"sha256":"083667843c5ff479e5a282c0fc5053c75257c696291a4c9baf4f2ad0de2bee89"},"session_linker":{"bytes":450560,"sha256":"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"}},"candidate_source":{"blob_sha":"1711d5e1f385084b4ff2048086338b9cde1ddb3c","bytes":13362558,"sha256":"779245d1ce5a70cdc9d64b886616de6e56a3b25dd86f00947224bcf5bbfbe434"},"main":{"core_functions":4012,"native_definitions":4040,"global_exports":4023,"all_calls":45404,"external_calls":31835,"objects":64},"probe":{"all_calls":45412,"external_calls":31842,"owner_probe":{"blob_sha":"d644a804b8fbf269936b80ca5a434d4832ca6135","bytes":28887,"sha256":"871ca32819110c51542ae339976ca52d6bbc335303ab0d2f7141acdff55a869d"}}}''')
PREFIX = "continuation/f64_mean_ad_v1/public-qualification-v1/"


def need(ok, message):
    if not ok:
        raise ValueError("F64 public mean candidate admission: " + message)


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
    profile_raw = inputs.bind(package / "profiles/f64-mean-ad-runtime.json")
    profile = C.decode(profile_raw)
    need(set(profile) == {"schema", "status", "fixture", "native_repository", "build",
                          "source_directory", "base_source_directory", "original_native_contract",
                          "active_native_sha256", "dtype_runtime_directories", "source", "native",
                          "complete_build_report", "old_image_qualification_transferred"}
         and profile["schema"] == "heptatorch.f64.mean-ad.isolated-runtime-profile.v1"
         and profile["status"] == "ACTUAL_CANDIDATE_BUILD_ONLY_PENDING_THIS_PUBLIC_SUITE"
         and profile["native_repository"] == str(root) and profile["build"] == str(build)
         and profile["source"] == FIXED["candidate_source"]
         and profile["old_image_qualification_transferred"] is False,
         "closed explicit candidate-only runtime profile")
    need(profile["fixture"]["path"] == PREFIX + "fixture-input.json", "fixed candidate fixture role")
    fixture_raw = bind(profile["fixture"])
    I = C.decode(fixture_raw)
    need(I["schema"] == "heptatorch.f64.mean-ad.public-fixture-input.v1"
         and I["status"] == "PENDING_ACTUAL_SOURCE_AND_NATIVE"
         and I["base_SOURCE_snapshot"] == FIXED["base_SOURCE_snapshot"], "fixed candidate fixture scope")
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
    verifier = module(I["programs"]["package_verifier"], "f64_public_mean_complete_package_verifier")
    runtime_component, original_runtime, runtime_raw = verifier.verify(I, bind)
    need(inputs.bind(package / "tensors.py", I["programs"]["runtime_candidate"]) == runtime_raw,
         "complete composed actual 4012 public runtime")
    initializer = bind(I["programs"]["initializer"])
    need(inputs.bind(package / "__init__.py", I["programs"]["initializer"]) == initializer,
         "complete copied public initializer independently admitted before native Owner")
    spec_raw = inputs.bind(package / "profiles/training-source-spec.json", FIXED["source_spec"])
    need(whole(spec_raw) == wanted(FIXED["source_spec"]), "original helper/spec identity retained separately")
    base_spec = C.decode(spec_raw)
    P = C.decode(bind(FIXED["public_contract"]))
    for rel, pin in P["installed_package"].items():
        original = bind(pin)
        target = package.parent / rel
        if rel == "heptatorch/tensors.py":
            need(inputs.bind(target, I["programs"]["runtime_candidate"]) == runtime_raw,
                 "complete public Tensor and Runtime composition in the candidate package")
        elif rel == "heptatorch/__init__.py":
            need(inputs.bind(target, I["programs"]["initializer"]) == initializer,
                 "complete installed public initializer differs by its two exact export edits")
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
    build_fixture_raw = bind(I["common_build_fixture"])
    build_I = C.decode(build_fixture_raw)
    need(build_I["schema"] == "heptatorch.f64.mean-ad.native-fixture-input.v1"
         and build_I["status"] == "PENDING_ACTUAL_SOURCE_AND_NATIVE"
         and all(build_I[key] == I[key] for key in
                 ("base_source", "base_native", "candidate_component", "source_construction",
                  "runtime_base", "source_spec", "public_contract", "native_tools", "dependencies"))
         and all(build_I["programs"][role] == I["programs"][role] for role in ("prepare", "build", "gate")),
         "one exact common 4012 SOURCE and two-cold HIA build for both public forms")
    spec, B, source_admission = builder.admit_candidate(
        build_I, build_fixture_raw, source, base_source, active_native, inputs)
    need(spec["candidate_source"] == FIXED["candidate_source"]
         and source_admission["native_qualification_granted"] is False,
         "current complete candidate SOURCE admission grants no inherited image")
    expected = C.decode(bind(FIXED["source_construction"]))
    need(expected["candidate_source"] == FIXED["candidate_source"]
         and expected["main"] == FIXED["main"] and expected["probe"] == FIXED["probe"],
         "whole reconstructed4012/4040 graph and exact counts")
    build_raw = inputs.bind(build / "build/result.json", profile["complete_build_report"])
    report = C.decode(build_raw)
    need(report["schema"] == "heptatorch.f64.mean-ad.actual-build.v1"
         and report["status"] == "PASS_F64_MEAN_AD_TWO_COLD_AND_ORIGINAL_OWNER_PREPARATION"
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
         and private["stack"] == probe_budget and private["actual_relocations"] == relocations == 31842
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
    proof = dict(schema="heptatorch.f64.mean-ad.complete-candidate-native-admission.v1",
        status="PASS_ACTUAL_CANDIDATE_BUILD_ONLY_PENDING_PUBLIC_EXECUTION",
        source=source_pair, native=audits[0]["image"], cold_side=side,
        fixture=profile["fixture"], source_construction=FIXED["source_construction"],
        complete_candidate_SOURCE_admission=source_admission,
        complete_gate_report=C.identity(build_raw), complete_cold_audits=audits,
        complete_compiler_linker_processes=process_groups,
        complete_original_Owner_probe=private,
        actual_ELF_relocation_rows_per_cold=31835, all_source_call_sites=45404,
        original_strict_global_relocation_limit=32768,
        original_Owner_source_unchanged=True, original_Session_source_unchanged=True,
        original_EventJournal_source_unchanged=True,
        Tensor_operations_unchanged=False, Runtime_loading_layer_derived=True,
        public_surface_exactly_composed=True, complete_public_initializer_admitted=True,
        common_build_fixture=I["common_build_fixture"],
        Module_application_qualified=False, Optimizer_application_qualified=False,
        Training_application_qualified=False, mean_application_qualified=False,
        actual_Torch=False, actual_native_application=False,
        old_image_qualification_transferred=False, complete_inputs_after=after)
    return dict(proof=proof, source=source_pair, native=audits[0]["image"])
