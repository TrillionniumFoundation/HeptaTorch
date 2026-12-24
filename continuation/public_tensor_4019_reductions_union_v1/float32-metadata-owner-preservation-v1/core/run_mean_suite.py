#!/usr/bin/env python3
"""Actual F64 no-AD mean on the complete current candidate and fixed original reference boundary."""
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

PREFIX="continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/core/"
FIXTURE_NAME="mean-fixture-input.json"
SUITE_FIXED = json.loads("{\"suite_key\":\"mean\",\"parent_suite_fixture\":{\"path\":\"continuation/f64_mean_ad_v1/native-qualification-v1/fixture-input.json\",\"blob_sha\":\"d2a9ed5fb6575077ec785264b37b015a33ec4d11\",\"bytes\":68095,\"sha256\":\"c03f2da74e08ff08bb165291caee8164923d98468f5d6a5dd9b9d11ef773ced8\"},\"build_fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/common/fixture-input.json\",\"blob_sha\":\"99868bbebe8d719393cb3005fe2cf2d394ac6a12\",\"bytes\":202040,\"sha256\":\"e9d1e0d9e7b9e8467639246e8835db9f0f55143976de0ef0395f338730da7207\"},\"union_source_inputs\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/common/source-admission-input.json\",\"blob_sha\":\"72d666e9699e8789eaca0ee8ec68544d585800c7\",\"bytes\":4511,\"sha256\":\"a3a4b363abbbc7ca3a77c1348c8a3c02e431ad206f0d8b9a2c6fed0376d85f7f\"},\"source_construction\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/common/construction.json\",\"blob_sha\":\"3f5bd813e6943b0f71296ce4b089bef3c91176b8\",\"bytes\":20502,\"sha256\":\"fcef1f3688b30dcb5240ffc9b7bc9c178cca3b18888b661c8746879476e89e50\"},\"candidate_component\":{\"path\":\"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/complete-component.json\",\"blob_sha\":\"0b16e21ffcbddcf08bb391baf3e460676bf3abdd\",\"bytes\":476708,\"sha256\":\"e07f420217f0c092853bccb4ec323dfdb3cf02bcca16873354a48194c372b844\"},\"plan\":{\"path\":\"continuation/f64_mean_ad_v1/native-qualification-v1/case-plan.json\",\"blob_sha\":\"25672e1bf7ee984e5742c304b9314332e6d68452\",\"bytes\":50520,\"sha256\":\"df054336062175aa30fdd3ee8df7a6c855a9cc9c1bb403a190bfc38337ea1033\"},\"suite\":{\"path\":\"continuation/f64_mean_ad_v1/native-qualification-v1/suite.py\",\"blob_sha\":\"a6328cca962eea610459cc7da4adf4f5d5d81a62\",\"bytes\":47754,\"sha256\":\"5266e8357b545790aec1e26d8e7de3ea4b35a5ed4af0d6754295900cb99c2fca\"},\"native_adapter\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/adapters/core_mean_native_adapter.py\",\"blob_sha\":\"62a78dde8c1ee23fb86bd94b82a9dcc40b755f06\",\"bytes\":20307,\"sha256\":\"3ee4786e6e91ce001b54656a1e7fd28ffa13dc06a38cf5368b9b999bfa292fcd\"},\"paired_cases\":71,\"native_only_controls\":14,\"owner_component\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/owner-metadata-component.json\",\"blob_sha\":\"737e48f1449c8499f2ccc926f09e4f25c0234c32\",\"bytes\":62485,\"sha256\":\"352ceeb86074aaa3f61c9a3a437c37936c9aada39db26ab49c4b8128519dc984\"},\"complete_unit_inputs\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/complete-64-unit-inputs.json\",\"blob_sha\":\"746b217187595d54a2db4aa83a940e3bdd0d7f5b\",\"bytes\":153001,\"sha256\":\"75a491d369891ef756328fe4c01ca6754a40fec524ce15e86ff10475d122a8f8\"},\"owner_source_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/source-input.json\",\"blob_sha\":\"14675ee27cfe30215acde131bb2dcde1c009cfa5\",\"bytes\":50690,\"sha256\":\"3f4244ddd3220860d8c6a6d8f0a3a81777ad76f0706bd9e958eea1cfdad69f22\"},\"original_native_adapter\":{\"path\":\"continuation/f64_permute_gradient_layout_v1/version-native-qualification-v1/native_adapter.py\",\"blob_sha\":\"d83fbddd6567070bd500fa399cae40b15b319800\",\"bytes\":17542,\"sha256\":\"ca054d555bf0ad50439c250f83e7b394f0ff0ee774899decd615ae5ce73c6c77\"},\"native_adapter_component\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/adapters/derivation-native-adapters.json\",\"blob_sha\":\"22a63580fd54643eca3a247da2225f886969ceab\",\"bytes\":608637,\"sha256\":\"29f366d71d924ba3b51bc13fc7874b2aae4b7ec3a8f6fc020c0b43406e4e4ece\"}}")
OWNER_SAVE_LITERAL = json.loads("{\"before\":\"            original_Owner_source_unchanged=True, old_image_qualification_transferred=False,\",\"after\":\"            original_Owner_source_unchanged=False, old_image_qualification_transferred=False,\\n            owner_successor_profile=getattr(self, \\\"_spec\\\", {}).get(\\\"profile\\\"),\\n            owner_successor_source={\\\"path\\\":\\\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/owners.hepta\\\",\\\"blob_sha\\\":\\\"00ea4f1eae4724c56de25c64774f6ed63fc43bb0\\\",\\\"bytes\\\":49592,\\\"sha256\\\":\\\"dbd819acf69733652080c4e2325fe55dbc092b511ed0c7515787ac0fb4472e7f\\\"},\\n            owner_successor_component={\\\"path\\\":\\\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/owner-metadata-component.json\\\",\\\"blob_sha\\\":\\\"737e48f1449c8499f2ccc926f09e4f25c0234c32\\\",\\\"bytes\\\":62485,\\\"sha256\\\":\\\"352ceeb86074aaa3f61c9a3a437c37936c9aada39db26ab49c4b8128519dc984\\\"},\\n            owner_successor_complete_units={\\\"path\\\":\\\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/complete-64-unit-inputs.json\\\",\\\"blob_sha\\\":\\\"746b217187595d54a2db4aa83a940e3bdd0d7f5b\\\",\\\"bytes\\\":153001,\\\"sha256\\\":\\\"75a491d369891ef756328fe4c01ca6754a40fec524ce15e86ff10475d122a8f8\\\"},\"}")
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
    path=root/PREFIX/FIXTURE_NAME
    raw=path.read_bytes()
    need(hashlib.sha256(raw).hexdigest()==args.fixture_sha256,"whole fixed caller fixture")
    pin=dict(path=path.relative_to(root).as_posix(),**identity(raw))
    fixed(root,pin)
    I=decode(raw)
    need(I["schema"]=="heptatorch.float32-metadata-owner-preservation.core-suite-fixture-input.v1"
         and I["status"]=="PENDING_ACTUAL_SOURCE_AND_NATIVE",
         "isolated candidate declaration grants no qualification")
    need(I["suite_key"]==SUITE_FIXED["suite_key"]
         and I["parent_suite_fixture"]==SUITE_FIXED["parent_suite_fixture"]
         and I["build_fixture"]==SUITE_FIXED["build_fixture"]
         and I["union_source_inputs"]==SUITE_FIXED["union_source_inputs"]
         and I["source_construction"]==SUITE_FIXED["source_construction"]
         and I["candidate_component"]==SUITE_FIXED["candidate_component"]
         and I["owner_component"]==SUITE_FIXED["owner_component"]
         and I["complete_unit_inputs"]==SUITE_FIXED["complete_unit_inputs"]
         and I["owner_source_input"]==SUITE_FIXED["owner_source_input"]
         and I["plan"]==SUITE_FIXED["plan"]
         and I["programs"]["suite"]==SUITE_FIXED["suite"]
         and I["programs"]["native_adapter"]==SUITE_FIXED["native_adapter"]
         and I["original_native_adapter"]==SUITE_FIXED["original_native_adapter"]
         and I["native_adapter_component"]==SUITE_FIXED["native_adapter_component"],
         "exact original suite and its common numerical successor build and four whole parent routes")
    fixed(root,SUITE_FIXED["parent_suite_fixture"])
    fixed(root,SUITE_FIXED["build_fixture"])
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
    need(I["candidate"]==I["programs"]["runtime_candidate"]
         and I["component"]==I["runtime_loading_component"]
         and I["source_contract"]==I["base_source"],
         "complete explicit candidate aliases join the fixed runtime loading roles")
    need(type(I["paired_cases"]) is int and I["paired_cases"]==71
         and type(I["native_only_controls"]) is int and I["native_only_controls"]==14
         and type(I["empty_owner_proofs_per_cold_execution"]) is int
         and I["empty_owner_proofs_per_cold_execution"]==1
         and I["full_comparisons_planned"]==142
         and I["per_child_timeout_seconds"]==600,
         "fixed71 paired,14 native controls,142 exact comparisons and one original empty Owner per cold")
    for role in ("suite","api_extension","native_adapter"):
        need(rows.get(I["programs"][role]["path"])==I["programs"][role],
             "complete actual suite, API extension and fixed provenance-only native adapter role "+role)
    return I,pin

