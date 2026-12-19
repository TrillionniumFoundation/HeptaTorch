"""Join the complete original Adam 123-source gate and retained mode failures."""
from pathlib import Path
import argparse, ast, hashlib, json, stat

def need(v,m):
    if not v: raise ValueError(m)
def pin(b): return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def raw(p):
    a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"regular whole input "+str(p))
    b=p.read_bytes();z=p.lstat()
    need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns","st_mode","st_nlink")),"stable input")
    return b
def doc(p):return json.loads(raw(p))
def sdk(p):
    x=doc(p);need(not x.get("isError"),"successful retained SDK "+str(p))
    return x.get("structuredContent") or json.loads(next(c["text"] for c in x["content"] if c["type"]=="text"))
def inverse(old,new,record,count):
    x=doc(record);a=raw(old).decode();b=raw(new).decode()
    need(pin(a.encode())=={k:x["original"][k] for k in ("bytes","sha256")},"whole original inverse pin")
    need(pin(b.encode())=={k:x["derived"][k] for k in ("bytes","sha256")},"whole derived inverse pin")
    need(len(x["changes"])==count,"only declared complete edits")
    forward=a
    for e in x["changes"]:
        need(forward.count(e["before"])==e["count"]==1,"one exact original occurrence")
        forward=forward.replace(e["before"],e["after"])
    need(forward==b,"entire forward file")
    back=b
    for e in reversed(x["changes"]):
        need(back.count(e["after"])==1,"one exact derived occurrence")
        back=back.replace(e["after"],e["before"])
    need(back==a,"entire inverse file")
    return {"original":pin(a.encode()),"derived":pin(b.encode()),"edits":count,"whole_forward_and_inverse":True}
def authority(path,job,code,sizes):
    x=sdk(path)
    need(x["job_id"]==job and x["exit_code"]==code and x["state"]==("succeeded" if code==0 else "failed"),"actual terminal")
    need(x["output_complete"] and x["output_durable"] and x["terminal_publication_confirmed"] and not x["timed_out"] and not x["cancelled"],"complete durable terminal")
    for k,n in zip(("stdout","stderr"),sizes):
        need(x["log_bytes"][k]=={"seen":n,"stored":n} and x["log_synced"][k] and not x["log_truncated"][k] and x["log_errors"][k] is None,"complete official stream extent")
    return x
def streams(path,job,sizes):
    x=sdk(path);need(x["job_id"]==job,"stream job")
    result={}
    for k,n in zip(("stdout","stderr"),sizes):
        r=x[k];b=bytes.fromhex(r["bytes_hex"])
        need(r["offset"]==0 and r["next_offset"]==r["size"]==len(b)==n and r["eof"] and r["text"].encode()==b,"complete byte-exact "+k)
        result[k]=b
    return result
