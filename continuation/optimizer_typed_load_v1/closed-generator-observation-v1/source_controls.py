"""SOURCE controls for the HELD two-case generator observation contract."""
import argparse
import copy
import hashlib
import os
from pathlib import Path
import stat
import sys
import traceback
import types

PREFIX="continuation/optimizer_typed_load_v1/closed-generator-observation-v1"
HELPER=dict(path="continuation/optimizer_typed_load_v1/current-view-replay-v1/replay_original_views.py",
    blob_sha="86630f027cbd74dbb1de7965d852cbe935be2a4c",bytes=18845,
    sha256="01195a15ed3b05601b89276ca088f64415bb952957284d188bbe1287c418c946")
FIELDS=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
NEGATIVES=(
    "wrong-case","wrong-leaf","extra-numeric-difference","incomplete-generator-repr",
    "wrong-backend-producer","different-mapping-structure",
    "generator-repr-at-another-leaf","inverse-marker-tamper","held-activation-gate",
)

def need(value,message):
    if not value:
        raise ValueError("Held observation SOURCE: "+message)

def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),
                bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def helper(root):
    path=root/HELPER["path"]
    before=path.lstat()
    need(path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode)
         and before.st_nlink==1 and before.st_size==HELPER["bytes"],
         "whole exact canonical helper before import")
    with path.open("rb") as stream:
        opened=os.fstat(stream.fileno())
        need(all(getattr(before,key)==getattr(opened,key) for key in FIELDS),"helper opened identity")
        raw=stream.read(1048577)
        need(len(raw)==before.st_size and stream.read(1)==b"","complete helper and EOF")
        after=os.fstat(stream.fileno())
    final=path.lstat()
    need(all(getattr(before,key)==getattr(after,key)==getattr(final,key) for key in FIELDS)
         and identity(raw)=={key:HELPER[key] for key in ("blob_sha","bytes","sha256")},
         "whole unchanged three-identity helper")
    module=types.ModuleType("closed_observation_original_source_physical_helper")
    module.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module

