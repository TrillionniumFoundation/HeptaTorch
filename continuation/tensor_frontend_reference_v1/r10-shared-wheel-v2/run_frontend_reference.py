#!/usr/bin/env python3
"""Two frontend SOURCE suites in supervised fixed-wheel children with explicit cache boundary v2."""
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

COMMON_PINS=json.loads(r'''[{"path":"compatibility/pytorch-oracle-lock.json","blob_sha":"e6518f36fb7065145d6b2746e458b9d389b662ca","bytes":5018,"sha256":"ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944"},{"path":"compatibility/upstream-lock.json","blob_sha":"8f4933f0e641d12eaaaefdfc72a2412d80296176","bytes":2743,"sha256":"d204c5a8268a0d0f0a1dd162b5e0ab184beee83310bcad643b084deb691f3f49"},{"path":"compatibility/pytorch-reference-requirements.txt","blob_sha":"ca2a75b08583618df47b76febea18e00bf104e80","bytes":447,"sha256":"cd49cdce73d64b096d08b346f171d13c29fd1c40b40e3845383b05c9ac4a0b89"},{"path":"tools/strict_private_reference_v1/prepare.py","blob_sha":"7211fd2089361fd06c0f7219d7946a6b0c6a5b80","bytes":8270,"sha256":"e70dc60dd3d210965db2f912f9a9fe653a844bc41ac28ab629acf94b354a292d"},{"path":"tools/strict_private_reference_v1/dependencies.py","blob_sha":"bb8705bb5b5fbe9c23c1da3e4653eae582a41eb7","bytes":8480,"sha256":"e30f36a815b25bf96c54fee4b5cde19fc9151aa129c2b2c47388433471ba1e6c"},{"path":"tests/layout_extensions_v1/oracle.py","blob_sha":"f33e405739e7a40108c44bb6b5d64d151bd6aede","bytes":4610,"sha256":"d6bc53798ee258018e752466a9567ae44aa804bcd38b1e0e5cec805c6a02c566"},{"path":"tests/rankn_float_copysign_v1/reference_environment.py","blob_sha":"3097ffe23e71e1dfc30e296f75d1fb546d8c9186","bytes":7644,"sha256":"04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1"},{"path":"tools/private_reference_single_link_v1/prepare.py","blob_sha":"36fa1289367fbb9a709c498f34883678dfa0d9e8","bytes":13176,"sha256":"a745b82fbf4fae23689c160fbfe035b7f12c178932303fc9fcfb6961c4ae5599"},{"path":"tests/private_reference_single_link_v1/source_controls.py","blob_sha":"7000ff67a91ac5474f35dd321ba9d4e315f4a59d","bytes":9778,"sha256":"d9d4c17f6f321f266cc1110bc65b1b21d62af06d7f5eaf9c56c3703ba6b9fde9"},{"path":"tests/main3908_cumsum_autograd_f32_v1/forward224/common.py","blob_sha":"436d7e91f68eba887a4d08d98d54336997254819","bytes":9931,"sha256":"369c4d1b6572d980123e26a0ce728c8de08d1b523f7aaddf93a3feda6791fc7d"},{"path":"tests/current_runtime_process.py","blob_sha":"d4341ebeaea9423433f92b1ea19807445a843724","bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"},{"path":"compatibility/pytorch-official-wheel-members.json","blob_sha":"6f9073c409a3d7abcbe2475635a7c4f4254ef1f9","bytes":2227036,"sha256":"0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"},{"path":"tests/rankn_expand_v1/reference.py","blob_sha":"8cc31bd773615cd486794d19902ee39ada6c2d25","bytes":19646,"sha256":"37946d1ecd281a439c4e7cba8a5ad14beb0af687fb708b9416851ca28417dccd"},{"path":"tests/public_tensor_f64_sub_v1/common.py","blob_sha":"a2f580ce7d3aa6c8fa4739ecbbf331f3bea39a37","bytes":23631,"sha256":"08a94a676705323e0ccd901251064f92a14a384c6f02db520dc36322ec7fc69b"},{"path":"tests/public_tensor_training_main3908_v1/common.py","blob_sha":"e0977580621dbc7eea905ad0e0aabde87f81ce84","bytes":5097,"sha256":"ccb6250952a74529adfa2b7683ccbd32d40509f4b017a2d14f36a5969f800ba0"},{"path":"tests/main3908_cumsum_autograd_f32_v1/public/private_reference.py","blob_sha":"ff5f4eb33a672b33b258a35b85bdfbe6e60b8b66","bytes":6860,"sha256":"de03220a969f9799c41465351dc82be5ef52253813f64266a8546a6b876d2f62"},{"path":"tests/pinned_reference_custody.py","blob_sha":"bd8f02a22ebee134580e87781352fe9f00a06598","bytes":52536,"sha256":"fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"},{"path":"tests/pytorch_oracle.py","blob_sha":"14c26ef34b885b0e1ab3c7059effe0c6db1ca2b8","bytes":61783,"sha256":"ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae"}]''')
ROLES=json.loads(r'''{"common":{"path":"tests/public_tensor_f64_sub_v1/common.py","blob_sha":"a2f580ce7d3aa6c8fa4739ecbbf331f3bea39a37","bytes":23631,"sha256":"08a94a676705323e0ccd901251064f92a14a384c6f02db520dc36322ec7fc69b"},"physical_common":{"path":"tests/public_tensor_training_main3908_v1/common.py","blob_sha":"e0977580621dbc7eea905ad0e0aabde87f81ce84","bytes":5097,"sha256":"ccb6250952a74529adfa2b7683ccbd32d40509f4b017a2d14f36a5969f800ba0"},"private_helper":{"path":"tests/main3908_cumsum_autograd_f32_v1/public/private_reference.py","blob_sha":"ff5f4eb33a672b33b258a35b85bdfbe6e60b8b66","bytes":6860,"sha256":"de03220a969f9799c41465351dc82be5ef52253813f64266a8546a6b876d2f62"},"custody":{"path":"tests/pinned_reference_custody.py","blob_sha":"bd8f02a22ebee134580e87781352fe9f00a06598","bytes":52536,"sha256":"fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"},"oracle":{"path":"tests/pytorch_oracle.py","blob_sha":"14c26ef34b885b0e1ab3c7059effe0c6db1ca2b8","bytes":61783,"sha256":"ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae"},"process":{"path":"tests/current_runtime_process.py","blob_sha":"d4341ebeaea9423433f92b1ea19807445a843724","bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"}}''')
PREFIX="continuation/tensor_frontend_reference_v1/r10-shared-wheel-v2/"
MANIFEST_PATH=PREFIX+"complete-inputs.json"
BOUNDARY=json.loads(r'''{"helper":{"path":"continuation/tensor_frontend_reference_v1/private-boundary-v2/private_reference.py","blob_sha":"ac99df1bb9ec4708e7d37c1a23522abe8d57d88f","bytes":8844,"sha256":"1a698ed2d1e679c7c7b9557946b67e044376c4f9fd4c9a6838ee5b6fa4fcae73"},"component":{"path":"continuation/tensor_frontend_reference_v1/private-boundary-v2/complete-boundary-component.json","blob_sha":"3d930feed3b7588eb074b4df7b792aa737db3114","bytes":23284,"sha256":"94657714bfe1e976f083b4db6a7a65dcfd9a55659586fcf518de2b53af8aaa31"},"controls":{"path":"continuation/tensor_frontend_reference_v1/private-boundary-v2/run_source_controls.py","blob_sha":"e40f37dc13babc248e9f08fedfcbfef3ba9ef68f","bytes":23118,"sha256":"f5d4deb483b195f74ae4043af3bd84ead73741ef663cd65b30b276f1ca15f33d"}}''')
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


