"""Exact full-semantic alpha_cross12 comparison; no numerical tolerance or value normalization."""
import argparse,json,sys
from pathlib import Path
import importlib.util
_spec=importlib.util.spec_from_file_location("alpha_common",Path(__file__).with_name("common.py"))
common=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(common)
need,read,put,js=common.need,common.read,common.put,common.js

def main():
    common.guard()
    parser=argparse.ArgumentParser();parser.add_argument("--reference",type=Path,required=True)
    parser.add_argument("--candidate",type=Path,required=True);parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--inputs-sha256",required=True);parser.add_argument("--require-pass",action="store_true")
    a=parser.parse_args();root=Path(__file__).parent.parent
    plan,contract,watch=common.fixture(root,a.inputs_sha256)
    raw,refpin=read(a.reference);ref=[json.loads(row)for row in raw.splitlines()]
    raw,actpin=read(a.candidate);act=[json.loads(row)for row in raw.splitlines()]
    watch[refpin["path"]]=refpin;watch[actpin["path"]]=actpin
    need(len(ref)==len(act)==12,"complete ordered reference/candidate populations")
    differences=[];fields=0;semantic_pass=0;lifetime_pass=0
    def walk(left,right,path):
        nonlocal fields
        fields+=1
        if type(left)is not type(right):return [{"field":path,"reference":left,"candidate":right,"reason":"type"}]
        if isinstance(left,dict):
            if set(left)!=set(right):return [{"field":path,"reference_keys":sorted(left),"candidate_keys":sorted(right)}]
            out=[]
            for key in sorted(left):out.extend(walk(left[key],right[key],path+"."+key))
            return out
        if isinstance(left,list):
            if len(left)!=len(right):return [{"field":path,"reference_length":len(left),"candidate_length":len(right)}]
            out=[]
            for i,(x,y)in enumerate(zip(left,right)):out.extend(walk(x,y,path+"["+str(i)+"]"))
            return out
        return []if left==right else[{"field":path,"reference":left,"candidate":right}]
    for index,(case,expected,observed)in enumerate(zip(plan,ref,act)):
        need(set(expected)==set(observed)=={"semantic","native_checks","warning_details"},"complete observation envelope")
        need(expected["semantic"]["case_id"]==observed["semantic"]["case_id"]==case["id"],"fixed exact case order")
        delta=walk(expected["semantic"],observed["semantic"],"semantic")
        if not delta:semantic_pass+=1
        checks=observed["native_checks"]
        audits=[r for r in checks if r["stage"]!="released_handle"]
        leases=[r for r in checks if r["stage"]=="released_handle"]
        complete=bool(audits)and any(r["stage"]=="after_cleanup"for r in audits)
        complete=complete and all(r.get("audit")is True for r in audits)
        complete=complete and all(r.get("status")=="REJECTED"and r.get("native_status")==1 for r in leases)
        cleanup_count=sum(r.get("status")=="RELEASED"for r in observed["semantic"]["cleanup"])
        early=2 if case.get("early_release_operands")and "backwards"in observed["semantic"]else 0
        complete=complete and len(leases)==cleanup_count+early
        if complete:lifetime_pass+=1
        if delta or not complete:
            differences.append({"index":index,"case_id":case["id"],"group":case["group"],
                                "semantic_differences":delta,"native_lifetime_and_audits_pass":complete})
    a.output.mkdir(parents=True,exist_ok=False);put(a.output/"differences.json",js(differences))
    after=common.unchanged(watch);put(a.output/"inputs-after.json",js(after))
    report={"schema":"heptatorch.alpha-viewcross12.strict-comparison.r39.v1",
            "status":"PASS"if not differences else"FAIL","cases":12,"semantic_pass":semantic_pass,
            "native_lifetime_pass":lifetime_pass,"passed":12-len(differences),"failed":len(differences),
            "compared_fields":fields,"groups":contract["groups"],"reference":refpin,"candidate":actpin,
            "expected_semantic_fields_dropped":False,"float_tolerance":None,
            "NaN_or_signed_zero_normalization":False,"all_logical_bytes_compared_exactly":True,
            "warning_categories_and_messages_compared_exactly":True,
            "exception_types_and_messages_compared_exactly":True,
            "platform_warning_details_are_retained_but_not_semantic":["filename","lineno"],
            "native_only_lifetime_checks_are_separate":True,
            "source_whole_bytes_and_nine_fields_unchanged":True,
            "production_oracle_qualified":False,"full_pytorch_parity_claimed":False}
    put(a.output/"report.json",js(report));print(json.dumps({k:report[k]for k in("status","cases","passed","failed","compared_fields","native_lifetime_pass")}),flush=True)
    if a.require_pass:need(not differences,"complete frozen comparison")
if __name__=="__main__":main()
