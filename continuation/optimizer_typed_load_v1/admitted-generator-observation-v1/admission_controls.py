"""Actual CPython admission and wrapper SOURCE controls; no producer execution."""
import argparse
import ast
import copy
import hashlib
import os
from pathlib import Path
import stat
import sys
import traceback
import types

PREFIX="continuation/optimizer_typed_load_v1/admitted-generator-observation-v1"
FIXED={
    "contract": {
        "path": "continuation/optimizer_typed_load_v1/admitted-generator-observation-v1/observation_contract.py",
        "blob_sha": "a1e603672ddfdfa2927ba0a2f36e246f0a7f5cd6",
        "bytes": 18464,
        "sha256": "3263bb57301eb63fbb513326fa57e7bf14fcb2877d5cf22677873edf21d47c03"
    },
    "contract_derivation": {
        "path": "continuation/optimizer_typed_load_v1/admitted-generator-observation-v1/contract-derivation.json",
        "blob_sha": "d8891790d8a6d4be3219717180f548a31df03f60",
        "bytes": 44059,
        "sha256": "774d11091dcd35967f454088a57b4a39d6c648bbe8c275a0f2b13098a4ed9c4c"
    },
    "held_contract": {
        "path": "continuation/optimizer_typed_load_v1/closed-generator-observation-v1/observation_contract.py",
        "blob_sha": "6879884a0b32c7f6874b48386f67f0bcff29ed50",
        "bytes": 18144,
        "sha256": "41d98446eb7c9b860f6b84b405423ee025e62f69549744fb7a7eafdbb1fd992a"
    },
    "held_controls": {
        "path": "continuation/optimizer_typed_load_v1/closed-generator-observation-v1/source_controls.py",
        "blob_sha": "0e62f6454e6d921a5a97a7e1cb999385a37d9155",
        "bytes": 16938,
        "sha256": "17c025cb5d286010c8af51c68d9a7a29471b6aac6e9b1d79c347e195bcee5d96"
    },
    "held_input": {
        "path": "continuation/optimizer_typed_load_v1/closed-generator-observation-v1/input.json",
        "blob_sha": "535c20ac8dec75259c1d372cf0ab4ecc9fbd1429",
        "bytes": 5125,
        "sha256": "ce259bfdc1949a5bf4a177ee5dea5f435c6287180b25adecb630044c3960e39d"
    },
    "held_ready": {
        "path": "continuation/optimizer_typed_load_v1/closed-generator-observation-v1/HELD_READY.json",
        "blob_sha": "46a625eae72692cb6df32ff26510bd981a6d4bda",
        "bytes": 76344,
        "sha256": "2cb18461b7a3cad4ff941b21c890f6a0626072bb8a661f283470562a9cdc84a3"
    },
    "physical_helper": {
        "path": "continuation/optimizer_typed_load_v1/current-view-replay-v1/replay_original_views.py",
        "blob_sha": "86630f027cbd74dbb1de7965d852cbe935be2a4c",
        "bytes": 18845,
        "sha256": "01195a15ed3b05601b89276ca088f64415bb952957284d188bbe1287c418c946"
    },
    "frames": {
        "path": "continuation/actual_collector_terminal_recovery_v1/optimizer30-current-failed-case-frames/2a7c7626c4ca3fb13db1361814abca57405834ae/decoded-original-failure-fields.json",
        "blob_sha": "88ec79221846720b710abcf0d1b02a31beaa104c",
        "bytes": 197451,
        "sha256": "d7779bcb43e3027e9f08e77f8a8a32dd8891a79477356d13d940fc9b72b29cd5"
    },
    "original_cases": {
        "path": "tests/public_tensor_training_f64_mse_reductions_v1/original_gates/optimizer_cases_nesterov_successor.py",
        "blob_sha": "60ccee2d46aea9cc2c18ec2bbc63cdd81b967f22",
        "bytes": 31218,
        "sha256": "09c5d91ac526149c5fbf02502a01e574c84e11b8386df4a0a4218f612b03964f"
    },
    "original_common": {
        "path": "tests/public_tensor_training_f64_mse_reductions_v1/original_gates/common.py",
        "blob_sha": "7baeb3c9a95a4b3ab4a929e8ac7df5b80cfbb70d",
        "bytes": 8847,
        "sha256": "2d6ddf813e4bfb9df54d7327094464bbfa7f340ea7da0032443096fb815e7e5e"
    },
    "original_readback": {
        "path": "tests/public_tensor_training_f64_mse_reductions_v1/original_gates/training_readback.py",
        "blob_sha": "4e1d61475b5ab985d2840a793b6ba233bd69472f",
        "bytes": 47240,
        "sha256": "177221285ce8f6588d4ad225581c821ba4e4e78c23726fedcddb8f0b5a2c1a81"
    },
    "original_observer": {
        "path": "tests/public_tensor_training_f64_mse_reductions_v1/original_gates/observe.py",
        "blob_sha": "993d4099d323e5a8aca85cb222cc05888b7b1dda",
        "bytes": 7423,
        "sha256": "0b61ab228565b7e79b215618d559933365da5597dd14c7d37db80dc0397cdd12"
    },
    "native_producer": {
        "path": "continuation/optimizer_typed_load_v1/recursive-container-candidate-v1/candidate-loading.py",
        "blob_sha": "8536d21a019fd1f2a703511212bd86601f00adfb",
        "bytes": 11869,
        "sha256": "e17528c7d328dc60d748c7612712ef89cf587dd6b6936aeb9a89da2ed4595767"
    },
    "fixed_Torch_producer": {
        "path": "continuation/optimizer_typed_load_v1/closed-generator-observation-v1/upstream/torch_optimizer.py",
        "blob_sha": "8dcac001b5690a3c0d1ae1df58a338124caebcfd",
        "bytes": 52695,
        "sha256": "4b0ecf48fa034f60e6ac1e5055846bbc907ec63c2f174b1bb81472354593075b"
    },
    "actual_six_view_report": {
        "path": "continuation/actual_collector_terminal_recovery_v1/optimizer30-six-view-source/ddb285e00a82a72d11864db8229455346c63d5ea/decoded-complete-original-view-source-report.json",
        "blob_sha": "d45e6671fb9e77964689c5f940ac43c3bb07bdff",
        "bytes": 85498,
        "sha256": "fa4ab5114b19e186095071f679e2ce265e84598d6a43272e58654e768fb76f0e"
    }
}
HELPER=FIXED["physical_helper"]
FIELDS=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
POSITIVES=("complete-actual-HELD13-source-gate","complete-actual-six-view-admission",
           "synthetic-full30-original-comparator")