def verify_component(root,I):
    unused,raw=fixed(root,I["runtime_loading_component"])
    component=decode(raw)
    unused,before=fixed(root,I["runtime_base"])
    unused,after=fixed(root,I["programs"]["runtime_candidate"])
    need(component["schema"]=="heptatorch.float32-metadata-owner-preservation.complete-core-runtime-loading-component.v1"
         and component["before"]["source"].encode("utf-8")==before
         and component["after"]["source"].encode("utf-8")==after
         and component["changed_methods"]==["Runtime._load","Runtime._save"]
         and component["qualifier"]==I["programs"]["qualifier"]
         and component["owner_component"]==I["owner_component"]
         and component["owner_source"]==I["owner_source"]
         and component["complete_unit_inputs"]==I["complete_unit_inputs"],
         "complete loader and terminal receipt metadata with exact Owner successor identities")
    edit=component["edit"]
    at=edit["offset"]
    old,new=edit["before"].encode("utf-8"),edit["after"].encode("utf-8")
    need(type(at) is int and at>=0 and before[at:at+len(old)]==old
         and before.count(old)==1,
         "complete original loading-method boundary")
    loaded=before[:at]+new+before[at+len(old):]
    need(loaded[at:at+len(new)]==new and loaded.count(new)==1
         and loaded[:at]+old+loaded[at+len(new):]==before,
         "complete loading-method forward and inverse")
    need(old.startswith(b"    def _load(self, build, dtype_runtime, repository):\n")
         and new.startswith(b"    def _load(self, build, dtype_runtime, repository):\n")
         and b"def _request(" not in new and b"def _permute(" not in new,
         "only admission and loading differ in the complete loader")
    receipt=component["terminal_receipt_edit"]
    at=receipt["offset"]
    old,new=receipt["before"].encode("utf-8"),receipt["after"].encode("utf-8")
    old_literal,new_literal=OWNER_SAVE_LITERAL["before"].encode("utf-8"),OWNER_SAVE_LITERAL["after"].encode("utf-8")
    need(receipt["literal"]==OWNER_SAVE_LITERAL and type(at) is int and at>=0
         and old.startswith(b"    def _save(self, status):\n")
         and old.count(old_literal)==new.count(new_literal)==1
         and old.replace(old_literal,new_literal,1)==new
         and new.replace(new_literal,old_literal,1)==old
         and loaded[at:at+len(old)]==old and loaded.count(old)==1
         and after[at:at+len(new)]==new and after.count(new)==1
         and loaded[:at]+new+loaded[at+len(old):]==after
         and after[:at]+old+after[at+len(new):]==loaded,
         "one exact terminal provenance receipt literal; original request, Owner, journal and lifecycle operations retained")
    return component,before,after


def dtype_inputs(base,env,root,I,args):
    legacy=args.dtype_package.absolute()
    need(legacy.resolve(strict=True)==legacy and legacy.is_dir()
         and legacy!=root,"canonical actual original dtype package")
    P=decode(fixed(root,I["public_contract"])[1])
    for name,wanted in P["complete_original_dtype_files"].items():
        raw,fact=base.whole(root/name,wanted)
        env["inputs"].bind(root/name,fact["identity"])
    old=module(root,I["dtype_common"],"typed_permute_original_complete_dtype_context")
    ctx=old.context(legacy,args.dtype_installation.absolute())
    before={name:base.whole(legacy/name,row["identity"])[1]
            for name,row in ctx["installation"]["installed_package"].items()}
    need(set(before)=={"heptatorch/__init__.py","heptatorch/values.py",
         "heptatorch/profiles/dtype-spec.json","heptatorch/profiles/public_dtype_object_v1.json"},
         "all four complete original installed dtype files")
    raw,fact=base.whole(args.dtype_qualification.absolute())
    pure=decode(raw)
    need(pure["schema"]=="heptatorch.public.dtype-complete-readback.v1"
         and pure["status"]=="PASS_COMPLETE_ORIGINAL_DTYPE_PUBLIC_ENTRY_TWO_COLD_AND_SCOPED_PICKLE_READBACK"
         and pure["actual_public_entry_receipts_received"] is True
         and pure["all_original_semantic_assertions_retained"] is True
         and pure["all_complete_inputs_unchanged"] is True,
         "complete unchanged original public dtype qualification")
    wanted=dict(actual_public_argument_rows=60372,actual_property_observations=658,
        actual_object_controls=2504,actual_surviving_owner_modes=8,
        actual_pickle_value_protocol_pairs=684,actual_pickle_type_protocol_pairs=12)
    need(all(pure["complete_two_cold_join"][k]==v for k,v in wanted.items()),
         "all original dtype and lifetime populations")
    for path,pin in pure["inputs"].items():
        ctx["inputs"].read(path,pin)
    producer=pure["original_producer"]
    producer_raw,producer_fact=base.whole(producer["path"],producer)
    need(decode(producer_raw)["complete_two_cold_join"]==pure["complete_two_cold_join"],
         "whole original six-process dtype producer")
    dtype_inputs_after=old.finish(ctx)
    installation_raw,installation_fact=base.whole(args.dtype_installation.absolute())
    need(decode(installation_raw)==ctx["installation"],"whole original dtype installation return")
    for p,f in [(args.dtype_installation.absolute(),installation_fact),
                (args.dtype_qualification.absolute(),fact),
                (Path(producer["path"]),producer_fact)]:
        env["inputs"].bind(p,f["identity"])
    for name,f in before.items():
        env["inputs"].bind(legacy/name,f["identity"])
    cold=[row["directory"] for row in ctx["installation"]["cold"]]
    need(len(cold)==2 and len(set(cold))==2
         and all(Path(p).resolve(strict=True)==Path(p) and Path(p).is_dir() for p in cold),
         "both independent original qualified dtype cold directories")
    result=dict(original_package_root=str(legacy),dtype_runtime_directories=cold,
        complete_original_dtype_join=pure["complete_two_cold_join"],
        complete_original_dtype_input_readback=dtype_inputs_after,
        original_four_files=before,installation=installation_fact,
        qualification=fact,producer=producer_fact,
        dtype_source_or_qualification_changed=False)
    return legacy,before,result

