#!/usr/bin/env python3
"""Independently verify full shard inputs, population, and frozen strict diffs."""
import argparse,ast,hashlib,json,sys,time
from pathlib import Path

def need(value,message):
    if not value:raise ValueError(message)
def pin(path):
    path=Path(path)
    need(path.is_file() and not any(x.is_symlink() for x in (path,*path.parents)),"regular input: "+str(path))
    digest=hashlib.sha256()
    with path.open("rb") as stream:
        while chunk:=stream.read(1048576):digest.update(chunk)
    return {"bytes":path.stat().st_size,"sha256":digest.hexdigest()}
def read(path):
    return json.loads(Path(path).read_text(),parse_constant=lambda value:(_ for _ in ()).throw(ValueError(value)))
def save(path,value):
    path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ("execution","basis","output"):p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args();root=a.execution.resolve(strict=True);basis=a.basis.resolve(strict=True);out=a.output.absolute()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"use -I -S -B")
    need(not out.exists(),"fresh output")
    started=time.monotonic();execution_pin=pin(root/"RESULT.json");execution=read(root/"RESULT.json")
    report={"schema":"heptatorch.frozen-cast-independent-evidence-review.r50.v1","status":"RUNNING",
      "execution":{"path":str(root),"result":execution_pin},"reviewer":pin(Path(__file__).resolve()),
      "native_executed":False,"original_128_case_session_qualification":False,
      "whole_owner_wire_qualification":False,"full_pytorch_rewrite_complete":False,"shards":[]}
    try:
        rows=execution["shards"];need([r["index"] for r in rows]==list(range(len(rows))),"ordered shards")
        if execution["schema"]=="heptatorch.sequential-shard-recovery.r50.v1":
            targets=[Path(r["result_path"]).parent for r in rows];prior=execution["prior"]
            need(pin(Path(prior["path"])/"RESULT.json")==prior["result"],"original failure record unchanged")
        elif execution["schema"]=="heptatorch.frozen-cast-parallel.r50.v1":
            targets=[root/("shard-%03d"%r["index"]) for r in rows]
        else:raise ValueError("unsupported execution")
        need(execution["status"] in ("PASS","FAIL_DIFFERENCES") and execution["case_coverage_complete"],"complete execution")
        children=[read(t/"RESULT.json") for t in targets];first=children[0];watched=first["watched_inputs"]
        need(all(str(basis/n) in watched for n in ("PLAN.json","REFERENCE_OBSERVATIONS.json","STRICT_COMPARER.py")),"fixed basis watched")
        before={n:pin(n) for n in watched};need(before==watched,"all actual inputs before review")
        report.update(watched_inputs=watched,watched_input_count=len(watched))
        for r,t,c in zip(rows,targets,children):
            need(pin(t/"RESULT.json")==r["result"],"child result pin")
            need(c["watched_inputs"]==watched and c["inputs_unchanged"] is True,"identical full watched inputs")
            need(c["native"]==first["native"] and c["client"]==execution["client"],"same image and client")
            need(c["status"] in ("PASS","FAIL_DIFFERENCES") and r["exit_code"]==(0 if c["status"]=="PASS" else 1),"child status and exit")
            need(c["case_ids"]==r["case_ids"] and c["counts"]["observed"]==len(r["case_ids"]),"exact complete child cases")
            need(all(b["status"]=="PASS_CLEANUP" and b["audit_after_release"] and b["exit_code"]==0 for b in c["batches"]),"actual cleanup audits")
            entry={"index":r["index"],"path":str(t),"result":pin(t/"RESULT.json"),"case_ids":r["case_ids"],"evidence":{},"inputs_identical":True}
            for filename,key in (("OBSERVATIONS.json","observations"),("DIFFERENCES.json","differences"),("CHECKPOINTS.json","checkpoints")):
                current=pin(t/filename);need(current=={k:c[key][k] for k in ("bytes","sha256")},"child evidence pin")
                entry["evidence"][filename]=current
            report["shards"].append(entry)
        report["status"]="INPUTS_AND_EVIDENCE_VERIFIED";save(out,report)
        plan=read(basis/"PLAN.json")["cases"];population=execution["population"]
        ids=[c["id"] for c in plan if population=="all3043" or c["source"] in ("float16","bfloat16") and (c["rank"]<=4 if population=="half318" else c["rank"]>4)]
        need(len(ids)=={"half318":318,"highrank196":196,"all3043":3043}[population],"fixed population")
        nodes=[n for n in ast.parse((basis/"STRICT_COMPARER.py").read_text()).body if isinstance(n,ast.FunctionDef) and n.name=="diff"]
        need(len(nodes)==1,"one original strict comparer")
        namespace={};exec(compile(ast.Module(body=nodes,type_ignores=[]),"original-frozen-comparer","exec"),namespace)
        expected=read(basis/"REFERENCE_OBSERVATIONS.json")
        need(len(expected)==len(plan)==3043 and [x["case_id"] for x in expected]==list(range(3043)),"complete original reference")
        observed=[];differences=[];matched=[]
        for r,t,c,e in zip(rows,targets,children,report["shards"]):
            obs=read(t/"OBSERVATIONS.json");need([x["case_id"] for x in obs]==r["case_ids"],"ordered observations")
            delta=[]
            for x in obs:
                i=x["case_id"];fields=namespace["diff"](expected[i],x)
                if fields:delta.append({"case_id":i,"case":plan[i],"fields":fields})
                else:matched.append(i)
            need(delta==read(t/"DIFFERENCES.json"),"independent exact strict differences")
            need(c["counts"]["matched"]==len(obs)-len(delta) and c["counts"]["mismatched"]==len(delta) and c["counts"]["fields"]==sum(len(x["fields"]) for x in delta),"recomputed child counts")
            e.update(strict_diff_recomputed=True,matched=len(obs)-len(delta),mismatched=len(delta))
            observed+=obs;differences+=delta
        need([x["case_id"] for x in observed]==ids and len(set(ids))==len(ids),"complete ordered unique IDs")
        need(observed==read(root/"OBSERVATIONS.json") and differences==read(root/"DIFFERENCES.json"),"exact aggregate evidence")
        need(execution["observed"]==len(ids) and execution["matched"]==len(ids)-len(differences) and execution["mismatched"]==len(differences),"aggregate counts")
        need({n:pin(n) for n in watched}==before==watched,"all actual pins after review")
        need(pin(root/"RESULT.json")==execution_pin,"unchanged execution")
        report.update(status="PASS_EVIDENCE_REVIEW",suite_status=execution["status"],population=population,
          observed=len(ids),matched=len(ids)-len(differences),mismatched=len(differences),
          strict_differing_fields=sum(len(x["fields"]) for x in differences),case_ids=ids,matched_case_ids=matched,
          full_population_match=not differences,comparer=pin(basis/"STRICT_COMPARER.py"),reference=pin(basis/"REFERENCE_OBSERVATIONS.json"),
          native=first["native"],all_actual_pins_match_before_and_after=True,independent_strict_comparison=True,
          aggregate_observations=pin(root/"OBSERVATIONS.json"),aggregate_differences=pin(root/"DIFFERENCES.json"))
    except Exception as error:report.update(status="FAIL_EVIDENCE_REVIEW",error={"type":type(error).__name__,"message":str(error)})
    report["elapsed_seconds"]=time.monotonic()-started;save(out,report)
    print(json.dumps({k:report.get(k) for k in ("status","suite_status","observed","matched","mismatched","error")}),flush=True)
    return 0 if report["status"]=="PASS_EVIDENCE_REVIEW" else 1
if __name__=="__main__":raise SystemExit(main())