NEGATIVES=(
    "held-predecessor-still-refuses","truncated-six-view-report","appended-six-view-report",
    "nonbytes-six-view-report","failed-HELD13-status","omitted-HELD13-control",
    "changed-HELD13-input","HELD13-native-claim","unadmitted-production-object",
    "nonfresh-production-receipt","synthetic-missing-original-case",
    "ordinary-case-strict-numeric-difference","typed-case-strict-numeric-difference",
    "typed-case-wrong-producer",
)

def need(value,message):
    if not value:
        raise ValueError("Admitted observation SOURCE: "+message)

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


def pin_identity(pin):
    return {key:pin[key] for key in ("blob_sha","bytes","sha256")}

def verify_held_report(value,held_input):
    need(value["schema"]=="heptatorch.optimizer30.closed-generator-observation.source.v1"
         and value["status"]=="PASS_ACTUAL_HELD_FOUR_POSITIVE_NINE_NEGATIVE_SOURCE_CONTROLS_ONLY",
         "complete actual HELD13 success status")
    for key in ("actual_CPython","all_read_fixed_inputs_rechecked",
                "all_complete_historical_inputs_unchanged"):
        need(value[key] is True,"actual HELD13 true field "+key)
    for key in ("actual_native","actual_Torch","actual_HIA_compiler",
                "actual_optimizer_execution","actual_tensor_math",
                "production_comparison_enabled","original_compare_population_executed",
                "original_cases_modified","original_encoder_modified",
                "original_compare_population_modified","old_failed_workflow_reclassified",
                "numerical_qualification_granted","primary_present"):
        need(value[key] is False,"actual HELD13 false field "+key)
    need(value["complete_retention_errors"]==[],"complete actual HELD13 retention")
    expected=dict(positive_controls_passed=4,historical_pair_controls_passed=3,
                  synthetic_reverse_route_controls_passed=1,negative_controls_passed=9,
                  total_controls_passed=13)
    need(all(type(value[key]) is int and value[key]==number for key,number in expected.items()),
         "complete actual HELD13 exact control counts")
    need(value["input"]["identity"]==pin_identity(FIXED["held_input"])
         and value["complete_input_copy"]["identity"]==pin_identity(FIXED["held_input"]),
         "complete actual HELD13 fixed input identity")
    rows=value["complete_fixed_inputs"]
    need(type(rows) is list and len(rows)==9 and len({row["role"] for row in rows})==9
         and {row["role"]:row["pin"] for row in rows}==held_input["sources"],
         "complete actual HELD13 original fixed source roster")
    for row in rows:
        wanted=pin_identity(row["pin"])
        need(row["complete_original_fact"]["identity"]==wanted
             and row["complete_retained_copy"]["identity"]==wanted,
             "complete actual HELD13 original and copied source identities")
    compiled=value["complete_compiled_python"]
    wanted={row["path"]:row for row in held_input["sources"].values()
            if row["path"].endswith(".py")}
    need(type(compiled) is list and len(compiled)==8
         and len({row["path"] for row in compiled})==8
         and {row["path"]:row for row in compiled}==wanted,
         "complete actual HELD13 eight compiled Python inputs")
    positive=value["positive_controls"]
    negative=value["negative_controls"]
    labels=held_input["historical_pair_roles"]+["synthetic-second-case-route"]
    need(type(positive) is list and type(negative) is list
         and [row["control"] for row in positive]==labels
         and [row["control"] for row in negative]==held_input["negative_controls"]
         and len(positive)==4 and len(negative)==9
         and all(row["passed"] is True for row in positive+negative),
         "complete actual HELD13 thirteen control records")
    for ordinal,row in enumerate(positive):
        need(row["synthetic_route_fixture_only"] is (ordinal==3)
             and row["actual_new_native_or_Torch_observation"] is False
             and row["original_views_still_unequal"] is True
             and row["exact_projected_views_equal"] is True
             and len(row["complete_projection_receipts"])==2
             and all(receipt["entire_original_encoded_view_restored"] is True
                     and receipt["original_raw_case_unchanged"] is True
                     for receipt in row["complete_projection_receipts"]),
             "complete actual HELD13 source-only inverse receipts")
    need(all(row["actual_new_native_or_Torch_observation"] is False for row in negative),
         "complete actual HELD13 negative controls remain source-only")
    return dict(schema=value["schema"],status=value["status"],positive=4,negative=9,total=13,
                complete_input=pin_identity(FIXED["held_input"]),
                all_original_inputs_and_controls_bound=True)

