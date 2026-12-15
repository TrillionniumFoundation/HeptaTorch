#!/usr/bin/env python3
"""Verify the original CI API/log boundary; artifact records remain uncollected."""
from pathlib import Path
import argparse,hashlib,json,re
PINS={
"terminal.json":(270773,"111044259b09bb0e6352168e233d99fec53b73e5cec863fc15fd767ea03f88a8"),
"reference.json":(511658,"b0c597e542fe218dda0f9910abd361d91f22d9809fdabf5205a0fbed69fab392")}
HEAD="aab486d790bab6ac3b0c4edc97c97c36b1b9e6c8"
LOG=(216820,"e9edd19ba9a89aa32fd67e6f08c6ab5e2c07ad87951511cf3c7c74ce6d884227","02eeb931e41160b7d63352c857053f4387129927")
def need(v,m):
    if not v:raise AssertionError(m)
def identity(b):
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),
      git_blob_sha1=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def pairs(items):
    d={}
    for k,v in items:
        need(k not in d,"no duplicate JSON key");d[k]=v
    return d
def decode(t):return json.loads(t,object_pairs_hook=pairs)
def emit(p,v):p.write_text(json.dumps(v,indent=2,sort_keys=True)+"\n",encoding="utf-8")
def main():
    a=argparse.ArgumentParser();a.add_argument("--inputs",type=Path,required=True);a.add_argument("--output",type=Path,required=True);args=a.parse_args()
    blobs={k:(args.inputs/k).read_bytes()for k in PINS}
    for k,(size,digest)in PINS.items():
        need(len(blobs[k])==size and hashlib.sha256(blobs[k]).hexdigest()==digest,"whole "+k)
    cap=decode(blobs["terminal.json"]);source=decode(blobs["reference.json"])
    need((cap["run"],cap["job"],cap["attempt"],cap["head"])==(49445420012,152205205013,1,HEAD),"exact original execution")
    records={r["store_key"]:r for r in cap["original_records"]}
    need(len(records)==5,"five complete original SDK records")
    def item(name):
        r=records["tad218:reference30Final:"+name]
        need(r["result"]["status"]=="fulfilled","original wrapper completion")
        return r["result"]["value"]
    log_sdk=item("logs");raw=log_sdk["structuredContent"]["content"].encode("utf-8")
    need(tuple(identity(raw).values())==LOG and cap["whole_decoded_log"]==identity(raw),"complete decoded log")
    run=decode(item("terminal")["structuredContent"]["content"])
    need((run["id"],run["head_sha"],run["run_attempt"],run["status"],run["conclusion"])==(49445420012,HEAD,1,"completed","success"),"original successful run")
    jobrows=records["tad218:reference30RunJobs4"]["result"]["structuredContent"]["jobs"]
    need(len(jobrows)==1,"one original job")
    job=jobrows[0]
    need(job["id"]==152205205013 and job["conclusion"]=="success","original successful job")
    steps=job["steps"]
    need([s["number"]for s in steps]==[1,2,3,4,5,6,7,8,9,10,11,22,23],"all actual steps")
    need(all(s["conclusion"]==("skipped"if s["number"]==10 else"success")for s in steps),"all terminal outcomes, retry skipped")
    artifacts=item("artifacts")["structuredContent"]["artifacts"]
    need(len(artifacts)==1,"one original artifact receipt")
    ar=artifacts[0]
    need((ar["id"],ar["size_in_bytes"],ar["digest"])==(16834114550,908446316,"sha256:5b4d0553e353e68b37bc2ecc316b3d9cd704dfec509755ed4a76025f0aef28b8"),"original artifact metadata")
    need(ar["workflow_run"]["id"]==49445420012 and ar["workflow_run"]["head_sha"]==HEAD,"artifact run binding")
    failed=item("job")
    need(failed.get("isError")is True,"unsupported direct job GET error retained")
    plan_text=source["files"]["tools/ci/typed_view_chain218_v1/reference/fixed-inputs.json"]
    plan=decode(plan_text);recipes=plan["cases"]
    need(len(recipes)==30 and len({r["case_id"]for r in recipes})==30,"frozen30 inputs")
    row_lines=[];counts=[]
    for n,line in enumerate(raw.decode("utf-8").splitlines(),1):
        body=re.sub(r"^\d{4}-\d\d-\d\dT[^ ]+ ","",line)
        if not body.startswith("{"):continue
        try:v=decode(body)
        except (ValueError,AssertionError):continue
        if "case_id"in v and"gradient_checkpoints"in v:row_lines.append((n,line,body,v))
        if "counts"in v and v.get("status")in("PASS_REFERENCE_CAPTURE_COMPLETE30","PASS_COMPLETE_PRIVATE_REFERENCE_COLLECTION","PASS_COMPLETE_REFERENCE_OBSERVATIONS"):counts.append((n,line,v))
    need(len(row_lines)==30 and [r[3]["case_id"]for r in row_lines]==[r["case_id"]for r in recipes],"all30 exact original ordered summaries")
    need(len(counts)==3 and all(c[2]["counts"]==counts[0][2]["counts"]for c in counts),"three original producer/collector/reader count records")
    observed=counts[0][2]["counts"]
    need(observed["cases"]==30 and observed["supported_inputs"]==26 and observed["domain_observations"]==4,"separate populations")
    need(observed["success"]==30 and observed["errors"]==0 and observed["successful_backward_calls"]==sum(r[3]["successful_backward_calls"]for r in row_lines),"all original outcomes")
    need(observed["snapshots"]*17==observed["fields"],"runner's full17 count equation")
    findings=[]
    for recipe,(line,original,body,row)in zip(recipes,row_lines):
        need(row["dtype"]==recipe["dtype"] and row["domain"]==recipe["domain"] and row["status"]=="ok" and row["actual_error"]is None,"actual input/outcome binding")
        points=row["gradient_checkpoints"];need(len({p["label"]for p in points})==len(points),"unambiguous actual labels")
        by={p["label"]:p["actual_gradient_roles"]for p in points}
        need("bound_gradient"in by["first-backward"],"actual first grad")
        first=by["first-backward"]["bound_gradient"]
        final=dict(case_id=row["case_id"],dtype=row["dtype"],domain=row["domain"],line=line,
          leaf_strides=recipe["base"]["strides"],first_version=first["version"],first_strides=first["strides"],
          first_logical_hex=first["logical_hex"],successful_backward_calls=row["successful_backward_calls"])
        if row["domain"]=="candidate-supported-finite":
            final.update(repeat_version=by["repeat-backward"]["oldgrad"]["version"],
              recreated_version=by["recreate-backward"]["bound_gradient"]["version"],
              recreated_strides=by["recreate-backward"]["bound_gradient"]["strides"])
        findings.append(final)
    need(not args.output.exists(),"new receiver output")
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/"original-job.log").write_bytes(raw)
    (args.output/"original30-summary-lines.jsonl").write_text("".join(r[2]+"\n"for r in row_lines),encoding="utf-8")
    emit(args.output/"original30-lines.json",dict(rows=[dict(line=n,original_line=l,json_body=b)for n,l,b,v in row_lines],counts=[dict(line=n,original_line=l,value=v)for n,l,v in counts]))
    result=dict(schema="heptatorch.typed-chain218.reference30-log-receiver.v1",status="PASS_ORIGINAL_API_AND_LOG_ONLY",input_pins={k:identity(v)for k,v in blobs.items()},log=identity(raw),plan=identity(plan_text.encode()),run=49445420012,job=152205205013,head=HEAD,
      runner_reported_counts=observed,actual_summary_findings=findings,artifact_metadata=ar,
      product_executed=False,artifact_body_collected=False,full17_record_replayed_here=False,
      original_log_and_API_retained=True,domain_success_is_not_HIA_acceptance=True,
      outputs={p.name:identity(p.read_bytes())for p in sorted(args.output.iterdir())})
    emit(args.output/"result.json",result)
    print(json.dumps({k:result[k]for k in("status","run","job","runner_reported_counts","artifact_body_collected","full17_record_replayed_here")},sort_keys=True))
if __name__=="__main__":main()
