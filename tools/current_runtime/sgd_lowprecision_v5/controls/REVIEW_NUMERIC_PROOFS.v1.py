#!/usr/bin/env python3
"""Independently bind every original reference row to every complete numeric proof stream."""
import argparse,gzip,hashlib,json,os,resource,signal,time
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def load(p):b=p.read_bytes();return json.loads(b),pin(b)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--root",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(45);os.nice(max(0,19-os.nice(0)));start,cpu=time.monotonic(),time.process_time()
 R,rpin=load(a.root/"actual-reference-numeric-v1/result/REPORT.json");need(rpin["git_blob_sha"]=="16638aefc3c05b62d99dc1b0859e068a2d50c815"and len(R["rows"])==560,"complete original actual560")
 reference={r["case"]:r for r in R["rows"]};need(set(reference)==set(range(560)),"exact case population")
 versions=[]
 for version in(1,2):
  rows=[];seen=set();total_values=total_lines=total_steps=0;all_bad=[]
  for dtype in(5,6):
   for op,flags in[(0,0),(0,1),(0,2),(0,3),(1,0),(2,0),(3,0)]:
    p=a.root/("actual-numeric-v"+str(version))/("dtype"+str(dtype)+"-op"+str(op)+"-flags"+str(flags))
    report,rp=load(p/"result/REPORT.json");terminal,tp=load(p/"TERMINAL.json");packed=(p/"result/COMPLETE_PROOF.jsonl.gz").read_bytes()
    need(pin(packed)==report["proof"]["compressed"],"whole compressed proof identity");raw=gzip.decompress(packed);need(len(raw)==report["proof"]["decoded_bytes"]and hashlib.sha256(raw).hexdigest()==report["proof"]["decoded_sha256"]and raw.endswith(b"\n"),"complete gzip CRC EOF decoded hash")
    lines=[json.loads(x)for x in raw.splitlines()];need(len(lines)==report["proof"]["lines"],"all proof lines")
    first=lines.pop(0);last=lines.pop();need(first["kind"]=="binding"and last["kind"]=="complete"and first["reference"]==rpin,"whole immutable binding")
    expected=[r for r in R["rows"]if(r["dtype"],r["op"],r["flags"])==(dtype,op,flags)]
    need(first["case_ids"]==[r["case"]for r in expected]and len(expected)==40,"complete predeclared group")
    i=0;computed_bad=[];values=0;steps=0
    for row in expected:
     entry=lines[i];i+=1;need(entry["kind"]=="row"and entry["reference"]==row,"entire original reference row")
     n=row["case"];need(n not in seen,"one observation per case");seen.add(n)
     eq=bool(entry["overflow"])==(row["status"]=="ERROR");need(entry["guard_equal"]is eq,"independent guard equality")
     if not eq:computed_bad.append(dict(case=n,kind="scalar-conversion-guard",actual_overflow=entry["overflow"],expected_status=row["status"]))
     actual=[]
     if row["status"]=="RETURN":
      for lane,want in enumerate(row["result_bits"]):
       item=lines[i];i+=1;need(item["kind"]=="element"and item["case"]==n and item["lane"]==lane and item["expected"]==want,"complete exact element")
       same=type(item["actual"])is int and item["actual"]==want;need(item["equal"]is same,"independent raw bit equality");actual.append(item["actual"]);values+=1
       if not same:computed_bad.append(dict(case=n,kind="result-bit-pattern",lane=lane,actual=item["actual"],expected=want))
     end=lines[i];i+=1;need(end["kind"]=="row-end"and end["case"]==n and end["all_actual_result_words"]==actual,"all actual row words");steps+=end["steps"];need(end["cumulative_steps"]==steps,"exact cumulative original VM steps")
    need(i==len(lines)and last["rows"]==40 and last["elements"]==values and last["VM_steps"]==steps and last["mismatches"]==computed_bad,"full stream population and final counts")
    need(report["rows"]==40 and report["elements"]==values and report["VM_steps"]==steps and report["mismatches"]==computed_bad,"actual report equals complete stream")
    need(terminal["exit_code"]==(1 if computed_bad else 0)and not terminal["outer_timeout"]and terminal["stdout_EOF"]and terminal["stderr_EOF"]and terminal["reaped"]and terminal["retry_count"]==0,"all actual process facts")
    need(terminal["limits"]==dict(AS=2147483648,CPU=90,child_wall=120,nice=19,outer_wall=150)and terminal["child_total_CPU_seconds"]<=90 and steps<=20000000,"unchanged original limits and actual usage")
    need(pin((p/"stdout.bin").read_bytes())==terminal["stdout"]and pin((p/"stderr.bin").read_bytes())==terminal["stderr"],"complete actual streams")
    rows.append(dict(dtype=dtype,op=op,flags=flags,report=rp,terminal=tp,proof=report["proof"],mismatch_count=len(computed_bad),CPU_seconds=terminal["child_total_CPU_seconds"],wall_seconds=terminal["elapsed_seconds"],rows=40,elements=values,VM_steps=steps))
    total_values+=values;total_lines+=len(lines)+2;total_steps+=steps;all_bad+=computed_bad
  need(seen==set(reference),"all560 exactly once for each actual HIA source")
  need((len(all_bad)==20 if version==1 else len(all_bad)==0),"actual old failures and new full comparison")
  versions.append(dict(version=version,all_groups=rows,rows=len(seen),element_words=total_values,proof_lines=total_lines,VM_steps_sum=total_steps,mismatches=all_bad))
 report=dict(schema="heptatorch.lowprecision-SGD.independent-complete-numeric-proof-read.v1",status="PASS_ALL28_COMPLETE_PROOFS_AND_ORIGINAL560_REFERENCE_BINDINGS",versions=versions,reference=rpin,original_two_failed_groups_preserved=True,source_VM_reexecuted=False,Torch_reexecuted=False,native_HIA_executed=False,new_qualification=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
 raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();(a.output/"REPORT.json").write_bytes(raw);print(json.dumps(dict(status=report["status"],report=pin(raw),versions=[dict(version=x["version"],rows=x["rows"],elements=x["element_words"],mismatches=len(x["mismatches"]))for x in versions])),flush=True)
if __name__=="__main__":main()