def verify_single_binding(P,states):
    proof=P.decode(states["contract_derivation"][1])
    before=states["held_contract"][1]
    after=states["contract"][1]
    need(pin_identity(proof["before"])==pin_identity(FIXED["held_contract"])
         and pin_identity(proof["after"])==pin_identity(FIXED["contract"])
         and proof["before"]["complete_source"].encode("utf-8")==before
         and proof["after"]["complete_source"].encode("utf-8")==after,
         "both complete original and admitted contract endpoints")
    edits=proof["edits"]
    need(len(edits)==1 and edits[0]["before"]=="ADMITTED_REPLAY_REPORT = None\n",
         "exactly one unresolved global admission binding changes")
    edit=edits[0]
    offset=edit["offset_bytes"]
    old,new=edit["before"].encode(),edit["after"].encode()
    need(type(offset) is int and offset>=0 and before[offset:offset+len(old)]==old
         and before[:offset]+new+before[offset+len(old):]==after
         and after[offset:offset+len(new)]==new
         and after[:offset]+old+after[offset+len(new):]==before,
         "complete one-literal forward and inverse")
    old_tree,new_tree=ast.parse(before),ast.parse(after)
    bindings=[node for node in new_tree.body if isinstance(node,ast.Assign)
              and len(node.targets)==1 and isinstance(node.targets[0],ast.Name)
              and node.targets[0].id=="ADMITTED_REPLAY_REPORT"]
    need(len(bindings)==1 and ast.literal_eval(bindings[0].value)==FIXED["actual_six_view_report"],
         "the sole new literal is the complete fixed actual six-view pin")
    old_nodes=[node for node in old_tree.body if isinstance(node,(ast.FunctionDef,ast.ClassDef))]
    new_nodes=[node for node in new_tree.body if isinstance(node,(ast.FunctionDef,ast.ClassDef))]
    need(len(old_nodes)==len(new_nodes)==15
         and [node.name for node in old_nodes]==[node.name for node in new_nodes]
         and all(ast.dump(a,include_attributes=False)==ast.dump(b,include_attributes=False)
                 for a,b in zip(old_nodes,new_nodes,strict=True)),
         "all fifteen complete original function and class ASTs unchanged")
    tail=before[before.index(b"_TOKEN=object()\n"):]
    need(after.endswith(tail) and identity(tail)==proof["complete_unchanged_definition_tail"],
         "the entire original function/class byte section is unchanged")
    return dict(complete_forward=True,complete_inverse=True,edits=1,
                unchanged_top_level_definitions=15,complete_unchanged_definition_tail=identity(tail))