def launch(path,job,request,code):
    x=sdk(path);j=x["job"];q=doc(request)
    need(j["id"]==job and j["launch_state"]=="launched" and j["launch_error"] is None and x["launch"]["ok"],"unique actual launch")
    for k in ("host","executable","cwd","idempotency_key","args"):need(j[k]==q[k],"whole original request "+k)
    need(q["args"]==["-I","-S","-B","-c",raw(code).decode()],"whole requested program")
    return {"job_id":job,"request_digest":j["request_digest"],"request":pin(raw(request)),"code":pin(raw(code)),"outer_timeout_seconds":q["timeout_seconds"]}

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--repository",type=Path,required=True);ap.add_argument("--root-source-reports",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
    base=a.repository/"tests/adam_addcdiv_order_common3700_public16_v1";src=base/"source-v2";ev=base/"evidence"
    old=ev/"source-prepared-v2";mode=ev/"source-stage-mode-v3";prepared=ev/"native-prepared-v1";nf=ev/"native-mode-failure-and-successor-v2"
    sm=doc(src/"source-manifest.json");expected={**sm["files"],"source-manifest.json":pin(raw(src/"source-manifest.json"))}
    actual={p.relative_to(src).as_posix() for p in src.rglob("*") if p.is_file()}
    need(len(expected)==123 and actual==set(expected),"closed complete123 source tree")
    for name,w in expected.items():
        p=src/name;need(pin(raw(p))==w and stat.S_IMODE(p.stat().st_mode)==0o644,"every complete source pin and mode")
    nm=doc(src/"native/native-source-manifest.json");need(len(nm["files"])+1==42 and nm["source"]==sm["source"] and nm["native"]==sm["native"],"complete42 on actual7313 image")
    need(sm["source"]=={"bytes":11900931,"sha256":"3148c7516dbb3e3253f522e232b117a132fd3f8d9c1b61f073eca9b421897fdc"},"actual cold source")
    need(sm["native"]=={"bytes":13471744,"sha256":"aaef031057e1660626c829c3396ee02d53455e0e196f8c207b3f52e02bd896b2"},"actual cold image")
    need(raw(src/"binding.json")==raw(src/"native/production-binding.json"),"same whole native binding")
    reports=doc(prepared/"source74b6-full-readback.json");need(len(reports)==8,"eight complete source reports")
    joined=[]
    for r in reports:
        name=r["name"];b=raw(prepared/"actual-source-gate"/name)
        need(pin(b)=={k:r[k] for k in ("bytes","sha256")},"actual H report pin")
        need(b==raw(old/"local-source-gate"/name)==raw(a.root_source_reports/name),"root executed and H source reports entirely equal")
        need(stat.S_IMODE((a.root_source_reports/name).stat().st_mode)==0o644,"root required report mode")
        joined.append({"path":name,**pin(b),"whole_three_way_match":True})
    gate=doc(prepared/"actual-source-gate/report.json")
    need(gate["status"]=="PASS_COMPLETE_PURE_READER_SOURCE_AND_PACKET_CONTROLS" and gate["source_files"]==123 and gate["cases"]==16 and gate["cycles"]==128 and gate["snapshots"]==3104,"original source counts")
    need(not gate["native_executed"] and not gate["Torch_executed"] and not gate["numerical_qualification_granted"] and gate["all_inputs_unchanged"],"source-only scope")
    s_inv=inverse(old/"stage.py",mode/"stage.py",mode/"stage-inverse.json",3)
    n_inv=inverse(prepared/"native-guard.py",nf/"native-guard-v2.py",nf/"native-guard-inverse.json",2)
    need("os.umask(0o022)\n" not in raw(prepared/"native-guard.py").decode() and raw(nf/"native-guard-v2.py").decode().count("os.umask(0o022)\n")==1,"explicit original output mode in new native process")
    j1="1a28c880def-774e-749d";j2="1a28c89f09d-774e-74b6";j3="1a28c8ae387-774e-74c3"
    starts=[
      launch(mode/"original-launch749d-sdk.json",j1,old/"stage-request.json",old/"stage.py"),
      launch(prepared/"source74b6-launch-sdk.json",j2,mode/"stage-request.json",mode/"stage.py"),
      launch(nf/"original-launch74c3-sdk.json",j3,prepared/"native-request.json",prepared/"native-guard.py")]
    need([x["outer_timeout_seconds"] for x in starts]==[1200,1200,1800],"original outer budgets")
    for p,j,c,sz in [(mode/"original-authority749d-sdk.json",j1,1,(0,850)),(prepared/"source74b6-authority-sdk.json",j2,0,(135,0)),(nf/"original-authority74c3-sdk.json",j3,1,(644,2070))]:authority(p,j,c,sz)
    stream_records=[]
    for p,j,sz,out in [(mode/"original-streams749d-sdk.json",j1,(0,850),mode),(prepared/"source74b6-streams-sdk.json",j2,(135,0),None),(nf/"original-streams74c3-sdk.json",j3,(644,2070),nf)]:
        ss=streams(p,j,sz)
        if out:
            for k in ss:need(ss[k]==raw(out/("original."+k)),"entire published original stream")
        stream_records.append({"job_id":j,**{k:pin(b) for k,b in ss.items()}})
    bad=sdk(mode/"original-generated-report-mode-sdk.json")
    need(bad["mode"]==0o600 and bad["size"]==15317 and bad["sha256"]==pin(raw(prepared/"actual-source-gate/previous-reader-source-gate/report.json"))["sha256"],"original749d wrong mode on exact previous report")
    child=sdk(nf/"original-problem-child-mode-sdk.json");badbody=raw(nf/"original-problem-child.json")
    need(child["mode"]==0o600 and pin(badbody)=={"bytes":child["size"],"sha256":child["sha256"]} and child["metadata"]["link_count"]==1,"whole actual native rejected child and mode")
    need("complete actual child identity and unchanged mode" in raw(nf/"original.stderr").decode() and child["path"] in raw(nf/"original.stderr").decode(),"native failure identifies actual rejected child")
    t=doc(nf/"original/control/terminal.json");rep=doc(nf/"original/report.json");request=doc(nf/"original/request.json")
    need(rep["status"]=="FAIL_RETAINED" and rep["process"]==t and not rep["independent_reference_join"] and not rep["whole_PyTorch_rewrite_complete"],"complete original failure report")
    need(t["argv"]==request["argv"] and t["timeout_seconds"]==request["timeout_seconds"]==1200 and t["elapsed_seconds"]<1200,"whole original child argv and budget")
    need(t["started"] and t["exit_code"]==1 and not t["forced_cleanup"] and not t["cleanup_errors"] and not t["running_descendants_after_cleanup"],"original child failure and cleanup")
    for k in ("stdout","stderr"):
        b=raw(nf/("original/control/runner."+k));need(t[k+"_EOF"] and pin(b)=={"bytes":t[k+"_bytes"],"sha256":t[k+"_sha256"]},"whole original child stream")
    need(raw(nf/"original/control/runner.stderr")==raw(nf/"original.stderr"),"complete mirrored original stderr")
    resource=doc(nf/"original/control/resource-report.json")
    need(resource["profile"]==doc(nf/"original/resource-start.json")["profile"] and resource["profile"]["timeout_seconds"]==3600 and resource["sample_count"]==249 and resource["actual_process_resource_violation"] is None and resource["final_resource_violation"] is None,"unchanged resource profile and249 actual samples")
    native=raw(src/"native/native.py").decode()
    functions={f.name:f for f in ast.parse(native).body if isinstance(f,ast.FunctionDef)}
    calls=[n for n in ast.walk(functions["main"]) if isinstance(n,ast.Call)]
    admissions=[n for n in calls if isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name) and n.func.value.id=="A" and n.func.attr=="admit"]
    observations=[n for n in calls if isinstance(n.func,ast.Name) and n.func.id=="observe"]
    sessions=[n for n in ast.walk(functions["observe"]) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=="Session"]
    need(len(admissions)==len(observations)==len(sessions)==1 and admissions[0].lineno<observations[0].lineno,"complete admission precedes the sole observer and Session")
    successor=doc(nf/"native-request-v2.json")
    need(successor["args"]==["-I","-S","-B","-c",raw(nf/"native-guard-v2.py").decode()] and successor["timeout_seconds"]==1800,"complete successor request without budget change")
    result={"schema":"heptatorch.root.adam123-source-mode-failures.v1","status":"PASS_ROOT_SOURCE123_H74B6_AND_TWO_COMPLETE_MODE_FAILURE_JOINS","source_files":123,"native_files":42,"source":sm["source"],"native":sm["native"],"cases":16,"cycles":128,"snapshots":3104,"whole_reports":joined,"source_stage_inverse":s_inv,"native_guard_inverse":n_inv,"actual_launches":starts,"official_streams":stream_records,"original749d":{"exit_code":1,"rejected_report_mode":bad["mode"]},"original74b6":{"exit_code":0,"whole_reports_equal_root":True},"original74c3":{"exit_code":1,"child_timeout_seconds":1200,"elapsed_seconds":t["elapsed_seconds"],"rejected_child":pin(badbody),"rejected_child_mode":child["mode"],"resource_samples":249,"before_native_session":True,"complete_large_nested_failure_archive_included":False},"successor":{"request":pin(raw(nf/"native-request-v2.json")),"guard":pin(raw(nf/"native-guard-v2.py")),"launch_and_terminal_not_claimed_by_this_review":True},"numerical_qualification_granted":False,"original_fourteen_field_qualification":False,"full35_qualification":False,"whole_PyTorch_rewrite_complete":False}
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n");a.output.chmod(0o644)
    print(json.dumps({"status":result["status"],"reports":len(joined),"source_files":123,"native_files":42,"output":str(a.output),"pin":pin(raw(a.output))}))
if __name__=="__main__":main()
