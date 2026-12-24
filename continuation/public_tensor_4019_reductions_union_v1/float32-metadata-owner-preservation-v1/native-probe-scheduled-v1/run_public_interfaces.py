#!/usr/bin/env python3
"""Original76 public interfaces on the complete AVX2-order union; every numerical claim requires actual children."""
import argparse
import base64
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import time
import traceback
import types

PREFIX="continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/"
OWNER_NUMERIC_BINDINGS = json.loads("{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/verify_numeric_owner_bindings.py\",\"blob_sha\":\"fefcebde995eae92c3a8eeb3c466ef8d0743c5dc\",\"bytes\":67852,\"sha256\":\"b2c7f076ae93c6d9459ad3b27d3d2ec4713a7f80ee3e8f2cc275e982a5831f4b\"}")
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
    path=root/PREFIX/"interfaces-fixture-input.json"
    raw=path.read_bytes()
    need(hashlib.sha256(raw).hexdigest()==args.fixture_sha256,"whole fixed caller fixture")
    pin=dict(path=path.relative_to(root).as_posix(),**identity(raw))
    fixed(root,pin)
    I=decode(raw)
    need(I["schema"]=="heptatorch.float32-metadata-owner-preservation.public-interfaces.actual-fixture.v1"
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
    need(type(I["paired_cases"]) is int and I["paired_cases"]==76
         and type(I["native_only_controls"]) is int and I["native_only_controls"]==2,
         "fixed76 paired and2 native-only controls")
    need(I["per_child_timeout_seconds"]==600 and I["actual_reference_processes_planned"]==1
         and I["actual_native_Runtime_processes_planned"]==2 and I["full_comparisons_planned"]==152
         and I["complete_empty_Owner_proofs_planned"]==6,
         "unchanged three actual600-second children,152 comparisons,4 native controls and6 Owner proofs")
    need(I["candidate"]==I["programs"]["runtime_candidate"]
         and I["component"]==I["runtime_loading_component"]
         and I["source_contract"]==I["base_source"],
         "complete current candidate, component and original SOURCE aliases")
    public_source_inputs(root,I)
    return I,pin

def public_source_inputs(root,I):
    pin=I["public_source_fixture"]
    need(pin["path"]=="continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/public/fixture-input.json",
         "the one canonical PUBLIC SOURCE fixture, separate from this numerical fixture")
    S=decode(fixed(root,pin)[1])
    need(S["schema"]=="heptatorch.float32-metadata-owner-preservation.public-surface-fixture.v1"
         and S["status"]=="PENDING_ACTUAL_SOURCE_AND_NATIVE"
         and S["actual_native"] is False and S["actual_Torch"] is False
         and S["full_PyTorch_qualification"] is False
         and S["old_image_qualification_transferred"] is False,
         "canonical whole public SOURCE declarations confer no numerical qualification")
    for role in ("candidate","component","runtime_loading_component","runtime_base","source_spec",
                 "public_contract","native_contract","values_source","original_roles","private_boundary",
                 "original_journal","native_observer","dtype_common","source_construction","base_native",
                 "base_source","source_contract","common_build_fixture","build_fixture","union_source_inputs",
                 "public_binding","profile_contract"):
        need(I[role]==S[role],"numerical fixture joins the complete canonical PUBLIC SOURCE role "+role)
    for role in ("runtime_candidate","qualifier","package_verifier","initializer","bind_public_package"):
        need(I["programs"][role]==S["programs"][role],
             "complete canonical installed public program "+role)
    need(S["parents"]["public11"]["fixture"]==I["original_interfaces_fixture"]
         and S["programs"]["original_mean_driver"]==I["original_mean_driver"],
         "both whole public parent programs remain bound")
    P=decode(fixed(root,I["original_interfaces_fixture"])[1])
    for role in ("plan","fixed_reference","original_roles","private_boundary","original_journal",
                 "native_observer","values_source","public_contract","source_spec","runtime_base"):
        need(I[role]==P[role],"unchanged original public11 qualification input "+role)
    for role in ("suite",):
        need(I["programs"][role]==P["programs"][role],
             "unchanged actual public11 suite and numerical adapter "+role)
    need(I["original_interfaces_driver"]==P["programs"]["driver"],
         "complete original progress-preserving public11 driver parent")
    rows={row["path"]:row for row in I["files"]}
    for row in S["files"]+P["files"]+[pin,I["original_interfaces_fixture"],I["original_mean_driver"]]:
        need(rows.get(row["path"])==row,"complete fixed parent input inventory "+row["path"])
    contract=I["profile_contract"]
    need(contract["filename"]=="profiles/public4019-float32-metadata-owner-runtime.json"
         and contract["schema"]=="heptatorch.float32-metadata-owner-preservation.public-isolated-runtime-profile.v1"
         and contract["status"]=="ACTUAL_CANDIDATE_BUILD_ONLY_PENDING_THIS_PUBLIC_SUITE"
         and contract["qualifier_filename"]=="_public4019_float32_metadata_owner_qualifier.py"
         and contract["verifier_filename"]=="_public4019_float32_metadata_owner_verifier.py"
         and contract["old_profile_fallback"] is False,
         "only the exact current complete public union profile and both installed admission programs")
    construction=decode(fixed(root,I["source_construction"])[1])
    need(contract["strict_native_union_source"]==construction["candidate_source"]
         and I["common_build_fixture"]==I["build_fixture"],
         "current complete4019 source and one common actual build fixture")
    need(I["owner_adapter_parent"]==P["programs"]["native_adapter"],
         "whole original numerical adapter is retained before its exact provenance route")
    need(I["programs"]["owner_numeric_bindings"]==OWNER_NUMERIC_BINDINGS,
         "one exact fixed numeric Owner source-verifier program")
    owner_bindings=module(root,OWNER_NUMERIC_BINDINGS,"fixed_owner_public_interfaces_numeric_sources")
    owner_bindings.verify(I,lambda pin:fixed(root,pin)[1],"public_interfaces")
    return S

def numerical_fixture_pin(root,I):
    path=PREFIX+"interfaces-fixture-input.json"
    raw=(root/path).read_bytes()
    pin=dict(path=path,**identity(raw))
    need(decode(fixed(root,pin)[1])==I,"whole independently bound numerical fixture")
    return pin

def verify_component(root,I):
    S=public_source_inputs(root,I)
    verifier=module(root,S["programs"]["package_verifier"],"public_interfaces_union_package_source_verifier")
    return verifier.verify(S,lambda pin:fixed(root,pin)[1])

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
        elif relative=="heptatorch/__init__.py":
            need(identity(raw)=={k:I["public_binding"]["initializer_before"][k]
                                  for k in ("bytes","sha256","blob_sha")},
                 "complete original initializer is the exact public export predecessor")
            raw=fixed(root,I["programs"]["initializer"])[1]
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
        need(changed==(relative in ("heptatorch/tensors.py","heptatorch/__init__.py")),
             "exactly the complete runtime and initializer public composition changes")
        rows.append(dict(relative=relative,source_pin=pin,complete_before=source_fact,
            complete_after=chosen,changed=changed,
            original_identity=identity(original),candidate_identity=identity(raw)))
    pending=decode(base.whole(destination/"heptatorch/profiles/training-runtime.json")[0])
    need(pending["activation"] is None and pending["native"] is None,
         "the old image profile remains its exact source-owned pending template")
    qualifier_pin=I["programs"]["qualifier"]
    qualifier_raw=fixed(root,qualifier_pin)[1]
    contract=I["profile_contract"]
    qualifier_relative="heptatorch/"+contract["qualifier_filename"]
    verifier_relative="heptatorch/"+contract["verifier_filename"]
    profile_relative="heptatorch/"+contract["filename"]
    qualifier_fact=base.write_bytes(destination/qualifier_relative,qualifier_raw)
    verifier_pin=I["programs"]["package_verifier"]
    verifier_raw=fixed(root,verifier_pin)[1]
    verifier_fact=base.write_bytes(destination/verifier_relative,verifier_raw)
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
    fixture_pin=I["public_source_fixture"]
    fixture_raw=fixed(root,fixture_pin)[1]
    canonical_source=public_source_inputs(root,I)
    build_fixture_raw=fixed(root,I["common_build_fixture"])[1]
    build_fixture_pin={k:I["common_build_fixture"][k] for k in ("bytes","sha256")}
    need(decode(fixture_raw)==canonical_source
         and built["schema"]=="heptatorch.float32-metadata-owner-preservation.actual-build.v1"
         and built["status"]=="PASS_FLOAT32_METADATA_OWNER_SUCCESSOR_TWO_COLD_AND_ORIGINAL_PROBE_PREPARATION"
         and built["fixture_input"]==build_fixture_pin
         and built["candidate_source"]==expected["candidate_source"]
         and built["actual_cold_processes"]==130 and len(built["cold"])==2
         and built["cold"][0]["image"]==built["cold"][1]["image"]==built["image"]
         and built["error"] is None
         and built["original_production_owners_unchanged"] is False
         and built["exact_owner_successor_verified"] is True
         and built["owner_component"]==I["owner_component"]
         and built["all63_predecessor_non_owner_units_unchanged"] is True
         and built["historical_native_qualification_transferred"] is False
         and built["native_application_executed"] is False,
         "whole same-execution candidate two-cold build, no inherited numerical qualification")
    env["inputs"].bind(build/"build/result.json",build_fact["identity"])
    profile=dict(schema=contract["schema"],
        status=contract["status"],
        fixture=fixture_pin,native_repository=str(native_repository),build=str(build),
        source_directory=str(source),base_source_directory=str(base_source),
        original_native_contract=str(original_native),active_native_sha256=args.active_native_sha256,
        dtype_runtime_directories=dtype_receipt["dtype_runtime_directories"],
        source=expected["candidate_source"],native=built["image"],
        complete_build_report=build_fact["identity"],old_image_qualification_transferred=False)
    profile_fact=base.write(destination/profile_relative,profile)
    added=[dict(relative=qualifier_relative,source_pin=qualifier_pin,
                complete_after=qualifier_fact),
           dict(relative=verifier_relative,source_pin=verifier_pin,
                complete_after=verifier_fact),
           dict(relative=profile_relative,source_pin=None,
                complete_after=profile_fact)]
    need(len(rows)==26 and sum(r["changed"] for r in rows)==2,
         "whole isolated package census and exactly two changed original public files")
    for name,old_fact in dtype_files.items():
        need(base.whole(legacy/name,old_fact["identity"])[1]==old_fact,
             "the entire canonical original dtype package remains unchanged")
    result=dict(schema="heptatorch.f64-mean-avx2-order-union.public-interfaces-isolated-copy.v1",
        status="ISOLATED_CANDIDATE_PACKAGE_PENDING_INDEPENDENT_NATIVE_ADMISSION",
        original_package_root=str(legacy),candidate_package_root=str(destination),
        original_dtype_qualification=dtype_receipt,
        candidate=I["candidate"],component=I["component"],complete_files=rows,
        added_files=added,candidate_profile=profile,
        actual_values_module_path=str(legacy/"heptatorch/values.py"),
        canonical_installation_modified=False,original_Tensor_operations_changed=True,
        public_parent_routes_replayed=["public11","public_mean","native_union","public4019","f32_mean100","arg164","reductions_union","scalar_index","export_closed_native_union","composition_v2","integer_axis","integer_canonical","scalar_owner_canonical","f64_metadata_owner_canonical"],
        numerical_fixture=numerical_fixture_pin(root,I),
        public_source_fixture=I["public_source_fixture"],
        candidate_initializer=I["programs"]["initializer"],
        common_build_fixture=I["common_build_fixture"],
        candidate_installation_admitted=False,actual_native=False)
    fact=base.write(output/"candidate-copy-manifest.json",result)
    return result,fact

def load_candidate(base,env,root,I,manifest_path,wanted_sha256,registered):
    raw,fact=base.whole(manifest_path)
    need(hashlib.sha256(raw).hexdigest()==wanted_sha256,"complete caller candidate-copy manifest")
    env["inputs"].bind(manifest_path,fact["identity"])
    M=decode(raw)
    need(M["schema"]=="heptatorch.f64-mean-avx2-order-union.public-interfaces-isolated-copy.v1"
         and M["status"]=="ISOLATED_CANDIDATE_PACKAGE_PENDING_INDEPENDENT_NATIVE_ADMISSION"
         and M["candidate"]==I["candidate"] and M["component"]==I["component"]
         and M["canonical_installation_modified"] is False
         and M["original_Tensor_operations_changed"] is True
         and M["public_parent_routes_replayed"]==["public11","public_mean","native_union","public4019","f32_mean100","arg164","reductions_union","scalar_index","export_closed_native_union","composition_v2","integer_axis","integer_canonical","scalar_owner_canonical","f64_metadata_owner_canonical"]
         and M["numerical_fixture"]==numerical_fixture_pin(root,I)
         and M["public_source_fixture"]==I["public_source_fixture"]
         and M["candidate_initializer"]==I["programs"]["initializer"]
         and M["common_build_fixture"]==I["common_build_fixture"]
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
         and sum(r["changed"] for r in M["complete_files"])==2,
         "complete unique26-file inventory and both public file changes")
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
             and row["changed"]==(row["relative"] in ("heptatorch/tensors.py","heptatorch/__init__.py")),
             "no hidden source-copy change")
        if pin is not None:
            need(identity(before)=={k:pin[k] for k in ("bytes","sha256","blob_sha")},
                 "every whole original Tensor source role")
        else:
            need(before_fact==dtype[row["relative"]],"whole original installed dtype source role")
        env["inputs"].bind(before_path,before_fact["identity"])
        env["inputs"].bind(copied/rel,after_fact["identity"])
    contract=I["profile_contract"]
    added_programs={"heptatorch/"+contract["qualifier_filename"]:I["programs"]["qualifier"],
                    "heptatorch/"+contract["verifier_filename"]:I["programs"]["package_verifier"]}
    profile_relative="heptatorch/"+contract["filename"]
    need(len(M["added_files"])==3 and {r["relative"] for r in M["added_files"]}==
         set(added_programs)|{profile_relative},
         "exact three separate candidate-only qualifier verifier and profile additions")
    for row in M["added_files"]:
        path=copied/PurePosixPath(row["relative"])
        added,added_fact=base.whole(path,row["complete_after"]["identity"])
        need(added_fact==row["complete_after"],"whole added candidate role")
        if row["relative"] in added_programs:
            need(row["source_pin"]==added_programs[row["relative"]]
                 and added==fixed(root,row["source_pin"])[1],
                 "exact complete canonical public qualifier or verifier")
        else:
            need(row["source_pin"] is None and decode(added)==M["candidate_profile"],
                 "complete explicit candidate profile")
        env["inputs"].bind(path,added_fact["identity"])
    profile=M["candidate_profile"]
    need(set(profile)=={"schema","status","fixture","native_repository","build","source_directory",
         "base_source_directory","original_native_contract","active_native_sha256",
         "dtype_runtime_directories","source","native","complete_build_report",
         "old_image_qualification_transferred"}
         and profile["schema"]==contract["schema"] and profile["status"]==contract["status"]
         and profile["fixture"]==I["public_source_fixture"]
         and profile["fixture"]!=M["numerical_fixture"]
         and profile["source"]==contract["strict_native_union_source"]
         and profile["old_image_qualification_transferred"] is False
         and profile["dtype_runtime_directories"]==M["original_dtype_qualification"]["dtype_runtime_directories"]
         and M["original_package_root"]==M["original_dtype_qualification"]["original_package_root"],
         "closed canonical SOURCE profile and complete independent dtype roots")
    for name in ("native_repository","build","source_directory","base_source_directory"):
        path=Path(profile[name])
        need(path.is_absolute() and path.resolve(strict=True)==path and path.is_dir(),
             "canonical complete candidate loading directory "+name)
    need(len(profile["dtype_runtime_directories"])==2
         and len(set(profile["dtype_runtime_directories"]))==2,
         "two distinct original qualified dtype cold paths")
    build_path=Path(profile["build"])/"build/result.json"
    build_raw,build_fact=base.whole(build_path,profile["complete_build_report"])
    built=decode(build_raw)
    need(built["schema"]=="heptatorch.float32-metadata-owner-preservation.actual-build.v1"
         and built["status"]=="PASS_FLOAT32_METADATA_OWNER_SUCCESSOR_TWO_COLD_AND_ORIGINAL_PROBE_PREPARATION"
         and built["fixture_input"]=={k:I["common_build_fixture"][k] for k in ("bytes","sha256")}
         and built["candidate_source"]==profile["source"]
         and built["image"]==profile["native"] and len(built["cold"])==2
         and built["cold"][0]["image"]==built["cold"][1]["image"]==built["image"]
         and built["actual_cold_processes"]==130 and built["error"] is None
         and built["original_production_owners_unchanged"] is False
         and built["exact_owner_successor_verified"] is True
         and built["owner_component"]==I["owner_component"]
         and built["all63_predecessor_non_owner_units_unchanged"] is True
         and built["historical_native_qualification_transferred"] is False
         and built["native_application_executed"] is False,
         "whole same-execution common build remains bound before actual Runtime admission")
    env["inputs"].bind(build_path,build_fact["identity"])
    complete_paths=set()
    for path in copied.rglob("*"):
        need(not path.is_symlink(),"no symlink in complete isolated public package")
        if path.is_file():
            complete_paths.add(path.relative_to(copied).as_posix())
        else:
            need(path.is_dir(),"only complete public package files and directories")
    need(complete_paths==expected|set(added_programs)|{profile_relative},
         "no undeclared installed file outside the26 unchanged/replaced roles and3 additions")
    unused,current,after=verify_component(root,I)
    native_path=copied/"heptatorch/tensors.py"
    need(base.whole(native_path)[0]==after,"complete candidate executable body")
    need(base.whole(copied/"heptatorch/__init__.py")[0]==fixed(root,I["programs"]["initializer"])[1]
         and M["actual_values_module_path"]==str(original/"heptatorch/values.py"),
         "whole actual public initializer and original values path")
    tensors=import_candidate_modules(base,I,copied,original,after,registered)
    return tensors,registered,M,fact

