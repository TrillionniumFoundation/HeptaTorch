#!/usr/bin/env python3
"""Actual original/candidate fixed-wheel private begin; no native or numerical comparison."""
import argparse
import base64
import copy
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import types

PINS=json.loads(r'''[{"path":"compatibility/pytorch-oracle-lock.json","blob_sha":"e6518f36fb7065145d6b2746e458b9d389b662ca","bytes":5018,"sha256":"ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944"},{"path":"compatibility/upstream-lock.json","blob_sha":"8f4933f0e641d12eaaaefdfc72a2412d80296176","bytes":2743,"sha256":"d204c5a8268a0d0f0a1dd162b5e0ab184beee83310bcad643b084deb691f3f49"},{"path":"compatibility/pytorch-reference-requirements.txt","blob_sha":"ca2a75b08583618df47b76febea18e00bf104e80","bytes":447,"sha256":"cd49cdce73d64b096d08b346f171d13c29fd1c40b40e3845383b05c9ac4a0b89"},{"path":"tools/strict_private_reference_v1/prepare.py","blob_sha":"7211fd2089361fd06c0f7219d7946a6b0c6a5b80","bytes":8270,"sha256":"e70dc60dd3d210965db2f912f9a9fe653a844bc41ac28ab629acf94b354a292d"},{"path":"tools/strict_private_reference_v1/dependencies.py","blob_sha":"bb8705bb5b5fbe9c23c1da3e4653eae582a41eb7","bytes":8480,"sha256":"e30f36a815b25bf96c54fee4b5cde19fc9151aa129c2b2c47388433471ba1e6c"},{"path":"tests/layout_extensions_v1/oracle.py","blob_sha":"f33e405739e7a40108c44bb6b5d64d151bd6aede","bytes":4610,"sha256":"d6bc53798ee258018e752466a9567ae44aa804bcd38b1e0e5cec805c6a02c566"},{"path":"tests/rankn_float_copysign_v1/reference_environment.py","blob_sha":"3097ffe23e71e1dfc30e296f75d1fb546d8c9186","bytes":7644,"sha256":"04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1"},{"path":"tools/private_reference_single_link_v1/prepare.py","blob_sha":"36fa1289367fbb9a709c498f34883678dfa0d9e8","bytes":13176,"sha256":"a745b82fbf4fae23689c160fbfe035b7f12c178932303fc9fcfb6961c4ae5599"},{"path":"tests/private_reference_single_link_v1/source_controls.py","blob_sha":"7000ff67a91ac5474f35dd321ba9d4e315f4a59d","bytes":9778,"sha256":"d9d4c17f6f321f266cc1110bc65b1b21d62af06d7f5eaf9c56c3703ba6b9fde9"},{"path":"tests/main3908_cumsum_autograd_f32_v1/forward224/common.py","blob_sha":"436d7e91f68eba887a4d08d98d54336997254819","bytes":9931,"sha256":"369c4d1b6572d980123e26a0ce728c8de08d1b523f7aaddf93a3feda6791fc7d"},{"path":"tests/current_runtime_process.py","blob_sha":"d4341ebeaea9423433f92b1ea19807445a843724","bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"},{"path":"compatibility/pytorch-official-wheel-members.json","blob_sha":"6f9073c409a3d7abcbe2475635a7c4f4254ef1f9","bytes":2227036,"sha256":"0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"},{"path":"tests/rankn_expand_v1/reference.py","blob_sha":"8cc31bd773615cd486794d19902ee39ada6c2d25","bytes":19646,"sha256":"37946d1ecd281a439c4e7cba8a5ad14beb0af687fb708b9416851ca28417dccd"},{"path":"tests/public_tensor_f64_sub_v1/common.py","blob_sha":"a2f580ce7d3aa6c8fa4739ecbbf331f3bea39a37","bytes":23631,"sha256":"08a94a676705323e0ccd901251064f92a14a384c6f02db520dc36322ec7fc69b"},{"path":"tests/public_tensor_training_main3908_v1/common.py","blob_sha":"e0977580621dbc7eea905ad0e0aabde87f81ce84","bytes":5097,"sha256":"ccb6250952a74529adfa2b7683ccbd32d40509f4b017a2d14f36a5969f800ba0"},{"path":"tests/main3908_cumsum_autograd_f32_v1/public/private_reference.py","blob_sha":"ff5f4eb33a672b33b258a35b85bdfbe6e60b8b66","bytes":6860,"sha256":"de03220a969f9799c41465351dc82be5ef52253813f64266a8546a6b876d2f62"},{"path":"continuation/private_reference_process_identity_v1/candidate-private_reference.py","blob_sha":"46e40806b424df18e63908580766f41e4d6826b0","bytes":7752,"sha256":"bcdec45f7b12902a49ed038989233039223eada40defb661060d3587a2f8aa6e"},{"path":"tests/pinned_reference_custody.py","blob_sha":"bd8f02a22ebee134580e87781352fe9f00a06598","bytes":52536,"sha256":"fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"},{"path":"tests/pytorch_oracle.py","blob_sha":"14c26ef34b885b0e1ab3c7059effe0c6db1ca2b8","bytes":61783,"sha256":"ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae"},{"path":"continuation/private_reference_process_identity_v1/complete-candidate-forward-inverse.json","blob_sha":"3036e08f85d4ddab4916112da9b07511c6be1b7d","bytes":27280,"sha256":"6d6b6fc657cacc232c6d03f82c0b40e9260cbecb20d24b25386d1525fd365f15"}]''')
ROLES=json.loads(r'''{"common":{"path":"tests/public_tensor_f64_sub_v1/common.py","blob_sha":"a2f580ce7d3aa6c8fa4739ecbbf331f3bea39a37","bytes":23631,"sha256":"08a94a676705323e0ccd901251064f92a14a384c6f02db520dc36322ec7fc69b"},"physical_common":{"path":"tests/public_tensor_training_main3908_v1/common.py","blob_sha":"e0977580621dbc7eea905ad0e0aabde87f81ce84","bytes":5097,"sha256":"ccb6250952a74529adfa2b7683ccbd32d40509f4b017a2d14f36a5969f800ba0"},"private_before":{"path":"tests/main3908_cumsum_autograd_f32_v1/public/private_reference.py","blob_sha":"ff5f4eb33a672b33b258a35b85bdfbe6e60b8b66","bytes":6860,"sha256":"de03220a969f9799c41465351dc82be5ef52253813f64266a8546a6b876d2f62"},"private_candidate":{"path":"continuation/private_reference_process_identity_v1/candidate-private_reference.py","blob_sha":"46e40806b424df18e63908580766f41e4d6826b0","bytes":7752,"sha256":"bcdec45f7b12902a49ed038989233039223eada40defb661060d3587a2f8aa6e"},"custody":{"path":"tests/pinned_reference_custody.py","blob_sha":"bd8f02a22ebee134580e87781352fe9f00a06598","bytes":52536,"sha256":"fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"},"oracle":{"path":"tests/pytorch_oracle.py","blob_sha":"14c26ef34b885b0e1ab3c7059effe0c6db1ca2b8","bytes":61783,"sha256":"ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae"},"process":{"path":"tests/current_runtime_process.py","blob_sha":"d4341ebeaea9423433f92b1ea19807445a843724","bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"},"component":{"path":"continuation/private_reference_process_identity_v1/complete-candidate-forward-inverse.json","blob_sha":"3036e08f85d4ddab4916112da9b07511c6be1b7d","bytes":27280,"sha256":"6d6b6fc657cacc232c6d03f82c0b40e9260cbecb20d24b25386d1525fd365f15"}}''')
EXPECTED_UPDATES={"ATEN_CPU_CAPABILITY":"avx2","OMP_NUM_THREADS":"1",
                  "MKL_NUM_THREADS":"1","OPENBLAS_NUM_THREADS":"1"}