def synthetic_populations(C,Q,K,frames):
    pair=frames["failed_current_comparison_frames"]["pairs"][0]["complete_current_pair"]
    left0,right0=pair["complete_current_left_case"],pair["complete_current_right_case"]
    need(left0["id"]==right0["id"]==K.CASES[0]
         and left0["backend"]=="native" and right0["backend"]=="pinned-Torch",
         "fixed historical first-case source fixtures")
    left,right=[],[]
    for ordinal,name in enumerate(Q.CASE_NAMES):
        if name in K.CASES:
            a,b=copy.deepcopy(left0),copy.deepcopy(right0)
            a["id"]=b["id"]=name
        else:
            a=dict(id=name,facts=dict(source_fixture_only=True,
                ordinal=ordinal,strict_numeric_sentinel=1000+ordinal),assertions=[],errors=[])
            b=copy.deepcopy(a)
        left.append(a);right.append(b)
    return dict(population="optimizer",cases=left),dict(population="optimizer",cases=right)

def original_failure_frames(R,error):
    result=[]
    cursor=error.__traceback__
    while cursor is not None:
        if cursor.tb_frame.f_code is R.compare_population.__code__:
            local=cursor.tb_frame.f_locals
            result.append(dict(function="compare_population",
                filename=cursor.tb_frame.f_code.co_filename,line=cursor.tb_lineno,
                expected=copy.deepcopy(local.get("expected")),
                complete_original_partial_return=copy.deepcopy(local.get("complete")),
                complete_current_left_case=copy.deepcopy(local.get("a")),
                complete_current_right_case=copy.deepcopy(local.get("b")),
                complete_current_left_view=copy.deepcopy(local.get("left")),
                complete_current_right_view=copy.deepcopy(local.get("right"))))
        cursor=cursor.tb_next
    return result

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
    need(args.input.absolute()==root/PREFIX/"input.json","fixed admitted SOURCE input path")
    out=args.output.absolute()
    need(out.parent.resolve(strict=True)==out.parent and not out.exists()
         and not out.is_relative_to(root),"fresh complete SOURCE output outside repository")
    out.mkdir(exist_ok=False)
    P=helper(root)
    report=dict(schema="heptatorch.optimizer30.admitted-generator-observation.source.v1",
        status="ENTERED_ADMISSION_SOURCE",source_only=True,actual_CPython=True,
        actual_native=False,actual_Torch=False,actual_HIA_compiler=False,
        actual_optimizer_execution=False,actual_tensor_math=False,
        original_compare_population_executed=False,original_cases_modified=False,
        original_encoder_modified=False,original_compare_population_modified=False,
        old_failed_workflow_reclassified=False,numerical_qualification_granted=False,
        production_native_workflow_enabled=False,
        complete_fixed_inputs=[],complete_compiled_python=[],positive_controls=[],
        negative_controls=[],synthetic_population_executions=[],
        complete_retention_errors=[],primary_present=False)
    primary=None
    states={}
    input_state=None
    try:
        pin=dict(blob_sha=args.input_blob_sha,bytes=args.input_bytes,sha256=args.input_sha256)
        input_raw,input_fact=P.whole(args.input,pin)
        input_state=(pin,input_raw,input_fact)
        I=P.decode(input_raw)
        need(I["schema"]=="heptatorch.optimizer30.admitted-generator-observation.input.v1"
             and I["status"]=="SOURCE_CONTROLS_ONLY_NUMERICAL_QUALIFICATION_PENDING",
             "closed SOURCE-only admission input")
        need(I["positive_controls"]==list(POSITIVES) and I["negative_controls"]==list(NEGATIVES)
             and I["expected"]==dict(positive_controls=3,negative_controls=14,total_controls=17,
                 synthetic_population_count=30,compiled_python=11,
                 fixed_files_including_manifest=18),
             "exact finite admission SOURCE population")
        need(set(I["sources"])==set(FIXED)|{"program","actual_held_source_report"}
             and len({row["path"] for row in I["sources"].values()})==17
             and all(I["sources"][role]==pin for role,pin in FIXED.items()),
             "all exact unchanged source roles and two complete actual reports")
        need(I["limits"]==dict(complete_file_bytes=1048576,console_bytes=524288,
             execution_seconds=120,termination_grace_seconds=30),"unchanged SOURCE bounds")
        need(P.source_path(root,I["sources"]["program"]["path"])==
             Path(__file__).resolve(strict=True),"whole executing admission program bound")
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
        need(len(report["complete_compiled_python"])==11,"all eleven complete Python inputs compiled first")
        report["complete_single_binding_replay"]=verify_single_binding(P,states)
        held_input=P.decode(states["held_input"][1])
        held_value=P.decode(states["actual_held_source_report"][1])
        held_gate=verify_held_report(held_value,held_input)
        report["positive_controls"].append(dict(control=POSITIVES[0],passed=True,
            complete_actual_report=states["actual_held_source_report"][2],
            complete_validated_scope=held_gate))
        report["complete_actual_HELD13_gate"]=dict(
            pin=states["actual_held_source_report"][0],complete_fact=states["actual_held_source_report"][2],
            validated=held_gate)
        C=P.original_module(root,*states["original_common"][:2],"admitted_observation_original_common")
        Q=P.original_module(root,*states["original_cases"][:2],"admitted_observation_original_cases")
        R=P.original_module(root,*states["original_readback"][:2],"admitted_observation_original_readback")
        O=P.original_module(root,*states["original_observer"][:2],"admitted_observation_original_observer")
        H=P.original_module(root,*states["held_contract"][:2],"predecessor_held_observation_contract")
        K=P.original_module(root,*states["contract"][:2],"admitted_optimizer_observation_contract")
        need(H.ADMITTED_REPLAY_REPORT is None
             and K.ADMITTED_REPLAY_REPORT==FIXED["actual_six_view_report"]
             and len(Q.CASE_NAMES)==30 and len(set(Q.CASE_NAMES))==30,
             "held predecessor and exact admitted successor remain distinct")
        complete_actual=states["actual_six_view_report"][1]
        admission=K.admit_original_view_replay(C,complete_actual)
        need(admission.identity==pin_identity(FIXED["actual_six_view_report"])
             and C.encode(admission.complete_actual_report)==C.encode(C.decode(complete_actual)),
             "actual admission retains the entire actual six-view report")
        report["positive_controls"].append(dict(control=POSITIVES[1],passed=True,
            complete_actual_report=states["actual_six_view_report"][2],
            admitted_identity=admission.identity))
        report["complete_actual_six_view_gate"]=dict(pin=FIXED["actual_six_view_report"],
            complete_fact=states["actual_six_view_report"][2],admitted_identity=admission.identity)
        modules=dict(observer=O,optimizer_cases=Q)
        need(O.names("optimizer",modules)==list(Q.CASE_NAMES),
             "the complete original names guard supplies all thirty cases")
        frames=C.decode(states["frames"][1])
        frozen_frames=C.encode(frames)
        left,right=synthetic_populations(C,Q,K,frames)
        baseline=(C.encode(left),C.encode(right))
        unequal=[a["id"] for a,b in zip(left["cases"],right["cases"],strict=True)
                 if C.encode(Q.comparison_view(a))!=C.encode(Q.comparison_view(b))]
        need(unequal==list(K.CASES),"only both explicit typed source fixtures differ in raw view")
        report["synthetic_original_raw_unequal_case_names"]=unequal
        def invoke_population(label,a,b):
            before=(C.encode(a),C.encode(b))
            module_objects=dict(modules)
            retention={}
            record=dict(control=label,synthetic_source_population_only=True,
                actual_new_native_or_Torch_observation=False,
                original30_names=list(Q.CASE_NAMES),
                first_typed_case_is_fixed_historical_fixture=True,
                second_typed_case_is_id_only_synthetic_route_fixture=True,
                other28_are_explicit_scalar_SOURCE_fixtures=True,entered=False,returned=False)
            report["synthetic_population_executions"].append(record)
            record["complete_input_fixture"]=P.write(out/"controls"/(label+"-population.json"),
                                                    C.encode(dict(left=a,right=b)))
            pending=None
            try:
                record["entered"]=True
                complete=K.compare_population_versioned(C,R,a,b,modules,admission,retention)
                report["original_compare_population_executed"]=True
                record["original_compare_population_entered"]=True
                record["returned"]=True
                need(len(complete)==30 and all(row["exact"] is True for row in complete)
                     and [row["case"] for row in complete]==list(Q.CASE_NAMES),
                     "all thirty original comparator returns preserved")
                need(retention["status"]=="PASS_VERSIONED_COMPLETE_ORIGINAL30_COMPARISON"
                     and len(retention["complete_projection_receipts"])==4
                     and retention["complete_original_cases_unchanged"] is True
                     and retention["complete_retention_errors"]==[],
                     "complete successful versioned retention and four whole inverse receipts")
                record["complete_original_return"]=P.write(out/"controls"/(label+"-return.json"),
                                                           C.encode(complete))
                record["complete_return_count"]=len(complete)
            except BaseException as error:
                pending=error
                record["complete_error"]=error_value(error)
                record["complete_original_comparison_frames"]=original_failure_frames(R,error)
                record["original_compare_population_entered"]=bool(record["complete_original_comparison_frames"])
                if record["original_compare_population_entered"]:
                    report["original_compare_population_executed"]=True
            finally:
                try:
                    need((C.encode(a),C.encode(b))==before
                         and set(modules)==set(module_objects)
                         and all(modules[key] is value for key,value in module_objects.items()),
                         "all original input and module objects preserved by wrapper")
                    need(retention["complete_original_cases_unchanged"] is True
                         and retention["complete_retention_errors"]==[]
                         and retention["complete_actual_source_gate"]==admission.identity
                         and all(row["entire_original_encoded_view_restored"] is True
                                 and row["original_raw_case_unchanged"] is True
                                 for row in retention["complete_projection_receipts"]),
                         "complete wrapper retention is valid on success and failure")
                    record["complete_inputs_and_module_objects_unchanged"]=True
                    record["complete_retention"]=P.write(out/"controls"/(label+"-retention.json"),
                                                         C.encode(retention))
                    record["complete_execution"]=P.write(out/"controls"/(label+"-execution.json"),
                                                         C.encode(record))
                except BaseException as error:
                    report["complete_retention_errors"].append(dict(
                        stage=label+"-complete-wrapper-retention",complete_error=error_value(error)))
                    if pending is None:
                        pending=error
                    else:
                        pending.add_note("SOURCE complete retention also failed: "+str(error))
            if pending is not None:
                raise pending
            return record
        positive=invoke_population("synthetic-full30-original-comparator",left,right)
        report["positive_controls"].append(dict(control=POSITIVES[2],passed=True,
            synthetic_source_population_only=True,complete_execution=positive["complete_execution"],
            actual_new_native_or_Torch_observation=False,
            complete_original_comparator_return_count=30))
        def reject(label,fixtures,call,expected):
            saved=P.write(out/"controls"/(label+"-negative-fixture.json"),C.encode(fixtures))
            try:
                call()
            except ValueError as error:
                need(str(error)==expected,"intended exact rejection for "+label)
                report["negative_controls"].append(dict(control=label,passed=True,
                    complete_fixture_file=saved,expected_error=expected,
                    complete_actual_error=error_value(error),
                    synthetic_source_control_only=True,actual_new_native_or_Torch_observation=False))
            else:
                raise ValueError("Admitted observation SOURCE: required rejection did not occur: "+label)
        reject("held-predecessor-still-refuses",dict(actual_report=FIXED["actual_six_view_report"]),
               lambda:H.admit_original_view_replay(C,complete_actual),
               "Closed optimizer observation: HELD until the complete actual six-view SOURCE report is pinned")
        reject("truncated-six-view-report",dict(report_bytes_hex=complete_actual[:-1].hex()),
               lambda:K.admit_original_view_replay(C,complete_actual[:-1]),
               "Closed optimizer observation: complete fixed actual original-view report")
        reject("appended-six-view-report",dict(report_bytes_hex=(complete_actual+b"\n").hex()),
               lambda:K.admit_original_view_replay(C,complete_actual+b"\n"),
               "Closed optimizer observation: complete fixed actual original-view report")
        reject("nonbytes-six-view-report",dict(report_text=complete_actual.decode()),
               lambda:K.admit_original_view_replay(C,complete_actual.decode()),
               "Closed optimizer observation: complete fixed actual original-view report")
        bad=copy.deepcopy(held_value);bad["status"]="FAIL_HELD_CLOSED_GENERATOR_SOURCE_CONTROLS"
        reject("failed-HELD13-status",bad,lambda:verify_held_report(bad,held_input),
               "Admitted observation SOURCE: complete actual HELD13 success status")
        bad=copy.deepcopy(held_value);bad["negative_controls"].pop()
        reject("omitted-HELD13-control",bad,lambda:verify_held_report(bad,held_input),
               "Admitted observation SOURCE: complete actual HELD13 thirteen control records")
        bad=copy.deepcopy(held_value);bad["input"]["identity"]["sha256"]="0"*64
        reject("changed-HELD13-input",bad,lambda:verify_held_report(bad,held_input),
               "Admitted observation SOURCE: complete actual HELD13 fixed input identity")
        bad=copy.deepcopy(held_value);bad["actual_native"]=True
        reject("HELD13-native-claim",bad,lambda:verify_held_report(bad,held_input),
               "Admitted observation SOURCE: actual HELD13 false field actual_native")
        reject("unadmitted-production-object",dict(admission=None),
               lambda:K.compare_population_versioned(C,R,left,right,modules,None,{}),
               "Closed optimizer observation: the pinned actual six-view gate is mandatory for production comparison")
        reject("nonfresh-production-receipt",dict(receipt={"already_used":True}),
               lambda:K.compare_population_versioned(C,R,left,right,modules,admission,{"already_used":True}),
               "Closed optimizer observation: fresh complete versioned receipt")
        bad=copy.deepcopy(right);bad["cases"].pop()
        reject("synthetic-missing-original-case",bad,
               lambda:invoke_population("synthetic-missing-original-case",left,bad),
               "Unified training source: complete source-owned comparison population and exact order")
        bad=copy.deepcopy(right);bad["cases"][0]["facts"]["strict_numeric_sentinel"]+=1
        reject("ordinary-case-strict-numeric-difference",bad,
               lambda:invoke_population("ordinary-case-strict-numeric-difference",left,bad),
               "Unified training source: complete exact native and original Torch comparison optimizer/"+Q.CASE_NAMES[0])
        bad=copy.deepcopy(right)
        data=bad["cases"][21]["facts"]["parameter_after"]["logical_hex"]
        need(type(data) is str and len(data)>0,"complete historical logical byte string")
        bad["cases"][21]["facts"]["parameter_after"]["logical_hex"]=data[:-1]+("1" if data[-1]!="1" else "0")
        reject("typed-case-strict-numeric-difference",bad,
               lambda:invoke_population("typed-case-strict-numeric-difference",left,bad),
               "Unified training source: complete exact native and original Torch comparison optimizer/"+K.CASES[0])
        bad=copy.deepcopy(right)
        old_slot=bad["cases"][21]["facts"]["optimizer_state"]["state"]["ordered_mapping"][0][1][
            "ordered_mapping"][3][1]["ordered_mapping"][1]
        old_slot[1]=left["cases"][21]["facts"]["optimizer_state"]["state"]["ordered_mapping"][0][1][
            "ordered_mapping"][3][1]["ordered_mapping"][1][1]
        reject("typed-case-wrong-producer",bad,
               lambda:invoke_population("typed-case-wrong-producer",left,bad),
               "Closed optimizer observation: complete generator repr and exact backend producer")
        need([row["control"] for row in report["positive_controls"]]==list(POSITIVES)
             and [row["control"] for row in report["negative_controls"]]==list(NEGATIVES)
             and C.encode(frames)==frozen_frames and (C.encode(left),C.encode(right))==baseline
             and H.ADMITTED_REPLAY_REPORT is None
             and K.ADMITTED_REPLAY_REPORT==FIXED["actual_six_view_report"]
             and report["complete_retention_errors"]==[],
             "complete fixed17 SOURCE population and original inputs unchanged")
        executions=report["synthetic_population_executions"]
        need([row["control"] for row in executions]==[
                "synthetic-full30-original-comparator","synthetic-missing-original-case",
                "ordinary-case-strict-numeric-difference","typed-case-strict-numeric-difference",
                "typed-case-wrong-producer"]
             and [row["returned"] for row in executions]==[True,False,False,False,False]
             and all(row["complete_inputs_and_module_objects_unchanged"] is True
                     and "complete_retention" in row and "complete_execution" in row
                     for row in executions)
             and all(len(row["complete_original_comparison_frames"])==1 for row in executions[1:]),
             "all five real wrapper executions and exact original comparator failure frames retained")
        report.update(status="PASS_ACTUAL_ADMISSION_THREE_POSITIVE_FOURTEEN_NEGATIVE_SOURCE_ONLY",
            positive_controls_passed=3,negative_controls_passed=14,total_controls_passed=17,
            actual_original_comparator_synthetic_successful_comparisons=30,
            synthetic_population_execution_count=len(executions),
            complete_compiled_python_count=len(report["complete_compiled_python"]),
            fixed_files_including_manifest=len(states)+1,all_complete_historical_inputs_unchanged=True,
            exact_original_names_guard_executed=True,original_HELD13_report_required_before_wrapper=True,
            actual_six_view_report_required_before_wrapper=True,
            native_and_Torch_producer_modules_imported=False)
    except BaseException as error:
        primary=error
        report["status"]="FAIL_ADMITTED_GENERATOR_OBSERVATION_SOURCE_CONTROLS"
        report["complete_error"]=error_value(error)
    finally:
        try:
            if input_state is not None:
                pin,raw,fact=input_state
                again,current=P.whole(args.input,pin)
                need(again==raw and current==fact,"whole admission input manifest unchanged")
            for fixed,raw,fact in states.values():
                again,current=P.whole(P.source_path(root,fixed["path"]),fixed)
                need(again==raw and current==fact,"whole fixed input and physical facts unchanged")
            report["all_read_fixed_inputs_rechecked"]=True
        except BaseException as error:
            report["complete_retention_errors"].append(error_value(error))
            if primary is None:
                primary=error
        report["primary_present"]=primary is not None
        if primary is not None:
            report["status"]="FAIL_ADMITTED_GENERATOR_OBSERVATION_SOURCE_CONTROLS"
        saved=P.encode(report)
        P.write(out/"source-report.json",saved)
        P.emit(saved,"admitted-generator-observation-source-report")
    if primary is not None:
        raise primary

if __name__=="__main__":
    main()