def import_candidate_modules(base, I, copied, original, after, registered):
    need(type(registered) is dict and not registered,
         "fresh mutable cleanup map before any actual candidate module import")
    native_path = copied / "heptatorch/tensors.py"
    values_path = original / "heptatorch/values.py"
    values_raw, unused = base.whole(values_path)
    need(identity(values_raw) == {key: I["values_source"][key]
                                 for key in ("bytes", "sha256", "blob_sha")}
         and base.whole(copied / "heptatorch/values.py")[0] == values_raw
         and base.whole(native_path)[0] == after,
         "whole real copied runtime and original canonical values dependency")
    prefix = "heptatorch"
    need(not any(name in (prefix, "heptatorch_optimizer") or name.startswith(prefix + ".") for name in sys.modules),
         "fresh entire candidate namespace before importing real package sources")
    try:
        package_spec = importlib.util.spec_from_file_location(
            prefix, copied / "heptatorch/__init__.py",
            submodule_search_locations=[str(copied / "heptatorch")])
        need(package_spec is not None and package_spec.loader is not None, "actual installed package spec")
        package = importlib.util.module_from_spec(package_spec)
        sys.modules[prefix] = package
        values_spec = importlib.util.spec_from_file_location(prefix + ".values", values_path)
        need(values_spec is not None and values_spec.loader is not None, "actual original values module spec")
        values = importlib.util.module_from_spec(values_spec)
        sys.modules[values.__name__] = values
        package.values = values
        exec(compile(values_raw, str(values_path), "exec", dont_inherit=True, optimize=0), values.__dict__)
        tensors_spec = importlib.util.spec_from_file_location(prefix + ".tensors", native_path)
        need(tensors_spec is not None and tensors_spec.loader is not None, "actual copied tensors module spec")
        tensors = importlib.util.module_from_spec(tensors_spec)
        sys.modules[tensors.__name__] = tensors
        package.tensors = tensors
        exec(compile(after, str(native_path), "exec", dont_inherit=True, optimize=0), tensors.__dict__)
        need(tensors._values is values and Path(values.__file__) == values_path
             and values._ROOT == original,
             "actual original qualified values path and runtime dependency namespace")
        return tensors
    finally:
        registered.update({name: value for name, value in tuple(sys.modules.items())
                           if name in (prefix, "heptatorch_optimizer") or name.startswith(prefix + ".")})


