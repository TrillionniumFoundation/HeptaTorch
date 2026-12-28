"""Read the actual complete-history SOURCE with the new CI18 integration reader."""
import hashlib,json,pathlib,sys,types
P=pathlib.Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 here=P(__file__).absolute().parent;q=json.loads((here/"REQUEST.json").read_bytes());cm=json.loads((here/"CONTROL_MANIFEST.json").read_bytes())
 for n,e in cm["files"].items():assert pin((here/n).read_bytes())==e,n
 def module(name,file):
  m=types.ModuleType(name);m.__file__=str(here/file);sys.modules[name]=m
  exec(compile((here/file).read_bytes(),m.__file__,"exec"),m.__dict__);return m
 C=module("_ci18_new_reader","RUN_CI18.py");T=module("_ci18_fixed17_reader","RUN_CI17.original.py");R=module("_ci18_fixed15_reader","RUN_CI15.original.py")
 repo=P(q["source_root"]);cfg=q["reader_config"];code,files=C.verify_source_package(repo,cfg["source"])
 integration=C.verify_complete_history_at(T,R,repo,repo,cfg,files,P(q["parent_root"]),P(q["source_result"]),P(q["history_root"]))
 report=dict(schema="r47.ci18.integration-reader.actual-check.v1",status="PASS_ACTUAL_COMPLETE_HISTORY_INTEGRATION_READER",
  integration=integration,source_or_models_reexecuted=False,compiler_executed=False,native_executed=False,GitHub_execution=False)
 rp=C.put(P(q["reader_output"])/"REPORT.json",report)
 print(json.dumps(dict(status=report["status"],report=rp),sort_keys=True),flush=True);return 0
if __name__=="__main__":raise SystemExit(main())
