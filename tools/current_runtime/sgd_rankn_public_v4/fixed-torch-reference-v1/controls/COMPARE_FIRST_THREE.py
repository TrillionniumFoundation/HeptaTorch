#!/usr/bin/env python3
"""Compare exact captured HIA reports with independently executed fixed Torch.
This reader does not rerun either model and does not claim raw Owner decoding.
"""
import argparse,hashlib,json,os,resource,signal,time
from pathlib import Path
SOURCE={
 0:(175415,"685f8320118e5278fa9dfbe3ce537933636aadebe6449eb7751edcc3ac17132e"),
 1:(184112,"9ef247180262a44351728580e52d4a1c0f18877e967d5b0417af96ac4a8505a3"),
 2:(184775,"a7655eb7f4cac2dbcc18434c6025a6f5e3e4859b3e0562d93aab7600bdb6cf00")}
REF=(10679,"33991a5e12040224ac81a02624fdabfe4e4bf38b303a3e6c65a417881d899dd8")
TERMINAL=(1500,"7586871736043c037afeabfb76d2508c057a311c03e2a54e5db4478f926b357a")
CASES=(37254,"5128ca6a166dca9287937e4af118f564516bf8caf53e608a11490e1303330aa7")
LABELS={"undefined-gradient-no-op":"undefined-gradient","candidate-version4-plain":"plain",
 "momentum-first":"momentum-first","momentum-continued-dampening":"momentum-continued",
 "nesterov-first":"nesterov-first","decay-maximize-first":"decay-maximize-first"}
def need(ok,s):
    if not ok:raise AssertionError(s)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def fixed(p,w):
    b=p.read_bytes();need((len(b),hashlib.sha256(b).hexdigest())==w,"fixed complete "+str(p));return b
def enc(d):return (json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--root",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
    signal.alarm(120);os.nice(max(0,19-os.nice(0)));start=time.monotonic()
    a.output.mkdir(parents=True,exist_ok=False)
    d=dict(schema="heptatorch.rankn-sgd.actual-captured-hia-torch-comparison.v1",status="STARTED",
      population_cases=[0,1,2],all_28_source_cases_passed=False,raw_owner_reader_executed=False,
      HIA_model_rerun=False,Torch_rerun=False,native_executed=False,
      full_SOURCE_admission=False,new_declaration_qualification=False,
      scope="Exact fields in frozen actual observer reports; their original complete buffers and traces remain in separate capsules.",
      inputs=[],comparisons=[],mismatches=[])
    refroot=a.root/"fixed-torch-reference-v1/actual-v1"
    rb=fixed(refroot/"result/REPORT.json",REF);rr=json.loads(rb)
    tb=fixed(refroot/"process/TERMINAL.json",TERMINAL);term=json.loads(tb)
    need(rr["status"]=="PASS_ALL_28_ACTUAL_FIXED_TORCH_CASES_ONLY" and len(rr["cases"])==28,"complete actual reference")
    need(term["exit_code"]==0 and not term["timed_out"] and term["stdout_EOF"] and term["stderr_EOF"] and term["reaped"] and term["process_group_gone"],"actual reference terminal")
    cb=fixed(a.root/"controls/CASES.json",CASES);spec=json.loads(cb)
    d["inputs"]=[dict(role="reference-report",**pin(rb)),dict(role="reference-terminal",**pin(tb)),dict(role="predeclared-cases",**pin(cb))]
    def compare(label,left,right):
        row=dict(label=label,HIA=left,Torch=right,equal=left==right)
        d["comparisons"].append(row)
        if not row["equal"]:d["mismatches"].append(row)
    for i,sp in SOURCE.items():
        sb=fixed(a.root/("case-%02d-v4/result/REPORT.json"%i),sp);src=json.loads(sb)
        need(src["status"]=="PASS_PREDECLARED_FINITE_PUBLIC_SOURCE_COHORT_ONLY" and len(src["observations"])==15,"complete actual source cohort")
        need(src["original_external_callees_executed"]==[],"no host cuts")
        rp=rr["cases"][i]["report"];rb2=fixed(refroot/("result/case-%02d.json"%i),(rp["bytes"],rp["sha256"]));ref=json.loads(rb2)
        need(src["spec"]==ref["exact_source_fixture_spec"]==spec["cases"][i],"whole fixed case relation")
        d["inputs"].extend([dict(role="HIA-case",case=i,**pin(sb)),dict(role="Torch-case",case=i,**pin(rb2))])
        pn=str(src["fixture"]["parameter"]);gn=str(src["fixture"]["gradient"])
        snaps={x["label"]:x["values"] for x in src["snapshots"]}
        need(len(snaps)==len(src["snapshots"])==14,"full unique source snapshot population")
        need({x["label"] for x in ref["scenarios"]}==set(LABELS) and len(ref["scenarios"])==6,"exact reference scenarios")
        for obs in ref["scenarios"]:
            label=obs["label"];sv=snaps[LABELS[label]];roles={"parameter":pn,"gradient":gn}
            if obs["after"]["buffer"] is not None:
                other=set(sv)-{pn,gn};need(len(other)==1,"one actual distinct momentum node");roles["buffer"]=next(iter(other))
            else:need(set(sv)=={pn,gn},"no hidden source buffer snapshot")
            for role,node in roles.items():
                s=sv[node];t=obs["after"][role];base="%02d/%s/%s"%(i,label,role)
                for sk,tk in (("shape","shape"),("strides","strides"),("rank","rank"),("dtype","dtype_code"),("count","numel"),("logical_bits","logical_bits")):
                    compare(base+"/"+sk,s[sk],t[tk])
                if role!="buffer":
                    previous="momentum-first" if label=="momentum-continued-dampening" else "fixture"
                    compare(base+"/version_delta",s["version"]-snaps[previous][node]["version"],t["version"]-obs["before"][role]["version"])
                elif label=="momentum-continued-dampening":
                    compare(base+"/version_delta",s["version"]-snaps["momentum-first"][node]["version"],t["version"]-obs["before"][role]["version"])
                else:compare(base+"/new_buffer_version",s["version"],t["version"])
            need(obs["step_return_is_none"] and obs["gradient_object_identity_retained"],"actual Torch identity/return")
        for obs in ref["configuration_errors"]:
            need(obs["exception"]["type"]=="ValueError","actual Torch API error class")
            source=[x for x in src["observations"] if x["label"]==obs["label"]]
            need(len(source)==1 and source[0]["reply_words"][3]==7,"source config status relation")
    d["comparison_count"]=len(d["comparisons"]);d["mismatch_count"]=len(d["mismatches"])
    d["status"]="PASS_ALL_CAPTURED_FIELDS_OF_THREE_COMPLETE_CASES" if not d["mismatches"] else "FAIL_ACTUAL_CAPTURED_DIFFERENCES"
    d["elapsed_seconds"]=time.monotonic()-start;d["program"]=pin(Path(__file__).read_bytes())
    out=enc(d);p=a.output/"REPORT.json"
    with p.open("xb") as f:f.write(out);f.flush();os.fsync(f.fileno())
    need(p.read_bytes()==out,"whole output readback");signal.alarm(0)
    print(json.dumps(dict(status=d["status"],comparisons=d["comparison_count"],mismatches=d["mismatch_count"],report=pin(out)),sort_keys=True),flush=True)
    return 0 if not d["mismatches"] else 1
if __name__=="__main__":raise SystemExit(main())
