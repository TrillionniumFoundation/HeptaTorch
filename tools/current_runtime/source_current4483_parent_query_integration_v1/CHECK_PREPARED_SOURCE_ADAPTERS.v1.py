#!/usr/bin/env python3
"""Whole source, AST and call-site checks only. Do not import or execute adapters."""
import ast,hashlib,json,os,resource,signal,sys,time
from pathlib import Path
ROOT=Path("/tmp/heptatorch-source4483-parent-query-static-v1")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete output readback");return dict(path=str(p),**pin(b))
def calls(node):
 return [ast.unparse(n.func)for n in ast.walk(node)if isinstance(n,ast.Call)]
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(134217728,134217728));signal.alarm(20)
 started=time.monotonic();r=json.loads(sys.stdin.buffer.read(1048577));ROOT.mkdir(mode=0o700,parents=True,exist_ok=False)
 need(hashlib.sha256(r["checker_utf8"].encode()).hexdigest()==sys.argv[1],"whole fixed checker")
 put(ROOT/"CHECK_PREPARED_SOURCE_ADAPTERS.v1.py",r["checker_utf8"].encode())
 observations={};trees={};raws={}
 need(set(r["sources"])=={"CoreAdapter","PhysicalGate","QueryBridge"},"all three entire prepared controllers")
 for role,item in r["sources"].items():
  raw=item["whole_utf8"].encode();need(pin(raw)==item["pin"],"complete fixed source "+role)
  tree=ast.parse(raw);compile(tree,item["name"],"exec")
  row=put(ROOT/item["name"],raw);raws[role]=raw;trees[role]=tree
  observations[role]=dict(source=row,top_level_functions=[n.name for n in tree.body if isinstance(n,ast.FunctionDef)],
                         classes=[n.name for n in tree.body if isinstance(n,ast.ClassDef)],AST_compiled=True)
 gate=raws["PhysicalGate"]
 need(pin(gate[:48582])==dict(bytes=48582,sha256="cf23441e0aa4ded43ea7093165988fc37cb432190d38ec4bc4b53e6f517951f4"),"entire original current64 prefix")
 gate_fn=next(n for n in trees["PhysicalGate"].body if isinstance(n,ast.FunctionDef)and n.name=="run_in_source_parent")
 original_calls=calls(gate_fn)
 for name in("bind_fresh","B.check_sources","physical_union","SG.verify","DU.scan","CFG.all_cfg",
              "DU.negative_controls","CFG.negative_controls","exercise_ssa_overflow"):
  need(original_calls.count(name)==1,"one complete actual original gate call "+name)
 for tree in(trees["CoreAdapter"],trees["QueryBridge"],gate_fn):
  need(not(set(calls(tree))&{"resource.setrlimit","signal.alarm","os.fork","subprocess.run","subprocess.Popen"}),
       "new phase adapters never reset budget or introduce hidden child processes")
 qc=calls(trees["QueryBridge"])
 need(qc.count("Task.QueryGroupTask")==1 and qc.count("Q.replay")==1 and qc.count("E.build_proof")==1
      and qc.count("C.compare")==1,"one original Query child, one unchanged full replay and exact source theorem path")
 cc=calls(trees["CoreAdapter"])
 need(cc.count("Task.CoreGroupTaskCurrent4483")==1 and cc.count("Core.verify_current4483")==1
      and cc.count("P.derive")==1 and cc.count("core_task.authorize")==1,
      "one original Core child, complete original35 construction and single actual gate grant")
 report=dict(schema="heptatorch.current4483.prepared-parent-query-actual-static-check.v1",
  status="PASS_COMPLETE_SOURCE_AST_AND_PHASE_CALL_COUNTS_ONLY",controllers=observations,
  complete_original_current64_prefix_retained=True,gate_calls=original_calls,
  actual_elapsed_seconds=time.monotonic()-started,actual_CPU_seconds=time.process_time(),
  no_adapter_imported=True,no_adapter_executed=True,model_executed=False,native_executed=False,
  Core_gate_grant_issued=False,full_SOURCE_admission=None)
 row=put(ROOT/"REPORT.json",enc(report));signal.alarm(0)
 print(json.dumps(dict(status=report["status"],report=row,elapsed_seconds=report["actual_elapsed_seconds"]),sort_keys=True))
if __name__=="__main__":main()