def remove_candidate_modules(registered):
    need(type(registered) is dict, "real mutable imported namespace map")
    if not registered:
        return []
    prefix = "heptatorch"
    current = {name: value for name, value in tuple(sys.modules.items())
               if name in (prefix, "heptatorch_optimizer") or name.startswith(prefix + ".")}
    mismatch = [name for name, value in registered.items() if current.get(name) is not value]
    names = sorted(current, key=lambda name: (name.count("."), name), reverse=True)
    for name in names:
        del sys.modules[name]
    need(not any(name in (prefix, "heptatorch_optimizer") or name.startswith(prefix + ".") for name in sys.modules),
         "complete actual candidate namespace removed including initializer relative imports")
    need(not mismatch, "all imported candidate module objects remained unchanged until cleanup")
    return names

def execute_public_package(base, root, I, tensors, registered, binder, report):
    copied = Path(tensors.__file__).parents[1]
    before_path = list(sys.path)
    primary = None
    try:
        need(tensors.__package__ == "heptatorch"
             and "heptatorch_optimizer" not in sys.modules,
             "the real installed package namespace and a fresh actual optimizer bridge")
        sys.path.insert(0, str(copied))
        package = binder.execute_public_initializer(
            base, tensors, registered, I["programs"]["initializer"], report)
        P = decode(fixed(root, I["public_contract"])[1])
        complete = {}
        for name, value in tuple(sys.modules.items()):
            if name in ("heptatorch", "heptatorch_optimizer") or name.startswith("heptatorch."):
                registered[name] = value
                path = Path(value.__file__)
                if name == "heptatorch.values":
                    expected = I["values_source"]
                    need(value is tensors._values, "the actual original qualified values module")
                else:
                    relative = path.relative_to(copied).as_posix()
                    expected = (I["programs"]["runtime_candidate"] if relative == "heptatorch/tensors.py"
                                else I["programs"]["initializer"] if relative == "heptatorch/__init__.py"
                                else P["installed_package"][relative])
                raw, fact = base.whole(path)
                need(identity(raw) == {key: expected[key] for key in ("bytes", "sha256", "blob_sha")},
                     "whole original relative or absolute public import " + name)
                complete[name] = dict(path=str(path), source=expected, file=fact)
        report["complete_public_imports"] = complete
        need("heptatorch_optimizer" in complete
             and "heptatorch._optimizer" in complete
             and package.optim.SGD is sys.modules["heptatorch_optimizer"].SGD
             and sys.modules["heptatorch._optimizer.owned"].Tensor is tensors.Tensor
             and sys.modules["heptatorch._optimizer.runtime"].Runtime is tensors.Runtime,
             "unchanged original absolute optimizer imports bind the actual candidate module objects")
        report["original_absolute_imports_executed"] = True
        return package
    except BaseException as error:
        primary = error
        report.setdefault("outer_import_errors", []).append(complete_error(error))
        raise
    finally:
        sys.path[:] = before_path
        registered.update({name: value for name, value in tuple(sys.modules.items())
                           if name in ("heptatorch", "heptatorch_optimizer")
                           or name.startswith("heptatorch.")})
        report["complete_import_namespace_names"] = sorted(registered)
        report["sys_path_restored"] = sys.path == before_path



