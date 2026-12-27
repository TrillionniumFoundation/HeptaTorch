#!/usr/bin/env python3
"""Replay the 48 bounded Python HIA-body controls on bundled original Owner bytes."""
import argparse,base64,hashlib,json,pathlib,resource,subprocess,sys,time
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def main():
 assert not sys.flags.optimize
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument("--runtime",type=pathlib.Path,required=True)
 ap.add_argument("--builder",type=pathlib.Path,required=True)
 ap.add_argument("--output",type=pathlib.Path,required=True)
 args=ap.parse_args();root=pathlib.Path(__file__).resolve().parent
 lock=json.loads((root/"LOCK.json").read_bytes());mr=(root/"MANIFEST.json").read_bytes();assert pin(mr)==lock["manifest"];manifest=json.loads(mr)
 for name,p in manifest["files"].items():
  rel=pathlib.PurePosixPath(name);assert not rel.is_absolute() and ".." not in rel.parts
  f=root/rel;assert f.is_file() and not f.is_symlink();assert pin(f.read_bytes())==p,name
 previous=json.loads((root/"REPORT.json").read_bytes());q=previous["inputs"]
 for kind,p in (("runtime",args.runtime),("builder",args.builder)):
  p=p.resolve(strict=True);assert p.is_file() and not p.is_symlink()
  expected={k:q[kind][k]for k in ("bytes","sha256")};assert pin(p.read_bytes())==expected,kind
  q[kind]={"path":str(p),**expected}
 out=args.output.resolve();out.mkdir(parents=True,exist_ok=False)
 fixtures=json.loads((root/"ACTUAL_OWNER_FIXTURES.json").read_bytes())
 for name,row in fixtures["files"].items():
  rel=pathlib.PurePosixPath(name);assert not rel.is_absolute() and ".."not in rel.parts
  b=base64.b64decode(row["base64"],validate=True);assert base64.b64encode(b).decode()==row["base64"]
  assert pin(b)=={k:row["original"][k]for k in ("bytes","sha256")}
  f=out/"fixtures"/rel;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
 for c in q["cases"]:
  for key,name in (("raw_file","owner.xz"),("census_file","census.json")):
   c[key]["path"]=str(out/"fixtures"/("case-"+str(c["id"]))/name)
 q["model"]={"path":str(root/"SOURCE_MODEL.original.py"),**pin((root/"SOURCE_MODEL.original.py").read_bytes())}
 q["spec"]=json.loads((root/"SPEC.json").read_bytes());q["output_root"]=str(out/"model")
 code=(root/"MODEL_CONTROLS.py").read_text()
 (out/"REQUEST.json").write_bytes(enc(q))
 def bounds():resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
 start=time.monotonic();timed_out=False
 try:
  child=subprocess.run([sys.executable,"-I","-S","-B","-c",code,json.dumps(q)],capture_output=True,timeout=180,preexec_fn=bounds,cwd=out)
  stdout,stderr,rc=child.stdout,child.stderr,child.returncode
 except subprocess.TimeoutExpired as exc:
  stdout,stderr,rc=exc.stdout or b"",exc.stderr or b"",None;timed_out=True
 (out/"stdout.log").write_bytes(stdout);(out/"stderr.log").write_bytes(stderr)
 actual={"schema":"r47.half-cast-audit.portable-model-actual.v1","exit_code":rc,"timeout":timed_out,"elapsed_seconds":time.monotonic()-start,"timeout_seconds":180,"address_space_limit_bytes":2147483648,"stdout":pin(stdout),"stderr":pin(stderr),"native_executed":False,"compiler_executed":False}
 (out/"ACTUAL.json").write_bytes(enc(actual))
 assert rc==0 and not timed_out and not stderr
 result=json.loads(stdout);r=json.loads((out/"model"/"REPORT.json").read_bytes())
 assert result["controls"]==48 and result["helper_count"]==213
 assert r["status"]==previous["status"]=="PASS_COMPLETE_RAW_MODEL_CONTROLS_ONLY"
 for key in ("controls","runtime_before","runtime_candidate","whole_runtime_inverse","unchanged4451_functions","counts_before","counts_after","executed_helper_bodies","source_scope","model_original","model_adapted"):
  assert r[key]==previous[key],key
 assert (out/"model"/"SPEC.json").read_bytes()==(root/"SPEC.json").read_bytes()
 assert (out/"model"/"SOURCE_MODEL.extended.py").read_bytes()==(root/"SOURCE_MODEL.extended.py").read_bytes()
 actual["status"]="PASS_PORTABLE_COMPLETE_RAW_MODEL_ONLY";actual["controls"]=48;actual["full_control_traces_equal"]=True
 (out/"RESULT.json").write_bytes(enc(actual));print(json.dumps(actual,sort_keys=True));return 0
if __name__=="__main__":raise SystemExit(main())
