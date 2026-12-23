"""Replay the original pure comparison view on complete fixed historical cases."""
import argparse
import ast
import base64
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import traceback
import types

PREFIX="continuation/optimizer_typed_load_v1/current-view-replay-v1"
CASE="typed-load-f32-moments-to-f64"
ROLES=(
    ("native-a-to-reference-original-strict-result","native","pinned-Torch"),
    ("native-b-to-reference-original-strict-result","native","pinned-Torch"),
    ("native-a-to-native-b-original-strict-result","native","native"))
PATH=("facts","optimizer_state","state","ordered_mapping",0,1,
      "ordered_mapping",3,1,"ordered_mapping",1,1)
FIELDS=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
SOURCE_LIMIT=1048576
REPORT_LIMIT=524288

def need(value,message):
    if not value:
        raise ValueError(message)

def identity(raw):
    need(type(raw) is bytes,"complete bytes")
    return dict(blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),
                bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def decode(raw):
    def pairs(items):
        result={}
        for key,value in items:
            need(key not in result,"no duplicate input JSON field")
            result[key]=value
        return result
    return json.loads(raw,object_pairs_hook=pairs,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))

def encode(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("utf-8")

def source_path(root,name):
    part=PurePosixPath(name)
    need(type(name) is str and name and str(part)==name and not part.is_absolute()
         and ".." not in part.parts and "\\" not in name,"normalized fixed relative source path")
    path=root/part
    need(path.resolve(strict=True)==path and not path.is_symlink(),"canonical complete fixed input")
    return path

def whole(path,pin=None):
    path=Path(path).absolute()
    before=path.lstat()
    need(path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode)
         and before.st_nlink==1 and 0<=before.st_size<=SOURCE_LIMIT,
         "complete bounded canonical single-link file")
    with path.open("rb") as stream:
        opened=os.fstat(stream.fileno())
        need(all(getattr(before,key)==getattr(opened,key) for key in FIELDS),"opened input identity")
        raw=stream.read(SOURCE_LIMIT+1)
        need(len(raw)==before.st_size and stream.read(1)==b"","whole bounded input and EOF")
        after=os.fstat(stream.fileno())
    final=path.lstat()
    need(all(getattr(before,key)==getattr(after,key)==getattr(final,key) for key in FIELDS),
         "all complete physical fields unchanged")
    observed=identity(raw)
    if pin is not None:
        need(observed=={key:pin[key] for key in ("blob_sha","bytes","sha256")},
             "whole Git blob, byte length and SHA256")
    return raw,dict(path=str(path),identity=observed,
                    physical={key:getattr(final,key) for key in FIELDS})

def write(path,raw):
    path=Path(path)
    need(type(raw) is bytes and len(raw)<=SOURCE_LIMIT
         and not path.exists() and not path.is_symlink(),"new complete bounded output")
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:
        need(stream.write(raw)==len(raw),"complete write")
        stream.flush()
        os.fsync(stream.fileno())
    saved,fact=whole(path,identity(raw))
    need(saved==raw,"complete output readback")
    return fact

