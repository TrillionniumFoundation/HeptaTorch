#!/usr/bin/env python3
"""Actual isolated argmin and argmax; original installed qualification remains separate."""
import argparse
import base64
import copy
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import traceback
import types

PREFIX="continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/"
OWNER_NUMERIC_BINDINGS = json.loads("{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/verify_numeric_owner_bindings.py\",\"blob_sha\":\"fefcebde995eae92c3a8eeb3c466ef8d0743c5dc\",\"bytes\":67852,\"sha256\":\"b2c7f076ae93c6d9459ad3b27d3d2ec4713a7f80ee3e8f2cc275e982a5831f4b\"}")
FIXED_SOURCE = json.loads("{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/public/fixture-input.json\",\"blob_sha\":\"8f6f73ceb7aa80bf76de396e1f35ac6a74562cb2\",\"bytes\":291020,\"sha256\":\"592053090881ff773d823deb2ff39197302994d75484d392e7744618673986ea\"}")
PARENT_FIXTURE=json.loads(r'''{"path":"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/fixture-input.json","blob_sha":"c94123deabe9610b625b57cf9c0c8dd430336616","bytes":19042,"sha256":"8542e616d1c36510b8c782602a6a5037c906ca5669c773ccd3711be5fc6f3689"}''')
PUBLIC_SOURCE_REPORT = json.loads("{\"schema\":\"heptatorch.float32-metadata-owner-preservation.public-source-controls.v1\",\"status\":\"PASS_SOURCE_IMPORT_CONTROLS_ONLY\",\"compiled\":260,\"inputs\":656,\"rejections\":17,\"class_checks\":44,\"imports\":5,\"scalar_behavior_groups\":75,\"original_scalar_groups\":46,\"new_scalar_groups\":29}")
ROLES=json.loads(r'''{"common":{"path":"tests/public_tensor_f64_sub_v1/common.py","blob_sha":"a2f580ce7d3aa6c8fa4739ecbbf331f3bea39a37","bytes":23631,"sha256":"08a94a676705323e0ccd901251064f92a14a384c6f02db520dc36322ec7fc69b"},"physical_common":{"path":"tests/public_tensor_training_main3908_v1/common.py","blob_sha":"e0977580621dbc7eea905ad0e0aabde87f81ce84","bytes":5097,"sha256":"ccb6250952a74529adfa2b7683ccbd32d40509f4b017a2d14f36a5969f800ba0"},"private_helper":{"path":"tests/main3908_cumsum_autograd_f32_v1/public/private_reference.py","blob_sha":"ff5f4eb33a672b33b258a35b85bdfbe6e60b8b66","bytes":6860,"sha256":"de03220a969f9799c41465351dc82be5ef52253813f64266a8546a6b876d2f62"},"custody":{"path":"tests/pinned_reference_custody.py","blob_sha":"bd8f02a22ebee134580e87781352fe9f00a06598","bytes":52536,"sha256":"fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"},"oracle":{"path":"tests/pytorch_oracle.py","blob_sha":"14c26ef34b885b0e1ab3c7059effe0c6db1ca2b8","bytes":61783,"sha256":"ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae"},"process":{"path":"tests/current_runtime_process.py","blob_sha":"d4341ebeaea9423433f92b1ea19807445a843724","bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"}}''')
BOUNDARY=json.loads(r'''{"helper":{"path":"continuation/tensor_frontend_reference_v1/private-boundary-v2/private_reference.py","blob_sha":"ac99df1bb9ec4708e7d37c1a23522abe8d57d88f","bytes":8844,"sha256":"1a698ed2d1e679c7c7b9557946b67e044376c4f9fd4c9a6838ee5b6fa4fcae73"},"component":{"path":"continuation/tensor_frontend_reference_v1/private-boundary-v2/complete-boundary-component.json","blob_sha":"3d930feed3b7588eb074b4df7b792aa737db3114","bytes":23284,"sha256":"94657714bfe1e976f083b4db6a7a65dcfd9a55659586fcf518de2b53af8aaa31"},"controls":{"path":"continuation/tensor_frontend_reference_v1/private-boundary-v2/run_source_controls.py","blob_sha":"e40f37dc13babc248e9f08fedfcbfef3ba9ef68f","bytes":23118,"sha256":"f5d4deb483b195f74ae4043af3bd84ead73741ef663cd65b30b276f1ca15f33d"}}''')
COMMON_PINS=json.loads(r'''[{"path":"compatibility/pytorch-oracle-lock.json","blob_sha":"e6518f36fb7065145d6b2746e458b9d389b662ca","bytes":5018,"sha256":"ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944"},{"path":"compatibility/upstream-lock.json","blob_sha":"8f4933f0e641d12eaaaefdfc72a2412d80296176","bytes":2743,"sha256":"d204c5a8268a0d0f0a1dd162b5e0ab184beee83310bcad643b084deb691f3f49"},{"path":"compatibility/pytorch-reference-requirements.txt","blob_sha":"ca2a75b08583618df47b76febea18e00bf104e80","bytes":447,"sha256":"cd49cdce73d64b096d08b346f171d13c29fd1c40b40e3845383b05c9ac4a0b89"},{"path":"tools/strict_private_reference_v1/prepare.py","blob_sha":"7211fd2089361fd06c0f7219d7946a6b0c6a5b80","bytes":8270,"sha256":"e70dc60dd3d210965db2f912f9a9fe653a844bc41ac28ab629acf94b354a292d"},{"path":"tools/strict_private_reference_v1/dependencies.py","blob_sha":"bb8705bb5b5fbe9c23c1da3e4653eae582a41eb7","bytes":8480,"sha256":"e30f36a815b25bf96c54fee4b5cde19fc9151aa129c2b2c47388433471ba1e6c"},{"path":"tests/layout_extensions_v1/oracle.py","blob_sha":"f33e405739e7a40108c44bb6b5d64d151bd6aede","bytes":4610,"sha256":"d6bc53798ee258018e752466a9567ae44aa804bcd38b1e0e5cec805c6a02c566"},{"path":"tests/rankn_float_copysign_v1/reference_environment.py","blob_sha":"3097ffe23e71e1dfc30e296f75d1fb546d8c9186","bytes":7644,"sha256":"04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1"},{"path":"tools/private_reference_single_link_v1/prepare.py","blob_sha":"36fa1289367fbb9a709c498f34883678dfa0d9e8","bytes":13176,"sha256":"a745b82fbf4fae23689c160fbfe035b7f12c178932303fc9fcfb6961c4ae5599"},{"path":"tests/private_reference_single_link_v1/source_controls.py","blob_sha":"7000ff67a91ac5474f35dd321ba9d4e315f4a59d","bytes":9778,"sha256":"d9d4c17f6f321f266cc1110bc65b1b21d62af06d7f5eaf9c56c3703ba6b9fde9"},{"path":"tests/main3908_cumsum_autograd_f32_v1/forward224/common.py","blob_sha":"436d7e91f68eba887a4d08d98d54336997254819","bytes":9931,"sha256":"369c4d1b6572d980123e26a0ce728c8de08d1b523f7aaddf93a3feda6791fc7d"},{"path":"tests/current_runtime_process.py","blob_sha":"d4341ebeaea9423433f92b1ea19807445a843724","bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"},{"path":"compatibility/pytorch-official-wheel-members.json","blob_sha":"6f9073c409a3d7abcbe2475635a7c4f4254ef1f9","bytes":2227036,"sha256":"0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"},{"path":"tests/rankn_expand_v1/reference.py","blob_sha":"8cc31bd773615cd486794d19902ee39ada6c2d25","bytes":19646,"sha256":"37946d1ecd281a439c4e7cba8a5ad14beb0af687fb708b9416851ca28417dccd"},{"path":"tests/public_tensor_f64_sub_v1/common.py","blob_sha":"a2f580ce7d3aa6c8fa4739ecbbf331f3bea39a37","bytes":23631,"sha256":"08a94a676705323e0ccd901251064f92a14a384c6f02db520dc36322ec7fc69b"},{"path":"tests/public_tensor_training_main3908_v1/common.py","blob_sha":"e0977580621dbc7eea905ad0e0aabde87f81ce84","bytes":5097,"sha256":"ccb6250952a74529adfa2b7683ccbd32d40509f4b017a2d14f36a5969f800ba0"},{"path":"tests/main3908_cumsum_autograd_f32_v1/public/private_reference.py","blob_sha":"ff5f4eb33a672b33b258a35b85bdfbe6e60b8b66","bytes":6860,"sha256":"de03220a969f9799c41465351dc82be5ef52253813f64266a8546a6b876d2f62"},{"path":"tests/pinned_reference_custody.py","blob_sha":"bd8f02a22ebee134580e87781352fe9f00a06598","bytes":52536,"sha256":"fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"},{"path":"tests/pytorch_oracle.py","blob_sha":"14c26ef34b885b0e1ab3c7059effe0c6db1ca2b8","bytes":61783,"sha256":"ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae"}]''')
EXPECTED_UPDATES={"ATEN_CPU_CAPABILITY":"avx2","OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1","OPENBLAS_NUM_THREADS":"1"}

def need(value,message):
    if not value:
        raise ValueError("tensor frontend reference: "+message)

def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest())

def emit_complete_json(role,raw):
    """Transport every original JSON byte in bounded console rows."""
    full=identity(raw)
    count=(len(raw)+32767)//32768
    print(json.dumps(dict(schema="heptatorch.tensor-frontends.complete-json-console-manifest.v1",
        role=role,complete_identity=full,part_count=count),sort_keys=True),flush=True)
    for ordinal,offset in enumerate(range(0,len(raw),32768)):
        part=raw[offset:offset+32768]
        print(json.dumps(dict(schema="heptatorch.tensor-frontends.complete-json-console-part.v1",
            role=role,complete_identity=full,ordinal=ordinal,part_count=count,
            offset_bytes=offset,bytes=len(part),sha256=hashlib.sha256(part).hexdigest(),
            complete_base64=base64.b64encode(part).decode("ascii")),sort_keys=True),flush=True)
    print(json.dumps(dict(schema="heptatorch.tensor-frontends.complete-json-console-end.v1",
        role=role,complete_identity=full,part_count=count,complete=True),sort_keys=True),flush=True)