def stage_candidate(base,env,root,I,args,output):
    component,before,candidate=verify_component(root,I)
    legacy,dtype_files,dtype_receipt=dtype_inputs(base,env,root,I,args)
    destination=fresh(output/"candidate-package")
    P=decode(fixed(root,I["public_contract"])[1])
    planned={}
    for relative,fact in dtype_files.items():
        raw,again=base.whole(legacy/relative,fact["identity"])
        need(again==fact,"all original qualified dtype package bytes unchanged")
        planned[relative]=(raw,fact,None)
    for relative,pin in P["installed_package"].items():
        source,raw=fixed(root,pin)
        fact=base.whole(source)[1]
        env["inputs"].bind(source,fact["identity"])
        if relative=="heptatorch/tensors.py":
            need(raw==before,"entire canonical Runtime is the exact loading predecessor")
            raw=candidate
        planned[relative]=(raw,fact,pin)
    need(len(P["installed_package"])==23 and len(planned)==26,
         "23 whole original Tensor package roles and the three other dtype files")
    rows=[]
    for relative,(raw,source_fact,pin) in sorted(planned.items()):
        rel=PurePosixPath(relative)
        need(not rel.is_absolute() and ".." not in rel.parts,"exact source-owned package path")
        target=destination/rel
        chosen=base.write_bytes(target,raw)
        original,again=base.whole(source_fact["path"],source_fact["identity"])
        need(again==source_fact,"all original source files unchanged while staged")
        changed=original!=raw
        need(changed==(relative=="heptatorch/tensors.py"),
             "only complete Runtime loading differs among staged original files")
        rows.append(dict(relative=relative,source_pin=pin,complete_before=source_fact,
            complete_after=chosen,changed=changed,
            original_identity=identity(original),candidate_identity=identity(raw)))
    pending=decode(base.whole(destination/"heptatorch/profiles/training-runtime.json")[0])
    need(pending["activation"] is None and pending["native"] is None,
         "the old image profile remains its exact source-owned pending template")
    qualifier_pin=I["programs"]["qualifier"]
    qualifier_raw=fixed(root,qualifier_pin)[1]
    qualifier_fact=base.write_bytes(destination/"heptatorch/_float32_metadata_owner_core_qualifier.py",qualifier_raw)
    native_repository=args.native_repository.absolute()
    build=args.build.absolute()
    source=args.source.absolute()
    base_source=args.base_source.absolute()
    original_native=args.original_native.absolute()
    for path in (native_repository,build,source,base_source):
        need(path.resolve(strict=True)==path and path.is_dir(),"canonical candidate execution input directory")
    need(native_repository!=root and original_native.resolve(strict=True)==original_native,
         "separate immutable producer and original active source checkout")
    original_raw,original_fact=base.whole(original_native,I["base_native"])
    env["inputs"].bind(original_native,original_fact["identity"])
    active_raw,active_fact=base.whole(native_repository/I["base_native"]["path"])
    need(hashlib.sha256(active_raw).hexdigest()==args.active_native_sha256,
         "whole same-execution active baseline SOURCE contract")
    active=decode(active_raw)
    original=decode(original_raw)
    allowed={"native_execution_enabled","status","actual_source_qualification"}
    need({k:v for k,v in active.items() if k not in allowed}
         == {k:v for k,v in original.items() if k not in allowed},
         "exact three-field baseline SOURCE activation before isolated candidate loading")
    env["inputs"].bind(native_repository/I["base_native"]["path"],active_fact["identity"])
    expected=decode(fixed(root,I["source_construction"])[1])
    build_raw,build_fact=base.whole(build/"build/result.json")
    built=decode(build_raw)
    fixture_raw=(root/PREFIX/FIXTURE_NAME).read_bytes()
    fixture_pin=dict(path=PREFIX+FIXTURE_NAME,**identity(fixture_raw))
    fixed(root,fixture_pin)
    build_fixture_raw=fixed(root,I["build_fixture"])[1]
    build_fixture=decode(build_fixture_raw)
    need(build_fixture["candidate_component"]==I["candidate_component"]
         and build_fixture["source_construction"]==I["source_construction"]
         and build_fixture["union_source_inputs"]==I["union_source_inputs"]
         and build_fixture["owner_component"]==I["owner_component"]
         and build_fixture["complete_unit_inputs"]==I["complete_unit_inputs"]
         and build_fixture["owner_source_input"]==I["owner_source_input"],
         "separate whole common union fixture is the actual build producer")
    need(decode(fixture_raw)==I
         and built["schema"]=="heptatorch.float32-metadata-owner-preservation.actual-build.v1"
         and built["status"]=="PASS_FLOAT32_METADATA_OWNER_SUCCESSOR_TWO_COLD_AND_ORIGINAL_PROBE_PREPARATION"
         and built["fixture_input"]=={k:I["build_fixture"][k] for k in ("bytes","sha256")}
         and built["candidate_source"]==expected["candidate_source"]
         and built["original_production_owners_unchanged"] is False
         and built["exact_owner_successor_verified"] is True
         and built["owner_component"]==I["owner_component"]
         and built["all63_predecessor_non_owner_units_unchanged"] is True
         and built["actual_cold_processes"]==130 and len(built["cold"])==2
         and built["cold"][0]["image"]==built["cold"][1]["image"]==built["image"]
         and built["error"] is None
         and built["historical_native_qualification_transferred"] is False
         and built["native_application_executed"] is False,
         "whole same-execution candidate two-cold build, no inherited numerical qualification")
    env["inputs"].bind(build/"build/result.json",build_fact["identity"])
    profile=dict(schema="heptatorch.float32-metadata-owner-preservation.core-isolated-runtime-profile.v1",
        status="ACTUAL_CANDIDATE_BUILD_ONLY_PENDING_THIS_PUBLIC_SUITE",
        fixture=fixture_pin,native_repository=str(native_repository),build=str(build),
        source_directory=str(source),base_source_directory=str(base_source),
        original_native_contract=str(original_native),active_native_sha256=args.active_native_sha256,
        dtype_runtime_directories=dtype_receipt["dtype_runtime_directories"],
        source=expected["candidate_source"],native=built["image"],
        complete_build_report=build_fact["identity"],old_image_qualification_transferred=False)
    profile_fact=base.write(destination/"heptatorch/profiles/float32-metadata-owner-core-runtime.json",profile)
    added=[dict(relative="heptatorch/_float32_metadata_owner_core_qualifier.py",source_pin=qualifier_pin,
                complete_after=qualifier_fact),
           dict(relative="heptatorch/profiles/float32-metadata-owner-core-runtime.json",source_pin=None,
                complete_after=profile_fact)]
    need(len(rows)==26 and sum(r["changed"] for r in rows)==1,
         "whole isolated package census and one changed original loading body")
    for name,old_fact in dtype_files.items():
        need(base.whole(legacy/name,old_fact["identity"])[1]==old_fact,
             "the entire canonical original dtype package remains unchanged")
    result=dict(schema="heptatorch.f64.mean-ad.isolated-copy.v1",
        status="ISOLATED_CANDIDATE_PACKAGE_PENDING_INDEPENDENT_NATIVE_ADMISSION",
        original_package_root=str(legacy),candidate_package_root=str(destination),
        original_dtype_qualification=dtype_receipt,
        candidate=I["candidate"],component=I["component"],complete_files=rows,
        added_files=added,candidate_profile=profile,
        actual_values_module_path=str(legacy/"heptatorch/values.py"),
        canonical_installation_modified=False,original_Tensor_operations_changed=False,
        candidate_Runtime_methods_changed=["_load","_save"],candidate_Tensor_methods_changed=[],
        candidate_installation_admitted=False,actual_native=False)
    fact=base.write(output/"candidate-copy-manifest.json",result)
    return result,fact

