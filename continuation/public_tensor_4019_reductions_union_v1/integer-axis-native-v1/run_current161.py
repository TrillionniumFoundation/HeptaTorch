#!/usr/bin/env python3
"""Actual current4019 integer-axis candidate retaining all161 paired cases and one explicit globalF64 control migration."""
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

PREFIX="continuation/public_tensor_4019_reductions_union_v1/integer-axis-native-v1/"
FIXED_SOURCE=json.loads(r'''{"path":"continuation/public_tensor_4019_reductions_union_v1/integer-axis-composition-v1/fixture-input.json","blob_sha":"986ac83095f87df0871c50be78fab6fa40981f7a","bytes":216488,"sha256":"5389d7b008b2aec577a2025d0edacff501ec304f8d6a78f0c90ae1e88b31f3c6"}''')
PARENT_FIXTURE=json.loads(r'''{"path":"continuation/public_tensor_f32_multi_axis_mean_integer_v1/native-qualification-v1/fixture-input.json","blob_sha":"2e2092830898811f248846a8ba9e785577d5d3ee","bytes":45402,"sha256":"7b021e7b22293dd9736a660e12dba87025e3ffad47ebcafcc197ac400b4fdeea"}''')
VERSIONED_CONTROL_COMPONENT=json.loads(r'''{"path":"continuation/public_tensor_4019_reductions_union_v1/integer-axis-native-v1/versioned-control-component.json","blob_sha":"cca9f6b4cc0c92482c1dd2ea57c770ccf88838a9","bytes":38468,"sha256":"f51dbc371e2e097ad73dc62b5123e245e5be179fa31c8ecfbf0193892321a582"}''')
PUBLIC_SOURCE_REPORT=json.loads(r'''{"schema":"heptatorch.public4019-integer-axis.source-controls.v1","status":"PASS_SOURCE_IMPORT_CONTROLS_ONLY","compiled":201,"inputs":516,"rejections":10,"class_checks":44,"imports":5,"scalar_behavior_groups":75,"original_scalar_groups":46,"new_scalar_groups":29}''')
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
    need(root==Path(__file__).resolve(strict=True).parents[3],"actual fixed driver repository")
    path=root/PREFIX/"fixture-input.json"
    raw=path.read_bytes()
    need(hashlib.sha256(raw).hexdigest()==args.fixture_sha256,"whole fixed caller fixture")
    pin=dict(path=path.relative_to(root).as_posix(),**identity(raw))
    fixed(root,pin)
    I=decode(raw)
    need(I["schema"]=="heptatorch.public4019-integer-axis.current161.actual-fixture.v1"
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
    need(type(I["paired_cases"]) is int and I["paired_cases"]==161
         and type(I["native_only_controls"]) is int and I["native_only_controls"]==9,
         "fixed161 paired and9 current native-only controls with one explicit globalF64 migration")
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

def verify_mean_component(root,I):
    parent=dict(I)
    parent["component"]=I["sum_parent"]["component"]
    parent["candidate"]=I["sum_parent"]["candidate"]
    sum_component,before,sum_after=verify_sum_component(root,parent)
    unused,raw=fixed(root,I["component"])
    C=decode(raw)
    unused,delta_raw=fixed(root,I["mean_delta"])
    D=decode(delta_raw)
    unused,after=fixed(root,I["candidate"])
    need(C["schema"]=="heptatorch.public.f32-mean.frontend-component.v1"
         and C["status"]=="SOURCE_CANDIDATE_NATIVE_QUALIFICATION_PENDING"
         and C["canonical_before"]==I["runtime_base"]
         and C["candidate_after"]==I["candidate"]
         and C["source_contract"]==I["source_contract"]
         and C["base_sum_candidate"]==I["sum_parent"]["candidate"]
         and C["sum_component"]==I["sum_parent"]["component"]
         and C["mean_delta"]==I["mean_delta"]
         and C["complete_intermediate_after_first_two_edits"]==I["sum_parent"]["candidate"],
         "complete canonical sum-parent and cumulative mean component joins")
    need(D["schema"]=="heptatorch.public.f32-mean.frontend-delta.v1"
         and D["status"]=="SOURCE_CANDIDATE_NATIVE_QUALIFICATION_PENDING"
         and D["before"]==I["sum_parent"]["candidate"] and D["after"]==I["candidate"]
         and D["sum_methods_preserved_verbatim"] is True
         and D["all_existing_parent_bytes_preserved"] is True,
         "whole two-insertion delta preserves every sum-parent byte")
    rows=C["edits"]
    need(type(rows) is list and len(rows)==4
         and [row["role"] for row in rows]==
             ["Tensor.sum","Runtime._sum","Tensor.mean","Runtime._mean"]
         and rows[:2]==[dict(row,kind="replace") for row in sum_component["edits"]]
         and rows[2:]==D["edits"]
         and [row["kind"] for row in rows]==["replace","replace","insert","insert"],
         "exact frozen sum edits followed by two complete mean-method insertions")
    current=before
    for ordinal,row in enumerate(rows):
        at=row["offset_in_current_before_bytes"]
        old=row["before"].encode("utf-8")
        new=row["after"].encode("utf-8")
        need(type(at) is int and at>=0 and type(row["offset_in_current_after_bytes"]) is int
             and row["offset_in_current_after_bytes"]==at and new and old!=new,
             "exact sequential byte offset for cumulative mean source")
        if row["kind"]=="replace":
            need(old and current.count(old)==1 and current[at:at+len(old)]==old,
                 "exact original complete sum replacement at current byte position")
        else:
            anchor=row["anchor"].encode("utf-8")
            need(old==b"" and anchor and current.count(anchor)==1
                 and current[at:at+len(anchor)]==anchor and current.count(new)==0
                 and row["anchor_before_offset"]==at
                 and row["anchor_after_offset"]==at+len(new),
                 "one complete original method anchor at exact insertion offset")
        current=current[:at]+new+current[at+len(old):]
        if ordinal==1:
            need(current==sum_after,"whole first two cumulative edits equal frozen sum candidate")
    need(current==after,"complete actual mean candidate equals all four fixed edits")
    for ordinal in range(3,-1,-1):
        row=rows[ordinal]
        at=row["offset_in_current_after_bytes"]
        old=row["before"].encode("utf-8")
        new=row["after"].encode("utf-8")
        need(current.count(new)==1 and current[at:at+len(new)]==new,
             "one complete current method at its exact inverse byte span")
        current=current[:at]+old+current[at+len(new):]
        if row["kind"]=="insert":
            anchor=row["anchor"].encode("utf-8")
            need(current.count(anchor)==1 and current[at:at+len(anchor)]==anchor,
                 "complete original method anchor restored after removing mean method")
        if ordinal==2:
            need(current==sum_after and identity(current)==D["complete_inverse"]["restored_identity"]
                 and D["complete_inverse"]["complete_before_equal"] is True,
                 "whole inverse of two mean insertions restores the exact sum candidate")
    need(current==before and identity(current)==C["complete_inverse"]["restored_identity"]
         and C["complete_inverse"]["complete_before_equal"] is True,
         "complete cumulative inverse restores the canonical runtime")
    need(C["installation"]["canonical_package_changed"] is False
         and C["installation"]["canonical_contract_changed"] is False
         and C["installation"]["candidate_copy_only"] is True
         and C["verification"]["all_sum_behavior_source_preserved_verbatim"] is True
         and C["verification"]["original_view_backwards_Owner_and_runtime_admission_preserved_verbatim"] is True
         and C["scope"]["signature"]=="Tensor.mean(self, dim=None, keepdim=False)"
         and C["scope"]["dtype"]=="F32 only"
         and C["scope"]["F64_mean_supported"] is False
         and C["scope"]["multi_axis_mean_supported"] is False
         and C["scope"]["new_retained_gradient_admission"] is False
         and C["scope"]["new_HIA_operator_required"] is False,
         "explicit finite F32 mean extension without production or broader native admission")
    return C,before,after

def verify_multi_axis_component(root,I):
    parent=dict(I)
    parent["component"]=I["mean_parent"]["component"]
    parent["candidate"]=I["mean_parent"]["candidate"]
    mean_component,before,mean_after=verify_mean_component(root,parent)
    unused,raw=fixed(root,I["component"])
    C=decode(raw)
    unused,delta_raw=fixed(root,I["multi_axis_delta"])
    D=decode(delta_raw)
    unused,after=fixed(root,I["candidate"])
    need(C["schema"]=="heptatorch.public.f32-multi-axis-mean.frontend-component.v1"
         and C["status"]=="SOURCE_CANDIDATE_NATIVE_QUALIFICATION_PENDING"
         and C["canonical_before"]==I["runtime_base"]
         and C["base_mean_candidate"]==I["mean_parent"]["candidate"]
         and C["mean_component"]==I["mean_parent"]["component"]
         and C["multi_axis_delta"]==I["multi_axis_delta"]
         and C["candidate_after"]==I["candidate"]
         and C["source_contract"]==I["source_contract"]
         and C["complete_intermediate_after_first_four_edits"]==I["mean_parent"]["candidate"],
         "complete canonical mean-parent and multi-axis component joins")
    need(D["schema"]=="heptatorch.public.f32-multi-axis-mean.delta.v1"
         and D["status"]=="SOURCE_CANDIDATE_NATIVE_QUALIFICATION_PENDING"
         and D["before"]==I["mean_parent"]["candidate"] and D["after"]==I["candidate"]
         and D["complete_before_utf8"].encode("utf-8")==mean_after
         and D["complete_after_utf8"].encode("utf-8")==after,
         "actual complete parent and candidate bytes in the new three-edit delta")
    rows=C["edits"]
    need(type(rows) is list and len(rows)==7 and rows[:4]==mean_component["edits"]
         and rows[4:]==D["edits"] and len(D["edits"])==3
         and [r["role"] for r in rows[4:]]==[
             "Tensor.mean docstring","Runtime._mean tuple/list delegation","Runtime._mean_dimensions"]
         and [r["kind"] for r in rows[4:]]==["replace","replace","insert"],
         "four fixed parent edits plus only the exact multi-axis frontend changes")
    current=before
    for ordinal,row in enumerate(rows):
        at=row["offset_in_current_before_bytes"]
        old,new=row["before"].encode("utf-8"),row["after"].encode("utf-8")
        need(type(at) is int and at>=0 and row["offset_in_current_after_bytes"]==at
             and new and old!=new,"complete sequential byte positions")
        if row["kind"]=="replace":
            need(old and current.count(old)==1 and current[at:at+len(old)]==old,
                 "unique complete original replacement")
        else:
            anchor=row["anchor"].encode("utf-8")
            need(old==b"" and anchor and current.count(anchor)==1
                 and current[at:at+len(anchor)]==anchor and current.count(new)==0,
                 "complete exact unique insertion anchor")
        current=current[:at]+new+current[at+len(old):]
        if ordinal==3:
            need(current==mean_after,"whole old four edits still equal the fixed mean candidate")
    need(current==after,"whole candidate equals exact seven-edit forward reconstruction")
    for ordinal in range(6,-1,-1):
        row=rows[ordinal]
        at=row["offset_in_current_after_bytes"]
        old,new=row["before"].encode("utf-8"),row["after"].encode("utf-8")
        need(current[at:at+len(new)]==new,"whole precise reverse byte span")
        current=current[:at]+old+current[at+len(new):]
        if row["kind"]=="insert":
            anchor=row["anchor"].encode("utf-8")
            need(current.count(anchor)==1 and current[at:at+len(anchor)]==anchor,
                 "complete original anchor after inverse")
        if ordinal==4:
            need(current==mean_after and identity(current)==D["complete_inverse"]["restored_identity"]
                 and D["complete_inverse"]["complete_before_equal"] is True,
                 "new three-edit whole inverse restores original mean candidate")
    need(current==before and identity(current)==C["complete_inverse"]["restored_identity"]
         and C["complete_inverse"]["complete_before_equal"] is True,
         "complete inverse restores canonical installed runtime")
    need(C["installation"]==dict(canonical_package_changed=False,canonical_contract_changed=False,
                                candidate_copy_only=True)
         and C["scope"]["signature"]=="Tensor.mean(self, dim=None, keepdim=False)"
         and C["scope"]["new_dtype"]=="F32 only"
         and C["scope"]["original_mean_None_and_integer_paths_preserved"] is True
         and C["scope"]["original_sum_methods_preserved"] is True
         and C["scope"]["F64_multi_axis_mean_supported"] is False
         and C["scope"]["higher_order_autograd_claimed"] is False,
         "isolated finite multi-axis change leaves original admission and installed package intact")
    return C,before,after


def verify_original_component(root,I):
    parent=dict(I)
    parent["candidate"]=I["integer_parent"]["candidate"]
    parent["component"]=I["integer_parent"]["component"]
    parent["multi_axis_delta"]=I["integer_parent"]["delta"]
    old_component,before,old_after=verify_multi_axis_component(root,parent)
    unused,old_delta_raw=fixed(root,I["integer_parent"]["delta"])
    old_delta=decode(old_delta_raw)
    unused,mean_raw=fixed(root,I["mean_parent"]["candidate"])
    unused,component_raw=fixed(root,I["component"])
    C=decode(component_raw)
    unused,delta_raw=fixed(root,I["multi_axis_delta"])
    D=decode(delta_raw)
    unused,after=fixed(root,I["candidate"])
    exact=json.loads(r'''{"role":"Runtime._mean_dimensions later-bool integer parsing","kind":"replace","before":"        if any(type(axis) is not int for axis in dimensions):\n            raise TypeError(\"mean dimensions must be Python ints, not bool\")\n","after":"        if any(type(axis) is not int and not (index > 0 and type(axis) is bool)\n               for index, axis in enumerate(dimensions)):\n            raise TypeError(\"mean dimensions must start with a Python int; later bool axes are accepted\")\n        dimensions = tuple(int(axis) for axis in dimensions)\n","offset_in_current_before_bytes":67039,"offset_in_current_after_bytes":67039}''')
    need(C["schema"]=="heptatorch.public.f32-multi-axis-mean-integer.frontend-component.v1"
         and D["schema"]=="heptatorch.public.f32-multi-axis-mean-integer.delta.v1"
         and C["status"]==D["status"]=="SOURCE_CANDIDATE_NATIVE_QUALIFICATION_PENDING"
         and C["canonical_before"]==I["runtime_base"]
         and C["base_mean_candidate"]==I["mean_parent"]["candidate"]
         and C["mean_component"]==I["mean_parent"]["component"]
         and C["candidate_after"]==I["candidate"]
         and C["multi_axis_delta"]==I["multi_axis_delta"]
         and C["source_contract"]==I["source_contract"]
         and C["integer_parent"]==I["integer_parent"]["candidate"]
         and C["integer_parent_component"]==I["integer_parent"]["component"]
         and C["integer_parent_delta"]==I["integer_parent"]["delta"]
         and C["complete_intermediate_after_first_four_edits"]==I["mean_parent"]["candidate"]
         and C["complete_intermediate_after_first_seven_edits"]==I["integer_parent"]["candidate"],
         "whole canonical, mean and original multi-axis parent joins")
    need(C["edits"]==old_component["edits"]+[exact]
         and D["edits"]==old_delta["edits"]+[exact]
         and D["before"]==I["mean_parent"]["candidate"] and D["after"]==I["candidate"]
         and D["complete_before_utf8"].encode("utf-8")==mean_raw
         and D["complete_after_utf8"].encode("utf-8")==after
         and D["integer_parent"]==I["integer_parent"]["candidate"]
         and D["integer_parent_component"]==I["integer_parent"]["component"]
         and D["integer_parent_delta"]==I["integer_parent"]["delta"]
         and D["integer_parser_edit"]==exact,
         "only the fixed later-bool parser literal extends the complete original routes")
    at=exact["offset_in_current_before_bytes"]
    old,new=exact["before"].encode("utf-8"),exact["after"].encode("utf-8")
    need(exact["offset_in_current_after_bytes"]==at and old_after.count(old)==1
         and old_after[at:at+len(old)]==old
         and old_after[:at]+new+old_after[at+len(old):]==after,
         "complete one-edit forward from the immutable old multi-axis candidate")
    need(after[at:at+len(new)]==new
         and after[:at]+old+after[at+len(new):]==old_after
         and C["complete_integer_parent_inverse"]["restored_identity"]==identity(old_after)
         and C["complete_integer_parent_inverse"]["complete_before_equal"] is True
         and D["complete_integer_parent_inverse"]==C["complete_integer_parent_inverse"]
         and C["complete_inverse"]["restored_identity"]==identity(before)
         and C["complete_inverse"]["complete_before_equal"] is True
         and D["complete_inverse"]["restored_identity"]==identity(mean_raw)
         and D["complete_inverse"]["complete_before_equal"] is True,
         "complete inverse preserves the old multi-axis, mean and canonical source bodies")
    need(C["fixed_upstream_sources"]==D["fixed_upstream_sources"]==I["fixed_parser_sources"]
         and C["original_actual_finding"]==I["original_axis_finding"]
         and C["installation"]==old_component["installation"]
         and C["scope"]["signature"]==old_component["scope"]["signature"]
         and C["scope"]["new_dtype"]=="F32 only"
         and C["scope"]["scalar_bool_rejection_preserved"] is True
         and C["scope"]["leading_bool_rejection_preserved"] is True
         and C["scope"]["integer_subclasses_and_custom_index_protocol_not_newly_admitted"] is True
         and C["scope"]["original_mean_None_and_integer_paths_preserved"] is True
         and C["scope"]["original_sum_methods_preserved"] is True
         and C["scope"]["F64_multi_axis_mean_supported"] is False
         and C["scope"]["higher_order_autograd_claimed"] is False,
         "the fixed finite parser repair grants no broader protocol or native qualification")
    return C,before,after


def verify_versioned_population(root,I):
    need(I["versioned_control_component"] == VERSIONED_CONTROL_COMPONENT,
         "one complete fixed current native-control migration")
    C=decode(fixed(root,VERSIONED_CONTROL_COMPONENT)[1])
    P=decode(fixed(root,PARENT_FIXTURE)[1])
    need(C["schema"]=="heptatorch.public4019-integer-axis.current161.versioned-control-component.v1"
         and C["original_suite"]==P["programs"]["suite"]
         and C["candidate_suite"]==I["programs"]["suite"]
         and C["original_plan"]==P["plan"] and C["candidate_plan"]==I["plan"]
         and C["unmodified_original_native_adapter"]==P["programs"]["native_adapter"]
         ==I["programs"]["native_adapter"],
         "whole original161 suite/plan and unchanged original eleven-empty Owner adapter")
    for old_pin,new_pin,edits in (
            (C["original_suite"],C["candidate_suite"],C["suite_ordered_literal_edits"]),
            (C["original_plan"],C["candidate_plan"],C["plan_ordered_literal_edits"])):
        before=fixed(root,old_pin)[1]
        after=fixed(root,new_pin)[1]
        current=before
        for edit in edits:
            at=edit["offset_in_current_before_bytes"]
            old,new=edit["before"].encode(),edit["after"].encode()
            need(type(at) is int and 0<=at<=len(current)
                 and edit["offset_in_current_after_bytes"]==at
                 and current[at:at+len(old)]==old,
                 "complete original control/suite literal forward")
            current=current[:at]+new+current[at+len(old):]
        need(current==after,"complete versioned control/suite forward endpoint")
        for edit in reversed(edits):
            at=edit["offset_in_current_after_bytes"]
            old,new=edit["before"].encode(),edit["after"].encode()
            need(current[at:at+len(new)]==new,"complete original control/suite literal inverse")
            current=current[:at]+old+current[at+len(new):]
        need(current==before,"complete historical suite/plan restored without reclassifying its result")
    old_plan=decode(fixed(root,P["plan"])[1])
    plan=decode(fixed(root,I["plan"])[1])
    old_names,new_names=old_plan["native_only_controls"],plan["native_only_controls"]
    need(plan["paired_cases"]==old_plan["paired_cases"]
         and len(plan["paired_cases"])==plan["paired_case_count"]==161
         and len(old_names)==len(new_names)==9
         and old_names[4]=="mean-f64-unsupported"
         and new_names[4]=="mean-f64-global-supported-axis-refused"
         and old_names[:4]==new_names[:4] and old_names[5:]==new_names[5:]
         and C["old_control_names"]==old_names and C["new_control_names"]==new_names
         and C["paired_case_rows_preserved"]==161 and C["paired_case_rows_changed"]==0
         and C["unchanged_other_native_controls"]==8
         and C["native_empty_Owner_checks_per_cold_preserved"]==11
         and plan["native_empty_owner_proofs_per_cold_execution"]==11
         and C["global_F64_value_derivation"]==plan["versioned_control_migration"]
         and plan["versioned_control_migration"]["original_global_refusal_claimed_passed"] is False
         and C["historical_322_comparisons_transferred"] is False,
         "all161 paired rows and eight other native controls remain complete and unchanged")
    need(C["whole_forward_inverse"] is True
         and C["original_dimensioned_F64_refusal_body_unchanged"] is True
         and C["all_comparison_numerical_tolerances_unchanged"] is True
         and C["exact_original_retained_sum_suite"]==I["sum_parent"]["suite"],
         "the only current numerical-domain migration is the explicit globalF64 native control")
    import ast
    def definitions(raw):
        lines=raw.splitlines(keepends=True)
        tree=ast.parse(raw)
        result={}
        for node in tree.body:
            if isinstance(node,ast.FunctionDef):
                start=min([node.lineno]+[value.lineno for value in node.decorator_list])-1
                end=node.end_lineno
                while end<len(lines) and not lines[end].strip():
                    end+=1
                result[node.name]=b"".join(lines[start:end])
        return result
    before=definitions(fixed(root,P["programs"]["suite"])[1])
    after=definitions(fixed(root,I["programs"]["suite"])[1])
    need(set(before)==set(after),"complete original suite function population")
    for row in C["complete_unchanged_suite_definitions"]:
        name=row["name"]
        need(before[name]==after[name] and identity(after[name])==
             {key:row[key] for key in ("bytes","sha256","blob_sha")},
             "complete unchanged actual suite function "+name)
    for role,body in (("complete_original_native_mean_control",before["native_mean_control"]),
                       ("complete_versioned_native_mean_control",after["native_mean_control"])):
        row=C[role]
        need(row["source"].encode()==body and identity(body)==
             {key:row[key] for key in ("bytes","sha256","blob_sha")},
             "whole historical/current global-F64 control body retained "+role)
    return C


def public_source_inputs(root,I):
    need(I["public_source_fixture"]==FIXED_SOURCE and I["original_finite_fixture"]==PARENT_FIXTURE,
         "fixed new canonical SOURCE and whole original161 finite parent")
    S=decode(fixed(root,FIXED_SOURCE)[1])
    need(S["schema"]=="heptatorch.public4019-integer-axis.public-surface-fixture.v1"
         and S["status"]=="PENDING_ACTUAL_SOURCE_AND_NATIVE"
         and all(S[k] is False for k in ("actual_native","actual_Torch","full_PyTorch_qualification",
                                        "old_image_qualification_transferred","historical_322_comparisons_transferred")),
         "complete canonical integer-axis SOURCE confers no numerical qualification")
    for role in ("candidate","component","runtime_loading_component","runtime_base","source_spec",
                 "public_contract","native_contract","values_source","original_roles","private_boundary",
                 "original_journal","native_observer","dtype_common","source_construction","base_native",
                 "base_source","source_contract","common_build_fixture","build_fixture","union_source_inputs",
                 "public_binding","profile_contract","dependencies","native_tools","integer_axis_component",
                 "integer_axis_actual_source","complete_core_unit_inputs"):
        need(I[role]==S[role],"same complete current4019 source/build role "+role)
    for role in ("runtime_candidate","qualifier","package_verifier","initializer","bind_public_package","stage_package"):
        need(I["programs"][role]==S["programs"][role],"source-owned public program "+role)
    need(I["programs"]["public_source_controls"]==S["programs"]["source_controls"]
         and I["profile_contract"]["old_profile_fallback"] is False,
         "complete current canonical SOURCE and no historical-profile fallback")
    P=decode(fixed(root,PARENT_FIXTURE)[1])
    for role in ("original_roles","private_boundary","original_journal","native_observer",
                 "values_source","public_contract","runtime_base","source_spec","fixed_reference",
                 "sum_parent","mean_parent","integer_parent","mean_delta","multi_axis_delta",
                 "multi_axis_source_input","fixed_parser_sources","original_axis_finding",
                 "integer_parser_source_derivation","serialization_source","native_adapter_component"):
        need(I[role]==P[role],"whole original161 custody and method-source ancestry "+role)
    for role in ("source_controls","mean_source_controls","multi_axis_source_controls","native_adapter"):
        need(I["programs"][role]==P["programs"][role],"whole original program "+role)
    need(I["original_frontend"]==dict(candidate=P["candidate"],component=P["component"],
                                     multi_axis_delta=P["multi_axis_delta"])
         and I["historical_322_comparisons_transferred"] is False
         and I["functional_mean_entry_qualification"] is False,
         "separately scoped original method controls and no historical numeric transfer")
    original_component,original_base,original_candidate=verify_original_component(root,P)
    need(original_base==fixed(root,P["runtime_base"])[1]
         and original_candidate==fixed(root,P["candidate"])[1]
         and original_component==decode(fixed(root,P["component"])[1]),
         "complete original161 frontend proof remains unchanged under its own whole fixture")
    verify_versioned_population(root,I)
    files={row["path"]:row for row in I["files"]}
    for row in S["files"]+P["files"]+[FIXED_SOURCE,PARENT_FIXTURE,VERSIONED_CONTROL_COMPONENT]:
        need(files.get(row["path"])==row,"whole fixed original/current inventory "+row["path"])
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
    env["inputs"].bind(behavior_path,behavior_fact["identity"])
    env["inputs"].bind(path,fact["identity"])
    ancestor=r["complete_integer_axis_SOURCE45_ancestor"]
    need(ancestor["whole_report_reconstructed"] is True and ancestor["source_groups"]==45
         and ancestor["complete_identity"]==S["integer_axis_actual_source"]["complete_identity"]
         and ancestor["historical_322_comparisons_transferred"] is False
         and ancestor["current_native_qualification"] is False
         and r["integer_axis_ancestor_qualification_scope"]["historical_groups_reexecuted_by_this_program"] is False,
         "whole actual parser SOURCE45 is retained only as an explicit source ancestor")
    return dict(fact=fact,value=r)


def verify_component(root,I):
    S=public_source_inputs(root,I)
    staging=module(root,S["programs"]["stage_package"],"public4019_integer_axis_actual_source_stager")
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
    staging=module(root,S["programs"]["stage_package"],"public4019_integer_axis_actual_package_stager")
    return staging.stage_candidate(base,env,root,S,args,output)


def load_candidate(base,env,root,I,manifest_path,wanted_sha256,registered):
    S=public_source_inputs(root,I)
    staging=module(root,S["programs"]["stage_package"],"public4019_integer_axis_actual_package_loader")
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
    mean_parent=I["mean_parent"]
    mean_raw=env["inputs"].read(root/mean_parent["plan"]["path"],mean_parent["plan"])
    original_mean=decode(mean_raw)
    mean=plan["retained_mean"]
    names=plan["native_only_controls"]
    migration=plan["versioned_control_migration"]
    need(len(names)==9 and names[4]=="mean-f64-global-supported-axis-refused"
         and migration["original_name"]=="mean-f64-unsupported"
         and migration["current_name"]==names[4] and migration["ordinal_zero_based"]==4
         and migration["paired_case_rows_changed"]==0
         and migration["original_global_refusal_claimed_passed"] is False,
         "only the explicitly versioned globalF64 control changes current native-domain expectations")
    historical_control_names=names[:4]+[migration["original_name"]]+names[5:]
    need(plan["schema"]=="heptatorch.public4019-integer-axis.current161.actual-cases.v1"
         and retained["suite"]==parent["suite"] and retained["plan_pin"]==parent["plan"]
         and base.encode(retained["plan"])==base.encode(original)
         and base.encode(plan["paired_cases"][:54])==base.encode(original["paired_cases"])
         and base.encode(plan["paired_cases"][:100])==base.encode(original_mean["paired_cases"])
         and mean["suite"]==mean_parent["suite"] and mean["case_plan"]==mean_parent["plan"]
         and mean["paired_case_count"]==46
         and base.encode(mean["paired_cases"])==base.encode(original_mean["paired_cases"][54:])
         and mean["original_native_controls"]==original_mean["native_only_controls"][2:]
         and mean["unchanged_native_controls"]==original_mean["native_only_controls"][2:5]
         and historical_control_names[:5]==original_mean["native_only_controls"][:5]
         and [row["original"] for row in mean["migration"]]==original_mean["native_only_controls"][5:]
         and all(row["replacements"] and row["reason"] for row in mean["migration"])
         and plan["paired_case_count"]==161 and plan["retained_sum_case_count"]==54
         and plan["mean_case_count"]==107 and plan["multi_axis_case_count"]==61
         and plan["native_only_controls"][:2]==original["native_only_controls"]
         and plan["native_empty_owner_proofs_per_cold_execution"]==11,
         "whole retained Sum54 and Mean46 plans with explicit two-control version migration")
    names={row["name"] for row in plan["paired_cases"]}|set(plan["native_only_controls"])
    need(all(name in names for row in mean["migration"] for name in row["replacements"]),
         "every historical tuple/list refusal replacement names an actual fixed case")
    need(parent["source_controls"]==I["programs"]["source_controls"]
         and mean_parent["source_controls"]==I["programs"]["mean_source_controls"],
         "original Sum23 and Mean49 source programs remain exactly pinned")
    integer_parent=I["integer_parent"]
    integer_raw=env["inputs"].read(root/integer_parent["plan"]["path"],integer_parent["plan"])
    original_multi=decode(integer_raw)
    retained_multi=plan["retained_multi_axis"]
    need(original_multi["schema"]=="heptatorch.public-f32-multi-axis-mean.actual-cases.v1"
         and original_multi["paired_case_count"]==151
         and len(original_multi["paired_cases"])==151
         and retained_multi["case_plan"]==integer_parent["plan"]
         and retained_multi["suite"]==integer_parent["suite"]
         and retained_multi["candidate"]==integer_parent["candidate"]
         and retained_multi["paired_case_count"]==151
         and retained_multi["unchanged_complete_case_rows"]==150
         and retained_multi["ordered_original_case_names"]==[row["name"] for row in original_multi["paired_cases"]]
         and historical_control_names==original_multi["native_only_controls"]
         and plan["native_empty_owner_proofs_per_cold_execution"]==original_multi["native_empty_owner_proofs_per_cold_execution"],
         "the complete old151 call roster and every historical native control remain bound before the explicit one-control version")
    migration=retained_multi["reclassified_case"]
    need(migration["ordinal_zero_based"]==142
         and migration["name"]=="mean-multi-tuple-bool-axis"
         and migration["before"]==original_multi["paired_cases"][142]
         and migration["after"]==plan["paired_cases"][142]
         and migration["actual_finding"]==I["original_axis_finding"]
         and migration["reason"] and migration["before"]["kind"]=="refusal"
         and migration["after"]["kind"]=="forward"
         and migration["after"]["expected_shape"]==[]
         and migration["after"]["expected_nan_elements"]==0,
         "only the originally accepted later-bool call changes from refusal to positive")
    for ordinal,old_case in enumerate(original_multi["paired_cases"]):
        new_case=plan["paired_cases"][ordinal]
        if ordinal==142:
            need(all(base.encode(old_case[key])==base.encode(new_case[key])
                     for key in ("name","dtype","shape","logical_input_shape","dim","keepdim")),
                 "all original bool-call arguments retained exactly")
        else:
            need(base.encode(old_case)==base.encode(new_case),
                 "entire unchanged original case "+old_case["name"])
    need(retained_multi["appended_case_count"]==10
         and retained_multi["appended_case_names"]==[row["name"] for row in plan["paired_cases"][151:]]
         and len(plan["paired_cases"])==161
         and len({row["name"] for row in plan["paired_cases"]})==161
         and sum(row["kind"]=="backward" for row in plan["paired_cases"][151:])==2
         and retained_multi["historical_original_plan_modified"] is False
         and retained_multi["historical_actual_verdict_transferred"] is False,
         "ten explicit extra boundaries include tracked tuple and list forward/backward calls")
    return original


def validate_suite(value,plan,native,sum_plan,encode):
    need(type(value) is dict and value["schema"]=="heptatorch.public4019-integer-axis.current161.actual-suite.v1"
         and value["status"]=="PASS_CURRENT4019_INTEGER161_WITH_VERSIONED_GLOBAL_F64_CONTROL"
         and value["backend"]==("native" if native else "torch")
         and value["Tensor_methods_simulated"] is False
         and value["full_PyTorch_qualification"] is False and value["error"] is None,
         "actual finite sum and multi-axis mean suite with retained original paired cases")
    retained=value["retained_sum_report"]
    validate_sum_suite(retained,sum_plan,native)
    rows=value["paired_cases"]
    need(len(rows)==161 and [r["name"] for r in rows]==[r["name"] for r in plan["paired_cases"]]
         and all(r["status"]=="PASS" and set(r)=={"name","status","observed"} for r in rows),
         "all ordered complete161 paired sum and multi-axis mean observations")
    need(encode(rows[:54])==encode(retained["paired_cases"]),
         "all54 complete original Sum suite rows retained byte for byte")
    controls=value["native_only_controls"]
    if native:
        need(len(controls)==9 and [r["name"] for r in controls]==plan["native_only_controls"]
             and all(r["status"]=="PASS" for r in controls)
             and encode(controls[:2])==encode(retained["native_only_controls"]),
             "nine actual native controls retain both entire original Sum controls")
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
    report=dict(schema="heptatorch.public4019-integer-axis.current161.actual-source-preflight.v1",status="ENTERED",
        fixture=pin,compiled=[],actual_CPython=True,actual_Torch=False,actual_native=False,
        controlled_process_fixtures=32,actual_supervised_smoke_processes=0)
    try:
        verify_component(root,I)
        report["complete_composed_public_SOURCE"]=require_public_source_report(base,env,root,I,args,out)
        report["original_method_SOURCE_parent"]=I["original_frontend"]
        report["original_method_controls_scope"]="UNCHANGED_ORIGINAL_PARENT_METHOD_SOURCE_ONLY"
        report["complete_versioned_control_source"]=verify_versioned_population(root,I)
        report["historical_322_comparisons_transferred"]=False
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
              "--candidate",str(root/I["mean_parent"]["candidate"]["path"]),
              "--component",str(root/I["mean_parent"]["component"]["path"]),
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
        controls_pin=I["programs"]["multi_axis_source_controls"]
        controls_path,unused=fixed(root,controls_pin)
        directory=out/"multi-axis-mean-source-process"
        directory.mkdir()
        controls_output=out/"multi-axis-mean-source-controls"
        argv=[str(Path(sys.executable).resolve(strict=True)),"-I","-S","-B",
              str(controls_path),"--repository",str(root),
              "--input",str(root/I["multi_axis_source_input"]["path"]),
              "--output",str(controls_output)]
        adapter.process_intent(env,directory,argv,600)
        report["actual_multi_axis_mean_source_control_processes"]=0
        receipt=supervisor.execute(argv,directory,600,cwd=root)
        report["actual_multi_axis_mean_source_control_processes"]=1
        report["complete_multi_axis_mean_source_process"]=receipt
        controls_report=controls_output/"source-report.json"
        if controls_report.is_file():
            control_raw,control_fact=base.whole(controls_report)
            control_value=decode(control_raw)
            report["complete_multi_axis_mean_source_controls"]=dict(fact=control_fact,value=control_value)
            emit_complete_json("f32-multi-axis-mean-integer-40-source-controls-report",control_raw)
        report["complete_multi_axis_mean_source_process_streams"]=verify_process(
            base,adapter,env,directory,receipt,argv,root)
        need("complete_multi_axis_mean_source_controls" in report,
             "complete actual40 controls retained before process verdict")
        controlled=report["complete_multi_axis_mean_source_controls"]["value"]
        need(controlled["schema"]=="heptatorch.public.f32-multi-axis-mean-integer.source-controls.v1"
             and controlled["status"]=="PASS_MULTI_AXIS_MEAN_INTEGER_SOURCE_CONTROLS"
             and controlled["complete_checks"]==controlled["passed_checks"]==40
             and len(controlled["checks"])==40
             and len({row["name"] for row in controlled["checks"]})==40
             and all(row["status"]=="PASS" for row in controlled["checks"])
             and controlled["CPython_source_compiled"] is True
             and controlled["original_Tensor_and_Runtime_methods_executed"] is True
             and controlled["original_wire_packet_and_reply_parser_executed"] is True
             and controlled["call_recorder_is_explicit_fixture"] is True
             and controlled["cleanup_success_not_inferred_from_attempt"] is True
             and controlled["native_Owner_instantiated"] is False
             and controlled["actual_network"] is False
             and controlled["numerical_tensor_math_performed"] is False
             and controlled["native_executed"] is False
             and controlled["HIA_compiler_executed"] is False
             and controlled["Torch_executed"] is False and "error" not in controlled,
             "actual40 original frontend and wire controls with explicit nonnumeric seams")
        env["inputs"].bind(controls_report,control_fact["identity"])
        report["multi_axis_mean_SOURCE_controls"]=40
        serialization=I["serialization_source"]
        need(serialization["fixed_dependencies"]["physical_common"]==ROLES["physical_common"],
             "serialized-return controls use the same complete original physical producer")
        control_module=module(root,serialization["program"],"mean_integer_serialization_controls")
        need(control_module.FIXED==serialization["fixed_dependencies"],
             "all immutable original serialization dependencies are fixed")
        serialization_returned=control_module.run(root,{"multi_axis_mean":I["programs"]["driver"]},
                                                  out/"serialization-source-controls")
        serialization_path=out/"serialization-source-controls"/"serialization-report.json"
        serialization_raw,serialization_fact=base.whole(serialization_path)
        serialization_saved,serialization_actual=base.whole(serialization_path)
        serialization_value=verify_serialized_return(
            base,base.encode(serialization_returned),serialization_saved,
            serialization_actual,serialization_fact,serialization_returned)
        need(serialization_raw==serialization_saved
             and serialization_value["schema"]=="heptatorch.serialized-return.actual-cpython-source-controls.v1"
             and serialization_value["status"]=="PASS_ACTUAL_CPYTHON_SERIALIZATION_SOURCE_ONLY"
             and serialization_value["actual_CPython"] is True
             and serialization_value["actual_original_file_IO"] is True
             and serialization_value["actual_driver_count"]==1
             and serialization_value["original_guard_control_count"]==2
             and serialization_value["helper_positive_control_count"]==2
             and serialization_value["helper_rejection_control_count"]==8
             and serialization_value["actual_progress_positive_control_count"]==4
             and serialization_value["actual_progress_rejection_control_count"]==1
             and serialization_value["total_control_count"]==17
             and serialization_value["complete_python_compile_count"]==11,
             "actual shared17 serialization controls with both original progress writers")
        for flag in ("actual_HIA_compiler","actual_native","actual_Torch","Tensor_methods_simulated",
                     "native_objects_constructed","full_PyTorch_qualification",
                     "old_image_qualification_transferred","historical_native_run_reclassified"):
            need(serialization_value[flag] is False,"serialization control source-only flag "+flag)
        retained_helper=serialization_value["helpers"]["multi_axis_mean"]
        need(set(serialization_value["helpers"])=={"multi_axis_mean"}
             and retained_helper["driver"]==I["programs"]["driver"]
             and retained_helper["status"]=="PASS"
             and retained_helper["actual_helper_executed"] is True
             and retained_helper["native_objects_constructed"] is False
             and len(retained_helper["cases"])==10
             and len(retained_helper["original_progress_cases"])==5
             and len(serialization_value["original_guard_controls"])==2,
             "all complete actual driver helper and original writer controls retained")
        all_serialization_rows=(serialization_value["original_guard_controls"]
                                +retained_helper["cases"]+retained_helper["original_progress_cases"])
        need(len(all_serialization_rows)==17
             and all(row["status"]=="PASS" for row in all_serialization_rows),
             "every complete original serialization control succeeded")
        import ast
        def native_progress_method(raw_source):
            lines=raw_source.splitlines(keepends=True)
            tree=ast.parse(raw_source)
            cls=next(node for node in tree.body if isinstance(node,ast.ClassDef) and node.name=="NativeAPI")
            method=next(node for node in cls.body if isinstance(node,ast.FunctionDef) and node.name=="save_progress")
            return b"".join(lines[method.lineno-1:method.end_lineno])
        current_native_raw=fixed(root,I["programs"]["native_adapter"])[1]
        original_writer_pin=serialization["fixed_dependencies"]["original_mean_native_adapter"]
        original_writer_raw=fixed(root,original_writer_pin)[1]
        current_writer=native_progress_method(current_native_raw)
        need(current_writer==native_progress_method(original_writer_raw),
             "the actual new collector adapter retains the complete tested original progress writer")
        report["serialization_SOURCE_controls"]=17
        report["serialization_complete_python_compilations"]=11
        report["complete_serialization_source_controls"]=dict(fact=serialization_fact,value=serialization_value)
        report["actual_native_progress_writer_source_binding"]=dict(
            native_adapter=I["programs"]["native_adapter"],tested_original=original_writer_pin,
            complete_method=identity(current_writer),entire_method_equal=True,native_executed=False)
        env["inputs"].bind(serialization_path,serialization_fact["identity"])
        report["complete_original_inputs_after"]=env["inputs"].finish()
        report["status"]="PASS_COMPLETE_SUM_AND_MULTI_AXIS_MEAN_INTEGER_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY"
    except BaseException as error:
        report["status"]="FAIL_COMPLETE_SOURCE_PREFLIGHT"
        report["error"]=complete_error(error)
        raise
    finally:
        base.write(out/"source-report.json",report)
        emit_complete_json("f32-multi-axis-mean-source-report",base.encode(report))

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
    report=dict(schema="heptatorch.public4019-integer-axis.current161.actual-child.v1",status="ENTERED",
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
            staging=module(root,S["programs"]["stage_package"],"public4019_integer_axis_child_importer")
            binder=module(root,S["programs"]["bind_public_package"],"public4019_integer_axis_child_initializer")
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
            need(admission["schema"]=="heptatorch.public4019-integer-axis.complete-candidate-native-admission.v1"
                 and admission["status"]=="PASS_ACTUAL_CANDIDATE_BUILD_ONLY_PENDING_PUBLIC_EXECUTION"
                 and admission["fixture"]==FIXED_SOURCE
                 and admission["public_runtime_component"]==I["runtime_loading_component"]
                 and admission["build_fixture"]==I["common_build_fixture"]
                 and admission["union_source_inputs"]==I["union_source_inputs"]
                 and admission["source_construction"]==I["source_construction"]
                 and admission["native"]==profile["native"]
                 and admission["source"]=={key:profile["source"][key] for key in ("bytes","sha256")}
                 and admission["public_parent_routes_replayed"]==["public11","public_mean","native_union","public4019","f32_mean100","arg164","reductions_union","scalar_index","export_closed_native_union","composition_v2","integer_axis"]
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
                fact=base.write(out/"suite-report.json",returned)
                saved,actual=base.whole(out/"suite-report.json")
                decoded=verify_serialized_return(base,expected,saved,actual,fact,returned)
                report["complete_suite_report"]=dict(fact=fact,value=decoded)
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
                staging=module(root,S["programs"]["stage_package"],"public4019_integer_axis_child_cleanup")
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
    report=dict(schema="heptatorch.public4019-integer-axis.current161.actual-collection.v1",status="ENTERED",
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
        need(source_report["schema"]=="heptatorch.public4019-integer-axis.current161.actual-source-preflight.v1"
             and source_report["status"]=="PASS_COMPLETE_SUM_AND_MULTI_AXIS_MEAN_INTEGER_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY"
             and source_report["fixture"]==pin and source_report["actual_CPython"] is True
             and source_report["actual_Torch"] is False and source_report["actual_native"] is False
             and source_report["actual_supervised_smoke_processes"]==1
             and source_report["controlled_process_fixtures"]==32
             and source_report["actual_dim_sum_source_control_processes"]==1
             and source_report["dim_sum_SOURCE_controls"]==23
             and source_report["actual_mean_source_control_processes"]==1
             and source_report["mean_SOURCE_controls"]==49
             and source_report["actual_multi_axis_mean_source_control_processes"]==1
             and source_report["multi_axis_mean_SOURCE_controls"]==40
             and source_report["serialization_SOURCE_controls"]==17
             and source_report["serialization_complete_python_compilations"]==11,
             "actual current source and original process caller preflight")
        public=source_report["complete_composed_public_SOURCE"]["value"]
        need(public["complete_fixture_identity"]==
             {key:FIXED_SOURCE[key] for key in ("bytes","sha256","blob_sha")}
             and public["status"]==PUBLIC_SOURCE_REPORT["status"]
             and source_report["original_method_SOURCE_parent"]==I["original_frontend"]
             and source_report["original_method_controls_scope"]=="UNCHANGED_ORIGINAL_PARENT_METHOD_SOURCE_ONLY"
             and source_report["complete_versioned_control_source"]==verify_versioned_population(root,I)
             and source_report["historical_322_comparisons_transferred"] is False,
             "same-execution canonical SOURCE and complete original/versioned finite source routes")
        adapter.recorded_inputs(env,source_report["complete_original_inputs_after"])
        env["inputs"].bind(path,fact["identity"])
        report["complete_source_preflight"]=dict(fact=fact,value=source_report)
        serialization_path=path.parent/"serialization-source-controls"/"serialization-report.json"
        serialization_raw,serialization_fact=base.whole(serialization_path)
        serialization_value=decode(serialization_raw)
        need(source_report["complete_serialization_source_controls"]==dict(
                 fact=serialization_fact,value=serialization_value)
             and serialization_value["status"]=="PASS_ACTUAL_CPYTHON_SERIALIZATION_SOURCE_ONLY"
             and serialization_value["total_control_count"]==17
             and serialization_value["helpers"]["multi_axis_mean"]["driver"]==I["programs"]["driver"]
             and serialization_value["actual_native"] is False
             and serialization_value["actual_Torch"] is False,
             "the actual same-execution serialized-return SOURCE record is completely reread")
        env["inputs"].bind(serialization_path,serialization_fact["identity"])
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
                    emit_complete_json("f32-multi-axis-mean-"+name+"-complete-child-report",child_raw)
                row["complete_streams"]=verify_process(base,adapter,env,directory,receipt,argv,root)
                need("complete_child_report" in row,"complete child return retained")
                value=row["complete_child_report"]["value"]
                need(value["schema"]=="heptatorch.public4019-integer-axis.current161.actual-child.v1"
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
                         and admission["native"]==value["actual_native_image"]==copied["candidate_profile"]["native"]
                         and admission["cold_side"]==side
                         and admission["public_parent_routes_replayed"]==["public11","public_mean","native_union","public4019","f32_mean100","arg164","reductions_union","scalar_index","export_closed_native_union","composition_v2","integer_axis"]
                         and admission["actual_native_application"] is False and admission["actual_Torch"] is False,
                         "complete initializer and independent strict native admission")
                    readback=value["complete_original_native_readback"]
                    need(readback["status"]=="PASS_COMPLETE_ORIGINAL_RUNTIME_AND_OWNER_READBACK"
                         and readback["actual_original_runtime_terminal_checked"] is True
                         and readback["original_Runtime_overridden"] is False
                         and readback["original_Session_overridden"] is False
                         and len(readback["complete_empty_Owner_checks"])==11,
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
                        +["mean107/complete-empty-Owner"]
                        +[name+"/complete-empty-Owner" for name in plan["native_only_controls"][2:]])
                    need(base.encode(readback["complete_empty_Owner_checks"])==base.encode(ordered_empty)
                         and [row["label"] for row in ordered_empty]==expected_empty_labels,
                         "all eleven original complete Owner proofs equal both actual suite reports in execution order")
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
        need(len(report["complete_comparisons"])==322,"all161 comparisons for each real cold image")
        report["actual_Torch_reference_processes"]=1
        report["actual_native_Runtime_processes"]=2
        actual_suites=[value["complete_suite_report"]["value"] for value in (a,b)]
        actual_readbacks=[value["complete_original_native_readback"] for value in (a,b)]
        report["native_only_controls_passed"]=sum(len(value["native_only_controls"]) for value in actual_suites)
        report["complete_original_empty_Owner_proofs"]=sum(
            len(value["complete_empty_Owner_checks"]) for value in actual_readbacks)
        need(report["native_only_controls_passed"]==2*len(plan["native_only_controls"])==18
             and report["complete_original_empty_Owner_proofs"]==2*(2+len(plan["native_only_controls"]))==22,
             "all counts come from both complete actual suites and original Owner readbacks")
        report["eight_unchanged_native_controls_per_cold"]=8
        report["versioned_global_F64_native_controls_passed"]=sum(
            row["name"]=="mean-f64-global-supported-axis-refused" and row["status"]=="PASS"
            for value in actual_suites for row in value["native_only_controls"])
        need(report["versioned_global_F64_native_controls_passed"]==2,
             "one explicit supported-globalF64 control actually passed for each cold")
        report["versioned_control_migration"]=copy.deepcopy(plan["versioned_control_migration"])
        report["old_global_F64_refusal_control_claimed_passed"]=False
        report["historical_322_comparisons_transferred"]=False
        report["actual_native_image"]=a["actual_native_image"]
        report["status"]="PASS_CURRENT4019_INTEGER161X2_WITH_VERSIONED_GLOBAL_F64_NATIVE_AND_FIXED_TORCH"
    except BaseException as error:
        primary=error
        report["status"]="FAIL_ISOLATED_F32_SUM_AND_MULTI_AXIS_MEAN_INTEGER_ACTUAL_QUALIFICATION"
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
                         "whole current qualifier/verifier/profile retained after all children")
                report["complete_package_before_and_after_rechecked"]=True
            keep("complete-package-copy",recheck_copy)
        report["complete_retention_errors"]=retention
        report["primary_present"]=primary is not None
        if retention and primary is None:
            report["status"]="FAIL_COMPLETE_COLLECTION_RETENTION"
        raw=base.encode(report)
        base.write_bytes(out/"collection-report.json",raw)
        emit_complete_json("f32-multi-axis-mean-complete-collection-report",raw)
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