def difference(before,after,path=()):
    rows=[]
    if type(before) is dict and type(after) is dict:
        for key in sorted(set(before)|set(after)):
            a,b=key in before,key in after
            if a and b:
                rows.extend(difference(before[key],after[key],path+(key,)))
            else:
                row=dict(path=list(path+(key,)),before_present=a,after_present=b)
                if a:row["before"]=before[key]
                if b:row["after"]=after[key]
                rows.append(row)
    elif type(before) is list and type(after) is list and len(before)==len(after):
        for i,(a,b) in enumerate(zip(before,after)):
            rows.extend(difference(a,b,path+(i,)))
    elif type(before) is not type(after) or before!=after:
        rows.append(dict(path=list(path),before_present=True,after_present=True,before=before,after=after))
    return rows


def add_identity_comparison(records,updates):
    result=dict(complete_original_records=copy.deepcopy(records))
    if "initial" in records:
        expected=dict(records["initial"],environment=dict(records["initial"]["environment"],**updates))
        result["expected_process_from_explicit_v2_predicate"]=expected
        if "actual" in records:
            result["expected_to_actual_differences"]=difference(expected,records["actual"])
            result["actual_equals_expected"]=records["actual"]==expected
    if "actual" in records and "receipt_process" in records:
        result["receipt_to_actual_differences"]=difference(records["receipt_process"],records["actual"])
        result["receipt_equals_actual"]=records["receipt_process"]==records["actual"]
    result["both_complete_process_comparisons_available"]=all(k in result for k in
        ("actual_equals_expected","receipt_equals_actual"))
    return result


