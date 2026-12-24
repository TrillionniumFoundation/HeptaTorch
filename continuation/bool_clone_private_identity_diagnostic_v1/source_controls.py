#!/usr/bin/env python3
"""Pure format/derivation SOURCE controls for unchanged-private-boundary diagnostics."""
import copy
from pathlib import Path
import types

PROOF = {
    "path": "continuation/bool_clone_private_identity_diagnostic_v1/diagnostic-derivation.json",
    "blob_sha": "90479ad34b8af9d627f9a995537886b0612c0574",
    "bytes": 10425,
    "sha256": "eb5d31cea2adebe6ce759f67d33d56621c3f0da6a76836a8f9cac6c17556f882"
}
UPDATES = dict(ATEN_CPU_CAPABILITY="avx2",OMP_NUM_THREADS="1",
               MKL_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")


def source_controls(A,custody,root):
    root=Path(root).absolute()
    proof=A.decode(custody.read(root/PROOF["path"],PROOF))
    A.need(proof["schema"]=="heptatorch.bool-clone.private-identity-diagnostic.literal-derivation.v1"
           and len(proof["complete_literal_edits"])==3,
           "exact complete three-literal diagnostic derivation")
    before=custody.read(root/proof["original"]["path"],proof["original"])
    after=custody.read(root/proof["candidate"]["path"],proof["candidate"])
    text=before.decode("utf-8")
    for edit in proof["complete_literal_edits"]:
        A.need(text.count(edit["before"])==1,"unique complete original literal")
        text=text.replace(edit["before"],edit["after"])
    A.need(text.encode("utf-8")==after,"all original reference bytes preserved outside three literals")
    for edit in reversed(proof["complete_literal_edits"]):
        A.need(text.count(edit["after"])==1,"unique complete reverse literal")
        text=text.replace(edit["after"],edit["before"])
    A.need(text.encode("utf-8")==before,"whole original reference recovered exactly")
    initial_input=A.decode(custody.read(root/proof["original_input"]["path"],proof["original_input"]))
    actual_input=A.decode(custody.read(root/proof["candidate_input"]["path"],proof["candidate_input"]))
    expected=copy.deepcopy(initial_input)
    expected["programs"]["reference"]=proof["candidate"]
    A.need(A.same(expected,actual_input),"only diagnostic reference program pin changes in full input")
    for role in ("unchanged_parent","unchanged_private_boundary","unchanged_24_cases","unchanged_24_selection"):
        pin=proof[role]
        custody.read(root/pin["path"],pin)
    private=custody.read(root/proof["unchanged_private_boundary"]["path"],
                         proof["unchanged_private_boundary"]).decode("utf-8")
    A.need(private.count(proof["original_guard_expression"])==1
           and 'ENVIRONMENT_UPDATES={"ATEN_CPU_CAPABILITY":"avx2","OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1","OPENBLAS_NUM_THREADS":"1"}' in private
           and A.same(proof["environment_updates"],UPDATES),"entire original guard and four updates unchanged")
    F=A.load_module(after,root/proof["candidate"]["path"],"actual_clone_traceback_diagnostic_source")
    rows=[]
    def check(name,left,right,wanted):
        actual=F.process_identity_differences(left,right)
        A.need(A.same(actual,wanted),"complete typed diagnostic difference "+name)
        rows.append(dict(name=name,left=left,right=right,expected=wanted,actual=actual,
                         comparison_complete=True))
    check("unchanged",dict(a=[1,"x",True,None]),dict(a=[1,"x",True,None]),[])
    check("nested-value",dict(environment=dict(X="a")),dict(environment=dict(X="b")),
          [dict(path=["environment","X"],kind="value",left="a",right="b")])
    check("extra-key",{},dict(extra="x"),
          [dict(path=["extra"],kind="presence",left_present=False,right_present=True,right="x")])
    check("missing-key",dict(extra="x"),{},
          [dict(path=["extra"],kind="presence",left_present=True,right_present=False,left="x")])
    check("argv-item",dict(argv=["python","-I"]),dict(argv=["python","-B"]),
          [dict(path=["argv",1],kind="value",left="-I",right="-B")])
    check("argv-length",dict(argv=["python"]),dict(argv=["python","-I"]),
          [dict(path=["argv",1],kind="presence",left_present=False,right_present=True,right="-I")])
    check("typed-integer",dict(pid=1),dict(pid=True),
          [dict(path=["pid"],kind="type",left_type="int",right_type="bool",left=1,right=True)])
    initial=dict(pid=17,ppid=11,argv=["fixed-python","-I","-B","fixed-script"],
                 environment=dict(PATH="/bin:/usr/bin",LANG="C.UTF-8",LC_ALL="C.UTF-8"))
    expected=dict(initial,environment=dict(initial["environment"],**UPDATES))
    matrices=[]
    for name,receipt,actual,wanted in (
        ("unchanged-explicit-updates",copy.deepcopy(expected),copy.deepcopy(expected),(True,True)),
        ("receipt-script-difference",dict(expected,script={"path":"receipt-script"}),
         dict(expected,script={"path":"actual-script"}),(False,False)),
        ("unexpected-environment",dict(expected,environment=dict(expected["environment"],EXTRA="value")),
         dict(expected,environment=dict(expected["environment"],EXTRA="value")),(True,False))):
        frozen=copy.deepcopy((initial,receipt,actual,UPDATES))
        result=F.process_identity_diagnostic(initial,receipt,actual,UPDATES)
        A.need(A.same((result["receipt_matches_actual"],result["actual_matches_expected"]),wanted)
               and A.same(result["initial_process"],initial)
               and A.same(result["receipt_actual_process"],receipt)
               and A.same(result["actual_process"],actual)
               and A.same(result["expected_process"],expected)
               and A.same((initial,receipt,actual,UPDATES),frozen),
               "complete immutable diagnostic inputs and original two comparisons")
        matrices.append(dict(name=name,expected_comparisons=list(wanted),complete_result=result))
    custody.stable()
    return dict(schema="heptatorch.bool-clone.private-identity-diagnostic.source-controls.v1",
                status="PASS_COMPLETE_PRIVATE_IDENTITY_DIAGNOSTIC_SOURCE_ONLY",
                complete_derivation=PROOF,complete_format_controls=rows,
                complete_process_matrices=matrices,total=10,format_controls=7,process_matrices=3,
                original_guard_and_four_updates_unchanged=True,
                complete_original_input_unchanged_except_reference_pin=True,
                actual_CPython=True,actual_Torch=False,actual_HIA=False,
                actual_process_identity_observed=False,qualification=False)