def fixed(root,pin):
    path=(root/pin["path"]).absolute()
    need(path.resolve(strict=True)==path and path.is_file() and not path.is_symlink(),"canonical fixed source")
    raw=path.read_bytes()
    need(identity(raw)=={k:pin[k] for k in ("bytes","sha256","blob_sha")},"whole fixed source "+pin["path"])
    need(path.read_bytes()==raw,"whole stable source")
    return path,raw

def module(root,pin,name,register=False):
    path,raw=fixed(root,pin)
    need(name not in sys.modules,"fresh source module")
    value=types.ModuleType(name)
    value.__file__=str(path)
    if register:
        sys.modules[name]=value
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    need(path.read_bytes()==raw,"whole imported source unchanged")
    return value

def complete_error(error):
    return dict(type_module=type(error).__module__,type=type(error).__name__,
        message=str(error),traceback="".join(traceback.format_exception(error)),
        notes=list(getattr(error,"__notes__",[])))

def fresh(path):
    path=path.absolute()
    need(path.resolve()==path and not path.exists(),"fresh canonical output")
    path.mkdir(parents=True)
    return path

def boundary_environment(root,manifest,manifest_pin,label,reference):
    base=module(root,ROLES["physical_common"],"frontend_"+label+"_physical")
    adapter=module(root,ROLES["common"],"frontend_"+label+"_original_adapter",True)
    adapter.environment(torch=reference)
    registry={pin["path"]:pin for pin in manifest["files"]}
    registry[manifest_pin["path"]]=manifest_pin
    env=dict(producer=root,inputs=adapter.Inputs(),G=adapter.B,
        config=dict(production_files={},basis_files=registry),
        diagnostic=dict(production_files={},basis_files={}))
    for pin in registry.values():
        env["inputs"].read(root/pin["path"],pin)
    helper=adapter.module(env,root/BOUNDARY["helper"]["path"],"frontend_"+label+"_explicit_cache_private_v2")
    need(helper.ENVIRONMENT_UPDATES==EXPECTED_UPDATES and helper.CACHE_NAME=="torchinductor-cache",
         "original four updates and one fixed explicit per-child cache path")
    return base,adapter,env,helper