def fresh(path):
    path=path.absolute()
    need(path.resolve()==path and not path.exists(),"fresh canonical output")
    path.mkdir(parents=True)
    return path



def validate_pin(pin):
    need(type(pin) is dict and set(pin)=={"path","bytes","sha256","blob_sha"},"exact complete input pin")
    part=PurePosixPath(pin["path"])
    need(type(pin["path"]) is str and pin["path"] and str(part)==pin["path"]
        and not part.is_absolute() and ".." not in part.parts and "\\" not in pin["path"],
        "relative exact input path")
    need(type(pin["bytes"]) is int and 0<pin["bytes"]<=8*1024*1024,"complete source size")
    for name,width in (("sha256",64),("blob_sha",40)):
        value=pin[name]
        need(type(value) is str and len(value)==width
            and all(c in "0123456789abcdef" for c in value),"complete "+name)

def load_manifest(root,args):
    pin=dict(path=MANIFEST_PATH,bytes=args.manifest_bytes,sha256=args.manifest_sha256,
             blob_sha=args.manifest_blob_sha)
    validate_pin(pin)
    path,raw=fixed(root,pin)
    def pairs(rows):
        result={}
        for key,value in rows:
            need(key not in result,"duplicate manifest field")
            result[key]=value
        return result
    value=json.loads(raw,object_pairs_hook=pairs,
        parse_constant=lambda word:(_ for _ in ()).throw(ValueError(word)))
    need(value["schema"]=="heptatorch.tensor-frontends.actual-fixed-wheel-inputs.v2"
        and value["common_sources"]==COMMON_PINS and value["original_roles"]==ROLES
        and value["private_boundary"]==BOUNDARY,
        "whole original fixed-wheel/common/process identity inputs")
    files=value["files"]
    need(type(files) is list and len(files)==value["source_files"]==48
        and len({p["path"] for p in files})==48,"complete48 unique source inputs")
    for item in files:
        validate_pin(item)
    registry={p["path"]:p for p in files}
    need(all(registry[p["path"]]==p for p in COMMON_PINS),"all18 original preparation/custody sources")
    need(set(BOUNDARY)=={"helper","component","controls"},"complete v2 boundary roles")
    for item in BOUNDARY.values():
        validate_pin(item)
        need(registry[item["path"]]==item,"whole explicit cache boundary manifest join")
    need([s["name"] for s in value["suites"]]==["transpose","metadata"],"exact two fixed frontend suites")
    for suite in value["suites"]:
        need(set(suite)=={"name","candidate","component","plan","controls","report_file"},
             "complete suite input roles")
        for role in ("candidate","component","plan","controls"):
            validate_pin(suite[role])
            need(registry[suite[role]["path"]]==suite[role],"suite file complete manifest join")
        need(suite["report_file"]==suite["name"]+"-report.json","one exact saved suite return")
    script=Path(__file__).resolve(strict=True)
    need(value["runner"]["path"]==PREFIX+"run_frontend_reference.py"
        and registry[value["runner"]["path"]]==value["runner"]
        and script==root/value["runner"]["path"],"actual complete collector/child source")
    need(identity(script.read_bytes())=={k:value["runner"][k] for k in ("blob_sha","bytes","sha256")},
         "entire actual runner identity")
    need(value["original_reference_process_budget_seconds"]==600
        and value["actual_native"] is False and value["production_admission_granted"] is False,
        "source-only scope and original600-second private process budget")
    for item in files:
        fixed(root,item)
    return pin,value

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


