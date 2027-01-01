#!/usr/bin/env python3
"""Derive only ESRCH-as-exited handling; preserve complete old control bytes."""
import ast,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+bytes([0])+b).hexdigest())
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"complete create-only file")
 need(p.read_bytes()==b,"whole readback")
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def derive(old,new,edits):
 before=(R/old).read_text();after=before;rows=[]
 for a,b in edits:
  need(after.count(a)==1,"one exact original control segment");after=after.replace(a,b);rows.append(dict(before=a,after=b))
 inv=after
 for e in reversed(rows):
  need(inv.count(e["after"])==1,"one inverse control segment");inv=inv.replace(e["after"],e["before"])
 need(inv==before,"complete original control reconstruction");ast.parse(after);put(R/new,after.encode())
 return dict(before_path=old,after_path=new,before=pin(before.encode()),after=pin(after.encode()),complete_before_text=before,complete_after_text=after,edits=rows,inverse_equal=True)
def main():
 rows=[]
 for old,new in (("ORIGINAL_NATIVE_HELPERS.py","PROC_EXIT_NATIVE_HELPERS.v2.py"),("ORIGINAL_PIPE_SUPERVISOR.py","PROC_EXIT_PIPE_SUPERVISOR.v2.py")):
  rows.append(derive(old,new,[("        raw = Path('/proc', str(pid), 'stat').read_text()\n    except FileNotFoundError:\n","        raw = Path('/proc', str(pid), 'stat').read_text()\n    except (FileNotFoundError, ProcessLookupError):\n")]))
 hp=rows[0]["after"];sp=rows[1]["after"]
 rows.append(derive("CHECK_NATIVE_SGD26.v1.py","CHECK_NATIVE_SGD26.v2.py",[
  ('HELPER=(43486,"e1f1f379fb14ddd621a1d567c423c2a732fab794438dda058e2d79543232492f")','HELPER=('+str(hp["bytes"])+',"'+hp["sha256"]+'")'),
  ('P=module(Path(__file__).with_name("ORIGINAL_NATIVE_HELPERS.py"),"duplicate_original_native_helpers",HELPER)','P=module(Path(__file__).with_name("PROC_EXIT_NATIVE_HELPERS.v2.py"),"duplicate_original_native_helpers",HELPER)'),
  ('P.binding(Path(__file__).with_name("ORIGINAL_NATIVE_HELPERS.py"),HELPER)','P.binding(Path(__file__).with_name("PROC_EXIT_NATIVE_HELPERS.v2.py"),HELPER)')]))
 rows.append(derive("RUN_COHORT_ONCE.v1.py","RUN_COHORT_ONCE.v2.py",[
  ('helper=Path(__file__).with_name("ORIGINAL_PIPE_SUPERVISOR.py")','helper=Path(__file__).with_name("PROC_EXIT_PIPE_SUPERVISOR.v2.py")'),
  ('(15380,"e04731824c994568dd31ed43c391416d5411ad07bd2f7e0ac19c5c005a5f12c4")','('+str(sp["bytes"])+',"'+sp["sha256"]+'")')]))
 need(len(rows)==4 and sum(len(x["edits"])for x in rows)==7,"only7 source binding and two exception edits")
 put(R/"COMPLETE_PROC_EXIT_CONTROL_INVERSES.json",enc(dict(schema="heptatorch.sgd-duplicate.proc-exit-repair.v2",status="PASS_COMPLETE_SOURCE_INVERSES",scope="Only ESRCH from complete /proc/<pid>/stat read is the same exited-process result as original ENOENT; all other OS exceptions propagate.",native_execution=False,limits_changed=False,limits=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19),files=rows)))
 q=json.loads((R/"CANDIDATE_NATIVE_REQUEST.v1.json").read_bytes());q["worker"]=dict(path=str(R/"CHECK_NATIVE_SGD26.v2.py"),content=rows[2]["after"])
 mapping={x["before_path"]:x["after_path"]for x in rows}
 q["control_inputs"]=[dict(path=str(R/mapping.get(Path(x["path"]).name,Path(x["path"]).name)),content=pin((R/mapping.get(Path(x["path"]).name,Path(x["path"]).name)).read_bytes()))for x in q["control_inputs"]]
 oldout=str(R/"actual-candidate-native26-v1/result");newout=str(R/"actual-candidate-native26-v2/result")
 need(q["arguments"].count(oldout)==1 and q["worker_report_path"]==oldout+"/REPORT.json","original output binding")
 q["arguments"]=[newout if x==oldout else x for x in q["arguments"]];q["worker_report_path"]=newout+"/REPORT.json"
 put(R/"CANDIDATE_NATIVE_REQUEST.v2.json",enc(q))
 print(json.dumps(dict(status="PASS_COMPLETE_SOURCE_INVERSES",files=[dict(path=x["after_path"],content=x["after"])for x in rows],request=pin((R/"CANDIDATE_NATIVE_REQUEST.v2.json").read_bytes())),sort_keys=True))
if __name__=="__main__":main()