def actual_candidate_binding(base,I,copied,runtime):
    profile=copied["candidate_profile"]
    proof=runtime._proof
    source={k:profile["source"][k] for k in ("bytes","sha256")}
    need(proof["schema"]=="heptatorch.float32-metadata-owner-preservation.complete-public-native-admission.v1"
         and proof["status"]=="PASS_ACTUAL_CANDIDATE_BUILD_ONLY_PENDING_PUBLIC_EXECUTION"
         and proof["source"]==runtime._spec["source"]==source
         and proof["native"]==runtime._spec["native"]==profile["native"]
         and proof["cold_side"]==runtime._side
         and proof["fixture"]==I["public_source_fixture"]
         and proof["build_fixture"]==I["common_build_fixture"]
         and proof["source_construction"]==I["source_construction"]
         and proof["union_source_inputs"]==I["union_source_inputs"]
         and proof["public_runtime_component"]==I["runtime_loading_component"]
         and proof["public_surface_exactly_composed"] is True
         and proof["public_parent_routes_replayed"]==["public11","public_mean","native_union","public4019","f32_mean100","arg164","reductions_union","scalar_index","export_closed_native_union","composition_v2","integer_axis","integer_canonical","scalar_owner_canonical","f64_metadata_owner_canonical"]
         and proof["Runtime_loading_layer_derived"] is True
         and proof["Tensor_operations_unchanged"] is False
         and proof["original_Owner_source_unchanged"] is False
         and proof["exact_owner_successor_verified"] is True
         and proof["owner_source"]==I["owner_source"]
         and proof["owner_component"]==I["owner_component"]
         and proof["complete_unit_inputs"]==I["complete_unit_inputs"]
         and proof["all63_predecessor_non_owner_units_unchanged"] is True
         and runtime._spec["profile"]=="public4019-float32-metadata-owner-candidate-v1"
         and proof["original_Session_source_unchanged"] is True
         and proof["original_EventJournal_source_unchanged"] is True
         and proof["mean_application_qualified"] is False
         and proof["actual_Torch"] is False and proof["actual_native_application"] is False
         and proof["old_image_qualification_transferred"] is False,
         "actual Runtime complete union admission is bound independently of both numerical suites")
    return dict(source=source,native=proof["native"],cold_side=proof["cold_side"],
        public_source_fixture=proof["fixture"],build_fixture=proof["build_fixture"],
        source_construction=proof["source_construction"],union_source_inputs=proof["union_source_inputs"],
        public_runtime_component=proof["public_runtime_component"],
        runtime_profile=copy.deepcopy(runtime._spec["f64_mse_scalar_broadcast"]),
        complete_admission_identity=identity(base.encode(proof)),
        actual_Runtime_constructor_returned=True,source_only_qualification_transferred=False,
        numerical_qualification_granted_by_admission=False)

