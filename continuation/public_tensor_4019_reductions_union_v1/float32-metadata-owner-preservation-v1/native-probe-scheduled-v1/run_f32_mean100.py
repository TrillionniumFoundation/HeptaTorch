#!/usr/bin/env python3
"""Actual isolated F32 sum and mean; complete original Sum54 suite executes unchanged."""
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
PARENT_FIXTURE=json.loads(r'''{"path":"continuation/public_tensor_f32_mean_v1/native-qualification-v1/fixture-input.json","blob_sha":"9dfef194e8ec90a01ac18521d8499d707fc9d16c","bytes":23744,"sha256":"e78fe9d20fb19b16234ac31c83ee4f54de1016ed9869db330e1f4ea9918cf842"}''')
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
    path=root/PREFIX/"f32-mean-fixture-input.json"
    raw=path.read_bytes()
    need(hashlib.sha256(raw).hexdigest()==args.fixture_sha256,"whole fixed caller fixture")
    pin=dict(path=path.relative_to(root).as_posix(),**identity(raw))
    fixed(root,pin)
    I=decode(raw)
    need(I["schema"]=="heptatorch.float32-metadata-owner-preservation.f32-mean100.actual-fixture.v1"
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
    need(type(I["paired_cases"]) is int and I["paired_cases"]==100
         and type(I["native_only_controls"]) is int and I["native_only_controls"]==4,
         "fixed100 paired and four applicable lifetime controls; three old refusals explicitly versioned")
    public_source_inputs(root,I)
    return I,pin

def verify_sum_component(root,I):
    unused,raw=fixed(root,I["component"])
    C=decode(raw)
    unused,before=fixed(root,I["runtime_base"])
    unused,after=fixed(root,I["candidate"])
    need(C["schema"]=="heptatorch.public.f32-dim-sum.frontend-component.v1"
         and C["status"]=="SOURCE_CANDIDATE_NATIVE_QUALIFICATION_PENDING"
         and C["canonical_before"]==I["runtime_base"]
         and C["candidate_after"]==I["candidate"]
         and C["source_contract"]==I["source_contract"],
         "complete canonical and candidate F32 sum component joins")
    rows=C["edits"]
    need(type(rows) is list and len(rows)==2
         and [row["role"] for row in rows]==["Tensor.sum","Runtime._sum"],
         "exact two complete public and runtime sum methods")
    current=before
    for row in rows:
        at=row["offset_in_current_before_bytes"]
        old=row["before"].encode("utf-8")
        new=row["after"].encode("utf-8")
        need(type(at) is int and at>=0 and type(row["offset_in_current_after_bytes"]) is int
             and row["offset_in_current_after_bytes"]==at and old and new and old!=new,
             "exact sequential byte offset and effective full method replacement")
        need(current.count(old)==1 and current[at:at+len(old)]==old,
             "one complete actual prior method at its current byte offset")
        current=current[:at]+new+current[at+len(old):]
    need(current==after,"whole candidate equals exactly two sequential method replacements")
    for row in reversed(rows):
        at=row["offset_in_current_after_bytes"]
        old=row["before"].encode("utf-8")
        new=row["after"].encode("utf-8")
        need(current.count(new)==1 and current[at:at+len(new)]==new,
             "one complete candidate method at its current inverse byte offset")
        current=current[:at]+old+current[at+len(new):]
    need(current==before and identity(current)==C["complete_inverse"]["restored_identity"]
         and C["complete_inverse"]["complete_before_equal"] is True,
         "whole method inverse restores the canonical installed runtime")
    old_runtime=rows[1]["before"].encode("utf-8")
    old_body=old_runtime[old_runtime.index(b"        with self._lock:\n"):]
    need(rows[1]["after"].encode("utf-8").endswith(old_body),
         "entire original no-argument sum lock command metadata and cleanup body remains exact")
    need(C["installation"]["canonical_package_changed"] is False
         and C["installation"]["canonical_contract_changed"] is False
         and C["installation"]["candidate_copy_only"] is True
         and C["verification"]["only_two_methods_changed"] is True
         and C["verification"]["original_runtime_sum_body_retained_verbatim"] is True
         and C["scope"]["signature"]=="Tensor.sum(self, dim=None, keepdim=False)"
         and C["scope"]["new_dtype"]=="F32 only",
         "explicit isolated two-method scope without production admission")
    return C,before,after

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
    owner_bindings=module(root,OWNER_NUMERIC_BINDINGS,"fixed_owner_f32_mean100_numeric_sources")
    owner_bindings.verify(I,lambda pin:fixed(root,pin)[1],"f32_mean100")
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


def validate_sum_suite(value,plan,native):
    need(type(value) is dict and value["schema"]=="heptatorch.public-f32-dim-sum.actual-suite.v1"
         and value["status"]=="PASS_ACTUAL_PUBLIC_F32_DIM_SUM_ONLY"
         and value["backend"]==("native" if native else "torch")
         and value["Tensor_methods_simulated"] is False
         and value["full_PyTorch_qualification"] is False and value["error"] is None,
         "actual finite suite and unchanged scope")
    rows=value["paired_cases"]
    need(len(rows)==54 and [r["name"] for r in rows]==[r["name"] for r in plan["paired_cases"]]
         and all(r["status"]=="PASS" and set(r)=={"name","status","observed"} for r in rows),
         "all ordered complete paired observations")
    controls=value["native_only_controls"]
    if native:
        need(len(controls)==2 and [r["name"] for r in controls]==plan["native_only_controls"]
             and all(r["status"]=="PASS" for r in controls),
             "two actual native closed-handle controls")
    else:
        need(controls==[],"no invented Torch native-close comparison")

def load_retained_sum_plan(base,env,root,I,plan):
    parent=I["sum_parent"]
    raw=env["inputs"].read(root/parent["plan"]["path"],parent["plan"])
    original=decode(raw)
    retained=plan["retained_sum"]
    need(plan["schema"]=="heptatorch.public4019-reductions-union.f32-mean100.versioned-cases.v1"
         and retained["suite"]==parent["suite"] and retained["plan_pin"]==parent["plan"]
         and base.encode(retained["plan"])==base.encode(original)
         and base.encode(plan["paired_cases"][:54])==base.encode(original["paired_cases"])
         and plan["paired_case_count"]==100 and plan["retained_sum_case_count"]==54
         and plan["mean_case_count"]==46
         and plan["native_only_controls"][:2]==original["native_only_controls"]
         and plan["native_empty_owner_proofs_per_cold_execution"]==6,
         "whole original fixed Sum54 plan and exact retained prefix in the cumulative mean plan")
    need(parent["source_controls"]==I["programs"]["source_controls"],
         "original Sum23 source-control program remains exactly pinned")
    return original

def validate_suite(value,plan,native,sum_plan,encode):
    need(type(value) is dict and value["schema"]=="heptatorch.public4019-reductions-union.f32-mean100.versioned-suite.v1"
         and value["status"]=="PASS_ACTUAL_PUBLIC4019_F32_100_PAIRED_AND_FOUR_LIFETIME_CONTROLS"
         and value["backend"]==("native" if native else "torch")
         and value["Tensor_methods_simulated"] is False
         and value["full_PyTorch_qualification"] is False and value["error"] is None,
         "actual cumulative finite sum and mean suite with unchanged scope")
    retained=value["retained_sum_report"]
    validate_sum_suite(retained,sum_plan,native)
    rows=value["paired_cases"]
    need(len(rows)==100 and [r["name"] for r in rows]==[r["name"] for r in plan["paired_cases"]]
         and all(r["status"]=="PASS" and set(r)=={"name","status","observed"} for r in rows),
         "all ordered complete100 paired sum and mean observations")
    need(encode(rows[:54])==encode(retained["paired_cases"]),
         "all54 complete original Sum suite rows retained byte for byte")
    controls=value["native_only_controls"]
    if native:
        need(len(controls)==4 and [r["name"] for r in controls]==plan["native_only_controls"]
             and all(r["status"]=="PASS" for r in controls)
             and encode(controls[:2])==encode(retained["native_only_controls"]),
             "four applicable lifetime controls retain both entire original Sum controls")
    else:
        need(controls==[] and retained["native_only_controls"]==[],
             "no invented Torch native-close or unsupported-native comparison")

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
    report=dict(schema="heptatorch.public4019-reductions-union.f32-mean100.actual-source-preflight.v1",status="ENTERED",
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
        directory=out/"dim-sum-source-process"
        directory.mkdir()
        controls_output=out/"dim-sum-source-controls"
        argv=[str(Path(sys.executable).resolve(strict=True)),"-I","-S","-B",
              str(controls_path),"--base",str(root/I["runtime_base"]["path"]),
              "--candidate",str(root/I["sum_parent"]["candidate"]["path"]),
              "--component",str(root/I["sum_parent"]["component"]["path"]),"--output",str(controls_output)]
        adapter.process_intent(env,directory,argv,600)
        report["actual_dim_sum_source_control_processes"]=0
        receipt=supervisor.execute(argv,directory,600,cwd=root)
        report["actual_dim_sum_source_control_processes"]=1
        report["complete_dim_sum_source_process"]=receipt
        controls_report=controls_output/"source-report.json"
        if controls_report.is_file():
            control_raw,control_fact=base.whole(controls_report)
            control_value=decode(control_raw)
            report["complete_dim_sum_source_controls"]=dict(fact=control_fact,value=control_value)
            emit_complete_json("f32-mean-parent-sum-23-source-controls-report",control_raw)
        report["complete_dim_sum_source_process_streams"]=verify_process(
            base,adapter,env,directory,receipt,argv,root)
        need("complete_dim_sum_source_controls" in report,
             "complete original23 F32 sum source controls report retained")
        controlled=report["complete_dim_sum_source_controls"]["value"]
        need(controlled["schema"]=="heptatorch.public.f32-dim-sum.source-controls.v1"
             and controlled["status"]=="PASS_SOURCE_CONTROLS"
             and len(controlled["checks"])==23
             and len({row["name"] for row in controlled["checks"]})==23
             and all(row["status"]=="PASS" for row in controlled["checks"])
             and controlled["CPython_source_compiled"] is True
             and controlled["call_recorder_is_explicit_fixture"] is True
             and controlled["numerical_tensor_math_performed"] is False
             and controlled["native_executed"] is False
             and controlled["HIA_compiler_executed"] is False
             and controlled["Torch_executed"] is False and "failure" not in controlled,
             "actual fixed23 SOURCE controls with explicit call-recorder scope")
        env["inputs"].bind(controls_report,control_fact["identity"])
        report["dim_sum_SOURCE_controls"]=23
        mean_controls_pin=I["programs"]["mean_source_controls"]
        mean_controls_path,unused=fixed(root,mean_controls_pin)
        directory=out/"mean-source-process"
        directory.mkdir()
        controls_output=out/"mean-source-controls"
        argv=[str(Path(sys.executable).resolve(strict=True)),"-I","-S","-B",
              str(mean_controls_path),"--canonical",str(root/I["runtime_base"]["path"]),
              "--sum-candidate",str(root/I["sum_parent"]["candidate"]["path"]),
              "--sum-component",str(root/I["sum_parent"]["component"]["path"]),
              "--candidate",str(root/I["original_frontend"]["candidate"]["path"]),
              "--component",str(root/I["original_frontend"]["component"]["path"]),
              "--delta",str(root/I["mean_delta"]["path"]),"--output",str(controls_output)]
        adapter.process_intent(env,directory,argv,600)
        report["actual_mean_source_control_processes"]=0
        receipt=supervisor.execute(argv,directory,600,cwd=root)
        report["actual_mean_source_control_processes"]=1
        report["complete_mean_source_process"]=receipt
        controls_report=controls_output/"source-report.json"
        if controls_report.is_file():
            control_raw,control_fact=base.whole(controls_report)
            control_value=decode(control_raw)
            report["complete_mean_source_controls"]=dict(fact=control_fact,value=control_value)
            emit_complete_json("f32-mean-49-source-controls-report",control_raw)
        report["complete_mean_source_process_streams"]=verify_process(
            base,adapter,env,directory,receipt,argv,root)
        need("complete_mean_source_controls" in report,
             "complete actual49 mean source controls report retained before process validation")
        controlled=report["complete_mean_source_controls"]["value"]
        need(controlled["schema"]=="heptatorch.public.f32-mean.source-controls.v1"
             and controlled["status"]=="PASS_SOURCE_CONTROLS"
             and len(controlled["checks"])==49
             and len({row["name"] for row in controlled["checks"]})==49
             and all(row["status"]=="PASS" for row in controlled["checks"])
             and controlled["CPython_source_compiled"] is True
             and controlled["sum_parent_methods_preserved_verbatim"] is True
             and controlled["call_recorder_is_explicit_fixture"] is True
             and controlled["numerical_tensor_math_performed"] is False
             and controlled["native_executed"] is False
             and controlled["HIA_compiler_executed"] is False
             and controlled["Torch_executed"] is False and "failure" not in controlled,
             "actual fixed49 mean SOURCE controls with explicit nonnumeric call-recorder scope")
        env["inputs"].bind(controls_report,control_fact["identity"])
        report["mean_SOURCE_controls"]=49
        report["complete_original_inputs_after"]=env["inputs"].finish()
        report["status"]="PASS_COMPLETE_SUM_AND_MEAN_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY"
    except BaseException as error:
        report["status"]="FAIL_COMPLETE_SOURCE_PREFLIGHT"
        report["error"]=complete_error(error)
        raise
    finally:
        base.write(out/"source-report.json",report)
        emit_complete_json("f32-mean-source-report",base.encode(report))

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
    report=dict(schema="heptatorch.public4019-reductions-union.f32-mean100.actual-child.v1",status="ENTERED",
        fixture=pin,backend=args.backend,side=None if reference else args.side,
        candidate=I["candidate"],component=I["component"],suite=I["programs"]["suite"],plan=I["plan"],
        retained_sum_suite=I["sum_parent"]["suite"],retained_sum_plan=I["sum_parent"]["plan"],
        complete_driver_identity=identity(script.read_bytes()),actual_CPython=True,
        actual_Torch=False,actual_native=False,Tensor_methods_simulated=False,
        candidate_installation_admitted=False,canonical_installation_modified=False,
        full_PyTorch_qualification=False,private_boundary=BOUNDARY if reference else None,
        boundary_begin_returned=False,boundary_finish_returned=False,
        suite_entered=False,suite_returned=False,complete_retention_errors=[])
    primary=state=runtime=api=returned=registered=observer_inputs=None
    try:
        plan=decode(env["inputs"].read(root/I["plan"]["path"],I["plan"]))
        sum_plan=load_retained_sum_plan(base,env,root,I,plan)
        retained_sum_suite=adapter.module(env,root/I["sum_parent"]["suite"]["path"],
            "mean_retained_complete_original_sum_suite")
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
            returned=suite.run_suite(api,plan,retained_sum_suite)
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
                returned=suite.run_suite(api,plan,retained_sum_suite)
        report["suite_returned"]=True
        validate_suite(returned,plan,not reference,sum_plan,base.encode)
        report["status"]="PASS_ACTUAL_FINITE_CANDIDATE_CHILD"
    except BaseException as error:
        primary=error
        report["status"]="FAIL_ACTUAL_FINITE_CANDIDATE_CHILD"
        report["complete_primary"]=complete_error(error)
        if hasattr(error,"complete_suite_report"):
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
    report=dict(schema="heptatorch.public4019-reductions-union.f32-mean100.actual-collection.v1",status="ENTERED",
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
        need(source_report["schema"]=="heptatorch.public4019-reductions-union.f32-mean100.actual-source-preflight.v1"
             and source_report["status"]=="PASS_COMPLETE_SUM_AND_MEAN_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY"
             and source_report["fixture"]==pin and source_report["actual_CPython"] is True
             and source_report["actual_Torch"] is False and source_report["actual_native"] is False
             and source_report["actual_supervised_smoke_processes"]==1
             and source_report["controlled_process_fixtures"]==32
             and source_report["actual_dim_sum_source_control_processes"]==1
             and source_report["dim_sum_SOURCE_controls"]==23
             and source_report["actual_mean_source_control_processes"]==1
             and source_report["mean_SOURCE_controls"]==49,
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
        sum_plan=load_retained_sum_plan(base,env,root,I,plan)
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
                    emit_complete_json("f32-mean-"+name+"-complete-child-report",child_raw)
                row["complete_streams"]=verify_process(base,adapter,env,directory,receipt,argv,root)
                need("complete_child_report" in row,"complete child return retained")
                value=row["complete_child_report"]["value"]
                need(value["schema"]=="heptatorch.public4019-reductions-union.f32-mean100.actual-child.v1"
                     and value["status"]=="PASS_ACTUAL_FINITE_CANDIDATE_CHILD"
                     and value["fixture"]==pin and value["backend"]==backend and value["side"]==side
                     and value["candidate"]==I["candidate"] and value["component"]==I["component"]
                     and value["suite"]==I["programs"]["suite"] and value["plan"]==I["plan"]
                     and value["retained_sum_suite"]==I["sum_parent"]["suite"]
                     and value["retained_sum_plan"]==I["sum_parent"]["plan"]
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
                validate_suite(suite_value,plan,backend=="native",sum_plan,base.encode)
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
                         and len(readback["complete_empty_Owner_checks"])==2+len(plan["native_only_controls"])==6,
                         "all original native terminal and empty Owner predicates")
                    retained=suite_value["retained_sum_report"]
                    ordered_empty=(
                        [retained["empty_after_all_paired_cases"]]
                        +[row["actual_original_empty_Owner"] for row in retained["native_only_controls"]]
                        +[suite_value["empty_after_all_paired_cases"]]
                        +[row["actual_original_empty_Owner"] for row in suite_value["native_only_controls"][2:]])
                    expected_empty_labels=(
                        ["paired54/complete-empty-Owner"]
                        +[name+"/complete-empty-Owner" for name in sum_plan["native_only_controls"]]
                        +["mean46/complete-empty-Owner"]
                        +[name+"/complete-empty-Owner" for name in plan["native_only_controls"][2:]])
                    need(base.encode(readback["complete_empty_Owner_checks"])==base.encode(ordered_empty)
                         and [row["label"] for row in ordered_empty]==expected_empty_labels,
                         "all actual complete Owner proofs equal both suite reports in execution order for the four-control version")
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
        need(len(report["complete_comparisons"])==200,"all100 comparisons for each real cold image")
        report["actual_Torch_reference_processes"]=1
        report["actual_native_Runtime_processes"]=2
        actual_suites=[value["complete_suite_report"]["value"] for value in (a,b)]
        actual_readbacks=[value["complete_original_native_readback"] for value in (a,b)]
        report["native_only_controls_passed"]=sum(len(value["native_only_controls"]) for value in actual_suites)
        report["complete_original_empty_Owner_proofs"]=sum(
            len(value["complete_empty_Owner_checks"]) for value in actual_readbacks)
        need(report["native_only_controls_passed"]==2*len(plan["native_only_controls"])==8
             and report["complete_original_empty_Owner_proofs"]==2*(2+len(plan["native_only_controls"]))==12,
             "counts recomputed from complete actual suites and associated original Owner readbacks")
        report["original_seven_control_suite_reexecuted"]=False
        report["versioned_control_migration"]=copy.deepcopy(plan["versioned_control_migration"])
        report["actual_native_image"]=a["actual_native_image"]
        report["status"]="PASS_ACTUAL_PUBLIC4019_F32_MEAN100X2_AND_FOUR_LIFETIME_CONTROLS_PER_COLD"
    except BaseException as error:
        primary=error
        report["status"]="FAIL_ISOLATED_F32_SUM_AND_MEAN_ACTUAL_QUALIFICATION"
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
        emit_complete_json("f32-mean-complete-collection-report",raw)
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