def load_candidate(base,env,root,I,manifest_path,wanted_sha256):
    raw,fact=base.whole(manifest_path)
    need(hashlib.sha256(raw).hexdigest()==wanted_sha256,"complete caller candidate-copy manifest")
    env["inputs"].bind(manifest_path,fact["identity"])
    M=decode(raw)
    need(M["schema"]=="heptatorch.f64.mean-ad.isolated-copy.v1"
         and M["status"]=="ISOLATED_CANDIDATE_PACKAGE_PENDING_INDEPENDENT_NATIVE_ADMISSION"
         and M["candidate"]==I["candidate"] and M["component"]==I["component"]
         and M["canonical_installation_modified"] is False
         and M["original_Tensor_operations_changed"] is False
         and M["candidate_Runtime_methods_changed"]==["_load","_save"]
         and M["candidate_Tensor_methods_changed"]==[]
         and M["candidate_installation_admitted"] is False,"exact independent candidate loading scope")
    original=Path(M["original_package_root"])
    copied=Path(M["candidate_package_root"])
    need(original.resolve(strict=True)==original and copied.resolve(strict=True)==copied
         and original!=copied,"separate canonical original and candidate roots")
    P=decode(fixed(root,I["public_contract"])[1])
    dtype=M["original_dtype_qualification"]["original_four_files"]
    expected=set(P["installed_package"])|set(dtype)
    need(len(expected)==26 and len(M["complete_files"])==26
         and {r["relative"] for r in M["complete_files"]}==expected
         and sum(r["changed"] for r in M["complete_files"])==1,
         "complete unique26-file inventory and single loading-body change")
    for row in M["complete_files"]:
        rel=PurePosixPath(row["relative"])
        need(not rel.is_absolute() and ".." not in rel.parts,"canonical copy member")
        pin=P["installed_package"].get(row["relative"])
        before_path=root/pin["path"] if pin is not None else original/rel
        need(row["source_pin"]==pin and row["complete_before"]["path"]==str(before_path),
             "original source path and complete role are fixed, not supplied by the copy")
        before,before_fact=base.whole(before_path)
        after,after_fact=base.whole(copied/rel)
        need(before_fact==row["complete_before"] and after_fact==row["complete_after"]
             and identity(before)==row["original_identity"]
             and identity(after)==row["candidate_identity"],"whole copy and original unchanged")
        need((before!=after)==row["changed"]
             and (not row["changed"] or row["relative"]=="heptatorch/tensors.py"),
             "no hidden source-copy change")
        if pin is not None:
            need(identity(before)=={k:pin[k] for k in ("bytes","sha256","blob_sha")},
                 "every whole original Tensor source role")
        else:
            need(before_fact==dtype[row["relative"]],"whole original installed dtype source role")
        env["inputs"].bind(before_path,before_fact["identity"])
        env["inputs"].bind(copied/rel,after_fact["identity"])
    need(len(M["added_files"])==2 and {r["relative"] for r in M["added_files"]}==
         {"heptatorch/_float32_metadata_owner_core_qualifier.py","heptatorch/profiles/float32-metadata-owner-core-runtime.json"},
         "exact two separate candidate-only additions")
    for row in M["added_files"]:
        path=copied/PurePosixPath(row["relative"])
        added,added_fact=base.whole(path,row["complete_after"]["identity"])
        need(added_fact==row["complete_after"],"whole added candidate role")
        if row["relative"].endswith("_float32_metadata_owner_core_qualifier.py"):
            need(row["source_pin"]==I["programs"]["qualifier"]
                 and added==fixed(root,row["source_pin"])[1],"exact complete candidate qualifier")
        else:
            need(row["source_pin"] is None and decode(added)==M["candidate_profile"],
                 "complete explicit candidate profile")
        env["inputs"].bind(path,added_fact["identity"])
    unused,current,after=verify_component(root,I)
    native_path=copied/"heptatorch/tensors.py"
    need(base.whole(native_path)[0]==after,"complete candidate executable body")
    values_path=original/"heptatorch/values.py"
    values_raw,unused=base.whole(values_path)
    need(identity(values_raw)=={k:I["values_source"][k] for k in ("bytes","sha256","blob_sha")}
         and base.whole(copied/"heptatorch/values.py")[0]==values_raw
         and M["actual_values_module_path"]==str(values_path),
         "whole original canonical values dependency equals its unmodified copy")
    prefix="heptatorch_f64_mean_ad_candidate"
    names=(prefix,prefix+".values",prefix+".tensors")
    need(all(n not in sys.modules for n in names),"isolated complete module namespace")
    package=types.ModuleType(prefix)
    package.__file__=str(copied/"heptatorch/__init__.py")
    package.__package__=prefix
    package.__path__=[str(copied/"heptatorch")]
    sys.modules[prefix]=package
    values=types.ModuleType(prefix+".values")
    values.__file__=str(values_path)
    values.__package__=prefix
    sys.modules[values.__name__]=values
    package.values=values
    exec(compile(values_raw,str(values_path),"exec",dont_inherit=True,optimize=0),values.__dict__)
    tensors=types.ModuleType(prefix+".tensors")
    tensors.__file__=str(native_path)
    tensors.__package__=prefix
    sys.modules[tensors.__name__]=tensors
    package.tensors=tensors
    exec(compile(after,str(native_path),"exec",dont_inherit=True,optimize=0),tensors.__dict__)
    need(tensors._values is values and Path(values.__file__)==values_path
         and values._ROOT==original,"real original qualified values path and dependency namespace")
    return tensors,dict(zip(names,(package,values,tensors))),M,fact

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


def original_prepared(root,I):
    pins=I["original_diagnostic"]
    entry=module(root,pins["entry"],"f64_mean_original_scalar_entry")
    prepared=entry.prepare(root,pins["observer_contract"]["path"],
                           pins["observer_contract"]["sha256"])
    original_spec=decode(fixed(root,I["source_spec"])[1])
    need(dict(original_spec["f64_mse_scalar_broadcast"],source=None)==prepared.profile_template,
         "all original arithmetic profile fields match the original Prepared SOURCE template")
    return prepared


def mean_suite_modules(root,I):
    suite=module(root,I["programs"]["suite"],"f64_mean_actual_suite")
    extension=module(root,I["programs"]["api_extension"],"f64_mean_actual_api_extension")
    plan=decode(fixed(root,I["plan"])[1])
    need(plan["schema"]=="heptatorch.f64.mean-ad.actual-plan.v1"
         and plan["paired_case_count"]==71 and plan["native_only_case_count"]==14
         and plan["empty_owner_proofs_per_native"]==1
         and len(plan["cases"])==71 and len(plan["native_only"])==14
         and [row["name"] for row in plan["cases"]]==plan["expected_case_names"]
         and [row["name"] for row in plan["native_only"]]==plan["expected_native_only_names"],
         "complete fixed current mean population")
    need(suite.SCHEMA=="heptatorch.f64.mean-ad.actual-suite.v1"
         and suite.PLAN_SCHEMA==plan["schema"]
         and suite.LOCAL_PASS=="PASS_F64_MEAN_AD_LOCAL_CHECKS"
         and callable(suite.run_suite) and callable(suite.compare_paired)
         and callable(extension.native_api_class) and callable(extension.torch_api_class),
         "actual immutable suite and API-extension interfaces")
    return suite,extension,plan