def original_module(root,pin,raw,name):
    module=types.ModuleType(name)
    module.__file__=str(source_path(root,pin["path"]))
    exec(compile(raw,module.__file__,"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module

def function_identity(raw,name):
    tree=ast.parse(raw)
    nodes=[node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name==name]
    need(len(nodes)==1,"one complete original function "+name)
    node=nodes[0]
    return identity(b"".join(raw.splitlines(keepends=True)[node.lineno-1:node.end_lineno]))

def differences(base,left,right,path=()):
    if type(left) is not type(right):
        return [dict(path=list(path),difference="type",complete_left=left,complete_right=right)]
    if type(left) is dict:
        if set(left)!=set(right):
            return [dict(path=list(path),difference="keys",
                         complete_left_keys=sorted(left),complete_right_keys=sorted(right))]
        rows=[]
        for key in sorted(left):
            rows.extend(differences(base,left[key],right[key],path+(key,)))
        return rows
    if type(left) is list:
        if len(left)!=len(right):
            return [dict(path=list(path),difference="length",complete_left=left,complete_right=right)]
        rows=[]
        for ordinal,(a,b) in enumerate(zip(left,right,strict=True)):
            rows.extend(differences(base,a,b,path+(ordinal,)))
        return rows
    if base.encode(left)!=base.encode(right):
        return [dict(path=list(path),difference="value",complete_left=left,complete_right=right)]
    return []

def emit(raw,role):
    pin=identity(raw)
    parts=[raw[i:i+24576] for i in range(0,len(raw),24576)] or [b""]
    lines=["OPTIMIZER30-VIEW-SOURCE-COMPLETE "+json.dumps(
        dict(role=role,identity=pin,parts=len(parts)),sort_keys=True)]
    for index,part in enumerate(parts):
        lines.append("OPTIMIZER30-VIEW-SOURCE-PART "+json.dumps(dict(
            role=role,index=index,bytes=len(part),sha256=hashlib.sha256(part).hexdigest(),
            base64=base64.b64encode(part).decode("ascii")),sort_keys=True))
    rendered=("\n".join(lines)+"\n").encode("ascii")
    if len(rendered)>REPORT_LIMIT:
        rendered=("OPTIMIZER30-VIEW-SOURCE-INDEX_ONLY "+json.dumps(dict(
            role=role,identity=pin,complete_local_file_retained=True,
            partial_payload_emitted=False,console_bytes_limit=REPORT_LIMIT),sort_keys=True)+"\n").encode("ascii")
    need(len(rendered)<=REPORT_LIMIT,"actual rendered console byte bound")
    need(sys.stdout.buffer.write(rendered)==len(rendered),"complete console envelope write")
    sys.stdout.buffer.flush()

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository",type=Path,required=True)
    parser.add_argument("--input",type=Path,required=True)
    parser.add_argument("--input-blob-sha",required=True)
    parser.add_argument("--input-bytes",type=int,required=True)
    parser.add_argument("--input-sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and __debug__ and not sys.flags.optimize,"actual unoptimized isolated CPython3.12 -I -S -B")
    root=args.repository.absolute()
    need(root.resolve(strict=True)==root==Path.cwd().resolve(strict=True),"canonical repository and cwd")
    input_path=args.input.absolute()
    need(input_path==root/PREFIX/"input.json","fixed closed input path")
    out=args.output.absolute()
    need(out.parent.resolve(strict=True)==out.parent and not out.exists()
         and not out.is_relative_to(root),"fresh output outside the fixed repository")
    out.mkdir(exist_ok=False)
    report=dict(schema="heptatorch.optimizer30.original-current-view-replay.source.v1",
        status="ENTERED",actual_CPython=True,actual_original_projection_executed=False,
        actual_original_encoder_executed=False,actual_native=False,actual_Torch=False,
        actual_HIA_compiler=False,original_compare_population_executed=False,
        original_compare_population_modified=False,original_encoder_modified=False,
        original_projection_modified=False,successor_projection_implemented=False,
        historical_failure_reclassified=False,full_Optimizer_qualification=False,
        original_raw_case_cross_process_equality_claimed=False,
        complete_fixed_inputs=[],complete_compiled_python=[],pairs=[],
        complete_retention_errors=[],primary_present=False)
    primary=None
    sources={}
    input_state=None
    try:
        input_pin=dict(blob_sha=args.input_blob_sha,bytes=args.input_bytes,sha256=args.input_sha256)
        input_raw,input_fact=whole(input_path,input_pin)
        input_state=(input_pin,input_raw,input_fact)
        I=decode(input_raw)
        need(I["schema"]=="heptatorch.optimizer30.original-current-view-replay.input.v1"
             and I["original_numeric_run_id"]==51225591400
             and I["original_numeric_job_id"]==158228798436
             and I["original_numeric_head"]=="e6f2fba1e155cd41fe66168cc9cd3898a65a2ec2",
             "exact historical failed run")
        need(I["roles"]==[dict(role=role,left_backend=a,right_backend=b) for role,a,b in ROLES]
             and I["expected_leaf_path"]==list(PATH)
             and I["case"]==CASE and I["case_count"]==1 and I["pair_count"]==3,
             "one exact closed historical case and three complete pairs")
        need(I["limits"]==dict(source_file_bytes=SOURCE_LIMIT,report_console_bytes=REPORT_LIMIT,
             execution_seconds=120,termination_grace_seconds=30),"fixed source-only bounds")
        need(set(I["sources"])=={"program","frames","original_cases","original_common","original_readback"}
             and len({pin["path"] for pin in I["sources"].values()})==5,"five unique immutable inputs")
        need(source_path(root,I["sources"]["program"]["path"])==Path(__file__).resolve(strict=True),
             "whole executed program is pinned")
        report["input"]=input_fact
        report["complete_input_copy"]=write(out/"inputs"/"input.json",input_raw)
        for role,pin in I["sources"].items():
            path=source_path(root,pin["path"])
            raw,fact=whole(path,pin)
            sources[role]=(pin,raw,fact)
            copied=write(out/"inputs"/pin["path"],raw)
            report["complete_fixed_inputs"].append(dict(role=role,pin=pin,
                complete_original_fact=fact,complete_retained_copy=copied))
            if path.suffix==".py":
                compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
                report["complete_compiled_python"].append(pin)
        need(len(report["complete_compiled_python"])==4,"all four complete Python sources compiled first")
        base=original_module(root,*sources["original_common"][:2],"optimizer30_original_encoder")
        Q=original_module(root,*sources["original_cases"][:2],"optimizer30_original_cases")
        R=original_module(root,*sources["original_readback"][:2],"optimizer30_original_readback")
        need(callable(R.compare_population) and len(Q.CASE_NAMES)==30
             and len(set(Q.CASE_NAMES))==30 and Q.CASE_NAMES[21]==CASE,
             "whole unchanged original strict comparator and complete30-case source order")
        report["original_function_identities"]=dict(
            comparison_view=function_identity(sources["original_cases"][1],"comparison_view"),
            encode=function_identity(sources["original_common"][1],"encode"),
            compare_population=function_identity(sources["original_readback"][1],"compare_population"))
        frames=base.decode(sources["frames"][1])
        projection=frames["failed_current_comparison_frames"]
        need(frames["status"]=="PASS_COMPLETE_FIXED_RECOVERY_REPORT_READ_ONLY"
             and frames["original_numeric_run_id"]==51225591400
             and frames["original_failed_workflow_reclassified"] is False
             and frames["qualification_granted"] is False,
             "complete fixed recovery retains the original failed verdict")
        need(projection["status"]=="COMPLETE_THREE_ORIGINAL_FAILED_CURRENT_FRAMES_ONLY"
             and projection["failed_case"]==CASE and len(projection["pairs"])==3
             and projection["address_or_metadata_normalization"] is False
             and projection["numerical_verdict_inferred"] is False
             and projection["original_failed_workflow_reclassified"] is False
             and projection["complete_retention_errors"]==[],
             "complete unnormalized original frames")
        need([row["complete_current_pair"]["role"] for row in projection["pairs"]]
             ==[row[0] for row in ROLES],"exact complete three-pair order")
        for outer,(role,left_backend,right_backend) in zip(projection["pairs"],ROLES,strict=True):
            pair=outer["complete_current_pair"]
            need(pair["original_status"]=="FAIL_ORIGINAL_EXACT_OPTIMIZER_COMPARISON"
                 and pair["original_entered"] is True and pair["original_returned"] is False,
                 "original strict comparator failure is retained")
            error=pair["complete_original_error"]
            need(error["type"]=="ValueError" and error["message"]==
                 "Unified training source: complete exact native and original Torch comparison optimizer/"+CASE,
                 "complete original exact comparison error")
            frame=pair["original_frame"]
            need(frame["function"]=="compare_population" and type(frame["line"]) is int
                 and frame["line"]==764
                 and frame["filename"].endswith(I["sources"]["original_readback"]["path"])
                 and frame["expected"]==list(Q.CASE_NAMES),"original whole frame and30 expected cases")
            sides=[]
            for side,backend in (("left",left_backend),("right",right_backend)):
                case=pair["complete_current_"+side+"_case"]
                stored=pair["complete_current_"+side+"_view"]
                need(case["id"]==stored["id"]==CASE and case["backend"]==backend
                     and case["schema"]=="heptatorch.optimizer3924.typed-state.actual-shared-scenario.v1"
                     and case["status"]=="PASS_FINITE_ACTUAL_MODULE_OPTIMIZER_SCENARIO",
                     "original current case and view binding")
                frozen_case=base.encode(case)
                rebuilt=Q.comparison_view(case)
                rebuilt_raw=base.encode(rebuilt)
                stored_raw=base.encode(stored)
                need(rebuilt_raw==stored_raw,"whole original projection/encoder exactly reproduce the stored "+side+" view")
                need(base.encode(case)==frozen_case,"the original complete raw case is unchanged")
                need(identity(rebuilt_raw)==identity(stored_raw),"whole re-encoded view identities agree")
                view_file=write(out/"views"/(role+"-"+side+".json"),rebuilt_raw)
                sides.append(dict(side=side,backend=backend,
                    original_complete_case_encoded_identity=identity(frozen_case),
                    complete_reconstructed_view=rebuilt,
                    complete_reconstructed_view_file=view_file,
                    original_stored_view_encoded_identity=identity(stored_raw),
                    exact_original_encoded_view_equal=True))
            left,right=(row["complete_reconstructed_view"] for row in sides)
            need(base.encode(left)!=base.encode(right),"the original strict compared views remain unequal")
            changed=differences(base,left,right)
            need(len(changed)==1 and changed[0]["path"]==list(PATH)
                 and changed[0]["difference"]=="value"
                 and type(changed[0]["complete_left"]) is str
                 and type(changed[0]["complete_right"]) is str,
                 "exactly the one complete source-owned metadata.name string differs")
            for value in (left,right):
                state=value["facts"]["optimizer_state"]["state"]["ordered_mapping"]
                state_fields=state[0][1]["ordered_mapping"]
                metadata_fields=state_fields[3][1]["ordered_mapping"]
                need(type(state[0][0]) is int and state[0][0]==0
                     and sum(type(row[0]) is int and row[0]==0 for row in state)==1
                     and state_fields[3][0]=="metadata"
                     and sum(row[0]=="metadata" for row in state_fields)==1
                     and metadata_fields[1][0]=="name"
                     and sum(row[0]=="name" for row in metadata_fields)==1,
                     "the frozen unique physical route is specifically parameter0 metadata.name")
            report["pairs"].append(dict(role=role,original_status=pair["original_status"],
                complete_original_error=error,complete_original_frame=frame,sides=sides,
                complete_leaf_differences=changed,original_encoded_views_equal=False,
                unchanged_original_projection_replayed=True,original_raw_cases_not_projected_in_place=True))
        need(len(report["pairs"])==3 and sum(len(row["sides"]) for row in report["pairs"])==6,
             "all three complete pairs and six complete original view rebuilds")
        report.update(status="PASS_ACTUAL_SIX_ORIGINAL_VIEW_REBUILDS_THREE_SINGLE_LEAF_DIFFERENCES_SOURCE_ONLY",
            actual_original_projection_executed=True,actual_original_encoder_executed=True,
            actual_original_view_rebuild_count=6,complete_pair_count=3,complete_leaf_difference_count=3,
            all_other_original_comparable_view_values_equal=True)
    except BaseException as error:
        primary=error
        report["status"]="FAIL_ORIGINAL_CURRENT_VIEW_SOURCE_REPLAY"
        report["complete_error"]=dict(type=type(error).__name__,message=str(error),
                                     traceback=traceback.format_exc())
    finally:
        try:
            if input_state is not None:
                fixed_input,input_raw,input_fact=input_state
                again,current=whole(input_path,fixed_input)
                need(again==input_raw and current==input_fact,"whole original input manifest stays unchanged")
            for pin,raw,fact in sources.values():
                again,current=whole(source_path(root,pin["path"]),pin)
                need(again==raw and current==fact,"every original complete source remains physically unchanged")
            report["all_read_fixed_inputs_rechecked"]=True
        except BaseException as error:
            report["complete_retention_errors"].append(dict(type=type(error).__name__,
                message=str(error),traceback=traceback.format_exc()))
            if primary is None:
                primary=error
        report["primary_present"]=primary is not None
        if primary is not None:
            report["status"]="FAIL_ORIGINAL_CURRENT_VIEW_SOURCE_REPLAY"
        saved=encode(report)
        write(out/"source-report.json",saved)
        emit(saved,"original-current-view-source-report")
    if primary is not None:
        raise primary

if __name__=="__main__":
    main()