def error_value(error):
    return dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())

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
         and __debug__ and not sys.flags.optimize,"actual unoptimized CPython3.12 -I -S -B")
    root=args.repository.absolute()
    need(root.resolve(strict=True)==root==Path.cwd().resolve(strict=True),"canonical repository cwd")
    need(args.input.absolute()==root/PREFIX/"input.json","fixed closed SOURCE input path")
    out=args.output.absolute()
    need(out.parent.resolve(strict=True)==out.parent and not out.exists()
         and not out.is_relative_to(root),"fresh complete SOURCE output outside repository")
    out.mkdir(exist_ok=False)
    P=helper(root)
    report=dict(schema="heptatorch.optimizer30.closed-generator-observation.source.v1",
        status="ENTERED_HELD_SOURCE",actual_CPython=True,actual_native=False,
        actual_Torch=False,actual_HIA_compiler=False,actual_optimizer_execution=False,
        actual_tensor_math=False,production_comparison_enabled=False,
        original_compare_population_executed=False,original_cases_modified=False,
        original_encoder_modified=False,original_compare_population_modified=False,
        old_failed_workflow_reclassified=False,numerical_qualification_granted=False,
        complete_fixed_inputs=[],complete_compiled_python=[],positive_controls=[],
        negative_controls=[],complete_retention_errors=[],primary_present=False)
    primary=None
    states={}
    input_state=None
    try:
        pin=dict(blob_sha=args.input_blob_sha,bytes=args.input_bytes,sha256=args.input_sha256)
        input_raw,input_fact=P.whole(args.input,pin)
        input_state=(pin,input_raw,input_fact)
        I=P.decode(input_raw)
        need(I["schema"]=="heptatorch.optimizer30.closed-generator-observation.input.v1"
             and I["status"]=="HELD_SOURCE_CONTROLS_ONLY"
             and I["admitted_actual_replay_report"] is None,
             "the production contract remains HELD")
        need(I["negative_controls"]==list(NEGATIVES)
             and I["expected"]==dict(positive_controls=4,historical_pair_controls=3,
                 synthetic_reverse_route_controls=1,negative_controls=9,total_controls=13,
                 compiled_python=8,fixed_files_including_manifest=10),
             "exact finite meaningful SOURCE control population")
        need(I["sources"]["physical_helper"]==HELPER
             and set(I["sources"])=={"contract","controls","physical_helper","frames",
                 "original_cases","original_common","original_readback","native_producer",
                 "fixed_Torch_producer"}
             and len({row["path"] for row in I["sources"].values()})==9,
             "nine unique complete fixed input roles")
        need(I["limits"]==dict(complete_file_bytes=1048576,console_bytes=524288,
             execution_seconds=120,termination_grace_seconds=30),"fixed SOURCE bounds")
        need(P.source_path(root,I["sources"]["controls"]["path"])==
             Path(__file__).resolve(strict=True),"whole executing control program bound")
        report["input"]=input_fact
        report["complete_input_copy"]=P.write(out/"inputs"/"input.json",input_raw)
        for role,fixed in I["sources"].items():
            path=P.source_path(root,fixed["path"])
            raw,fact=P.whole(path,fixed)
            states[role]=(fixed,raw,fact)
            report["complete_fixed_inputs"].append(dict(role=role,pin=fixed,
                complete_original_fact=fact,
                complete_retained_copy=P.write(out/"inputs"/fixed["path"],raw)))
            if path.suffix==".py":
                compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
                report["complete_compiled_python"].append(fixed)
        need(len(report["complete_compiled_python"])==8,"all eight full Python sources compiled first")
        C=P.original_module(root,*states["original_common"][:2],"held_observation_original_common")
        Q=P.original_module(root,*states["original_cases"][:2],"held_observation_original_cases")
        R=P.original_module(root,*states["original_readback"][:2],"held_observation_original_readback")
        K=P.original_module(root,*states["contract"][:2],"held_optimizer_observation_contract")
        need(K.ADMITTED_REPLAY_REPORT is None and tuple(K.CASES)==(
            "typed-load-f32-moments-to-f64","typed-load-f64-moments-to-f32")
             and list(K.CASES)==I["closed_cases"]
             and list(K.PATH)==I["single_field_path"]
             and K._pin(I["sources"]["frames"])==K.FRAMES,
             "closed HELD contract and exact one field and recovered frames")
        report["complete_unchanged_original_modules"]=K._original_sources(C,Q,R)
        frames=C.decode(states["frames"][1])
        projection=frames["failed_current_comparison_frames"]
        need(frames["original_numeric_run_id"]==51225591400
             and frames["original_failed_workflow_reclassified"] is False
             and projection["status"]=="COMPLETE_THREE_ORIGINAL_FAILED_CURRENT_FRAMES_ONLY"
             and projection["complete_retention_errors"]==[],
             "fixed complete historical failures remain failures")
        pairs=projection["pairs"]
        need([row["complete_current_pair"]["role"] for row in pairs]==I["historical_pair_roles"],
             "all three fixed complete historical pairs")
        frozen_frames=C.encode(frames)
        def row_slot(row):
            return row["facts"]["optimizer_state"]["state"]["ordered_mapping"][0][1][
                "ordered_mapping"][3][1]["ordered_mapping"][1]
        def observe_pair(left,right,label,synthetic):
            before=(C.encode(left),C.encode(right))
            old_left,old_right=Q.comparison_view(left),Q.comparison_view(right)
            C.need(C.encode(old_left)!=C.encode(old_right),
                   "SOURCE fixture retains the original complete unequal views")
            lview,lreceipt=K._project_case(C,Q,left)
            rview,rreceipt=K._project_case(C,Q,right)
            C.need(C.encode(lview)==C.encode(rview),
                   "SOURCE closed whole projected view equality")
            need(C.encode(K._restore(C,lview,lreceipt))==C.encode(old_left)
                 and C.encode(K._restore(C,rview,rreceipt))==C.encode(old_right)
                 and (C.encode(left),C.encode(right))==before,
                 "both complete original views inverse and both raw cases unchanged")
            fixtures=P.write(out/"controls"/(label+"-complete-fixtures.json"),
                             C.encode(dict(left=left,right=right)))
            return dict(control=label,passed=True,synthetic_route_fixture_only=synthetic,
                actual_new_native_or_Torch_observation=False,
                original_views_still_unequal=True,exact_projected_views_equal=True,
                complete_fixture_file=fixtures,complete_projection_receipts=[lreceipt,rreceipt])
        for row in pairs:
            pair=row["complete_current_pair"]
            need(pair["original_status"]=="FAIL_ORIGINAL_EXACT_OPTIMIZER_COMPARISON",
                 "original comparison status retained")
            report["positive_controls"].append(observe_pair(
                pair["complete_current_left_case"],pair["complete_current_right_case"],
                pair["role"],False))
        baseline=pairs[0]["complete_current_pair"]
        left0=baseline["complete_current_left_case"]
        right0=baseline["complete_current_right_case"]
        reverse_left,reverse_right=copy.deepcopy(left0),copy.deepcopy(right0)
        reverse_left["id"]=reverse_right["id"]=K.CASES[1]
        synthetic=observe_pair(reverse_left,reverse_right,"synthetic-second-case-route",True)
        synthetic["explicit_synthetic_transform"]={
            "only_case_id_changed_from":K.CASES[0],"to":K.CASES[1],
            "purpose":"only the closed dispatch and one-field inverse are tested",
            "tensor_values_are_not_a_second_case_observation":True}
        report["positive_controls"].append(synthetic)
        def reject(label,fixtures,call,expected):
            saved=P.write(out/"controls"/(label+"-complete-fixtures.json"),C.encode(fixtures))
            try:
                call()
            except ValueError as error:
                need(str(error)==expected,"the intended exact rejection for "+label)
                report["negative_controls"].append(dict(control=label,passed=True,
                    complete_fixture_file=saved,expected_error=expected,
                    complete_actual_error=error_value(error),
                    actual_new_native_or_Torch_observation=False))
            else:
                raise ValueError("Held observation SOURCE: required rejection did not occur: "+label)
        bad=copy.deepcopy(left0)
        bad["id"]="typed-f64-adamw-step"
        reject("wrong-case",bad,lambda:K._project_case(C,Q,bad),
               "Closed optimizer observation: one of exactly two typed-load cases")
        bad=copy.deepcopy(left0)
        row_slot(bad)[0]="another_name"
        reject("wrong-leaf",bad,lambda:K._project_case(C,Q,bad),
               "Closed optimizer observation: closed parameter0 metadata mapping keys and order")
        def exact_pair(a,b):
            lv,_=K._project_case(C,Q,a)
            rv,_=K._project_case(C,Q,b)
            C.need(C.encode(lv)==C.encode(rv),
                   "SOURCE all other complete view values remain exact")
        bad=copy.deepcopy(right0)
        data=bad["facts"]["parameter_after"]["logical_hex"]
        need(type(data) is str and len(data)>0,"complete original tensor logical bytes")
        bad["facts"]["parameter_after"]["logical_hex"]=data[:-1]+("1" if data[-1]!="1" else "0")
        reject("extra-numeric-difference",dict(left=left0,right=bad),
               lambda:exact_pair(left0,bad),
               "Unified training source: SOURCE all other complete view values remain exact")
        bad=copy.deepcopy(left0)
        row_slot(bad)[1]=row_slot(bad)[1][:-1]
        reject("incomplete-generator-repr",bad,lambda:K._project_case(C,Q,bad),
               "Closed optimizer observation: complete generator repr and exact backend producer")
        bad=copy.deepcopy(left0)
        row_slot(bad)[1]=row_slot(right0)[1]
        reject("wrong-backend-producer",bad,lambda:K._project_case(C,Q,bad),
               "Closed optimizer observation: complete generator repr and exact backend producer")
        bad=copy.deepcopy(left0)
        bad["facts"]["optimizer_state"]["state"]["ordered_mapping"][0][1][
            "ordered_mapping"][3][1]["ordered_mapping"].append(["name",row_slot(bad)[1]])
        reject("different-mapping-structure",bad,lambda:K._project_case(C,Q,bad),
               "Closed optimizer observation: closed parameter0 metadata mapping rows")
        extra_left,extra_right=copy.deepcopy(left0),copy.deepcopy(right0)
        extra_left["facts"]["optimizer_state"]["state"]["ordered_mapping"][1][1][
            "ordered_mapping"][0][1]=row_slot(left0)[1]
        extra_right["facts"]["optimizer_state"]["state"]["ordered_mapping"][1][1][
            "ordered_mapping"][0][1]=row_slot(right0)[1]
        reject("generator-repr-at-another-leaf",dict(left=extra_left,right=extra_right),
               lambda:exact_pair(extra_left,extra_right),
               "Unified training source: SOURCE all other complete view values remain exact")
        view,receipt=K._project_case(C,Q,left0)
        K._slot(view,K.CASES[0])[1]["representation"]="a different marker"
        receipt["projected_view_identity"]=K._identity(C.encode(view))
        reject("inverse-marker-tamper",dict(projected=view,receipt=receipt),
               lambda:K._restore(C,view,receipt),
               "Closed optimizer observation: exact versioned marker at the one inverse field")
        reject("held-activation-gate",dict(report_bytes_hex=b"{}\n".hex()),
               lambda:K.admit_original_view_replay(C,b"{}\n"),
               "Closed optimizer observation: HELD until the complete actual six-view SOURCE report is pinned")
        need([row["control"] for row in report["negative_controls"]]==list(NEGATIVES)
             and len(report["positive_controls"])==4
             and C.encode(frames)==frozen_frames
             and K.ADMITTED_REPLAY_REPORT is None,
             "all four positive and nine negative controls, frozen historical inputs, still HELD")
        report.update(status="PASS_ACTUAL_HELD_FOUR_POSITIVE_NINE_NEGATIVE_SOURCE_CONTROLS_ONLY",
            positive_controls_passed=4,historical_pair_controls_passed=3,
            synthetic_reverse_route_controls_passed=1,negative_controls_passed=9,
            total_controls_passed=13,all_complete_historical_inputs_unchanged=True,
            production_comparison_enabled=False)
    except BaseException as error:
        primary=error
        report["status"]="FAIL_HELD_CLOSED_GENERATOR_SOURCE_CONTROLS"
        report["complete_error"]=error_value(error)
    finally:
        try:
            if input_state is not None:
                pin,raw,fact=input_state
                again,current=P.whole(args.input,pin)
                need(again==raw and current==fact,"whole input manifest unchanged")
            for fixed,raw,fact in states.values():
                again,current=P.whole(P.source_path(root,fixed["path"]),fixed)
                need(again==raw and current==fact,"whole fixed file and physical facts unchanged")
            report["all_read_fixed_inputs_rechecked"]=True
        except BaseException as error:
            report["complete_retention_errors"].append(error_value(error))
            if primary is None:
                primary=error
        report["primary_present"]=primary is not None
        if primary is not None:
            report["status"]="FAIL_HELD_CLOSED_GENERATOR_SOURCE_CONTROLS"
        saved=P.encode(report)
        P.write(out/"source-report.json",saved)
        P.emit(saved,"held-closed-generator-observation-source-report")
    if primary is not None:
        raise primary

if __name__=="__main__":
    main()