def validate_suite(value,plan,native,I):
    need(type(value) is dict
         and value["schema"]=="heptatorch.f64.mean-ad.actual-suite.v1"
         and value["status"]=="PASS_F64_MEAN_AD_LOCAL_CHECKS"
         and value["backend"]==("native" if native else "torch")
         and value["complete_plan"]==plan
         and value["cross_backend_comparison_performed"] is False
         and value["local_status_does_not_claim_Torch_numerical_equivalence"] is True
         and value["actual_Tensor_calls"] is True and value["simulated_tensor_execution"] is False,
         "complete actual mean local report without inherited numerical qualification")
    paired=value["paired"]
    need(len(paired)==71 and [row["name"] for row in paired]==plan["expected_case_names"]
         and all(type(row) is dict and set(row)=={"name","status","observed"}
                 and row["status"]=="PASS" and type(row["observed"]) is dict
                 and row["observed"] for row in paired),
         "all71 complete original paired observations in fixed order")
    local=value["native_only"]
    need(len(local)==(14 if native else 0)
         and (not native or [row["name"] for row in local]==plan["expected_native_only_names"])
         and all(type(row) is dict and set(row)=={"name","status","observed"}
                 and row["status"]=="PASS" for row in local),
         "native-only controls remain separate from paired Torch comparisons")
    for row,case in zip(local,plan["native_only"]):
        observed=row["observed"]
        need(observed["expected_status"]==case["status"]
             and observed["complete_original_error"]["original_native_status"]==case["status"]
             and observed["whole_owner_unchanged"] is True
             and observed["complete_original_Owner_before"]["owner"]
                 ==observed["complete_original_Owner_after"]["owner"],
             "exact original native refusal and complete unchanged Owner")
    need(value["errors"]==[] and value["progress_errors"]==[]
         and len(value["observations"])>=180
         and all(row["status"]=="OBSERVED" for row in value["observations"])
         and value["cleanup"] and all(row["status"]=="RETURNED"
             and row["complete_return_repr"]=="None" for row in value["cleanup"])
         and all(row["status"]=="OBSERVED" for row in value["checkpoints"]),
         "all original reads, final cleanups and progress retention completed")
    if native:
        proof=value["empty_after_all_cases"]
        need(proof["label"]=="f64-mean-ad-after-all-cases"
             and proof["status"]=="PASS_ORIGINAL_EMPTY_PUBLIC_AND_GRAPH"
             and proof["complete_original_observer_proof"]==
                 {"live_tensor_slots":0,"live_descriptors":[]},
             "the original full Owner empty predicate follows all cases")
    else:
        environment=value["runtime_environment"]
        need(value["empty_after_all_cases"] is None
             and value["Torch_original_Owner_equivalence_claimed"] is False
             and environment["torch_version"]==I["fixed_reference"]["version"]
             and environment["torch_source_commit"]==I["fixed_reference"]["wheel_source_commit"]
             and environment["cpu_capability"]=="AVX2"
             and environment["num_threads"]==1
             and type(environment["num_interop_threads"]) is int
             and environment["num_interop_threads"]>=1
             and environment["capability_or_thread_settings_changed"] is False,
             "actual fixed reference environment is recorded, not selected to match a mean result")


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
    report=dict(schema="heptatorch.f64.mean-ad.actual-source-preflight.v1",status="ENTERED",
        fixture=pin,compiled=[],actual_CPython=True,actual_Torch=False,actual_native=False,
        controlled_process_fixtures=32,actual_supervised_smoke_processes=0)
    primary=None
    try:
        verify_component(root,I)
        for row in I["files"]:
            if row["path"].endswith(".py"):
                path,raw=fixed(root,row)
                compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
                report["compiled"].append(row)
        controls=adapter.module(env,root/BOUNDARY["controls"]["path"],"retained_boundary_source_controls")
        controls_output=fresh(out/"boundary-source-controls")
        returned=controls.run_controls(fixed(root,BOUNDARY["helper"])[1],
            decode(fixed(root,BOUNDARY["component"])[1]),controls_output)
        need(returned["status"]=="PASS32_CONTROLLED_PROCESS_REAL_FILE_IO_SOURCE_ONLY"
             and returned["successful_cases"]==32 and returned["retention_errors"]==[],
             "actual original32 explicit-cache boundary source controls")
        raw,fact=base.whole(out/"boundary-source-controls"/"report.json")
        need(decode(raw)==returned,"whole actual boundary controls report")
        report["complete_boundary_source_controls"]=dict(fact=fact,value=returned)
        supervisor=module(root,ROLES["process"],"retained_source_original_supervisor")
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
        prepared=original_prepared(root,I)
        suite,extension,plan=mean_suite_modules(root,I)
        before=prepared.recheck()
        controlled=prepared.modules["controls"].run(prepared)
        need(controlled["classification"]=="NON_NATIVE" and controlled["complete"] is True
             and controlled["passed"] is True and controlled["cases"]==13
             and controlled["native_executed"] is False and controlled["Torch_executed"] is False,
             "all13 unchanged original Prepared source controls")
        need(prepared.recheck()==before,"all complete original observers remain unchanged")
        report["complete_original_diagnostic_inputs"]=before
        report["complete_original_source_controls"]=controlled
        report["original_Prepared_SOURCE_controls"]=13
        report["plan"]=I["plan"]
        report["suite"]=I["programs"]["suite"]
        report["api_extension"]=I["programs"]["api_extension"]
        report["complete_original_inputs_after"]=env["inputs"].finish()
        report["status"]="PASS_COMPLETE_F64_MEAN_AD_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY"
    except BaseException as error:
        primary=error
        report["status"]="FAIL_COMPLETE_SOURCE_PREFLIGHT"
        report["error"]=complete_error(error)
        raise
    finally:
        retention=[]
        report["complete_retention_errors"]=retention
        report["primary_present"]=primary is not None
        first_retention=None
        def preserve(stage,action):
            nonlocal first_retention
            try:
                action()
            except BaseException as error:
                if first_retention is None:
                    first_retention=error
                retention.append(dict(stage=stage,exception=complete_error(error)))
                if primary is not None:
                    primary.add_note("source "+stage+" retention also failed: "+repr(error))
                else:
                    report["status"]="FAIL_COMPLETE_SOURCE_RETENTION"
        preserve("complete-source-report",lambda:base.write(out/"source-report.json",report))
        preserve("whole-source-console",lambda:emit_complete_json(
            "f64-mean-ad-source-report",base.encode(report)))
        if first_retention is not None and primary is None:
            raise first_retention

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
    report=dict(schema="heptatorch.f64.mean-ad.actual-child.v1",status="ENTERED",
        fixture=pin,backend=args.backend,side=None if reference else args.side,
        candidate=I["candidate"],component=I["component"],suite=I["programs"]["suite"],plan=I["plan"],
        api_extension=I["programs"]["api_extension"],
        complete_driver_identity=identity(script.read_bytes()),actual_CPython=True,
        actual_Torch=False,actual_native=False,Tensor_methods_simulated=False,
        candidate_installation_admitted=False,canonical_installation_modified=False,
        full_PyTorch_qualification=False,Runtime_loading_layer_derived=True,
        Tensor_operations_unchanged=True,old_image_qualification_transferred=False,
        mean_application_qualified=False,
        private_boundary=BOUNDARY if reference else None,
        boundary_begin_returned=False,boundary_finish_returned=False,
        suite_entered=False,suite_returned=False,complete_retention_errors=[])
    primary=state=runtime=api=returned=registered=observer_inputs=None
    try:
        suite,extension,plan=mean_suite_modules(root,I)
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
            api=extension.torch_api_class(TorchAPI)(base,out,torch)
            report["suite_entered"]=True
            returned=suite.run_suite(api,plan)
        else:
            tensors,registered,copied,copy_fact=load_candidate(base,env,root,I,
                args.candidate_manifest.absolute(),args.candidate_sha256)
            report["complete_candidate_copy"]=dict(fact=copy_fact,value=copied)
            installed=copied["candidate_profile"]
            observer,observer_inputs=initialize_observer(root,I)
            native_adapter=adapter.module(env,root/I["programs"]["native_adapter"]["path"],
                "f64_mean_actual_native_adapter")
            report["native_Runtime_constructor_entered"]=True
            report["actual_native"]=None
            runtime=tensors.Runtime(Path(installed["build"]),
                dtype_runtime=Path(installed["dtype_runtime_directories"][0 if args.side=="a" else 1]),
                repository=Path(installed["native_repository"]),side=args.side,
                journal=out/"original-runtime")
            report["actual_native"]=True
            report["actual_native_image"]=copy.deepcopy(runtime._spec["native"])
            binding=dict(source=runtime._proof["source"],native=runtime._proof["native"],
                         runtime_profile=runtime._spec["f64_mse_scalar_broadcast"])
            need(runtime._proof["mean_application_qualified"] is False,
                 "source/build admission does not grant mean numerical qualification")
            report["complete_actual_binding"]=copy.deepcopy(binding)
            with runtime:
                api=extension.native_api_class(native_adapter.NativeAPI)(
                    base,out/"native-adapter",runtime,observer)
                report["complete_initial_Owner"]=api.checkpoint("before-all-f64-mean-cases")
                report["suite_entered"]=True
                returned=suite.run_suite(api,plan)
        report["suite_returned"]=True
        validate_suite(returned,plan,not reference,I)
        report["status"]="PASS_ACTUAL_FINITE_CANDIDATE_CHILD"
    except BaseException as error:
        primary=error
        report["status"]="FAIL_ACTUAL_FINITE_CANDIDATE_CHILD"
        report["complete_primary"]=complete_error(error)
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
                    primary.add_note("f64-mean-ad "+stage+" also failed: "+repr(error))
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
        expected_suite_bytes=None
        if returned is not None:
            def retain_suite():
                nonlocal expected_suite_bytes
                expected_suite_bytes=base.encode(returned)
                fact=base.write(out/"suite-report.json",returned)
                saved,actual=base.whole(out/"suite-report.json")
                verify_serialized_return(base,expected_suite_bytes,saved,actual,fact,returned)
                report["complete_suite_report"]=dict(fact=fact,value=returned)
            retain("complete-actual-suite-return",retain_suite)
        def retain_progress():
            path=out/("suite-progress.json" if reference else "native-adapter/suite-progress.json")
            if not path.exists():
                report["complete_suite_progress"]=dict(path=str(path),observed_absent=True)
                need(returned is None,"a completed suite has its original atomic progress")
                return
            raw,fact=base.whole(path)
            row=dict(fact=fact,observed_absent=False)
            report["complete_suite_progress"]=row
            try:
                value=decode(raw)
            except BaseException:
                row["complete_original_base64"]=base64.b64encode(raw).decode("ascii")
                raise
            row["value"]=value
            if returned is not None:
                saved,actual=base.whole(path,fact["identity"])
                need(saved==raw,"whole original progress remains unchanged through its decoded readback")
                verify_serialized_return(base,expected_suite_bytes,saved,actual,fact,returned)
        retain("complete-actual-suite-progress",retain_progress)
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
                need(all(sys.modules.get(name) is obj for name,obj in registered.items()),
                     "isolated candidate module objects remain unchanged")
                for name in reversed(tuple(registered)):
                    del sys.modules[name]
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
        retain("final-child-report",lambda:base.write(out/"child-report.json",report))
        if errors and primary is None:
            raise errors[0][1]
    print(json.dumps(dict(status=report["status"],backend=args.backend,side=report["side"],
        actual_Torch=reference,actual_native=not reference,paired_cases=71,
        native_only_controls=0 if reference else 14,
        canonical_installation_modified=False,full_PyTorch_qualification=False),sort_keys=True),flush=True)