def validate_suite_return(name,value):
    need(type(value) is dict,"one complete suite return")
    if name=="transpose":
        need(value["schema"]=="heptatorch.tensor.transpose-aliases.actual-frontend-reference-controls.v1"
            and value["status"]=="PASS_ACTUAL_WHOLE_FRONTEND_AND_FIXED_TORCH_REFERENCE_ONLY",
            "whole successful fixed47 source/reference return")
        need(value["actual_CPython"] is True and value["actual_Torch"] is True
            and all(value[k] is False for k in ("actual_native","actual_HIA",
                "Runtime_constructor_executed","original_Owner_executed",
                "numeric_qualification","production_admission_granted")),
            "whole candidate source and explicit real Torch adapter; no HIA claim")
        need(value["case_count"]==len(value["complete_cases"])==47
            and value["successful_reference_parities"]==24 and value["expected_refusals"]==23
            and value["complete_backward_comparisons"]==22 and value["complete_mutation_comparisons"]==1
            and value["actual_reference_adapter_permute_calls"]==24 and value["failed_cases"]==0,
            "complete47 forward/refusal/gradient/alias population")
        need(len(value["complete_closed_handle_controls"])==8
            and all(r["passed"] is True for r in value["complete_closed_handle_controls"])
            and all(c["passed"] is True for r in value["complete_cases"] for c in r["checks"]),
            "all recorded original closed guards and complete case checks")
        need(value["complete_source_forward_inverse_and_AST_verified"] is True
            and value["whole_candidate_and_original_values_imported"] is True
            and value["primary_present"] is False and value["source_package_cleanup_conflicts"]==[],
            "complete source inverse, import and cleanup")
    else:
        need(name=="metadata" and value["schema"]=="heptatorch.tensor-metadata.actual-source-controls.v1"
            and value["status"]=="PASS_ACTUAL_TORCH_COMPLETE_SOURCE_AND_CONTROLLED_METADATA_TRANSPORT",
            "whole successful metadata source/reference return")
        need(value["actual_Torch_import"] is True
            and value["actual_Torch_version"]=="2.15.0+cpu"
            and value["actual_Torch_wheel_source_commit"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
            "metadata actual fixed wheel identity, distinct from source tag")
        need(all(value[k] is False for k in ("Runtime_constructor_executed",
            "original_native_Owner_executed","candidate_HIA_execution","numerical_kernel_comparison",
            "actual_native_qualification","full_PyTorch_rewrite_qualification")),
            "explicit controlled metadata transport is not HIA execution")
        need(all(value[k] is True for k in ("complete_candidate_module_executed",
            "complete_original_values_module_executed","original_Runtime_metadata_decoder_executed")),
            "whole candidate module and original metadata decoder ran")
        expected=dict(positive_layout_dtype_rows=114,positive_api_observations=798,
            malformed_api_refusals=119,postfailure_repeat_refusals=119,lifecycle_api_refusals=35,
            readonly_refusals=18,argument_refusals=8,total_api_observations=1097)
        need(value["observed_populations"]==expected
            and [len(value[k]) for k in ("positive","malformed","lifecycle","readonly","arguments")]
                ==[114,119,35,18,8],"complete1097 metadata observations")


def child(args):
    root=args.repository.absolute()
    need(root.resolve(strict=True)==root and Path.cwd().resolve()==root,"original child repository/cwd")
    manifest_pin,manifest=load_manifest(root,args)
    suites=[s for s in manifest["suites"] if s["name"]==args.suite]
    need(len(suites)==1,"one fixed child suite")
    suite=suites[0]
    out=fresh(args.output)
    base,adapter,env,helper=boundary_environment(root,manifest,manifest_pin,args.suite,True)
    script=Path(__file__).resolve(strict=True)
    helper_path=root/BOUNDARY["helper"]["path"]
    report=dict(schema="heptatorch.tensor-frontends.actual-private-child.v2",status="ENTERED",
        suite=args.suite,manifest=manifest_pin,source_roles=suite,
        complete_runner_identity=identity(script.read_bytes()),
        actual_CPython=True,actual_Torch_import_observed=False,actual_native=False,
        production_admission_granted=False,numeric_qualification=False,
        original_private_helper_modified=False,private_boundary=BOUNDARY,derived_private_boundary_version=2,
        boundary_v2_begin_entered=False,
        boundary_v2_begin_returned=False,boundary_v2_finish_entered=False,boundary_v2_finish_returned=False,
        source_suite_entered=False,source_suite_returned=False,complete_retention_errors=[])
    primary=state=returned=None
    suite_path=out/"controls"/suite["report_file"]
    try:
        report["boundary_v2_begin_entered"]=True
        state=helper.begin(env,out,script)
        report["boundary_v2_begin_returned"]=True
        report["actual_Torch_import_observed"]=True
        report["complete_boundary_v2_binding"]=copy.deepcopy(state["binding"])
        report["complete_original_provenance"]=copy.deepcopy(state["provenance"])
        candidate_raw=env["inputs"].read(root/suite["candidate"]["path"],suite["candidate"])
        component=base.decode(env["inputs"].read(root/suite["component"]["path"],suite["component"]))
        plan=base.decode(env["inputs"].read(root/suite["plan"]["path"],suite["plan"]))
        controls=adapter.module(env,root/suite["controls"]["path"],"frontend_controls_"+args.suite)
        controls_out=out/"controls"
        controls_out.mkdir()
        report["source_suite_entered"]=True
        returned=controls.run_controls(state["torch"],candidate_raw,component,plan,controls_out)
        report["source_suite_returned"]=True
        validate_suite_return(args.suite,returned)
        complete_raw,complete_fact=base.whole(suite_path)
        need(base.decode(complete_raw)==returned,"entire actual return equals whole saved suite JSON")
        report["complete_saved_suite_report"]=dict(fact=complete_fact,value=returned)
        report["boundary_v2_finish_entered"]=True
        helper.finish(state)
        report["boundary_v2_finish_returned"]=True
        report["complete_original_inputs_after"]=env["inputs"].finish()
        report["status"]="PASS_EXPLICIT_CACHE_BOUNDARY_V2_AND_COMPLETE_FRONTEND_SOURCE"
    except BaseException as error:
        primary=error
        report["status"]="FAIL_EXPLICIT_CACHE_BOUNDARY_V2_OR_FRONTEND_SOURCE"
        report["complete_primary"]=complete_error(error)
        frames=[]
        cursor=error.__traceback__
        while cursor is not None:
            frame=cursor.tb_frame
            if frame.f_code.co_name=="begin" and Path(frame.f_code.co_filename).absolute()==helper_path:
                local=frame.f_locals
                records={key:copy.deepcopy(local[key]) for key in ("initial","actual") if key in local}
                if type(local.get("receipt")) is dict:
                    report["complete_boundary_v2_begin_receipt_before_rejection"]=copy.deepcopy(local["receipt"])
                    if "actual_process" in local["receipt"]:
                        records["receipt_process"]=copy.deepcopy(local["receipt"]["actual_process"])
                frames.append(dict(filename=frame.f_code.co_filename,line=cursor.tb_lineno,
                    complete_records=records))
            cursor=cursor.tb_next
        report["complete_boundary_v2_begin_failure_frames"]=frames
        if len(frames)==1:
            report["complete_boundary_v2_process_identity_comparison"]=add_identity_comparison(
                frames[0]["complete_records"],dict(EXPECTED_UPDATES,TORCHINDUCTOR_CACHE_DIR=str(out/"torchinductor-cache")))
        report["actual_Torch_import_observed"]="torch" in sys.modules
        raise

    finally:
        errors=[]
        def retain(stage,action):
            try:
                action()
            except BaseException as error:
                errors.append((stage,error))
                if primary is not None:
                    primary.add_note("frontend child "+stage+" also failed: "+repr(error))
        if state is not None and not report["boundary_v2_finish_entered"]:
            def finish_original():
                report["boundary_v2_finish_entered"]=True
                helper.finish(state)
                report["boundary_v2_finish_returned"]=True
            retain("unchanged-original-private-finish",finish_original)
        def retain_suite():
            if suite_path.is_file():
                raw,fact=base.whole(suite_path)
                value=base.decode(raw)
                if returned is not None:
                    need(value==returned,"complete saved report retains entire returned object")
                report["complete_saved_suite_report"]=dict(fact=fact,value=value)
        retain("whole-suite-report",retain_suite)
        def retain_receipt():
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
        retain("whole-original-reference-receipt",retain_receipt)
        def recheck_inputs():
            report["complete_original_inputs_after"]=env["inputs"].finish()
        retain("all-original-physical-inputs",recheck_inputs)
        report["complete_retention_errors"]=[dict(stage=stage,exception=complete_error(error))
                                             for stage,error in errors]
        report["primary_present"]=primary is not None
        if errors and primary is None:
            report["status"]="FAIL_COMPLETE_CHILD_RETENTION"
        base.write(out/"child-report.json",report)
        if errors and primary is None:
            raise errors[0][1]
    print(json.dumps(dict(status=report["status"],suite=args.suite,
        actual_fixed_Torch=True,actual_native=False,production_admission_granted=False),sort_keys=True),flush=True)

def manifest_arguments(args):
    return ["--manifest-bytes",str(args.manifest_bytes),"--manifest-sha256",args.manifest_sha256,
            "--manifest-blob-sha",args.manifest_blob_sha]

def collect(args):
    root=args.repository.absolute()
    need(root.resolve(strict=True)==root and Path.cwd().resolve()==root,"canonical collector repository/cwd")
    manifest_pin,manifest=load_manifest(root,args)
    interpreter=args.python.absolute()
    need(interpreter.resolve(strict=True)==interpreter and interpreter.is_file()
        and not interpreter.is_symlink(),"actual original copied private interpreter")
    out=fresh(args.output)
    base,adapter,env,helper=boundary_environment(root,manifest,manifest_pin,"collector",False)
    supervisor=module(root,ROLES["process"],"frontend_original_process_supervisor")
    script=Path(__file__).resolve(strict=True)
    report=dict(schema="heptatorch.tensor-frontends.actual-fixed-wheel-collection.v2",
        status="ENTERED",manifest=manifest_pin,complete_sources=manifest["files"],
        complete_runner_identity=identity(script.read_bytes()),complete_suites=[],
        actual_CPython=True,actual_Torch_in_collector=False,actual_native=False,
        production_admission_granted=False,numeric_qualification=False,
        original_private_helper_modified=False,private_boundary=BOUNDARY,derived_private_boundary_version=2,
        original_supervisor=ROLES["process"],
        original_reference_process_budget_seconds=600)
    primary=None
    failures=[]
    try:
        controls_path=args.boundary_controls_report.absolute()
        need(controls_path.resolve(strict=True)==controls_path
            and controls_path==out.parent/"boundary-source-controls"/"report.json",
            "same-execution canonical boundary SOURCE controls report")
        controls_raw,controls_fact=base.whole(controls_path)
        source_controls=base.decode(controls_raw)
        need(source_controls["schema"]=="heptatorch.private-reference.explicit-cache.source-controls.v2"
            and source_controls["status"]=="PASS32_CONTROLLED_PROCESS_REAL_FILE_IO_SOURCE_ONLY"
            and source_controls["actual_CPython"] is True and source_controls["actual_Torch"] is False
            and source_controls["actual_native"] is False and source_controls["actual_process_started"] is False
            and source_controls["controlled_process_fixtures"] is True and source_controls["real_file_IO"] is True
            and source_controls["numeric_qualification"] is False
            and source_controls["whole_original_inverse"] is True and source_controls["whole_original_finish_unchanged"] is True
            and source_controls["candidate_helper_identity"]=={k:BOUNDARY["helper"][k] for k in ("bytes","sha256","blob_sha")}
            and source_controls["case_count"]==source_controls["successful_cases"]==32
            and source_controls["positive_cases"]==2 and source_controls["expected_refusals"]==30
            and source_controls["retention_errors"]==[],"whole32 actual controlled file-I/O SOURCE results")
        boundary_controls=adapter.module(env,root/BOUNDARY["controls"]["path"],"frontend_complete_boundary_source_controls")
        need([[r["phase"],r["name"]] for r in source_controls["cases"]]==boundary_controls.CASES
            and len(source_controls["case_files"])==32 and all(r["passed"] is True for r in source_controls["cases"]),
            "all exact boundary SOURCE populations and results")
        for control,pin in zip(source_controls["cases"],source_controls["case_files"],strict=True):
            path=Path(pin["path"])
            need(path==controls_path.parent/("%02d-%s"%(control["ordinal"],control["name"]))/"complete-case-result.json",
                 "canonical complete boundary case result")
            case_raw,case_fact=base.whole(path)
            need(identity(case_raw)=={k:pin[k] for k in ("bytes","sha256","blob_sha")}
                and base.decode(case_raw)==control,"entire rehashed boundary case raw result")
            env["inputs"].bind(path,case_fact["identity"])
        env["inputs"].bind(controls_path,controls_fact["identity"])
        report["complete_boundary_source_controls"]=dict(fact=controls_fact,value=source_controls)
        report["actual_controlled_CPython_SOURCE_cases"]=32
        for suite in manifest["suites"]:
            name=suite["name"]
            process_dir=out/"processes"/name
            process_dir.mkdir(parents=True,exist_ok=False)
            child_out=out/"children"/name
            argv=[str(interpreter),"-I","-B",str(script),"child",
                "--repository",str(root),"--suite",name,"--output",str(child_out),*manifest_arguments(args)]
            row=dict(suite=name,argv=argv,status="ENTERED",complete_original_supervisor=None)
            report["complete_suites"].append(row)
            try:
                adapter.process_intent(env,process_dir,argv,600)
                receipt=supervisor.execute(argv,process_dir,600,cwd=root)
                row["complete_original_supervisor"]=receipt
                saved=base.decode(base.whole(process_dir/"runner.json")[0])
                need(saved==receipt and receipt["argv"]==argv and receipt["timeout_seconds"]==600,
                     "whole original supervisor saved and returned receipt")
                row["complete_streams"]={}
                for channel in ("stdout","stderr"):
                    raw,fact=base.whole(process_dir/("runner."+channel))
                    need(fact["identity"]==dict(bytes=receipt[channel+"_bytes"],
                        sha256=receipt[channel+"_sha256"]),"whole original raw process stream")
                    row["complete_streams"][channel]=fact
                if (child_out/"child-report.json").is_file():
                    raw,fact=base.whole(child_out/"child-report.json")
                    value=base.decode(raw)
                    row["complete_child_report"]=dict(fact=fact,value=value)
                    emit_complete_json(name+"-complete-child-report",raw)
                need(receipt["started"] is True and receipt["stdout_EOF"] is True
                    and receipt["stderr_EOF"] is True and receipt["forced_cleanup"] is False
                    and not receipt.get("timed_out") and not receipt.get("execution_error")
                    and receipt["cleanup_errors"]==[] and receipt["running_descendants_after_cleanup"]==[]
                    and receipt["terminated_process_groups"]==[]
                    and receipt["termination_method"]=="exact-PID-starttime-and-pidfd-signals"
                    and receipt["exit_code"]==0,"unchanged original complete process terminal and exit zero")

                need("complete_child_report" in row,"complete actual child return exists")
                value=row["complete_child_report"]["value"]
                need(value["schema"]=="heptatorch.tensor-frontends.actual-private-child.v2"
                    and value["suite"]==name and value["source_roles"]==suite
                    and value["manifest"]==manifest_pin
                    and value["complete_runner_identity"]==report["complete_runner_identity"]
                    and value["status"]=="PASS_EXPLICIT_CACHE_BOUNDARY_V2_AND_COMPLETE_FRONTEND_SOURCE",
                    "whole source-bound child identity and successful suite")
                need(value["actual_CPython"] is True and value["actual_Torch_import_observed"] is True
                    and value["actual_native"] is False and value["numeric_qualification"] is False
                    and value["production_admission_granted"] is False
                    and value["original_private_helper_modified"] is False
                    and value["private_boundary"]==BOUNDARY
                    and type(value["derived_private_boundary_version"]) is int and value["derived_private_boundary_version"]==2
                    and value["primary_present"] is False and value["complete_retention_errors"]==[]
                    and all(value[k] is True for k in ("boundary_v2_begin_entered","boundary_v2_begin_returned",
                        "boundary_v2_finish_entered","boundary_v2_finish_returned","source_suite_entered",
                        "source_suite_returned","original_eleven_predicates_recomputed")),
                    "actual derived v2 begin, complete suite and unchanged original finish all passed")
                suite_raw,suite_fact=base.whole(child_out/"controls"/suite["report_file"])
                suite_value=base.decode(suite_raw)
                need(value["complete_saved_suite_report"]==dict(fact=suite_fact,value=suite_value),
                     "whole child return and complete independently reread suite file")
                validate_suite_return(name,suite_value)
                env["inputs"].bind(child_out/"controls"/suite["report_file"],suite_fact["identity"])
                original=helper.read(env,child_out,process_dir,receipt,argv,600)
                need(original["schema"]=="heptatorch.frontend.explicit-cache.complete-isolated-private-custody-readback.v2"
                    and original["status"]=="PASS"
                    and original["original_eleven_checks_unchanged"] is True
                    and original["explicit_isolated_boundary"] is True
                    and original["original_private_helper_unchanged"] is True
                    and type(original["derived_private_boundary_version"]) is int and original["derived_private_boundary_version"]==2
                    and original["explicit_environment_updates"]==dict(EXPECTED_UPDATES,TORCHINDUCTOR_CACHE_DIR=str(child_out/"torchinductor-cache"))
                    and original["torchinductor_cache_directory"]==value["complete_boundary_v2_binding"]["torchinductor_cache_directory"],
                    "complete independently derived v2 reader with original process and provenance guards")
                original_path=out/"complete-boundary-v2-readback"/(name+".json")
                original_fact=base.write(original_path,original)
                need(base.decode(base.whole(original_path)[0])==original,
                     "entire original reader return saved and reread")
                row["complete_boundary_v2_readback_file"]=original_fact
                row["complete_boundary_v2_readback_status"]=original["status"]
                adapter.recorded_inputs(env,value["complete_original_inputs_after"])
                row["status"]="PASS_EXPLICIT_CACHE_BOUNDARY_V2_AND_COMPLETE_FRONTEND_SUITE"
            except BaseException as error:
                row["status"]="FAIL_COMPLETE_FRONTEND_SUITE_OR_PRIVATE_CUSTODY"
                row["complete_primary"]=complete_error(error)
                failures.append(error)
        report["actual_reference_processes"]=sum(
            r.get("complete_original_supervisor",{}).get("started") is True
            for r in report["complete_suites"] if r.get("complete_original_supervisor") is not None)
        report["successful_complete_suites"]=sum(
            r["status"]=="PASS_EXPLICIT_CACHE_BOUNDARY_V2_AND_COMPLETE_FRONTEND_SUITE"
            for r in report["complete_suites"])
        if failures:
            for extra in failures[1:]:
                failures[0].add_note("another independent frontend suite also failed: "+repr(extra))
            raise failures[0]
        need(report["actual_reference_processes"]==report["successful_complete_suites"]==2,
             "both separately supervised actual fixed-wheel frontend suites")
        report["complete_original_inputs_after"]=env["inputs"].finish()
        need("torch" not in sys.modules,"Torch executes only in original supervised private children")
        report["status"]="PASS_TWO_COMPLETE_FRONTEND_SUITES_FIXED_TORCH_SOURCE_ONLY"
    except BaseException as error:
        primary=error
        report["status"]="FAIL_COMPLETE_FRONTEND_COLLECTION"
        report["complete_primary"]=complete_error(error)
        raise
    finally:
        report["primary_present"]=primary is not None
        try:
            base.write(out/"report.json",report)
            emit_complete_json("complete-collector-report",base.whole(out/"report.json")[0])
            files={}
            for path in sorted(out.rglob("*")):
                info=path.lstat()
                need(not path.is_symlink() and (stat.S_ISDIR(info.st_mode) or stat.S_ISREG(info.st_mode)),
                     "every complete output is a regular file or directory")
                if stat.S_ISREG(info.st_mode):
                    files[path.relative_to(out).as_posix()]=base.whole(path)[1]
            custody=dict(schema="heptatorch.tensor-frontends.complete-output-custody.v2",
                complete_files=files,files=len(files),
                bytes=sum(v["identity"]["bytes"] for v in files.values()),self_exclusions=["custody.json"])
            base.write(out/"custody.json",custody)
            for rel,before in files.items():
                need(base.whole(out/rel,before["identity"])[1]==before,
                     "all complete original output bytes and physical fields reread")
        except BaseException as error:
            if primary is not None:
                primary.add_note("complete frontend output custody also failed: "+repr(error))
            else:
                raise
    print(json.dumps(dict(status=report["status"],actual_reference_processes=2,
        complete_frontend_suites=2,actual_native=False,numeric_qualification=False,
        production_admission_granted=False),sort_keys=True),flush=True)

def main():
    need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
        and sys.flags.isolated and sys.flags.dont_write_bytecode
        and __debug__ and not sys.flags.optimize,"isolated unoptimized actual CPython3.12 -B")
    parser=argparse.ArgumentParser(allow_abbrev=False)
    commands=parser.add_subparsers(dest="command",required=True)
    for name in ("collect","child"):
        command=commands.add_parser(name,allow_abbrev=False)
        command.add_argument("--repository",type=Path,required=True)
        command.add_argument("--output",type=Path,required=True)
        command.add_argument("--manifest-bytes",type=int,required=True)
        command.add_argument("--manifest-sha256",required=True)
        command.add_argument("--manifest-blob-sha",required=True)
        if name=="collect":
            command.add_argument("--python",type=Path,required=True)
            command.add_argument("--boundary-controls-report",type=Path,required=True)
        else:
            command.add_argument("--suite",choices=("transpose","metadata"),required=True)
    args=parser.parse_args()
    if args.command=="collect":
        need(sys.flags.no_site and "torch" not in sys.modules,"source-only original collecting interpreter")
        collect(args)
        need("torch" not in sys.modules,"Torch remains in supervised private children")
    else:
        need(not sys.flags.no_site,"exact original reference -I -B child")
        child(args)

if __name__=="__main__":
    main()