IDENTITY_MESSAGE="complete process identity and only explicit environment updates"

def need(value,message):
    if not value:
        raise ValueError("reference identity observation: "+message)

def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest())

def emit_complete_json(role,raw):
    """Transport every original JSON byte in bounded console rows."""
    full=identity(raw)
    count=(len(raw)+32767)//32768
    print(json.dumps(dict(schema="heptatorch.private-reference.complete-json-console-manifest.v1",
        role=role,complete_identity=full,part_count=count),sort_keys=True),flush=True)
    for ordinal,offset in enumerate(range(0,len(raw),32768)):
        part=raw[offset:offset+32768]
        print(json.dumps(dict(schema="heptatorch.private-reference.complete-json-console-part.v1",
            role=role,complete_identity=full,ordinal=ordinal,part_count=count,
            offset_bytes=offset,bytes=len(part),sha256=hashlib.sha256(part).hexdigest(),
            complete_base64=base64.b64encode(part).decode("ascii")),sort_keys=True),flush=True)
    print(json.dumps(dict(schema="heptatorch.private-reference.complete-json-console-end.v1",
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
        result["expected_process_from_unchanged_predicate"]=expected
        if "actual" in records:
            result["expected_to_actual_differences"]=difference(expected,records["actual"])
            result["actual_equals_expected"]=records["actual"]==expected
    if "actual" in records and "receipt_process" in records:
        result["receipt_to_actual_differences"]=difference(records["receipt_process"],records["actual"])
        result["receipt_equals_actual"]=records["receipt_process"]==records["actual"]
    result["both_original_comparisons_available"]=all(k in result for k in
        ("actual_equals_expected","receipt_equals_actual"))
    return result

def fresh(path):
    path=path.absolute()
    need(path.resolve()==path and not path.exists(),"fresh canonical output")
    path.mkdir(parents=True)
    return path

def child(args):
    root=args.repository.absolute()
    need(root.resolve(strict=True)==root and Path.cwd().resolve()==root,"exact child producer cwd")
    out=fresh(args.output)
    report=dict(schema="heptatorch.private-reference.actual-identity-child.v1",
        status="ENTERED",variant=args.variant,actual_CPython=True,
        actual_native=False,numerical_comparisons=0,full_PyTorch_qualified=False,
        scope="isolated reproduction of the exact shared begin/finish, not a complete D3 worker",
        complete_sources=[],actual_original_begin_entered=False,original_begin_returned=False,
        complete_original_begin_records=None,actual_Torch_import_observed=False)
    base=adapter=env=custody=helper=state=None
    primary=None
    helper_pin=ROLES["private_before" if args.variant=="original" else "private_candidate"]
    helper_path=root/helper_pin["path"]
    script=Path(__file__).resolve(strict=True)
    try:
        for pin in PINS:
            fixed(root,pin)
            report["complete_sources"].append(pin)
        base=module(root,ROLES["physical_common"],"identity_reproducer_physical")
        adapter=module(root,ROLES["common"],"identity_reproducer_original_adapter",True)
        adapter.environment(torch=True)
        registry={pin["path"]:pin for pin in PINS}
        env=dict(producer=root,inputs=adapter.Inputs(),G=adapter.B,
            config=dict(production_files={},basis_files=registry),
            diagnostic=dict(production_files={},basis_files={}))
        for pin in PINS:
            env["inputs"].read(root/pin["path"],pin)
        env["inputs"].bind(script)
        custody=adapter.module(env,root/ROLES["custody"]["path"],"identity_reproducer_outer_custody")
        helper=adapter.module(env,helper_path,"identity_reproducer_private_"+args.variant)
        need(helper.ENVIRONMENT_UPDATES==EXPECTED_UPDATES,"only original four explicit environment updates")
        report["observer_script"]=custody.identity(script)
        report["external_actual_process_before"]=custody.actual_process(script)
        report["actual_original_begin_entered"]=True
        state=helper.begin(env,out,script)
        report["original_begin_returned"]=True
        report["complete_original_binding"]=copy.deepcopy(state["binding"])
        report["complete_original_provenance"]=copy.deepcopy(state["provenance"])
        report["complete_original_begin_records"]={
            "initial":copy.deepcopy(state["binding"]["initial_process"]),
            "actual":copy.deepcopy(state["binding"]["actual_process"])}
        helper.finish(state)
        report["status"]="ORIGINAL_BEGIN_AND_FINISH_ACCEPTED"
    except BaseException as error:
        primary=error
        report["status"]=("ORIGINAL_FINISH_REJECTED" if report["original_begin_returned"] else
            "ORIGINAL_BEGIN_REJECTED" if report["actual_original_begin_entered"] else "BOOTSTRAP_FAILED")
        report["complete_primary"]=complete_error(error)
        cursor=error.__traceback__
        frames=[]
        while cursor is not None:
            frame=cursor.tb_frame
            if frame.f_code.co_name=="begin" and Path(frame.f_code.co_filename).absolute()==helper_path:
                values=frame.f_locals
                records={}
                for name in ("initial","actual"):
                    if name in values:
                        records[name]=copy.deepcopy(values[name])
                if "receipt" in values and type(values["receipt"]) is dict:
                    report["complete_original_begin_receipt"]=copy.deepcopy(values["receipt"])
                    if "actual_process" in values["receipt"]:
                        records["receipt_process"]=copy.deepcopy(values["receipt"]["actual_process"])
                frames.append(dict(filename=frame.f_code.co_filename,line=cursor.tb_lineno,
                    function=frame.f_code.co_name,complete_records=records))
            cursor=cursor.tb_next
        report["complete_matched_original_begin_frames"]=frames
        if len(frames)==1:
            report["complete_original_begin_records"]=frames[0]["complete_records"]
        report["exact_original_identity_rejection"]=(
            type(error) is ValueError and str(error)=="Unified training source: "+IDENTITY_MESSAGE
            and len(frames)==1 and all(k in frames[0]["complete_records"]
                for k in ("initial","actual","receipt_process")))
        raise
    finally:
        secondary=[]
        def retain(stage,action):
            try:
                action()
            except BaseException as error:
                secondary.append((stage,error))
                if primary is not None:
                    primary.add_note("complete identity observation "+stage+" also failed: "+repr(error))
        if base is not None:
            def retain_receipt():
                path=out/"private-reference-custody"/"reference-inputs.json"
                if path.is_file():
                    raw,fact=base.whole(path)
                    value=base.decode(raw)
                    report["complete_physical_reference_receipt"]=dict(fact=fact,value=value)
                    if "complete_original_begin_receipt" in report:
                        need(report["complete_original_begin_receipt"]==value,"entire traceback receipt equals original saved receipt")
                    records=report["complete_original_begin_records"]
                    if type(records) is dict and "actual_process" in value:
                        records.setdefault("receipt_process",copy.deepcopy(value["actual_process"]))
                    report["original_eleven_predicates_recomputed"]=(
                        value.get("original_eleven_checks_recomputed") is True
                        and value.get("full_installation_provenance_verified") is True
                        and type(value.get("checks")) is dict and len(value["checks"])==11
                        and all(type(v) is bool and v for v in value["checks"].values()))
            retain("whole-original-receipt",retain_receipt)
            def retain_candidate():
                path=out/"private-reference-custody"/"process-identity-before-validation.json"
                report["candidate_saved_identity_record_present"]=path.is_file()
                if path.is_file():
                    raw,fact=base.whole(path)
                    report["complete_candidate_saved_identity_record"]=dict(fact=fact,value=base.decode(raw))
            retain("candidate-record",retain_candidate)
        records=report["complete_original_begin_records"]
        if type(records) is dict:
            retain("entire-original-comparisons",
                lambda:report.update(complete_identity_comparison=add_identity_comparison(records,EXPECTED_UPDATES)))
        if custody is not None:
            retain("actual-process-after",lambda:report.update(
                external_actual_process_after=custody.actual_process(script)))
        report["actual_Torch_import_observed"]="torch" in sys.modules
        if env is not None:
            retain("complete-original-input-recheck",lambda:report.update(
                complete_inputs_after=env["inputs"].recheck()))
            report["complete_actual_input_reads"]=env["inputs"].rows
        report["complete_retention_errors"]=[
            dict(stage=stage,complete_error=complete_error(error)) for stage,error in secondary]
        if primary is not None:
            report["complete_primary"]=complete_error(primary)
        elif secondary:
            report["status"]="FAIL_COMPLETE_OBSERVATION_RETENTION"
            report["complete_primary"]=complete_error(secondary[0][1])
        report["primary_present"]=primary is not None or bool(secondary)
        try:
            if base is not None:
                base.write(out/"child-report.json",report)
            else:
                with (out/"child-report.json").open("x",encoding="utf-8") as stream:
                    json.dump(report,stream,sort_keys=True,indent=2,allow_nan=False)
                    stream.write("\n")
        except BaseException as storage_error:
            if primary is not None:
                primary.add_note("complete child report also failed: "+repr(storage_error))
            else:
                raise
        if primary is None and secondary:
            raise secondary[0][1]
    print(report["status"],flush=True)

def collect(args):
    root=args.repository.absolute()
    need(root.resolve(strict=True)==root,"canonical producer repository")
    interpreter=args.python.absolute()
    need(interpreter.resolve(strict=True)==interpreter and interpreter.is_file()
        and not interpreter.is_symlink(),"actual private copied interpreter")
    out=fresh(args.output)
    base=module(root,ROLES["physical_common"],"identity_collection_original_physical")
    supervisor=module(root,ROLES["process"],"identity_collection_original_supervisor")
    script=Path(__file__).resolve(strict=True)
    report=dict(schema="heptatorch.private-reference.actual-identity-observations.v1",
        status="ENTERED",actual_CPython=True,actual_native=False,numerical_comparisons=0,
        full_PyTorch_qualified=False,production_helper_modified=False,
        process_supervisor=ROLES["process"],complete_sources=PINS,
        observer_script=identity(script.read_bytes()),complete_observations=[])
    primary=None
    failures=[]
    try:
        for pin in PINS:
            fixed(root,pin)
        for variant in ("original","candidate"):
            process_dir=out/"processes"/variant
            process_dir.mkdir(parents=True,exist_ok=False)
            child_out=out/"children"/variant
            argv=[str(interpreter),"-I","-B",str(script),"child",
                "--repository",str(root),"--variant",variant,"--output",str(child_out)]
            row=dict(variant=variant,argv=argv,status="ENTERED",complete_original_supervisor=None)
            report["complete_observations"].append(row)
            try:
                receipt=supervisor.execute(argv,process_dir,600,cwd=root)
                row["complete_original_supervisor"]=receipt
                saved=base.decode(base.whole(process_dir/"runner.json")[0])
                need(saved==receipt and receipt["argv"]==argv and receipt["timeout_seconds"]==600,
                     "entire original supervisor returned and saved receipt")
                need(receipt["started"] is True and receipt["stdout_EOF"] is True
                    and receipt["stderr_EOF"] is True and receipt["forced_cleanup"] is False
                    and not receipt.get("timed_out") and not receipt.get("execution_error")
                    and receipt["cleanup_errors"]==[] and receipt["running_descendants_after_cleanup"]==[]
                    and receipt["terminated_process_groups"]==[]
                    and receipt["termination_method"]=="exact-PID-starttime-and-pidfd-signals",
                    "complete original bounded process cleanup and EOF")
                row["complete_streams"]={}
                for channel in ("stdout","stderr"):
                    raw,fact=base.whole(process_dir/("runner."+channel))
                    need(fact["identity"]==dict(bytes=receipt[channel+"_bytes"],
                        sha256=receipt[channel+"_sha256"]),"whole original raw stream")
                    row["complete_streams"][channel]=fact
                raw,fact=base.whole(child_out/"child-report.json")
                emit_complete_json(variant+"-child-report",raw)
                value=base.decode(raw)
                row["complete_child_report"]=dict(fact=fact,value=value)
                need(value["schema"]=="heptatorch.private-reference.actual-identity-child.v1"
                    and value["variant"]==variant and value["actual_original_begin_entered"] is True
                    and value["actual_CPython"] is True and value["actual_native"] is False
                    and value["numerical_comparisons"]==0 and value["full_PyTorch_qualified"] is False
                    and value["complete_retention_errors"]==[]
                    and value["observer_script"]["sha256"]==report["observer_script"]["sha256"],
                    "whole actual child observation scope and byte identity")
                proof=value["complete_identity_comparison"]
                need(proof["both_original_comparisons_available"] is True
                    and value["original_eleven_predicates_recomputed"] is True
                    and value["actual_Torch_import_observed"] is True,
                    "entire actual fixed-wheel provenance and original process comparisons")
                original=proof["complete_original_records"]
                initial=original["initial"]
                need(initial["pid"]==receipt["pid"] and initial["ppid"]==os.getpid() and initial["argv"]==argv
                    and initial["cwd"]==str(root)
                    and initial["environment"]=={"PATH":"/bin:/usr/bin","LANG":"C.UTF-8","LC_ALL":"C.UTF-8"}
                    and initial["flags"]==dict(isolated=1,no_site=0,no_user_site=1,
                        ignore_environment=1,dont_write_bytecode=1,optimize=0)
                    and initial["script"]["sha256"]==report["observer_script"]["sha256"],
                    "complete actual initial process binds the original supervisor")
                python_raw,python_fact=base.whole(interpreter)
                need(initial["python"]["path"]==str(interpreter)
                    and {k:initial["python"][k] for k in ("bytes","sha256")}==python_fact["identity"],
                    "actual private interpreter identity")
                row["complete_actual_interpreter"]=python_fact
                if receipt["exit_code"]==0:
                    need(value["status"]=="ORIGINAL_BEGIN_AND_FINISH_ACCEPTED"
                        and value["primary_present"] is False and proof["actual_equals_expected"] is True
                        and proof["receipt_equals_actual"] is True,
                        "unchanged original begin and finish both actually accepted")
                    row["status"]="OBSERVED_ORIGINAL_STRICT_IDENTITY_ACCEPTED"
                else:
                    need(receipt["exit_code"]==1 and value["status"]=="ORIGINAL_BEGIN_REJECTED"
                        and value["primary_present"] is True
                        and value["exact_original_identity_rejection"] is True
                        and not (proof["actual_equals_expected"] and proof["receipt_equals_actual"]),
                        "only exact observed original identity rejection is classified")
                    row["status"]="OBSERVED_ORIGINAL_STRICT_IDENTITY_REJECTED"
                if variant=="candidate":
                    need(value["candidate_saved_identity_record_present"] is True,
                         "candidate actually retained the entire pre-validation record")
                    retained=value["complete_candidate_saved_identity_record"]["value"]
                    need(retained==dict(
                        schema="heptatorch.half-f64.complete-process-identity-before-validation.v1",
                        initial_process=original["initial"],
                        expected_process=proof["expected_process_from_unchanged_predicate"],
                        receipt_process=original["receipt_process"],actual_process=original["actual"],
                        explicit_environment_updates=EXPECTED_UPDATES),
                        "whole candidate record equals exact original runtime process values")
                else:
                    need(value["candidate_saved_identity_record_present"] is False,
                         "original helper remains physically unmodified")
            except BaseException as error:
                row["status"]="FAIL_COMPLETE_OBSERVATION"
                row["complete_primary"]=complete_error(error)
                failures.append(error)
        if failures:
            for extra in failures[1:]:
                failures[0].add_note("second actual observation also failed: "+repr(extra))
            raise failures[0]
        for pin in PINS:
            fixed(root,pin)
        need(identity(script.read_bytes())==report["observer_script"],"observer source unchanged")
        report.update(status="COMPLETE_TWO_ACTUAL_PRIVATE_REFERENCE_IDENTITY_OBSERVATIONS",
            actual_reference_processes=2,actual_identity_rejections=sum(
                row["status"]=="OBSERVED_ORIGINAL_STRICT_IDENTITY_REJECTED"
                for row in report["complete_observations"]),
            actual_fixed_Torch_imports=2,production_admission_granted=False)
    except BaseException as error:
        primary=error
        report["status"]="FAIL_COMPLETE_ACTUAL_IDENTITY_OBSERVATION"
        report["complete_primary"]=complete_error(error)
        raise
    finally:
        report["primary_present"]=primary is not None
        try:
            base.write(out/"report.json",report)
            emit_complete_json("collector-report",base.whole(out/"report.json")[0])
            files={}
            for path in sorted(out.rglob("*")):
                need(not path.is_symlink() and (path.is_file() or path.is_dir()),
                     "complete regular output population")
                if path.is_file():
                    files[path.relative_to(out).as_posix()]=base.whole(path)[1]
            base.write(out/"custody.json",dict(
                schema="heptatorch.private-reference.actual-identity-complete-output-custody.v1",
                complete_files=files,files=len(files),
                bytes=sum(v["identity"]["bytes"] for v in files.values()),
                self_exclusions=["custody.json"]))
        except BaseException as error:
            if primary is not None:
                primary.add_note("complete observation output custody also failed: "+repr(error))
            else:
                raise
    print(json.dumps(dict(status=report["status"],actual_reference_processes=2,
        actual_identity_rejections=report["actual_identity_rejections"],
        numerical_comparisons=0,actual_native=False,production_admission_granted=False),sort_keys=True))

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
        if name=="collect":
            command.add_argument("--python",type=Path,required=True)
        else:
            command.add_argument("--variant",choices=("original","candidate"),required=True)
    args=parser.parse_args()
    if args.command=="collect":
        need(sys.flags.no_site and "torch" not in sys.modules,"source-only collecting interpreter")
        collect(args)
        need("torch" not in sys.modules,"Torch stays in the original separately supervised children")
    else:
        need(not sys.flags.no_site,"exact original reference -I -B child")
        child(args)

if __name__=="__main__":
    main()