def preserve_child_outputs(base,directory,child_out,reference):
    paths=[
        ("runner",directory/"runner.json",True),
        ("stdout",directory/"runner.stdout",False),
        ("stderr",directory/"runner.stderr",False),
        ("child",child_out/"child-report.json",True),
        ("suite",child_out/"suite-report.json",True),
        ("progress",child_out/("suite-progress.json" if reference
                              else "native-adapter/suite-progress.json"),True)]
    result={}
    for role,path,is_json in paths:
        row=dict(path=str(path),state="ENTERED")
        result[role]=row
        try:
            if not path.exists():
                row["state"]="OBSERVED_ABSENT"
                continue
            raw,fact=base.whole(path)
            row["fact"]=fact
            if is_json:
                try:
                    row["complete_value"]=decode(raw)
                except BaseException as error:
                    row["complete_original_base64"]=base64.b64encode(raw).decode("ascii")
                    row["JSON_error"]=complete_error(error)
            else:
                row["complete_original_base64"]=base64.b64encode(raw).decode("ascii")
            row["state"]="WHOLE_FILE_RETAINED"
        except BaseException as error:
            row["state"]="RETENTION_FAILED"
            row["complete_error"]=complete_error(error)
    return result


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
    supervisor=module(root,ROLES["process"],"f64_mean_actual_original_supervisor")
    script=Path(__file__).resolve(strict=True)
    reference_python=args.python.absolute()
    need(reference_python.resolve(strict=True)==reference_python and reference_python.is_file()
         and not reference_python.is_symlink(),"actual complete private copied interpreter")
    report=dict(schema="heptatorch.f64.mean-ad.actual-collection.v1",status="ENTERED",
        fixture=pin,candidate=I["candidate"],component=I["component"],
        complete_driver_identity=identity(script.read_bytes()),complete_processes=[],
        complete_comparisons=[],complete_comparison_reports=[],
        actual_CPython=True,actual_Torch_in_collector=False,
        Tensor_methods_simulated=False,canonical_installation_modified=False,
        Runtime_loading_layer_derived=True,Tensor_operations_unchanged=True,
        old_image_qualification_transferred=False,candidate_installation_admitted=False,
        mean_application_qualified=False,full_PyTorch_qualification=False,
        original_supervisor=ROLES["process"],per_child_timeout_seconds=600,
        original_reference_environment_updates=dict(EXPECTED_UPDATES),
        original_private_eleven_checks_unchanged=True)
    failures=[]
    primary=None
    actual_returns={}
    try:
        path=args.source_report.absolute()
        need(path.resolve(strict=True)==path and path==out.parent/"source-preflight"/"source-report.json",
             "same-execution source preflight record")
        raw,fact=base.whole(path)
        source_report=decode(raw)
        need(source_report["schema"]=="heptatorch.f64.mean-ad.actual-source-preflight.v1"
             and source_report["status"]=="PASS_COMPLETE_F64_MEAN_AD_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY"
             and source_report["fixture"]==pin and source_report["actual_CPython"] is True
             and source_report["actual_Torch"] is False and source_report["actual_native"] is False
             and source_report["actual_supervised_smoke_processes"]==1
             and source_report["controlled_process_fixtures"]==32
             and source_report["original_Prepared_SOURCE_controls"]==13
             and source_report["primary_present"] is False
             and source_report["complete_retention_errors"]==[],
             "actual current source and original process caller preflight")
        adapter.recorded_inputs(env,source_report["complete_original_inputs_after"])
        env["inputs"].bind(path,fact["identity"])
        report["complete_source_preflight"]=dict(fact=fact,value=source_report)
        copied,copy_fact=stage_candidate(base,env,root,I,args,out)
        report["complete_candidate_copy"]=dict(fact=copy_fact,value=copied)
        suite,extension,plan=mean_suite_modules(root,I)
        J=adapter.module(env,root/I["original_journal"]["path"],"f64_mean_whole_original_journal")
        binding=dict(source={k:copied["candidate_profile"]["source"][k] for k in ("bytes","sha256")},
                     native=copied["candidate_profile"]["native"])
        report["complete_actual_binding"]=binding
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
                # Read partial progress and original streams before any exit-code refusal.
                row["complete_available_outputs"]=preserve_child_outputs(
                    base,directory,child_out,backend=="torch")
                if (child_out/"child-report.json").is_file():
                    child_raw,child_fact=base.whole(child_out/"child-report.json")
                    value=decode(child_raw)
                    row["complete_child_report"]=child_fact
                    row["complete_child_primary"]=value.get("complete_primary")
                    row["complete_child_retention_errors"]=value["complete_retention_errors"]
                    del child_raw
                row["complete_streams"]=verify_process(base,adapter,env,directory,receipt,argv,root)
                need("complete_child_report" in row,"complete child return retained")
                need(value["schema"]=="heptatorch.f64.mean-ad.actual-child.v1"
                     and value["status"]=="PASS_ACTUAL_FINITE_CANDIDATE_CHILD"
                     and value["fixture"]==pin and value["backend"]==backend and value["side"]==side
                     and value["candidate"]==I["candidate"] and value["component"]==I["component"]
                     and value["suite"]==I["programs"]["suite"] and value["plan"]==I["plan"]
                     and value["api_extension"]==I["programs"]["api_extension"]
                     and value["complete_driver_identity"]==report["complete_driver_identity"]
                     and value["actual_CPython"] is True and value["primary_present"] is False
                     and value["complete_retention_errors"]==[] and value["suite_entered"] is True
                     and value["suite_returned"] is True and value["Tensor_methods_simulated"] is False
                     and value["canonical_installation_modified"] is False
                     and value["candidate_installation_admitted"] is False
                     and value["full_PyTorch_qualification"] is False
                     and value["Runtime_loading_layer_derived"] is True
                     and value["Tensor_operations_unchanged"] is True
                     and value["old_image_qualification_transferred"] is False
                     and value["mean_application_qualified"] is False,
                     "whole exact-source child and complete current local result")
                suite_raw,suite_fact=base.whole(child_out/"suite-report.json")
                suite_value=decode(suite_raw)
                need(value["complete_suite_report"]==dict(fact=suite_fact,value=suite_value),
                     "complete actual return equals independently read whole suite report")
                validate_suite(suite_value,plan,backend=="native",I)
                progress_path=child_out/("suite-progress.json" if backend=="torch"
                                        else "native-adapter/suite-progress.json")
                progress_raw,progress_fact=base.whole(progress_path)
                need(value["complete_suite_progress"]==
                     dict(fact=progress_fact,observed_absent=False,value=suite_value)
                     and decode(progress_raw)==suite_value,
                     "whole final atomic progress and actual return agree in the correct backend directory")
                need(all(saved["state"]=="WHOLE_FILE_RETAINED" and "JSON_error" not in saved
                         for saved in row["complete_available_outputs"].values()),
                     "all original outputs retained before process validation")
                env["inputs"].bind(child_out/"suite-report.json",suite_fact["identity"])
                env["inputs"].bind(progress_path,progress_fact["identity"])
                row["complete_actual_suite_report"]=suite_fact
                row["complete_actual_progress"]=progress_fact
                actual_returns[name]=suite_value
                del suite_raw,progress_raw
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
                    row["complete_reference_readback"]=base.write(out/"original-reference-readback.json",original)
                    report["complete_actual_reference_environment"]=suite_value["runtime_environment"]
                else:
                    need(value["actual_Torch"] is False and value["actual_native"] is True
                         and value["original_Runtime_closed"] is True and value["original_dtype_closed"] is True
                         and value["isolated_candidate_modules_removed"] is True
                         and value["complete_candidate_copy"]==dict(fact=copy_fact,value=copied)
                         and value["complete_actual_binding"]["source"]==binding["source"]
                         and value["complete_actual_binding"]["native"]==binding["native"]
                         and value["actual_native_image"]==binding["native"],
                         "actual independent candidate loading and complete original Tensor operations")
                    readback=value["complete_original_native_readback"]
                    need(readback["status"]=="PASS_COMPLETE_ORIGINAL_RUNTIME_AND_OWNER_READBACK"
                         and readback["actual_original_runtime_terminal_checked"] is True
                         and readback["original_Runtime_overridden"] is False
                         and readback["original_Session_overridden"] is False
                         and len(readback["complete_empty_Owner_checks"])==1,
                         "all original native terminal and complete final empty Owner predicates")
                    for role in ("runtime_report","runtime_state","original_event_readback","original_event_log",
                                 "original_transport","complete_requests","complete_responses","receipt_file"):
                        native_fact=readback[role]
                        file=Path(native_fact["path"])
                        file.relative_to(child_out)
                        need(base.whole(file,native_fact["identity"])[1]==native_fact,
                             "entire unchanged native record "+role)
                        env["inputs"].bind(file,native_fact["identity"])
                    for native_fact in readback["complete_Owner_CAS_files"]:
                        file=Path(native_fact["path"])
                        file.relative_to(child_out/"native-adapter"/"owner-cas")
                        need(base.whole(file,native_fact["identity"])[1]==native_fact,
                             "whole original Owner CAS remains stable")
                        env["inputs"].bind(file,native_fact["identity"])
                    events=J.read_event_log(Path(readback["original_event_log"]["path"]),
                        readback["original_event_log"]["identity"],require_terminal=True)
                    saved=decode(base.whole(readback["original_event_readback"]["path"])[0])
                    terminal=decode(base.whole(readback["runtime_report"]["path"])[0])
                    need(events==saved and terminal["complete_request_events"]==events["complete_request_events"]
                         and events["open_ordinal"] is None and events["started"]==events["finished"]
                         and terminal["native"]==value["actual_native_image"]
                         and terminal["status"]=="CLOSED_ORIGINAL_NATIVE_EOF_AND_EXIT_ZERO"
                         and terminal["native_exit_code"]==0 and terminal["side"]==side,
                         "independent original whole-journal reader and complete native terminal")
                    observer_rows=value["complete_original_observer_inputs"]
                    need(type(observer_rows) is dict and observer_rows,"complete original native observer custody")
                    observer_common=adapter.module(env,root/I["native_observer"]["common"]["path"],
                        "retained_independent_original_observer_common_"+side)
                    for source_path,native_fact in observer_rows.items():
                        unused,again=observer_common.regular(Path(source_path),native_fact["identity"])
                        need(again==native_fact,"whole original native observer physical input facts")
                        env["inputs"].read(Path(source_path),native_fact["identity"])
                    owner_root=child_out/"original-runtime"
                    need(Path(readback["runtime_report"]["path"])==owner_root/"runtime.json",
                         "the exact current child's original Owner journal root")
                    need(terminal["source"]==binding["source"]
                         and terminal["complete_original_build_readback"]["mean_application_qualified"] is False,
                         "current source/image receipt does not inherit mean numerical qualification")
                    need(readback["complete_empty_Owner_checks"]==[suite_value["empty_after_all_cases"]],
                         "the original final empty Owner proof is the exact suite return")
                    empty=suite_value["empty_after_all_cases"]
                    empty_fact=empty["receipt_file"]
                    empty_path=Path(empty_fact["path"])
                    empty_path.relative_to(child_out/"native-adapter"/"empty-proofs")
                    empty_raw,again=base.whole(empty_path,empty_fact["identity"])
                    need(again==empty_fact and decode(empty_raw)==
                         {k:v for k,v in empty.items() if k!="receipt_file"},
                         "complete original physical empty Owner receipt")
                    env["inputs"].bind(empty_path,empty_fact["identity"])
                    checkpoints=[value["complete_initial_Owner"]]
                    checkpoints += [item["complete_original_checkpoint"] for item in suite_value["checkpoints"]]
                    checkpoints += [suite_value["empty_after_all_cases"]["checkpoint"]]
                    prefixes=readback["complete_checkpoint_prefix_checks"]
                    need(readback["checkpoint_count"]==len(checkpoints)==len(prefixes),
                         "all actual complete checkpoint rows join original readback")
                    journal_raw=base.whole(readback["original_event_log"]["path"],
                                           readback["original_event_log"]["identity"])[0]
                    for sequence,(checkpoint_row,prefix_row) in enumerate(zip(checkpoints,prefixes)):
                        need(checkpoint_row["sequence"]==prefix_row["sequence"]==sequence
                             and checkpoint_row["label"]==prefix_row["label"]
                             and prefix_row["complete_prefix_equal"] is True
                             and checkpoint_row["journal_prefix"]["identity"]==prefix_row["identity"],
                             "exact original checkpoint label, sequence and committed prefix")
                        prefix_identity=prefix_row["identity"]
                        need(prefix_identity["bytes"]<=len(journal_raw)
                             and base.identity(journal_raw[:prefix_identity["bytes"]])==prefix_identity,
                             "complete committed checkpoint prefix remains in original final journal")
                        checkpoint_fact=checkpoint_row["receipt_file"]
                        checkpoint_path=Path(checkpoint_fact["path"])
                        checkpoint_path.relative_to(child_out/"native-adapter"/"checkpoints")
                        checkpoint_raw,again=base.whole(checkpoint_path,checkpoint_fact["identity"])
                        need(again==checkpoint_fact and decode(checkpoint_raw)==
                             {k:v for k,v in checkpoint_row.items() if k!="receipt_file"},
                             "entire original physical checkpoint receipt and returned row")
                        need(checkpoint_row["owner_file"] in readback["complete_Owner_CAS_files"]
                             and checkpoint_row["owner_file"]["identity"]==checkpoint_row["owner"]["identity"],
                             "every complete checkpoint Owner is one independently re-read original CAS file")
                    row["complete_empty_Owner_checks"]=readback["complete_empty_Owner_checks"]
                adapter.recorded_inputs(env,value["complete_original_inputs_after"])
                row["status"]="PASS_COMPLETE_ACTUAL_CHILD_AND_ORIGINAL_READBACK"
                del value
            except BaseException as error:
                row["status"]="FAIL_COMPLETE_ACTUAL_CHILD_OR_READBACK"
                row["complete_failure"]=complete_error(error)
                failures.append(error)
            finally:
                if "complete_available_outputs" not in row:
                    row["complete_available_outputs"]=preserve_child_outputs(
                        base,directory,child_out,backend=="torch")
        if failures:
            raise failures[0]
        need(len(report["complete_processes"])==3 and all(r["status"]==
             "PASS_COMPLETE_ACTUAL_CHILD_AND_ORIGINAL_READBACK" for r in report["complete_processes"]),
             "all three real supervised processes and current local suite results")
        comparison_failures=[]
        for side in ("a","b"):
            try:
                compared=suite.compare_paired(actual_returns["native-"+side],actual_returns["torch"],plan)
                # Persist every complete result, including FAIL, before interpreting its verdict.
                comparison_fact=base.write(out/("comparison-"+side+".json"),compared)
                saved,again=base.whole(out/("comparison-"+side+".json"))
                report["complete_comparison_reports"].append(dict(side=side,fact=comparison_fact,value=compared))
                need(again==comparison_fact and decode(saved)==compared,
                     "complete actual comparison file is preserved before verdict")
                need(compared["schema"]=="heptatorch.f64.mean-ad.strict-paired-comparison.v1"
                     and compared["status"] in ("PASS_COMPLETE_EXACT_FIXED_F64_MEAN_AD_CASES",
                                                "FAIL_COMPLETE_EXACT_FIXED_F64_MEAN_AD_CASES")
                     and compared["finite_infinity_signed_zero_original_bits_compared"] is True
                     and compared["NaN_class_only_in_comparison_original_payloads_retained_in_reports"] is True
                     and compared["tolerance_used"] is False
                     and compared["source_predictions_used_as_oracle"] is False
                     and compared["full_F64_mean_equivalence_claimed"] is False,
                     "strict finite-bit comparison and complete original NaN payload custody")
                rows=compared["complete_comparisons"]
                need(len(rows)==71 and [r["name"] for r in rows]==plan["expected_case_names"]
                     and [r["ordinal"] for r in rows]==list(range(71))
                     and all(set(r)=={"ordinal","name","equal","complete_native","complete_Torch"}
                             and type(r["equal"]) is bool for r in rows),
                     "all71 original full comparisons in exact fixed order")
                for index,compared_row in enumerate(rows):
                    need(compared_row["complete_native"]==actual_returns["native-"+side]["paired"][index]
                         and compared_row["complete_Torch"]==actual_returns["torch"]["paired"][index]
                         and compared_row["equal"]==
                             (compared_row["complete_native"]==compared_row["complete_Torch"]),
                         "each complete comparison binds both actual original rows")
                    report["complete_comparisons"].append(dict(side=side,**compared_row))
                need((compared["status"]=="PASS_COMPLETE_EXACT_FIXED_F64_MEAN_AD_CASES")
                     ==all(r["equal"] for r in rows),"complete original comparison verdict agrees")
            except BaseException as error:
                comparison_failures.append(error)
                report.setdefault("complete_comparison_failures",[]).append(dict(
                    side=side,error=complete_error(error)))
        report["actual_Torch_reference_processes"]=1
        report["actual_native_Runtime_processes"]=2
        report["actual_native_paired_cases"]=142
        report["actual_native_only_controls"]=28
        report["complete_original_empty_Owner_proofs"]=2
        report["actual_native_source"]=binding["source"]
        report["actual_native_image"]=binding["native"]
        report["actual_cold_paired_observations_equal"]=(
            actual_returns["native-a"]["paired"]==actual_returns["native-b"]["paired"])
        if comparison_failures:
            raise comparison_failures[0]
        need(len(report["complete_comparison_reports"])==2
             and len(report["complete_comparisons"])==142,
             "both complete current fixed71 comparisons were persisted")
        need(all(row["equal"] for row in report["complete_comparisons"]),
             "strict actual F64 mean comparison differs; every original bit and row is retained")
        need(report["actual_cold_paired_observations_equal"],
             "both real cold native paired populations agree")
        report["status"]="PASS_ISOLATED_F64_MEAN_AD_COMPLETE71X2_STRICT_COMPARISON"
    except BaseException as error:
        primary=error
        report["status"]="FAIL_ISOLATED_F64_MEAN_AD_ACTUAL_QUALIFICATION"
        report["complete_primary"]=complete_error(error)
        raise
    finally:
        retention=[]
        first_retention=None
        def keep(stage,action):
            nonlocal first_retention
            try:
                action()
            except BaseException as error:
                if first_retention is None:
                    first_retention=error
                retention.append(dict(stage=stage,exception=complete_error(error)))
                if primary is not None:
                    primary.add_note("f64-mean-ad collector "+stage+" also failed: "+repr(error))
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
                         "whole candidate qualifier and runtime profile remain unchanged")
                report["complete_package_before_and_after_rechecked"]=True
            keep("complete-package-copy",recheck_copy)
        report["complete_retention_errors"]=retention
        report["primary_present"]=primary is not None
        if retention and primary is None:
            report["status"]="FAIL_COMPLETE_COLLECTION_RETENTION"
        def write_report():
            raw=base.encode(report)
            fact=base.write_bytes(out/"collection-report.json",raw)
            saved,again=base.whole(out/"collection-report.json")
            need(again==fact and saved==raw,"complete final collection file readback")
        keep("final-collection-report",write_report)
        keep("complete-collection-console",
             lambda:emit_complete_json("f64-mean-ad-complete-collection-report",base.encode(report)))
        if retention and primary is None:
            raise first_retention
    print(json.dumps(dict(status=report["status"],comparisons=len(report["complete_comparisons"]),
        actual_native_Runtime_processes=2,actual_Torch_reference_processes=1,
        actual_native_only_controls=28,
        canonical_installation_modified=False,full_PyTorch_qualification=False),sort_keys=True),flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    modes=parser.add_subparsers(dest="mode",required=True)
    for mode in ("source","child","collect"):
        command=modes.add_parser(mode)
        command.add_argument("--repository",type=Path,required=True)
        command.add_argument("--fixture-sha256",required=True)
        command.add_argument("--output",type=Path,required=True)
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