def decode(raw):
    def pairs(items):
        result={}
        for key,value in items:
            need(key not in result,"no duplicate JSON key")
            result[key]=value
        return result
    return json.loads(raw,object_pairs_hook=pairs,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON "+value)))

def load_fixture(root,args):
    need(root.resolve(strict=True)==root and Path.cwd().resolve(strict=True)==root,
         "exact original process producer root")
    need(root==Path(__file__).resolve(strict=True).parents[4],"actual fixed driver repository")
    path=root/PREFIX/"arg-fixture-input.json"
    raw=path.read_bytes()
    need(hashlib.sha256(raw).hexdigest()==args.fixture_sha256,"whole fixed caller fixture")
    pin=dict(path=path.relative_to(root).as_posix(),**identity(raw))
    fixed(root,pin)
    I=decode(raw)
    need(I["schema"]=="heptatorch.float32-metadata-owner-preservation.arg164-scalar29.actual-fixture.v1"
         and I["status"]=="PENDING_ACTUAL_ISOLATED_NATIVE_AND_FIXED_TORCH",
         "isolated candidate declaration grants no qualification")
    need(I["original_roles"]==ROLES and I["private_boundary"]==BOUNDARY,
         "complete fixed original processes and explicit cache boundary")
    rows={p["path"]:p for p in I["files"]}
    need(len(rows)==len(I["files"]),"unique full fixture source files")
    for p in COMMON_PINS:
        need(rows.get(p["path"])==p,"whole existing common dependency "+p["path"])
    for p in I["files"]:
        fixed(root,p)
    own=I["programs"]["driver"]
    need(rows[own["path"]]==own and root/own["path"]==Path(__file__).resolve(strict=True),
         "actual driver is the complete pinned fixture program")
    need(type(I["paired_cases"]) is int and I["paired_cases"]==164
         and type(I["native_only_controls"]) is int and I["native_only_controls"]==4
         and type(I["empty_owner_proofs_per_cold_execution"]) is int
         and I["empty_owner_proofs_per_cold_execution"]==5,
         "fixed164 paired, 4 native-only controls and 5 empty Owner proofs per cold")
    public_source_inputs(root,I)
    return I,pin

def public_source_inputs(root,I):
    need(I["public_source_fixture"]==FIXED_SOURCE and I["original_finite_fixture"]==PARENT_FIXTURE,
         "fixed canonical SOURCE and original finite suite parent")
    S=decode(fixed(root,FIXED_SOURCE)[1])
    need(S["schema"]=="heptatorch.float32-metadata-owner-preservation.public-surface-fixture.v1"
         and S["status"]=="PENDING_ACTUAL_SOURCE_AND_NATIVE"
         and all(S[k] is False for k in ("actual_native","actual_Torch","full_PyTorch_qualification",
                                        "old_image_qualification_transferred")),
         "complete canonical public SOURCE confers no numerical qualification")
    for role in ("candidate","component","runtime_loading_component","runtime_base","source_spec",
                 "public_contract","native_contract","values_source","original_roles","private_boundary",
                 "original_journal","native_observer","dtype_common","source_construction","base_native",
                 "base_source","source_contract","common_build_fixture","build_fixture","union_source_inputs",
                 "public_binding","profile_contract","dependencies","native_tools"):
        need(I[role]==S[role],"same4019 source/build role "+role)
    for role in ("runtime_candidate","qualifier","package_verifier","initializer","bind_public_package","stage_package"):
        need(I["programs"][role]==S["programs"][role],"source-owned public program "+role)
    need(I["programs"]["public_source_controls"]==S["programs"]["source_controls"]
         and I["profile_contract"]["old_profile_fallback"] is False,"fixed SOURCE and no old-profile fallback")
    P=decode(fixed(root,PARENT_FIXTURE)[1])
    for role in ("original_roles","private_boundary","original_journal","native_observer",
                 "values_source","public_contract","runtime_base","source_spec","fixed_reference"):
        need(I[role]==P[role],"original finite-suite custody "+role)
    need(I["original_frontend"]==dict(candidate=P["candidate"],component=P["component"]),
         "complete original finite method-SOURCE parent")
    if P["schema"]=="heptatorch.public-f32-mean.actual-fixture.v1":
        C=decode(fixed(root,I["native_adapter_component"])[1])
        need(C["schema"]=="heptatorch.public4019-reductions-union.f32-mean100.owner-count-adapter-derivation.v1"
             and C["parent"]==P["programs"]["native_adapter"]
             and C["candidate"]==I["owner_adapter_parent"]
             and C["versioned_suite"]==S["programs"]["f32_versioned_suite"]
             and C["versioned_plan"]==S["f32_versioned_plan"]
             and C["original_empty_owner_count"]==9 and C["versioned_empty_owner_count"]==6
             and C["original_native_control_count"]==7 and C["versioned_native_control_count"]==4
             and C["unchanged_paired_case_count"]==100
             and C["old_three_domain_refusal_controls_claimed_passed"] is False,
             "explicit versioned F32 Owner-count adapter with all original100 paired comparisons")
        before=fixed(root,C["parent"])[1]
        after=fixed(root,C["candidate"])[1]
        expected=[
            ("len(self.empty_checks) == 9","len(self.empty_checks) == 6"),
            ("all nine actual complete original empty Owner checks",
             "all six actual complete original empty Owner checks")]
        current=before
        need(len(C["edits"])==2,"only the two complete F32 population literals")
        for change,pair in zip(C["edits"],expected,strict=True):
            offset,old,new=change["offset"],change["before"].encode(),change["after"].encode()
            need((change["before"],change["after"])==pair
                 and current[offset:offset+len(old)]==old and current.count(old)==1,
                 "whole unique literal F32 adapter forward")
            current=current[:offset]+new+current[offset+len(old):]
        need(current==after,"the whole scoped F32 adapter has no other changes")
        for change in reversed(C["edits"]):
            offset,old,new=change["offset"],change["before"].encode(),change["after"].encode()
            need(current[offset:offset+len(new)]==new,"whole exact F32 adapter inverse")
            current=current[:offset]+old+current[offset+len(new):]
        need(current==before,"complete original nine-empty adapter restored")
    else:
        need(I["owner_adapter_parent"]==P["programs"]["native_adapter"],
             "original whole arg164 NativeAPI is retained before exact provenance versioning")
        need(I["retained_scalar_index_api"]==S["programs"]["scalar_index_api"]
             and I["retained_scalar_index_native_adapter"]==S["programs"]["scalar_index_native_adapter"],
             "whole canonical retained supplemental ancestry precedes the explicit numeric successor")
        need(I["scalar_index"]["paired_cases"]==29
             and I["scalar_index"]["native_controls"]==3 and I["scalar_index"]["empty_Owner_proofs"]==4
             and I["scalar_index"]["new_API_and_output_required"] is True
             and I["scalar_index"]["original_164_suite_replaced"] is False,
             "independent same-Runtime scalar29 scope leaves original164 intact")
    need(I["programs"]["source_controls"]==P["programs"]["source_controls"],
         "the complete original method-SOURCE control program")
    if P["schema"]=="heptatorch.public-f32-mean.actual-fixture.v1":
        need(I["plan"]==S["f32_versioned_plan"]
             and I["programs"]["suite"]==S["programs"]["f32_versioned_suite"]
             and I["sum_parent"]==P["sum_parent"] and I["mean_delta"]==P["mean_delta"]
             and I["programs"]["mean_source_controls"]==P["programs"]["mean_source_controls"],
             "all original100 cases/comparators and explicit four-lifetime-control version")
    else:
        need(P["schema"]=="heptatorch.public-arg-reduce.actual-fixture.v1"
             and I["plan"]==P["plan"] and I["programs"]["suite"]==P["programs"]["suite"],
             "whole original164 suite and plan are unchanged")
    files={row["path"]:row for row in I["files"]}
    for row in S["files"]+P["files"]+[FIXED_SOURCE,PARENT_FIXTURE]:
        need(files.get(row["path"])==row,"whole fixed inventory "+row["path"])
    need(I["programs"]["owner_numeric_bindings"]==OWNER_NUMERIC_BINDINGS,
         "one exact fixed numeric Owner source-verifier program")
    owner_bindings=module(root,OWNER_NUMERIC_BINDINGS,"fixed_owner_arg164_numeric_sources")
    owner_bindings.verify(I,lambda pin:fixed(root,pin)[1],"arg164")
    return S


def require_public_source_report(base,env,root,I,args,out):
    S=public_source_inputs(root,I)
    path=args.public_source_report.absolute()
    need(path.resolve(strict=True)==path
         and path==out.parent.parent/"public-source"/"controls"/"source-controls-report.json",
         "shared same-execution canonical public SOURCE report")
    raw,fact=base.whole(path)
    r=decode(raw)
    ident=lambda pin:{key:pin[key] for key in ("bytes","sha256","blob_sha")}
    expected={row["path"]:ident(row) for row in S["files"]}
    compiled={row["source"]["path"]:ident(row["source"]) for row in r["complete_compiled_inputs"]}
    need(r["schema"]==PUBLIC_SOURCE_REPORT["schema"] and r["status"]==PUBLIC_SOURCE_REPORT["status"]
         and r["complete_fixture_identity"]==ident(FIXED_SOURCE)
         and r["actual_CPython"] is True and r["primary_present"] is False
         and r["complete_source_inputs"]==expected
         and compiled=={path:pin for path,pin in expected.items() if path.endswith(".py")}
         and len(compiled)==PUBLIC_SOURCE_REPORT["compiled"]
         and len(expected)==r["complete_unique_input_paths"]==PUBLIC_SOURCE_REPORT["inputs"]
         and r["source_rejection_control_count"]==len(r["complete_negative_controls"])==PUBLIC_SOURCE_REPORT["rejections"]
         and all(row["status"]=="REJECTED" for row in r["complete_negative_controls"])
         and r["actual_class_source_checks"]==PUBLIC_SOURCE_REPORT["class_checks"]
         and r["all_programs_fully_compiled"] is True
         and r["actual_staging_source_path_read"]["status"]=="PASS"
         and r["complete_cleanup_errors"]==r["complete_retention_errors"]==[],
         "whole actual package SOURCE identities, controls, cleanup and retained result")
    five=r["complete_original_five_control_report"]
    need(five["status"]=="PASS_ACTUAL_CPYTHON_PUBLIC_IMPORT_INTERFACES"
         and len(five["controlled_cases"])==PUBLIC_SOURCE_REPORT["imports"]
         and all(row["status"]=="PASS" for row in five["controlled_cases"]),"all original actual package import controls")
    for flag in ("actual_native","actual_Torch","actual_HIA_compiler","Runtime_instantiated",
                 "Tensor_operations_executed","original_comparator_executed",
                 "numerical_qualification_claimed","manual_package_exports_assigned"):
        need(r[flag] is False,"SOURCE-only scope "+flag)
    scalar=r["complete_scalar_behavior_report"]
    behavior_path=path.parent/"scalar-behavior"/"source-report.json"
    behavior_raw,behavior_fact=base.whole(behavior_path)
    behavior=decode(behavior_raw)
    need(scalar["fact"]==behavior_fact and scalar["complete_utf8_identity"]==identity(behavior_raw)
         and scalar["status"]=="PASS_SOURCE_CONTROLS" and scalar["control_count"]==75
         and r["scalar_behavior_source_controls"]==PUBLIC_SOURCE_REPORT["scalar_behavior_groups"]==75
         and r["original_scalar_behavior_groups"]==46 and r["additional_scalar_behavior_groups"]==29
         and r["controlled_source_methods_executed"] is True
         and r["source_method_replies_are_explicit_fixtures"] is True
         and len(behavior["checks"])==len({row["name"] for row in behavior["checks"]})==75
         and all(row["status"]=="PASS" for row in behavior["checks"])
         and behavior["final_Runtime_source_used"] is True
         and behavior["actual_selected_source_methods_executed"] is True
         and behavior["call_recorder_is_explicit_fixture"] is True
         and all(behavior[flag] is False for flag in ("Runtime_instantiated","native_executed",
             "Torch_executed","HIA_compiler_executed","numerical_tensor_math_performed")),
         "complete actual75 final-method source controls remain distinct from numerical execution")
    api_source=r["complete_scalar_API_source_route"]
    need(api_source["status"]=="PASS_COMPLETE_SOURCE_ROUTE_ONLY"
         and api_source["full_adapter_forward_inverse"] is True
         and api_source["paired_cases"]==29 and api_source["native_controls"]==3
         and api_source["native_empty_proofs"]==4 and api_source["original_164_adapter_changed"] is False
         and api_source["actual_native"] is False and api_source["actual_Torch"] is False,
         "the complete scalar API source route is bound without numerical qualification")

    terminal=r["complete_terminal_owner_provenance_report"]
    terminal_path=path.parent/"terminal-owner-provenance"/"source-report.json"
    terminal_raw,terminal_fact=base.whole(terminal_path)
    terminal_report=decode(terminal_raw)
    need(terminal["fact"]==terminal_fact and terminal["complete_utf8_identity"]==identity(terminal_raw)
         and terminal["program"]==I["owner_terminal_provenance"]
         and terminal["control_count"]==r["terminal_owner_provenance_source_controls"]==14
         and terminal["positive_count"]==2 and terminal["rejection_count"]==12
         and terminal_report["schema"]=="heptatorch.float32-metadata-owner-preservation.terminal-provenance-source-controls.v1"
         and terminal_report["status"]=="PASS_ACTUAL_TERMINAL_PROVENANCE_SOURCE_ONLY"
         and terminal_report["control_count"]==len(terminal_report["controls"])==14
         and terminal_report["positive_count"]==2 and terminal_report["rejection_count"]==12
         and terminal_report["actual_CPython"] is True
         and terminal_report["explicit_source_dictionary_fixtures"] is True
         and all(row["status"]=="PASS" for row in terminal_report["controls"])
         and all(terminal_report[key] is False for key in
                 ("actual_Runtime_constructed","actual_Owner_constructed","actual_native",
                  "actual_HIA_compiler","actual_Torch","numerical_qualification_claimed",
                  "original_Owner_predicates_modified"))
         and len(r["controlled_source_mutations"])==5,
         "the complete actual14 provenance controls and all five exact component mutations")
    env["inputs"].bind(terminal_path,terminal_fact["identity"])
    env["inputs"].bind(behavior_path,behavior_fact["identity"])
    env["inputs"].bind(path,fact["identity"])
    return dict(fact=fact,value=r)


def verify_component(root,I):
    S=public_source_inputs(root,I)
    staging=module(root,S["programs"]["stage_package"],"public4019_reductions_actual_source_stager")
    return staging.verify_component(root,S)


def installation_inputs(base,root,path):
    raw,fact=base.whole(path)
    value=base.decode(raw)
    need(value["status"]=="PASS_TRAINING_UNIFIED_INSTALLATION_NEW_IMAGE_ADMITTED_UNEXECUTED"
         and value["source_root"]==str(root),"original actual current installation source and status")
    package_root=Path(value["package_root"])
    need(package_root.is_absolute() and package_root.resolve(strict=True)==package_root
         and package_root.is_dir(),"canonical original installed package root")
    for key in ("native_gate","native_source_repository"):
        p=Path(value[key])
        need(p.is_absolute() and p.resolve(strict=True)==p and p.is_dir(),
             "complete original installation input "+key)
    need(len(value["dtype_runtime_directories"])==2,"both original qualified dtype cold directories")
    for path in value["dtype_runtime_directories"]:
        p=Path(path)
        need(p.is_absolute() and p.resolve(strict=True)==p and p.is_dir(),"original actual dtype directory")
    return value,fact,package_root

def stage_candidate(base,env,root,I,args,output):
    S=public_source_inputs(root,I)
    staging=module(root,S["programs"]["stage_package"],"public4019_reductions_actual_package_stager")
    return staging.stage_candidate(base,env,root,S,args,output)


def load_candidate(base,env,root,I,manifest_path,wanted_sha256,registered):
    S=public_source_inputs(root,I)
    staging=module(root,S["programs"]["stage_package"],"public4019_reductions_actual_package_loader")
    return staging.load_candidate(base,env,root,S,manifest_path,wanted_sha256,registered)
class ProgressAPI:
    def __init__(self,base,output):
        self.base,self.output,self.progress_count=base,output,0
    def save_progress(self,report):
        self.progress_count+=1
        temporary=self.output/("suite-progress-"+str(self.progress_count)+".new")
        raw=self.base.encode(report)
        self.base.write_bytes(temporary,raw)
        temporary.replace(self.output/"suite-progress.json")
        need(self.base.whole(self.output/"suite-progress.json")[0]==raw,"whole current suite progress")

class TorchAPI(ProgressAPI):
    side="torch"
    def __init__(self,base,output,torch):
        super().__init__(base,output)
        self.torch=torch
    def make(self,shape,flat_values,dtype_name,requires_grad=False):
        value=self.torch.tensor(flat_values,dtype=getattr(self.torch,dtype_name)).reshape(tuple(shape))
        return value.requires_grad_(requires_grad)
    def copy_into(self,destination,source):
        with self.torch.no_grad():
            return destination.copy_(source)
    def close(self,value):
        return None
    def checkpoint(self,label):
        return None


def validate_suite(value,plan,native):
    need(type(value) is dict and value["schema"]=="heptatorch.public-arg-reduce.actual-suite.v1"
         and value["status"]=="PASS_ACTUAL_PUBLIC_ARG_REDUCTIONS_ONLY"
         and value["backend"]==("native" if native else "torch")
         and value["Tensor_methods_simulated"] is False
         and value["full_PyTorch_qualification"] is False and value["error"] is None,
         "actual finite suite and unchanged scope")
    rows=value["paired_cases"]
    need(len(rows)==164 and [r["name"] for r in rows]==[r["name"] for r in plan["paired_cases"]]
         and all(r["status"]=="PASS" and set(r)=={"name","status","observed"} for r in rows),
         "all ordered complete paired observations")
    controls=value["native_only_controls"]
    if native:
        need(len(controls)==4 and [r["name"] for r in controls]==plan["native_only_controls"]
             and all(r["status"]=="PASS" for r in controls),
             "all fixed actual native-only controls")
    else:
        need(controls==[],"no invented Torch native-close comparison")

def initialize_observer(root,I):
    common=module(root,I["native_observer"]["common"],"interfaces_original_native_observer_common")
    inputs=common.Inputs()
    observer=inputs.module(root/I["native_observer"]["observer"]["path"],
        I["native_observer"]["observer"],"interfaces_original_native_observer")
    observer.initialize(inputs,dict(dependencies=dict(memory_observer=I["native_observer"]["memory"])))
    return observer,inputs

def source(args):
    root=args.repository.absolute()
    I,pin=load_fixture(root,args)
    out=fresh(args.output)
    base,adapter,env,helper=boundary_environment(root,I,pin,"source",False)
    report=dict(schema="heptatorch.public4019-reductions-scalar-composition.arg164-scalar29.actual-source-preflight.v1",status="ENTERED",
        fixture=pin,compiled=[],actual_CPython=True,actual_Torch=False,actual_native=False,
        controlled_process_fixtures=32,actual_supervised_smoke_processes=0)
    try:
        verify_component(root,I)
        report["complete_composed_public_SOURCE"]=require_public_source_report(base,env,root,I,args,out)
        report["original_method_SOURCE_parent"]=I["original_frontend"]
        report["original_method_controls_scope"]="UNCHANGED_ORIGINAL_PARENT_METHOD_SOURCE_ONLY"
        for row in I["files"]:
            if row["path"].endswith(".py"):
                path,raw=fixed(root,row)
                compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
                report["compiled"].append(row)
        controls=adapter.module(env,root/BOUNDARY["controls"]["path"],"interfaces_boundary_source_controls")
        controls_output=fresh(out/"boundary-source-controls")
        returned=controls.run_controls(fixed(root,BOUNDARY["helper"])[1],
            decode(fixed(root,BOUNDARY["component"])[1]),controls_output)
        need(returned["status"]=="PASS32_CONTROLLED_PROCESS_REAL_FILE_IO_SOURCE_ONLY"
             and returned["successful_cases"]==32 and returned["retention_errors"]==[],
             "actual original32 explicit-cache boundary source controls")
        raw,fact=base.whole(out/"boundary-source-controls"/"report.json")
        need(decode(raw)==returned,"whole actual boundary controls report")
        report["complete_boundary_source_controls"]=dict(fact=fact,value=returned)
        supervisor=module(root,ROLES["process"],"interfaces_source_original_supervisor")
        directory=out/"process-writer-reader-smoke"
        directory.mkdir()
        argv=[str(Path(sys.executable).resolve(strict=True)),"-I","-S","-B","-c","pass"]
        adapter.process_intent(env,directory,argv,600)
        receipt=supervisor.execute(argv,directory,600,cwd=root)
        report["actual_supervised_smoke_processes"]=1
        report["complete_smoke_process"]=receipt
        adapter.check_process(env,directory,receipt,argv,600,root)
        need(base.decode(base.whole(directory/"runner.json")[0])==receipt,
             "original actual process writer/supervisor/reader round trip")
        controls_pin=I["programs"]["source_controls"]
        controls_path,unused=fixed(root,controls_pin)
        directory=out/"arg-reduce-source-process"
        directory.mkdir()
        controls_output=out/"arg-reduce-source-controls"
        argv=[str(Path(sys.executable).resolve(strict=True)),"-I","-S","-B",
              str(controls_path),"--base",str(root/I["runtime_base"]["path"]),
              "--candidate",str(root/I["original_frontend"]["candidate"]["path"]),
              "--component",str(root/I["original_frontend"]["component"]["path"]),"--output",str(controls_output)]
        adapter.process_intent(env,directory,argv,600)
        report["actual_arg_reduce_source_control_processes"]=0
        receipt=supervisor.execute(argv,directory,600,cwd=root)
        report["actual_arg_reduce_source_control_processes"]=1
        report["complete_arg_reduce_source_process"]=receipt
        controls_report=controls_output/"source-report.json"
        if controls_report.is_file():
            control_raw,control_fact=base.whole(controls_report)
            control_value=decode(control_raw)
            report["complete_arg_reduce_source_controls"]=dict(fact=control_fact,value=control_value)
            emit_complete_json("arg-reduce-46-source-controls-report",control_raw)
        report["complete_arg_reduce_source_process_streams"]=verify_process(
            base,adapter,env,directory,receipt,argv,root)
        need("complete_arg_reduce_source_controls" in report,
             "complete original46 argmin/argmax source controls report retained")
        controlled=report["complete_arg_reduce_source_controls"]["value"]
        need(controlled["schema"]=="heptatorch.public.arg-reduce.source-controls.v1"
             and controlled["status"]=="PASS_SOURCE_CONTROLS"
             and len(controlled["checks"])==46
             and len({row["name"] for row in controlled["checks"]})==46
             and all(row["status"]=="PASS" for row in controlled["checks"])
             and controlled["CPython_source_compiled"] is True
             and controlled["actual_selected_source_methods_executed"] is True
             and controlled["original_runtime_helpers_preserved_verbatim"] is True
             and controlled["call_recorder_is_explicit_fixture"] is True
             and controlled["numerical_tensor_math_performed"] is False
             and controlled["native_executed"] is False
             and controlled["HIA_compiler_executed"] is False
             and controlled["Torch_executed"] is False and "failure" not in controlled,
             "actual fixed46 SOURCE controls with explicit call-recorder scope")
        env["inputs"].bind(controls_report,control_fact["identity"])
        report["arg_reduce_SOURCE_controls"]=46
        report["complete_original_inputs_after"]=env["inputs"].finish()
        report["status"]="PASS_COMPLETE_ARG_REDUCE_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY"
    except BaseException as error:
        report["status"]="FAIL_COMPLETE_SOURCE_PREFLIGHT"
        report["error"]=complete_error(error)
        raise
    finally:
        base.write(out/"source-report.json",report)
        emit_complete_json("arg-reduce-source-report",base.encode(report))

def verify_serialized_return(base, expected, saved, actual, fact, returned):
    base.need(type(expected) is bytes and type(saved) is bytes,
              "complete frozen and saved serialization bytes")
    base.need(actual == fact, "whole serialized return physical fact is unchanged")
    base.need(saved == expected, "whole saved return equals frozen original encoded bytes")
    decoded = base.decode(saved)
    base.need(base.encode(decoded) == expected,
              "complete decoded return re-encodes to the original bytes")
    base.need(base.encode(returned) == expected,
              "original returned value stayed unchanged during retention")
    return decoded


def child(args):
    root=args.repository.absolute()
    I,pin=load_fixture(root,args)
    out=fresh(args.output)
    reference=args.backend=="torch"
    name="torch" if reference else "native-"+args.side
    base,adapter,env,helper=boundary_environment(root,I,pin,name,reference)
    script=Path(__file__).resolve(strict=True)
    report=dict(schema="heptatorch.public4019-reductions-scalar-composition.arg164-scalar29.actual-child.v1",status="ENTERED",
        fixture=pin,backend=args.backend,side=None if reference else args.side,
        candidate=I["candidate"],component=I["component"],suite=I["programs"]["suite"],plan=I["plan"],
        complete_driver_identity=identity(script.read_bytes()),actual_CPython=True,
        actual_Torch=False,actual_native=False,Tensor_methods_simulated=False,
        candidate_installation_admitted=False,canonical_installation_modified=False,
        full_PyTorch_qualification=False,private_boundary=BOUNDARY if reference else None,
        boundary_begin_returned=False,boundary_finish_returned=False,
        suite_entered=False,suite_returned=False,complete_retention_errors=[])
    primary=state=runtime=api=returned=registered=observer_inputs=None
    scalar_module=scalar_binding=scalar_state=None
    float32_module=float32_state=None
    original164_progress=None
    report["scalar_index_suite_entered"]=False
    report["scalar_index_suite_returned"]=False
    report["original_164_suite_replaced"]=False
    report["float32_owner_regressions_entered"]=False
    report["float32_owner_regressions_returned"]=False
    try:
        plan=decode(env["inputs"].read(root/I["plan"]["path"],I["plan"]))
        scalar_module=module(root,I["programs"]["scalar_index_api"],"public4019_scalar29_actual_child")
        scalar_binding=scalar_module.load_current(root,base,I["programs"]["scalar_index_api"])
        suite=adapter.module(env,root/I["programs"]["suite"]["path"],"interfaces_actual_suite")
        if reference:
            state=helper.begin(env,out,script)
            report["boundary_begin_returned"]=True
            report["actual_Torch"]=True
            report["complete_boundary_binding"]=copy.deepcopy(state["binding"])
            report["complete_original_provenance"]=copy.deepcopy(state["provenance"])
            torch=state["torch"]
            need(torch.__version__==I["fixed_reference"]["version"]
                 and torch.version.git_version==I["fixed_reference"]["wheel_source_commit"],
                 "actual fixed wheel version and built commit")
            api=TorchAPI(base,out,torch)
            report["suite_entered"]=True
            returned=suite.run_suite(api,plan)
            report["suite_returned"]=True
            validate_suite(returned,plan,False)
            original_progress_raw,original_progress_fact=base.whole(api.output/"suite-progress.json")
            original164_progress=dict(expected=base.encode(returned),fact=original_progress_fact)
            verify_serialized_return(base,original164_progress["expected"],original_progress_raw,
                original_progress_fact,original_progress_fact,returned)
            scalar_state=scalar_module.reference(scalar_binding,out/"scalar-index29",torch)
            report["scalar_index_suite_entered"]=True
            scalar_module.run(scalar_state)
            report["scalar_index_suite_returned"]=True
        else:
            registered={}
            tensors,registered,copied,copy_fact=load_candidate(base,env,root,I,
                args.candidate_manifest.absolute(),args.candidate_sha256,registered)
            report["complete_candidate_copy"]=dict(fact=copy_fact,value=copied)
            profile=copied["candidate_profile"]
            S=public_source_inputs(root,I)
            staging=module(root,S["programs"]["stage_package"],"public4019_reductions_child_importer")
            binder=module(root,S["programs"]["bind_public_package"],"public4019_reductions_child_initializer")
            binding={}
            package=staging.execute_public_package(base,root,S,tensors,registered,binder,binding)
            need(package.Runtime is tensors.Runtime and package.Tensor is tensors.Tensor
                 and binding["complete_initializer_executed"] is True
                 and binding["manual_export_alias_assigned"] is False
                 and binding["original_absolute_imports_executed"] is True,
                 "complete actual initializer and original nn/optimizer imports")
            report["complete_public_initializer_binding"]=binding
            observer,observer_inputs=initialize_observer(root,I)
            native_adapter=adapter.module(env,root/I["programs"]["native_adapter"]["path"],
                "interfaces_actual_native_adapter")
            report["native_Runtime_constructor_entered"]=True
            report["actual_native"]=None
            runtime=package.Runtime(Path(profile["build"]),
                dtype_runtime=Path(profile["dtype_runtime_directories"][0 if args.side=="a" else 1]),
                repository=Path(profile["native_repository"]),side=args.side,
                journal=out/"original-runtime")
            admission=copy.deepcopy(runtime._proof)
            need(admission["schema"]=="heptatorch.float32-metadata-owner-preservation.complete-public-native-admission.v1"
                 and admission["status"]=="PASS_ACTUAL_CANDIDATE_BUILD_ONLY_PENDING_PUBLIC_EXECUTION"
                 and admission["fixture"]==FIXED_SOURCE
                 and admission["public_runtime_component"]==I["runtime_loading_component"]
                 and admission["build_fixture"]==I["common_build_fixture"]
                 and admission["original_Owner_source_unchanged"] is False
                 and admission["exact_owner_successor_verified"] is True
                 and admission["owner_source"]==I["owner_source"]
                 and admission["owner_component"]==I["owner_component"]
                 and admission["complete_unit_inputs"]==I["complete_unit_inputs"]
                 and admission["all63_predecessor_non_owner_units_unchanged"] is True
                 and runtime._spec["profile"]=="public4019-float32-metadata-owner-candidate-v1"
                 and admission["union_source_inputs"]==I["union_source_inputs"]
                 and admission["source_construction"]==I["source_construction"]
                 and admission["native"]==profile["native"]
                 and admission["source"]=={key:profile["source"][key] for key in ("bytes","sha256")}
                 and admission["public_parent_routes_replayed"]==["public11","public_mean","native_union","public4019","f32_mean100","arg164","reductions_union","scalar_index","export_closed_native_union","composition_v2","integer_axis","integer_canonical","scalar_owner_canonical","f64_metadata_owner_canonical"]
                 and admission["old_image_qualification_transferred"] is False
                 and admission["actual_native_application"] is False and admission["actual_Torch"] is False,
                 "whole fresh strict4019 admission before the original finite suite")
            report["complete_candidate_admission"]=admission
            report["actual_native"]=True
            report["actual_native_image"]=copy.deepcopy(runtime._spec["native"])
            with runtime:
                api=native_adapter.NativeAPI(base,out/"native-adapter",runtime,observer)
                report["suite_entered"]=True
                returned=suite.run_suite(api,plan)
                report["suite_returned"]=True
                validate_suite(returned,plan,True)
                original_progress_raw,original_progress_fact=base.whole(api.output/"suite-progress.json")
                original164_progress=dict(expected=base.encode(returned),fact=original_progress_fact)
                verify_serialized_return(base,original164_progress["expected"],original_progress_raw,
                    original_progress_fact,original_progress_fact,returned)
                scalar_state=scalar_module.native(scalar_binding,out/"scalar-index29",runtime,observer)
                report["scalar_index_suite_entered"]=True
                scalar_module.run(scalar_state)
                report["scalar_index_suite_returned"]=True
                float32_module=adapter.module(env,root/I["programs"]["float32_owner_binding"]["path"],
                    "complete_separate_float32_owner_binding")
                float32_state={}
                report["float32_owner_regressions_entered"]=True
                float32_module.run_additional(float32_state,root,I,base,adapter,env,
                    scalar_state,runtime,observer,out/"float32-owner-regressions")
                report["float32_owner_regressions_returned"]=True
        report["suite_returned"]=True
        validate_suite(returned,plan,not reference)
        report["status"]="PASS_ACTUAL_FINITE_CANDIDATE_CHILD"
    except BaseException as error:
        primary=error
        report["status"]="FAIL_ACTUAL_FINITE_CANDIDATE_CHILD"
        report["complete_primary"]=complete_error(error)
        if scalar_state is None and hasattr(error,"complete_suite_report"):
            returned=error.complete_suite_report
        if reference and state is None:
            frames=[]
            trace=error.__traceback__
            while trace is not None:
                f=trace.tb_frame
                if f.f_code.co_name=="begin" and f.f_code.co_filename==str(root/BOUNDARY["helper"]["path"]):
                    frames.append({k:copy.deepcopy(f.f_locals[k]) for k in
                        ("initial","actual","receipt","updates") if k in f.f_locals})
                trace=trace.tb_next
            report["complete_failed_private_begin_records"]=frames
        raise
    finally:
        errors=[]
        def retain(stage,action):
            try:
                action()
            except BaseException as error:
                errors.append((stage,error))
                if primary is not None:
                    primary.add_note("interfaces "+stage+" also failed: "+repr(error))
        if state is not None:
            def finish_reference():
                helper.finish(state)
                report["boundary_finish_returned"]=True
            retain("original-private-finish",finish_reference)
        if runtime is not None:
            if not runtime.closed:
                retain("original-native-Runtime-close",runtime.close)
            if runtime._dtypes is not None and not runtime._dtypes._native._closed:
                retain("original-qualified-dtype-close",runtime._dtypes._native.close)
            report["original_Runtime_closed"]=runtime.closed
            report["original_dtype_closed"]=(runtime._dtypes is not None and runtime._dtypes._native._closed)
            if api is not None:
                def read_native():
                    report["complete_original_native_readback"]=api.verify_after_close()
                retain("whole-original-native-readback",read_native)
            if scalar_state is not None and scalar_state["suite_entered"]:
                def read_scalar_native():
                    report["complete_scalar_index_native_readback"]=scalar_module.after_close(scalar_state)
                retain("whole-original-scalar-native-readback",read_scalar_native)
            if float32_state is not None and float32_state.get("api") is not None:
                def read_float32_native():
                    float32_module.after_close(float32_state)
                retain("whole-original-additional-float32-native-readback",read_float32_native)
        if observer_inputs is not None:
            def retain_observer():
                report["complete_original_observer_inputs"]=observer_inputs.recheck()
            retain("original-observer-source-recheck",retain_observer)
        if returned is not None:
            def retain_suite():
                expected=base.encode(returned)
                fact=base.write_bytes(out/"suite-report.json",expected)
                saved,actual=base.whole(out/"suite-report.json")
                verify_serialized_return(base,expected,saved,actual,fact,returned)
                report["complete_suite_report"]=dict(fact=fact,value=returned)
            retain("complete-suite-return",retain_suite)
        if original164_progress is not None:
            def retain_original164_progress():
                saved,actual=base.whole(api.output/"suite-progress.json")
                value=verify_serialized_return(base,original164_progress["expected"],saved,actual,
                    original164_progress["fact"],returned)
                report["complete_original164_progress"]=dict(fact=actual,value=value)
            retain("whole-original164-progress-unchanged-after29",retain_original164_progress)
        if scalar_state is not None:
            def retain_scalar_stage():
                report["complete_scalar_index_stage"]=copy.deepcopy(scalar_state["complete_stage_report"])
                report["complete_scalar_index_suite"]=copy.deepcopy(scalar_state["complete_suite_report"])
                report["complete_scalar_index_progress"]=copy.deepcopy(scalar_state["complete_suite_progress"])
                report["scalar_original_164_API_reused"]=scalar_state["original_164_API_reused"]
            retain("complete-separate-scalar29-return-and-progress",retain_scalar_stage)
        if scalar_binding is not None:
            def retain_scalar_sources():
                report["complete_scalar_index_source_readback"]=scalar_module.source_readback(scalar_binding)
            retain("complete-separate-scalar29-source-inputs",retain_scalar_sources)
        if float32_state is not None:
            def retain_float32_stage():
                report["complete_float32_owner_regressions"]=float32_module.retained(float32_state)
            retain("complete-separate-float32-owner-regressions",retain_float32_stage)
        if reference:
            def retain_original_receipt():
                path=out/"private-reference-custody"/"reference-inputs.json"
                if path.is_file():
                    raw,fact=base.whole(path)
                    value=base.decode(raw)
                    report["complete_original_reference_receipt"]=dict(fact=fact,value=value)
                    report["original_eleven_predicates_recomputed"]=(
                        value.get("original_eleven_checks_recomputed") is True
                        and value.get("full_installation_provenance_verified") is True
                        and type(value.get("checks")) is dict and len(value["checks"])==11
                        and all(type(v) is bool and v for v in value["checks"].values()))
            retain("complete-original-reference-receipt",retain_original_receipt)
        if registered is not None:
            def remove_isolated_modules():
                S=public_source_inputs(root,I)
                staging=module(root,S["programs"]["stage_package"],"public4019_reductions_child_cleanup")
                report["complete_removed_candidate_modules"]=staging.remove_candidate_modules(registered)
                report["isolated_candidate_modules_removed"]=True
            retain("isolated-module-cleanup",remove_isolated_modules)
        def finish_inputs():
            report["complete_original_inputs_after"]=env["inputs"].finish()
        retain("all-original-and-copied-inputs",finish_inputs)
        report["primary_present"]=primary is not None
        report["complete_retention_errors"]=[dict(stage=stage,exception=complete_error(error))
                                            for stage,error in errors]
        if errors and primary is None:
            report["status"]="FAIL_COMPLETE_CHILD_RETENTION"
        base.write(out/"child-report.json",report)
        if errors and primary is None:
            raise errors[0][1]
    print(json.dumps(dict(status=report["status"],backend=args.backend,side=report["side"],
        actual_Torch=reference,actual_native=not reference,
        canonical_installation_modified=False,full_PyTorch_qualification=False),sort_keys=True),flush=True)

def verify_process(base,adapter,env,directory,receipt,argv,root):
    saved=decode(base.whole(directory/"runner.json")[0])
    need(saved==receipt and receipt["argv"]==argv and receipt["timeout_seconds"]==600,
         "entire original supervisor return and saved record")
    streams={}
    for channel in ("stdout","stderr"):
        raw,fact=base.whole(directory/("runner."+channel))
        need(fact["identity"]==dict(bytes=receipt[channel+"_bytes"],sha256=receipt[channel+"_sha256"]),
             "every original raw process stream")
        streams[channel]=fact
    adapter.check_process(env,directory,receipt,argv,600,root)
    return streams

def validate_scalar_child(base,adapter,env,root,I,child_out,value,backend,scalar_module,scalar_binding):
    need(value["scalar_index_suite_entered"] is True and value["scalar_index_suite_returned"] is True
         and value["original_164_suite_replaced"] is False
         and value["scalar_original_164_API_reused"] is False,
         "the complete separate29 API executed without replacing or sharing original164 state")
    original_progress=value["complete_original164_progress"]
    original_path=(child_out/"native-adapter" if backend=="native" else child_out)/"suite-progress.json"
    original_raw,original_fact=base.whole(original_path,original_progress["fact"]["identity"])
    need(original_fact==original_progress["fact"]
         and base.encode(decode(original_raw))==base.encode(original_progress["value"])
         and base.encode(original_progress["value"])==base.encode(value["complete_suite_report"]["value"]),
         "original164 progress remains whole and equal after separate29 API execution")
    env["inputs"].bind(original_path,original_fact["identity"])
    directory=child_out/"scalar-index29"
    def retained(name,record):
        path=directory/name
        raw,fact=base.whole(path,record["fact"]["identity"])
        need(fact==record["fact"] and base.encode(decode(raw))==base.encode(record["value"]),
             "complete independently retained scalar file "+name)
        env["inputs"].bind(path,fact["identity"])
        return decode(raw),fact
    stage,stage_fact=retained("suite-stage-report.json",value["complete_scalar_index_stage"])
    suite,suite_fact=retained("suite-report.json",value["complete_scalar_index_suite"])
    progress_name="native-adapter/suite-progress.json" if backend=="native" else "torch-api/suite-progress.json"
    progress,progress_fact=retained(progress_name,value["complete_scalar_index_progress"])
    need(base.encode(progress)==base.encode(suite)
         and stage["schema"]=="heptatorch.public4019-reductions-union.scalar-api-stage.v1"
         and stage["status"]==("PASS_ACTUAL_SCALAR_SUITE_PENDING_ORIGINAL_CLOSE" if backend=="native"
                              else "PASS_ACTUAL_SCALAR_SUITE_PENDING_PRIVATE_FINISH")
         and stage["backend"]==backend and stage["primary_present"] is False
         and stage["complete_retention_errors"]==[]
         and stage["complete_suite_report"]==suite_fact
         and stage["complete_suite_progress"]==progress_fact
         and stage["actual_native"] is (backend=="native")
         and stage["actual_Torch"] is (backend=="torch")
         and stage["native_admission_owned_by_caller"] is True
         and stage["private_boundary_owned_by_caller"] is True
         and stage["original_Runtime_close_owned_by_caller"] is True
         and stage["original_164_suite_or_API_replaced"] is False
         and stage["original_164_progress_modified"] is False
         and stage["Tensor_methods_simulated"] is False
         and stage["full_schema_qualification"] is False
         and stage["full_PyTorch_qualification"] is False,
         "complete supplemental original suite/progress/cleanup and finite qualification boundary")
    scalar_binding["modules"]["scalar_suite"].validate_scalar_index_suite(suite,scalar_binding["plan"])
    current_sources=scalar_module.source_readback(scalar_binding)
    need(value["complete_scalar_index_source_readback"]==current_sources
         and stage["complete_fixed_source_readback"]==current_sources,
         "every complete supplementary API source is unchanged across actual processes")
    result=dict(suite=dict(fact=suite_fact,value=suite),stage=dict(fact=stage_fact,value=stage),
                progress=dict(fact=progress_fact,value=progress),complete_fixed_source_readback=current_sources,
                same_original_Runtime_admission=True,original164_readback_replaced=False)
    if backend=="native":
        wrapper=value["complete_scalar_index_native_readback"]
        readback=wrapper["complete_original_native_readback"]
        original=value["complete_original_native_readback"]
        need(wrapper["original_164_readback_replaced"] is False
             and wrapper["original_Runtime_overridden"] is False
             and wrapper["actual_native"] is True and wrapper["actual_Torch"] is False
             and wrapper["full_schema_qualification"] is False
             and wrapper["complete_fixed_source_readback"]==current_sources
             and readback["status"]=="PASS_COMPLETE_ORIGINAL_RUNTIME_AND_OWNER_READBACK"
             and readback["actual_original_runtime_terminal_checked"] is True
             and readback["original_Runtime_overridden"] is False
             and readback["original_Session_overridden"] is False
             and readback["Tensor_methods_simulated"] is False
             and len(readback["complete_empty_Owner_checks"])==4,
             "complete independent scalar adapter verifies the same successfully closed actual Runtime")
        for role in ("runtime_report","runtime_state","original_event_readback","original_event_log",
                     "original_transport","complete_requests","complete_responses"):
            need(readback[role]==original[role],"both original adapters read the same complete Runtime record "+role)
        need(readback["complete_actual_frame_checks"]==original["complete_actual_frame_checks"]
             and readback["original_closed_writer_state"]==original["original_closed_writer_state"],
             "both actual adapters independently verified every frame and the same final committed journal")
        ordered=([suite["empty_after_all_paired_cases"]]
                 +[row["actual_original_empty_Owner"] for row in suite["native_only_controls"]])
        labels=(["scalar-index29/complete-empty-Owner"]
                +[name+"/complete-empty-Owner" for name in scalar_binding["plan"]["native_only_controls"]])
        need(base.encode(ordered)==base.encode(readback["complete_empty_Owner_checks"])
             and [row["label"] for row in ordered]==labels,
             "four complete original Owner proofs remain associated with the supplemental29 rows")
        for role in ("runtime_report","runtime_state","original_event_readback","original_event_log",
                     "original_transport","complete_requests","complete_responses","receipt_file"):
            fact=readback[role]
            path=Path(fact["path"])
            path.relative_to(child_out)
            need(base.whole(path,fact["identity"])[1]==fact,"whole scalar native record "+role)
            env["inputs"].bind(path,fact["identity"])
        for fact in readback["complete_Owner_CAS_files"]:
            path=Path(fact["path"])
            path.relative_to(directory/"native-adapter"/"owner-cas")
            need(base.whole(path,fact["identity"])[1]==fact,"whole separate scalar Owner CAS")
            env["inputs"].bind(path,fact["identity"])
        result["complete_original_native_readback"]=readback
    else:
        need("complete_scalar_index_native_readback" not in value
             and suite["native_only_controls"]==[],
             "the fixed reference receives no invented native lifetime or Owner qualification")
    return result


def collect(args):
    root=args.repository.absolute()
    I,pin=load_fixture(root,args)
    out=fresh(args.output)
    base,adapter,env,helper=boundary_environment(root,I,pin,"collector",False)
    supervisor=module(root,ROLES["process"],"interfaces_actual_original_supervisor")
    script=Path(__file__).resolve(strict=True)
    reference_python=args.python.absolute()
    need(reference_python.resolve(strict=True)==reference_python and reference_python.is_file()
         and not reference_python.is_symlink(),"actual complete private copied interpreter")
    report=dict(schema="heptatorch.public4019-reductions-scalar-composition.arg164-scalar29.actual-collection.v1",status="ENTERED",
        fixture=pin,candidate=I["candidate"],component=I["component"],
        complete_driver_identity=identity(script.read_bytes()),complete_processes=[],
        complete_comparisons=[],actual_CPython=True,actual_Torch_in_collector=False,
        Tensor_methods_simulated=False,canonical_installation_modified=False,
        candidate_installation_admitted=False,full_PyTorch_qualification=False,
        original_supervisor=ROLES["process"],per_child_timeout_seconds=600)
    failures=[]
    primary=None
    try:
        path=args.source_report.absolute()
        need(path.resolve(strict=True)==path and path==out.parent/"source-preflight"/"source-report.json",
             "same-execution source preflight record")
        raw,fact=base.whole(path)
        source_report=decode(raw)
        need(source_report["schema"]=="heptatorch.public4019-reductions-scalar-composition.arg164-scalar29.actual-source-preflight.v1"
             and source_report["status"]=="PASS_COMPLETE_ARG_REDUCE_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY"
             and source_report["fixture"]==pin and source_report["actual_CPython"] is True
             and source_report["actual_Torch"] is False and source_report["actual_native"] is False
             and source_report["actual_supervised_smoke_processes"]==1
             and source_report["controlled_process_fixtures"]==32
             and source_report["actual_arg_reduce_source_control_processes"]==1
             and source_report["arg_reduce_SOURCE_controls"]==46,
             "actual current source and original process caller preflight")
        public=source_report["complete_composed_public_SOURCE"]["value"]
        need(public["complete_fixture_identity"]==
             {key:FIXED_SOURCE[key] for key in ("bytes","sha256","blob_sha")}
             and public["status"]==PUBLIC_SOURCE_REPORT["status"]
             and source_report["original_method_SOURCE_parent"]==I["original_frontend"]
             and source_report["original_method_controls_scope"]=="UNCHANGED_ORIGINAL_PARENT_METHOD_SOURCE_ONLY",
             "composed package SOURCE and separately scoped original method controls")
        adapter.recorded_inputs(env,source_report["complete_original_inputs_after"])
        env["inputs"].bind(path,fact["identity"])
        report["complete_source_preflight"]=dict(fact=fact,value=source_report)
        copied,copy_fact=stage_candidate(base,env,root,I,args,out)
        report["complete_candidate_copy"]=dict(fact=copy_fact,value=copied)
        plan=decode(env["inputs"].read(root/I["plan"]["path"],I["plan"]))
        scalar_module=module(root,I["programs"]["scalar_index_api"],"public4019_scalar29_actual_collector")
        scalar_binding=scalar_module.load_current(root,base,I["programs"]["scalar_index_api"])
        for name,backend,side in (("torch","torch",None),("native-a","native","a"),("native-b","native","b")):
            directory=out/"processes"/name
            directory.mkdir(parents=True,exist_ok=False)
            child_out=out/"children"/name
            executable=reference_python if backend=="torch" else Path(sys.executable).resolve(strict=True)
            flags=["-I","-B"] if backend=="torch" else ["-I","-S","-B"]
            argv=[str(executable),*flags,str(script),"child","--repository",str(root),
                  "--fixture-sha256",args.fixture_sha256,"--backend",backend,"--output",str(child_out)]
            if side is not None:
                argv += ["--side",side,"--candidate-manifest",copy_fact["path"],
                         "--candidate-sha256",copy_fact["identity"]["sha256"]]
            row=dict(name=name,backend=backend,side=side,argv=argv,status="ENTERED",
                     complete_original_supervisor=None)
            report["complete_processes"].append(row)
            try:
                adapter.process_intent(env,directory,argv,600)
                receipt=supervisor.execute(argv,directory,600,cwd=root)
                row["complete_original_supervisor"]=receipt
                if (child_out/"child-report.json").is_file():
                    child_raw,child_fact=base.whole(child_out/"child-report.json")
                    child_value=decode(child_raw)
                    row["complete_child_report"]=dict(fact=child_fact,value=child_value)
                    emit_complete_json("arg-reduce-"+name+"-complete-child-report",child_raw)
                row["complete_streams"]=verify_process(base,adapter,env,directory,receipt,argv,root)
                need("complete_child_report" in row,"complete child return retained")
                value=row["complete_child_report"]["value"]
                need(value["schema"]=="heptatorch.public4019-reductions-scalar-composition.arg164-scalar29.actual-child.v1"
                     and value["status"]=="PASS_ACTUAL_FINITE_CANDIDATE_CHILD"
                     and value["fixture"]==pin and value["backend"]==backend and value["side"]==side
                     and value["candidate"]==I["candidate"] and value["component"]==I["component"]
                     and value["suite"]==I["programs"]["suite"] and value["plan"]==I["plan"]
                     and value["complete_driver_identity"]==report["complete_driver_identity"]
                     and value["actual_CPython"] is True and value["primary_present"] is False
                     and value["complete_retention_errors"]==[] and value["suite_entered"] is True
                     and value["suite_returned"] is True and value["Tensor_methods_simulated"] is False
                     and value["canonical_installation_modified"] is False
                     and value["candidate_installation_admitted"] is False
                     and value["full_PyTorch_qualification"] is False,
                     "whole exact-source child and complete finite result")
                suite_raw,suite_fact=base.whole(child_out/"suite-report.json")
                suite_value=decode(suite_raw)
                need(value["complete_suite_report"]==dict(fact=suite_fact,value=suite_value),
                     "complete actual return equals independently read whole suite report")
                validate_suite(suite_value,plan,backend=="native")
                env["inputs"].bind(child_out/"suite-report.json",suite_fact["identity"])
                if backend=="torch":
                    need(value["actual_Torch"] is True and value["actual_native"] is False
                         and value["private_boundary"]==BOUNDARY
                         and value["boundary_begin_returned"] is True
                         and value["boundary_finish_returned"] is True
                         and value["original_eleven_predicates_recomputed"] is True,
                         "actual fixed Torch and every original private boundary predicate")
                    original=helper.read(env,child_out,directory,receipt,argv,600)
                    need(original["schema"]=="heptatorch.frontend.explicit-cache.complete-isolated-private-custody-readback.v2"
                         and original["status"]=="PASS" and original["original_eleven_checks_unchanged"] is True
                         and original["original_private_helper_unchanged"] is True
                         and original["derived_private_boundary_version"]==2
                         and original["explicit_environment_updates"]==dict(EXPECTED_UPDATES,
                             TORCHINDUCTOR_CACHE_DIR=str(child_out/"torchinductor-cache"))
                         and original["torchinductor_cache_directory"]==
                             value["complete_boundary_binding"]["torchinductor_cache_directory"],
                         "entire independently read original private process and wheel custody")
                    row["complete_reference_readback"]=dict(
                        fact=base.write(out/"original-reference-readback.json",original),value=original)
                else:
                    need(value["actual_Torch"] is False and value["actual_native"] is True
                         and value["original_Runtime_closed"] is True and value["original_dtype_closed"] is True
                         and value["isolated_candidate_modules_removed"] is True
                         and value["complete_candidate_copy"]==dict(fact=copy_fact,value=copied),
                         "actual separate original Runtime and complete unchanged isolated package")
                    binding=value["complete_public_initializer_binding"]
                    admission=value["complete_candidate_admission"]
                    need(binding["complete_initializer_executed"] is True
                         and binding["manual_export_alias_assigned"] is False
                         and binding["original_absolute_imports_executed"] is True
                         and admission["fixture"]==FIXED_SOURCE
                         and admission["public_runtime_component"]==I["runtime_loading_component"]
                         and admission["build_fixture"]==I["common_build_fixture"]
                         and admission["original_Owner_source_unchanged"] is False
                         and admission["exact_owner_successor_verified"] is True
                         and admission["owner_source"]==I["owner_source"]
                         and admission["owner_component"]==I["owner_component"]
                         and admission["complete_unit_inputs"]==I["complete_unit_inputs"]
                         and admission["all63_predecessor_non_owner_units_unchanged"] is True
                         and admission["native"]==value["actual_native_image"]==copied["candidate_profile"]["native"]
                         and admission["cold_side"]==side
                         and admission["public_parent_routes_replayed"]==["public11","public_mean","native_union","public4019","f32_mean100","arg164","reductions_union","scalar_index","export_closed_native_union","composition_v2","integer_axis","integer_canonical","scalar_owner_canonical","f64_metadata_owner_canonical"]
                         and admission["actual_native_application"] is False and admission["actual_Torch"] is False,
                         "complete initializer and independent strict native admission")
                    readback=value["complete_original_native_readback"]
                    need(readback["status"]=="PASS_COMPLETE_ORIGINAL_RUNTIME_AND_OWNER_READBACK"
                         and readback["actual_original_runtime_terminal_checked"] is True
                         and readback["original_Runtime_overridden"] is False
                         and readback["original_Session_overridden"] is False
                         and len(readback["complete_empty_Owner_checks"])==5,
                         "all original native terminal and empty Owner predicates")
                    ordered_empty=([suite_value["empty_after_all_paired_cases"]]
                         +[entry["actual_original_empty_Owner"] for entry in suite_value["native_only_controls"]])
                    labels=(["paired164/complete-empty-Owner"]
                         +[name+"/complete-empty-Owner" for name in plan["native_only_controls"]])
                    need(base.encode(ordered_empty)==base.encode(readback["complete_empty_Owner_checks"])
                         and [entry["label"] for entry in ordered_empty]==labels,
                         "all complete original arg Owner proofs associate with their actual suite rows")
                    for role in ("runtime_report","runtime_state","original_event_readback","original_event_log",
                                 "original_transport","complete_requests","complete_responses","receipt_file"):
                        fact=readback[role]
                        file=Path(fact["path"])
                        file.relative_to(child_out)
                        need(base.whole(file,fact["identity"])[1]==fact,"entire unchanged native record "+role)
                        env["inputs"].bind(file,fact["identity"])
                    for fact in readback["complete_Owner_CAS_files"]:
                        file=Path(fact["path"])
                        file.relative_to(child_out/"native-adapter"/"owner-cas")
                        need(base.whole(file,fact["identity"])[1]==fact,"whole original Owner CAS remains stable")
                        env["inputs"].bind(file,fact["identity"])
                    journal=adapter.module(env,root/I["original_journal"]["path"],
                        "interfaces_independent_original_journal_"+side)
                    events=journal.read_event_log(Path(readback["original_event_log"]["path"]),
                        readback["original_event_log"]["identity"],require_terminal=True)
                    saved=decode(base.whole(readback["original_event_readback"]["path"])[0])
                    terminal=decode(base.whole(readback["runtime_report"]["path"])[0])
                    need(events==saved and terminal["complete_request_events"]==events["complete_request_events"]
                         and events["open_ordinal"] is None and events["started"]==events["finished"]
                         and terminal["native"]==value["actual_native_image"]
                         and terminal["status"]=="CLOSED_ORIGINAL_NATIVE_EOF_AND_EXIT_ZERO"
                         and terminal["native_exit_code"]==0 and terminal["side"]==side,
                         "independent original whole-journal reader and complete native terminal")
                    row["complete_independent_original_journal"]=dict(
                        fact=base.write(out/"independent-native-readback"/(side+".json"),events),
                        identity=events["identity"],records=events["records"],finished=events["finished"])
                    observer_rows=value["complete_original_observer_inputs"]
                    need(type(observer_rows) is dict and observer_rows,"complete original native observer custody")
                    observer_common=adapter.module(env,root/I["native_observer"]["common"]["path"],
                        "interfaces_independent_original_observer_common_"+side)
                    for path,native_fact in observer_rows.items():
                        unused,again=observer_common.regular(Path(path),native_fact["identity"])
                        need(again==native_fact,"whole original native observer physical input facts")
                        env["inputs"].read(Path(path),native_fact["identity"])
                row["complete_scalar_index_readback"]=validate_scalar_child(
                    base,adapter,env,root,I,child_out,value,backend,scalar_module,scalar_binding)
                if backend=="native":
                    float32_binding=adapter.module(env,root/I["programs"]["float32_owner_binding"]["path"],
                        "complete_separate_float32_owner_stopped_reader")
                    row["complete_float32_owner_regression_readback"]=float32_binding.validate_child(
                        base,adapter,env,root,I,child_out,value,side)
                else:
                    need(value["float32_owner_regressions_entered"] is False
                         and value["float32_owner_regressions_returned"] is False
                         and "complete_float32_owner_regressions" not in value,
                         "no invented native regression or Owner state in the original fixed reference")
                adapter.recorded_inputs(env,value["complete_original_inputs_after"])
                row["status"]="PASS_COMPLETE_ACTUAL_CHILD_AND_ORIGINAL_READBACK"
            except BaseException as error:
                row["status"]="FAIL_COMPLETE_ACTUAL_CHILD_OR_READBACK"
                row["complete_failure"]=complete_error(error)
                failures.append(error)
        if failures:
            raise failures[0]
        need(len(report["complete_processes"])==3 and all(r["status"]==
             "PASS_COMPLETE_ACTUAL_CHILD_AND_ORIGINAL_READBACK" for r in report["complete_processes"]),
             "all three real supervised processes")
        reference,a,b=[row["complete_child_report"]["value"] for row in report["complete_processes"]]
        need(a["actual_native_image"]==b["actual_native_image"],
             "two independent actual cold images have the same complete native identity")
        expected=reference["complete_suite_report"]["value"]["paired_cases"]
        for native in (a,b):
            observed=native["complete_suite_report"]["value"]["paired_cases"]
            for target,actual in zip(expected,observed,strict=True):
                need(base.encode(target)==base.encode(actual),
                     "complete actual paired observation "+native["side"]+"/"+target["name"])
                report["complete_comparisons"].append(dict(side=native["side"],name=target["name"],
                    status="PASS",complete_reference=target,complete_native=actual))
        need(len(report["complete_comparisons"])==328,"all164 comparisons for each real cold image")
        scalar_reference=report["complete_processes"][0]["complete_scalar_index_readback"]["suite"]["value"]
        report["complete_scalar_index_comparisons"]=[]
        for row in report["complete_processes"][1:]:
            scalar_native=row["complete_scalar_index_readback"]["suite"]["value"]
            result=scalar_module.compare(scalar_binding,scalar_native,scalar_reference,
                out/"scalar-index-comparisons"/(row["side"]+".json"))
            report["complete_scalar_index_comparisons"].append(dict(side=row["side"],**result))
            path=Path(result["fact"]["path"])
            need(base.whole(path,result["fact"]["identity"])[1]==result["fact"],
                 "whole saved complete original29 comparator result")
            env["inputs"].bind(path,result["fact"]["identity"])
        comparisons=report["complete_scalar_index_comparisons"]
        need(len(comparisons)==2 and [row["side"] for row in comparisons]==["a","b"]
             and all(row["value"]["status"]=="PASS"
                     and len(row["value"]["comparisons"])==29
                     and all(case["equal"] is True for case in row["value"]["comparisons"])
                     and row["value"]["original_164_comparison_replaced"] is False
                     and row["value"]["full_schema_qualification"] is False for row in comparisons),
             "all58 separate exact scalar-index observations pass their complete original comparator")
        report["scalar_index_exact_comparisons"]=sum(len(row["value"]["comparisons"]) for row in comparisons)
        supplemental=[row["complete_scalar_index_readback"] for row in report["complete_processes"][1:]]
        report["scalar_index_native_controls_passed"]=sum(
            len(row["suite"]["value"]["native_only_controls"]) for row in supplemental)
        report["scalar_index_complete_empty_Owner_proofs"]=sum(
            len(row["complete_original_native_readback"]["complete_empty_Owner_checks"]) for row in supplemental)
        need(report["scalar_index_exact_comparisons"]==58
             and report["scalar_index_native_controls_passed"]==6
             and report["scalar_index_complete_empty_Owner_proofs"]==8,
             "supplemental counts derive from both complete actual suites and their separate Owner checks")
        report["complete_scalar_index_source_readback"]=scalar_module.source_readback(scalar_binding)
        report["same_admitted_Runtime_for_original164_and_additional29"]=True
        additional=[row["complete_float32_owner_regression_readback"]
                    for row in report["complete_processes"][1:]]
        need([row["cold_side"] for row in additional]==["a","b"]
             and all(row["status"]=="PASS_COMPLETE_ADDITIONAL_21_AND_ORIGINAL_CLOSE_READBACK"
                     and row["complete_actual_cases"]==21
                     and row["complete_original_empty_Owner_checks"]==4
                     and row["all_three_original_API_Runtime_records_equal"] is True
                     and row["original_164_and29_replaced"] is False
                     and row["original_counts_replaced"] is False for row in additional),
             "both original cold processes additionally passed all separate21 cases and original close")
        report["float32_owner_additional_native_cases"]=sum(row["complete_actual_cases"] for row in additional)
        report["float32_owner_additional_empty_Owner_checks"]=sum(
            row["complete_original_empty_Owner_checks"] for row in additional)
        need(report["float32_owner_additional_native_cases"]==42
             and report["float32_owner_additional_empty_Owner_checks"]==8,
             "additional42 and8 remain distinct from original1320/180/74 populations")
        report["actual_Torch_reference_processes"]=1
        report["actual_native_Runtime_processes"]=2
        actual_suites=[value["complete_suite_report"]["value"] for value in (a,b)]
        actual_readbacks=[value["complete_original_native_readback"] for value in (a,b)]
        report["native_only_controls_passed"]=sum(len(value["native_only_controls"]) for value in actual_suites)
        report["complete_original_empty_Owner_proofs"]=sum(
            len(value["complete_empty_Owner_checks"]) for value in actual_readbacks)
        need(report["native_only_controls_passed"]==2*len(plan["native_only_controls"])==8
             and report["complete_original_empty_Owner_proofs"]==2*(1+len(plan["native_only_controls"]))==10,
             "counts recomputed from complete actual arg suites and associated original Owner proofs")
        report["actual_native_image"]=a["actual_native_image"]
        report["status"]="PASS_ACTUAL_PUBLIC4019_ARG164X2_SCALAR29X2_AND_ALL_ORIGINAL_LIFETIME_CONTROLS"
    except BaseException as error:
        primary=error
        report["status"]="FAIL_ISOLATED_ARG_REDUCTIONS_ACTUAL_QUALIFICATION"
        report["complete_primary"]=complete_error(error)
        raise
    finally:
        retention=[]
        def keep(stage,action):
            try:
                action()
            except BaseException as error:
                retention.append(dict(stage=stage,exception=complete_error(error)))
                if primary is not None:
                    primary.add_note("interfaces collector "+stage+" also failed: "+repr(error))
        def recheck_inputs():
            report["complete_original_inputs_after"]=env["inputs"].finish()
        keep("complete-original-inputs",recheck_inputs)
        if "complete_candidate_copy" in report:
            def recheck_copy():
                current=report["complete_candidate_copy"]["value"]
                for row in current["complete_files"]:
                    for key in ("complete_before","complete_after"):
                        fact=row[key]
                        need(base.whole(fact["path"],fact["identity"])[1]==fact,
                             "whole original and candidate package remain unchanged after all children")
                for row in current["added_files"]:
                    fact=row["complete_after"]
                    need(base.whole(fact["path"],fact["identity"])[1]==fact,
                         "whole qualifier/verifier/profile retained after all children")
                report["complete_package_before_and_after_rechecked"]=True
            keep("complete-package-copy",recheck_copy)
        report["complete_retention_errors"]=retention
        report["primary_present"]=primary is not None
        if retention and primary is None:
            report["status"]="FAIL_COMPLETE_COLLECTION_RETENTION"
        raw=base.encode(report)
        base.write_bytes(out/"collection-report.json",raw)
        emit_complete_json("arg-reduce-complete-collection-report",raw)
        if retention and primary is None:
            raise ValueError("complete collection retention failed: "+repr(retention))
    print(json.dumps(dict(status=report["status"],comparisons=len(report["complete_comparisons"]),
        actual_native_Runtime_processes=2,actual_Torch_reference_processes=1,
        canonical_installation_modified=False,full_PyTorch_qualification=False),sort_keys=True),flush=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    modes=parser.add_subparsers(dest="mode",required=True)
    for mode in ("source","child","collect"):
        command=modes.add_parser(mode)
        command.add_argument("--repository",type=Path,required=True)
        command.add_argument("--fixture-sha256",required=True)
        command.add_argument("--output",type=Path,required=True)
        if mode=="source":
            command.add_argument("--public-source-report",type=Path,required=True)
        if mode=="child":
            command.add_argument("--backend",choices=("torch","native"),required=True)
            command.add_argument("--side",choices=("a","b"))
            command.add_argument("--candidate-manifest",type=Path)
            command.add_argument("--candidate-sha256")
        if mode=="collect":
            command.add_argument("--python",type=Path,required=True)
            for name in ("dtype-package","dtype-installation","dtype-qualification",
                         "native-repository","build","source","base-source","original-native"):
                command.add_argument("--"+name,type=Path,required=True)
            command.add_argument("--active-native-sha256",required=True)
            command.add_argument("--source-report",type=Path,required=True)
    args=parser.parse_args()
    need(len(args.fixture_sha256)==64 and all(c in "0123456789abcdef" for c in args.fixture_sha256),
         "exact full fixture SHA256")
    if args.mode=="child":
        if args.backend=="native":
            need(args.side is not None and args.candidate_manifest is not None
                 and args.candidate_sha256 is not None,"complete native isolated-copy arguments")
        else:
            need(args.side is None and args.candidate_manifest is None
                 and args.candidate_sha256 is None,"reference has no native candidate runtime arguments")
    {"source":source,"child":child,"collect":collect}[args.mode](args)

if __name__=="__main__":
    main()