class ProgressRecorder:
    """Durable observations only; no Tensor or Owner operation."""
    def __init__(self, base, output, label, context):
        self.base, self.output, self.label = base, fresh(output), label
        self.context, self.sequence, self.records = copy.deepcopy(context), 0, []
        self.errors = []

    def record(self, phase, event, **details):
        need(type(phase) is str and phase and type(event) is str and event,
             "explicit original execution observation")
        sequence = self.sequence
        self.sequence += 1
        value = dict(schema="heptatorch.public11.progress-observation.v1",
            sequence=sequence, label=self.label, phase=phase, event=event,
            process_id=os.getpid(), monotonic_ns_decimal=str(time.monotonic_ns()),
            context=self.context, details=details, observation_only=True,
            qualification_granted=False, original_numerical_verdict_changed=False)
        raw = self.base.encode(value)
        fact = self.base.write_bytes(self.output / ("%06d.json" % sequence), raw)
        self.records.append(dict(sequence=sequence, phase=phase, event=event, fact=fact))
        directory = os.open(self.output, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
        emit_complete_json("combined11-progress-" + self.label + "-%06d" % sequence, raw)
        return fact

    def observe(self, phase, event, **details):
        try:
            return self.record(phase, event, **details)
        except BaseException as error:
            self.errors.append((phase, error))
            return None

    def call(self, phase, action, *, details=None, retain_result=False):
        details = {} if details is None else details
        self.observe(phase, "ENTERED", **details)
        try:
            returned = action()
        except BaseException as primary:
            self.observe(phase, "RAISED", complete_original_exception=complete_error(primary),
                         **details)
            raise
        observed = dict(details)
        if retain_result:
            observed["complete_original_return"] = returned
        self.observe(phase, "RETURNED", **observed)
        return returned


class ObservedSuiteAPI:
    """Delegate the unchanged API; retain observations the original suite already made."""
    def __init__(self, original, progress):
        self._original, self._progress = original, progress
        self._seen_rows = {"paired_cases": {}, "native_only_controls": {}}

    def __getattr__(self, name):
        return getattr(self._original, name)

    def make(self, shape, flat_values, dtype_name, requires_grad=False):
        return self._progress.call("original-api-make",
            lambda: self._original.make(shape, flat_values, dtype_name, requires_grad),
            details=dict(shape=shape, flat_values=flat_values, dtype_name=dtype_name,
                         requires_grad=requires_grad))

    def copy_into(self, destination, source):
        return self._progress.call("original-api-copy-into",
            lambda: self._original.copy_into(destination, source),
            details=dict(destination_object_id_decimal=str(id(destination)),
                         source_object_id_decimal=str(id(source))))

    def close(self, tensor):
        return self._progress.call("original-api-close",
            lambda: self._original.close(tensor),
            details=dict(tensor_object_id_decimal=str(id(tensor))))

    def checkpoint(self, label):
        return self._progress.call("suite-checkpoint",
            lambda: self._original.checkpoint(label),
            details=dict(original_label=label), retain_result=True)

    def assert_empty(self, label):
        return self._progress.call("original-empty-Owner-check",
            lambda: self._original.assert_empty(label),
            details=dict(original_label=label), retain_result=True)

    def save_progress(self, report):
        returned = self._progress.call("original-suite-progress-save",
            lambda: self._original.save_progress(report),
            details=dict(original_report_status=report.get("status")))
        try:
            whole_identity = self._progress.base.identity(self._progress.base.encode(report))
            for field in ("paired_cases", "native_only_controls"):
                rows = report[field]
                need(type(rows) is list, "original complete progress row list")
                previous = self._seen_rows[field]
                for ordinal, row in enumerate(rows):
                    raw = self._progress.base.encode(row)
                    current = self._progress.base.identity(raw)
                    if previous.get(ordinal) == current:
                        continue
                    self._progress.observe("complete-original-suite-row", "OBSERVED",
                        original_field=field, ordinal=ordinal, complete_original_row=row,
                        complete_original_row_identity=current,
                        complete_original_progress_identity=whole_identity,
                        previously_observed_row_identity=previous.get(ordinal))
                    previous[ordinal] = current
            if type(report.get("status")) is str and report["status"].startswith("FAIL"):
                self._progress.observe("complete-original-failing-progress", "OBSERVED",
                    complete_original_report=report,
                    complete_original_report_identity=whole_identity)
        except BaseException as error:
            self._progress.errors.append(("complete-original-progress-observation", error))
        return returned

def retain_child_progress(base, progress, directory, child_out, name, backend):
    """Retain existing original bytes before qualification; absence grants nothing."""
    result = dict(schema="heptatorch.public11.partial-child-evidence.v1",
        name=name, backend=backend, complete_files=[], complete_retention_errors=[],
        partial_progress_grants_qualification=False)
    errors = []
    paths = [("intent", directory / "intent.json"),
             ("original-runner", directory / "runner.json"),
             ("original-stdout", directory / "runner.stdout"),
             ("original-stderr", directory / "runner.stderr"),
             ("original-suite-progress", child_out / ("native-adapter/suite-progress.json"
                if backend == "native" else "suite-progress.json")),
             ("complete-child-report", child_out / "child-report.json"),
             ("complete-suite-report", child_out / "suite-report.json")]
    for role, path in paths:
        row = dict(role=role, path=str(path), status="ENTERED")
        result["complete_files"].append(row)
        progress.observe("partial-child-readback", "ENTERED", child=name, role=role,
                         original_path=str(path))
        try:
            if not os.path.lexists(path):
                row["status"] = "MISSING"
                progress.observe("partial-child-readback", "MISSING", child=name, role=role,
                                 original_path=str(path))
                continue
            raw, fact = base.whole(path)
            row["complete_original_fact"] = fact
            row["status"] = "WHOLE_ORIGINAL_FILE_READ"
            emit_complete_json("combined11-partial-" + name + "-" + role, raw)
            row["status"] = "WHOLE_ORIGINAL_FILE_RETAINED"
            progress.observe("partial-child-readback", "RETURNED", child=name, role=role,
                             complete_original_fact=fact)
        except BaseException as error:
            row["status"] = "FAIL_ORIGINAL_FILE_RETENTION"
            row["complete_failure"] = complete_error(error)
            result["complete_retention_errors"].append(dict(role=role,
                original_path=str(path), complete_failure=complete_error(error)))
            errors.append((role, error))
            progress.observe("partial-child-readback", "RAISED", child=name, role=role,
                             complete_original_exception=complete_error(error))
    return result, errors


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
    need(type(value) is dict and value["schema"]=="heptatorch.public-interfaces.combined-actual-suite.v1"
         and value["status"]=="PASS_ACTUAL_COMBINED_PUBLIC_INTERFACES_ONLY"
         and value["backend"]==("native" if native else "torch")
         and value["Tensor_methods_simulated"] is False
         and value["full_PyTorch_qualification"] is False and value["error"] is None,
         "actual finite suite and unchanged scope")
    rows=value["paired_cases"]
    need(len(rows)==76 and [r["name"] for r in rows]==[r["name"] for r in plan["paired_cases"]]
         and all(r["status"]=="PASS" and set(r)=={"name","status","observed"} for r in rows),
         "all ordered complete paired observations")
    controls=value["native_only_controls"]
    if native:
        need(len(controls)==2 and [r["name"] for r in controls]==plan["native_only_controls"]
             and all(r["status"]=="PASS" for r in controls),
             "two actual native closed-handle controls")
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
    report=dict(schema="heptatorch.public-interfaces.actual-source-preflight.v1",status="ENTERED",
        fixture=pin,public_source_fixture=I["public_source_fixture"],compiled=[],
        actual_CPython=True,actual_Torch=False,actual_native=False,actual_HIA_compiler=False,
        source_only_qualification_transferred=False,
        controlled_process_fixtures=32,actual_supervised_smoke_processes=0)
    try:
        verify_component(root,I)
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
        report["complete_original_inputs_after"]=env["inputs"].finish()
        report["status"]="PASS_COMPLETE_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY"
    except BaseException as error:
        report["status"]="FAIL_COMPLETE_SOURCE_PREFLIGHT"
        report["error"]=complete_error(error)
        raise
    finally:
        base.write(out/"source-report.json",report)
        emit_complete_json("combined11-source-report",base.encode(report))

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
    report=dict(schema="heptatorch.public-interfaces.actual-child.v1",status="ENTERED",
        fixture=pin,backend=args.backend,side=None if reference else args.side,
        candidate=I["candidate"],component=I["component"],suite=I["programs"]["suite"],plan=I["plan"],
        public_source_fixture=I["public_source_fixture"],common_build_fixture=I["common_build_fixture"],
        source_only_qualification_transferred=False,numerical_qualification_granted_by_admission=False,
        complete_driver_identity=identity(script.read_bytes()),actual_CPython=True,
        actual_Torch=False,actual_native=False,Tensor_methods_simulated=False,
        candidate_installation_admitted=False,canonical_installation_modified=False,
        full_PyTorch_qualification=False,private_boundary=BOUNDARY if reference else None,
        boundary_begin_returned=False,boundary_finish_returned=False,
        suite_entered=False,suite_returned=False,complete_retention_errors=[])
    primary=state=runtime=api=returned=registered=observer_inputs=progress=None
    try:
        progress=ProgressRecorder(base,out/"driver-progress",name,
            dict(fixture=pin,backend=args.backend,side=report["side"],candidate=I["candidate"],
                 suite=I["programs"]["suite"],plan=I["plan"]))
        progress.observe("child-original-source-load","ENTERED")
        plan=decode(env["inputs"].read(root/I["plan"]["path"],I["plan"]))
        suite=adapter.module(env,root/I["programs"]["suite"]["path"],"interfaces_actual_suite")
        progress.observe("child-original-source-load","RETURNED")
        if reference:
            state=progress.call("original-private-begin",lambda: helper.begin(env,out,script))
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
            returned=progress.call("original-suite",
                lambda: suite.run_suite(ObservedSuiteAPI(api,progress),plan))
        else:
            registered={}
            tensors,registered,copied,copy_fact=progress.call("original-candidate-package-load",
                lambda: load_candidate(base,env,root,I,
                    args.candidate_manifest.absolute(),args.candidate_sha256,registered))
            report["complete_candidate_copy"]=dict(fact=copy_fact,value=copied)
            public_binding={}
            report["complete_public_binding"]=public_binding
            binder=module(root,I["programs"]["bind_public_package"],"interfaces_real_public_initializer_binder")
            package=progress.call("complete-real-public-package-initializer",
                lambda: execute_public_package(base,root,I,tensors,registered,binder,public_binding))
            need(package.Tensor is tensors.Tensor and package.Runtime is tensors.Runtime
                 and package.mean is tensors.mean,
                 "both actual public mean entries and all11 interfaces share the real imported package")
            installed=copied["candidate_profile"]
            observer,observer_inputs=initialize_observer(root,I)
            native_adapter=adapter.module(env,root/I["programs"]["native_adapter"]["path"],
                "interfaces_actual_native_adapter")
            report["native_Runtime_constructor_entered"]=True
            report["actual_native"]=None
            runtime=progress.call("original-native-Runtime-constructor",
                lambda: tensors.Runtime(Path(installed["build"]),
                    dtype_runtime=Path(installed["dtype_runtime_directories"][0 if args.side=="a" else 1]),
                    repository=Path(installed["native_repository"]),side=args.side,
                    journal=out/"original-runtime"))
            report["actual_native"]=True
            report["actual_native_image"]=copy.deepcopy(runtime._spec["native"])
            report["complete_actual_binding"]=actual_candidate_binding(base,I,copied,runtime)
            progress.observe("original-native-context","ENTERED")
            with runtime:
                api=native_adapter.NativeAPI(base,out/"native-adapter",runtime,observer)
                report["suite_entered"]=True
                returned=progress.call("original-suite",
                    lambda: suite.run_suite(ObservedSuiteAPI(api,progress),plan))
            progress.observe("original-native-context","RETURNED")
        report["suite_returned"]=True
        validate_suite(returned,plan,not reference)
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
                if progress is None:
                    action()
                else:
                    progress.call("child-retention-"+stage,action)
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
                report["complete_removed_candidate_modules"]=remove_candidate_modules(registered)
                report["isolated_candidate_modules_removed"]=True
            retain("isolated-module-cleanup",remove_isolated_modules)
        def finish_inputs():
            report["complete_original_inputs_after"]=env["inputs"].finish()
        retain("all-original-and-copied-inputs",finish_inputs)
        report["primary_present"]=primary is not None
        report["original_status_before_progress_retention"]=(
            "FAIL_COMPLETE_CHILD_RETENTION" if errors and primary is None else report["status"])
        if progress is not None:
            progress.observe("child-final-report-write","ENTERED")
            report["complete_progress_records"]=progress.records
            for stage,error in progress.errors:
                errors.append(("progress-"+stage,error))
                if primary is not None:
                    primary.add_note("Public11 progress retention also failed: "+repr(error))
        report["complete_retention_errors"]=[dict(stage=stage,exception=complete_error(error))
                                            for stage,error in errors]
        if errors and primary is None:
            report["status"]="FAIL_COMPLETE_CHILD_RETENTION"
        try:
            base.write(out/"child-report.json",report)
        except BaseException as error:
            if primary is not None:
                primary.add_note("complete child report retention also failed: "+repr(error))
            elif errors:
                errors[0][1].add_note("complete child report retention also failed: "+repr(error))
            else:
                raise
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
    report=dict(schema="heptatorch.public-interfaces.actual-collection.v1",status="ENTERED",
        fixture=pin,candidate=I["candidate"],component=I["component"],
        public_source_fixture=I["public_source_fixture"],common_build_fixture=I["common_build_fixture"],
        source_only_qualification_transferred=False,numerical_qualification_granted_by_admission=False,
        complete_driver_identity=identity(script.read_bytes()),complete_processes=[],
        complete_comparisons=[],actual_CPython=True,actual_Torch_in_collector=False,
        Tensor_methods_simulated=False,canonical_installation_modified=False,
        candidate_installation_admitted=False,full_PyTorch_qualification=False,
        original_supervisor=ROLES["process"],per_child_timeout_seconds=600)
    failures=[]
    primary=progress=None
    try:
        progress=ProgressRecorder(base,out/"driver-progress","collector",
            dict(fixture=pin,candidate=I["candidate"],suite=I["programs"]["suite"],plan=I["plan"]))
        progress.observe("collector-original-source-preflight-read","ENTERED")
        path=args.source_report.absolute()
        need(path.resolve(strict=True)==path and path==out.parent/"source-preflight"/"source-report.json",
             "same-execution source preflight record")
        raw,fact=base.whole(path)
        source_report=decode(raw)
        need(source_report["schema"]=="heptatorch.public-interfaces.actual-source-preflight.v1"
             and source_report["status"]=="PASS_COMPLETE_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY"
             and source_report["fixture"]==pin and source_report["actual_CPython"] is True
             and source_report["actual_Torch"] is False and source_report["actual_native"] is False
             and source_report["actual_supervised_smoke_processes"]==1
             and source_report["controlled_process_fixtures"]==32,
             "actual current source and original process caller preflight")
        adapter.recorded_inputs(env,source_report["complete_original_inputs_after"])
        env["inputs"].bind(path,fact["identity"])
        report["complete_source_preflight"]=dict(fact=fact,value=source_report)
        progress.observe("collector-original-source-preflight-read","RETURNED")
        copied,copy_fact=progress.call("original-package-stage",
            lambda: stage_candidate(base,env,root,I,args,out))
        report["complete_candidate_copy"]=dict(fact=copy_fact,value=copied)
        binding=dict(source={k:copied["candidate_profile"]["source"][k] for k in ("bytes","sha256")},
                     native=copied["candidate_profile"]["native"])
        report["expected_candidate_binding"]=copy.deepcopy(binding)
        plan=decode(env["inputs"].read(root/I["plan"]["path"],I["plan"]))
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
                process_primary=None
                partial_errors=[]
                try:
                    adapter.process_intent(env,directory,argv,600)
                    receipt=progress.call("original-supervisor",
                        lambda: supervisor.execute(argv,directory,600,cwd=root),
                        details=dict(child=name,argv=argv,timeout_seconds=600))
                    row["complete_original_supervisor"]=receipt
                except BaseException as error:
                    process_primary=error
                    raise
                finally:
                    try:
                        partial,partial_errors=retain_child_progress(base,progress,directory,
                            child_out,name,backend)
                        row["complete_existing_child_evidence"]=partial
                        if process_primary is not None:
                            for role,error in partial_errors:
                                process_primary.add_note("partial "+role+" retention also failed: "+repr(error))
                    except BaseException as error:
                        partial_errors.append(("partial-child-reader",error))
                        row["complete_partial_retention_failure"]=complete_error(error)
                        if process_primary is not None:
                            process_primary.add_note("partial child evidence also failed: "+repr(error))
                progress.observe("complete-original-child-validation","ENTERED",child=name)
                if (child_out/"child-report.json").is_file():
                    child_raw,child_fact=base.whole(child_out/"child-report.json")
                    child_value=decode(child_raw)
                    row["complete_child_report"]=dict(fact=child_fact,value=child_value)
                    emit_complete_json("combined11-"+name+"-complete-child-report",child_raw)
                row["complete_streams"]=progress.call("original-process-readback",
                    lambda: verify_process(base,adapter,env,directory,receipt,argv,root),
                    details=dict(child=name))
                need("complete_child_report" in row,"complete child return retained")
                value=row["complete_child_report"]["value"]
                need(value["schema"]=="heptatorch.public-interfaces.actual-child.v1"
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
                     and value["full_PyTorch_qualification"] is False
                     and value["public_source_fixture"]==I["public_source_fixture"]
                     and value["common_build_fixture"]==I["common_build_fixture"]
                     and value["source_only_qualification_transferred"] is False
                     and value["numerical_qualification_granted_by_admission"] is False,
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
                         and value["complete_candidate_copy"]==dict(fact=copy_fact,value=copied)
                         and value["actual_native_image"]==binding["native"],
                         "actual separate original Runtime and complete unchanged isolated package")
                    actual=value["complete_actual_binding"]
                    need(actual["source"]==binding["source"] and actual["native"]==binding["native"]
                         and actual["cold_side"]==side and actual["actual_Runtime_constructor_returned"] is True
                         and actual["public_source_fixture"]==I["public_source_fixture"]
                         and actual["build_fixture"]==I["common_build_fixture"]
                         and actual["source_construction"]==I["source_construction"]
                         and actual["union_source_inputs"]==I["union_source_inputs"]
                         and actual["public_runtime_component"]==I["runtime_loading_component"]
                         and actual["source_only_qualification_transferred"] is False
                         and actual["numerical_qualification_granted_by_admission"] is False,
                         "actual constructor admission matches this canonical union source and fresh build")
                    public_binding=value["complete_public_binding"]
                    need(public_binding["status"]=="PASS_COMPLETE_PUBLIC_PACKAGE_INITIALIZER"
                         and public_binding["complete_initializer_executed"] is True
                         and public_binding["Runtime_load_replaced"] is False
                         and public_binding["manual_export_alias_assigned"] is False
                         and public_binding["caller_cleanup_namespace_extended"] is True
                         and public_binding["errors"]==[] and public_binding["namespace_cleanup_errors"]==[]
                         and public_binding["complete_initializer"]["identity"]==
                             {k:I["programs"]["initializer"][k] for k in ("bytes","sha256","blob_sha")}
                         and set(value["complete_removed_candidate_modules"])==
                             set(public_binding["complete_import_namespace_names"])
                         and public_binding["original_absolute_imports_executed"] is True
                         and public_binding["sys_path_restored"] is True,
                         "complete real initializer execution and every original imported module removed")
                    readback=value["complete_original_native_readback"]
                    need(readback["status"]=="PASS_COMPLETE_ORIGINAL_RUNTIME_AND_OWNER_READBACK"
                         and readback["actual_original_runtime_terminal_checked"] is True
                         and readback["original_Runtime_overridden"] is False
                         and readback["original_Session_overridden"] is False
                         and len(readback["complete_empty_Owner_checks"])==3,
                         "all original native terminal and empty Owner predicates")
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
                    terminal_proof=terminal["complete_original_build_readback"]
                    need(terminal["source"]==binding["source"] and terminal["native"]==binding["native"]
                         and identity(base.encode(terminal_proof))==actual["complete_admission_identity"]
                         and terminal_proof["fixture"]==I["public_source_fixture"]
                         and terminal_proof["build_fixture"]==I["common_build_fixture"]
                         and terminal_proof["public_runtime_component"]==I["runtime_loading_component"]
                         and terminal_proof["mean_application_qualified"] is False
                         and terminal_proof["actual_native_application"] is False,
                         "whole final native terminal retains exactly the independently bound admission")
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
                if partial_errors:
                    raise partial_errors[0][1]
                row["status"]="PASS_COMPLETE_ACTUAL_CHILD_AND_ORIGINAL_READBACK"
                progress.observe("complete-original-child-validation","RETURNED",child=name)
            except BaseException as error:
                row["status"]="FAIL_COMPLETE_ACTUAL_CHILD_OR_READBACK"
                row["complete_failure"]=complete_error(error)
                failures.append(error)
                progress.observe("complete-original-child-validation","RAISED",child=name,
                                 complete_original_exception=complete_error(error))
        if failures:
            raise failures[0]
        need(len(report["complete_processes"])==3 and all(r["status"]==
             "PASS_COMPLETE_ACTUAL_CHILD_AND_ORIGINAL_READBACK" for r in report["complete_processes"]),
             "all three real supervised processes")
        progress.observe("original152-complete-comparisons","ENTERED")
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
        need(len(report["complete_comparisons"])==152,"all76 comparisons for each real cold image")
        report["actual_Torch_reference_processes"]=1
        report["actual_native_Runtime_processes"]=2
        report["native_only_controls_passed"]=4
        report["complete_original_empty_Owner_proofs"]=6
        report["actual_native_image"]=a["actual_native_image"]
        report["actual_native_source"]=a["complete_actual_binding"]["source"]
        report["complete_actual_binding"]=dict(
            source=a["complete_actual_binding"]["source"],native=a["actual_native_image"],
            public_source_fixture=I["public_source_fixture"],common_build_fixture=I["common_build_fixture"],
            cold=[a["complete_actual_binding"],b["complete_actual_binding"]])
        need(report["actual_native_source"]==b["complete_actual_binding"]["source"]==binding["source"],
             "both actual returned Runtime admissions have the current complete union source")
        report["status"]="PASS_ISOLATED_COMBINED11_NATIVE_AND_FIXED_TORCH_76X2"
        progress.observe("original152-complete-comparisons","RETURNED")
    except BaseException as error:
        primary=error
        report["status"]="FAIL_ISOLATED_COMBINED11_ACTUAL_QUALIFICATION"
        report["complete_primary"]=complete_error(error)
        raise
    finally:
        retention=[]
        def keep(stage,action):
            try:
                if progress is None:
                    action()
                else:
                    progress.call("collector-retention-"+stage,action)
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
                         "whole canonical public qualifier verifier and profile unchanged after all children")
                report["complete_package_before_and_after_rechecked"]=True
            keep("complete-package-copy",recheck_copy)
        report["original_status_before_progress_retention"]=(
            "FAIL_COMPLETE_COLLECTION_RETENTION" if retention and primary is None else report["status"])
        if progress is not None:
            progress.observe("collector-final-report-write-and-transport","ENTERED")
            report["complete_progress_records"]=progress.records
            for stage,error in progress.errors:
                retention.append(dict(stage="progress-"+stage,exception=complete_error(error)))
                if primary is not None:
                    primary.add_note("Public11 collector progress also failed: "+repr(error))
        report["complete_retention_errors"]=retention
        report["primary_present"]=primary is not None
        if retention and primary is None:
            report["status"]="FAIL_COMPLETE_COLLECTION_RETENTION"
        try:
            raw=base.encode(report)
            base.write_bytes(out/"collection-report.json",raw)
            emit_complete_json("combined11-complete-collection-report",raw)
        except BaseException as error:
            if primary is not None:
                primary.add_note("complete collection report retention also failed: "+repr(error))
            else:
                if retention:
                    error.add_note("prior complete retention failures: "+repr(retention))
                raise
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
