#!/usr/bin/env python3
"""Run the exact source transform in both directions and cold-build its restored product."""
import argparse,hashlib,json,os,sys,types,traceback
from pathlib import Path
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("ascii")
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
def main():
 assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in("repository","basis","source","package","output","native-output"):p.add_argument("--"+n,type=Path,required=True)
 a=p.parse_args();paths=[a.repository,a.basis,a.source,a.package,a.output,a.native_output];assert all(x.is_absolute()for x in paths)
 assert not a.output.exists()and not a.native_output.exists()
 for output in(a.output,a.native_output):
  assert all(output!=x and output not in x.parents and x not in output.parents for x in(a.basis,a.source,a.package))
 a.output.mkdir(mode=0o700);watched={};phases=[];result={"status":"FAIL","runtime_qualified":False}
 def read(path):
  assert not any(q.is_symlink()for q in(path,*path.parents))
  with path.open("rb")as f:
   first=os.fstat(f.fileno());raw=f.read();last=os.fstat(f.fileno())
  identity={k:str(getattr(first,k))for k in FIELDS};assert identity=={k:str(getattr(last,k))for k in FIELDS}=={k:str(getattr(path.lstat(),k))for k in FIELDS}
  item={**pin(raw),"physical":identity}
  if str(path)in watched:assert watched[str(path)]==item
  watched[str(path)]=item;return raw
 def tree(root):
  sr=root/"tools/current_runtime/source";manifest=json.loads(read(sr/"manifest.json"));names=["tools/current_runtime/build.py","tools/stack_budget/inspect_stack.py","tools/current_runtime/source/manifest.json","tools/current_runtime/source/runtime.hepta"]+["tools/current_runtime/source/"+e["path"]for e in manifest["units"]]
  assert len(names)==len(set(names))==47
  return {n:read(root/n)for n in names}
 try:
  read(Path(__file__).resolve())
  sp=a.repository/"tools/current_runtime/grad_owned_f64_dag_r39_v1/process_supervisor.py";raw=read(sp);assert pin(raw)=={"bytes":29904,"sha256":"6ac8543ead72b7271e0212ea3663fd27b2ee817d541e43062749219b4d300d39"}
  S=types.ModuleType("clone_cold_supervisor");S.__file__=str(sp);exec(compile(raw,str(sp),"exec"),S.__dict__)
  base=tree(a.basis);target=tree(a.source)
  assert pin(base["tools/current_runtime/source/runtime.hepta"])["sha256"]=="412ac134590654d94146f7a7f6c908cb1ed5f1704ba0a5b54a723295b51c1c5b"
  index=json.loads(read(a.package/"INPUTS.json"))
  for n,expected in index["files"].items():assert pin(read(a.package/n))==expected
  compiler=a.repository/"build/pinned-tools/stack-module-compiler";linker=a.repository/"build/pinned-tools/stack-linker-session";read(compiler);read(linker)
  def phase(name,argv,seconds):
   out=a.output/name;out.mkdir();request={"argv":argv,"timeout_seconds":seconds}
   put(out/"request.json",enc(request))
   with(out/"stdout").open("xb")as stdout,(out/"stderr").open("xb")as stderr:receipt=S.supervise(argv,stdout,stderr,seconds)
   put(out/"process.json",enc(receipt));item={"name":name,"exit_code":receipt["exit_code"],"timed_out":receipt["timed_out"],"entry_streams_closed":stdout.closed and stderr.closed,"process":pin((out/"process.json").read_bytes()),"stdout":pin((out/"stdout").read_bytes()),"stderr":pin((out/"stderr").read_bytes())};phases.append(item)
   assert not receipt["timed_out"]and all(receipt.get(k)is True for k in("cleanup_complete","all_owned_children_reaped","supervisor_reaped","all_child_stream_descriptors_closed","receipt_pipe_eof")),(name,"complete owned cleanup")
   assert receipt["exit_code"]==0,(name,"original process failed",receipt["exit_code"])
  applier=a.package/"apply.py";forward=a.output/"forward";reverse=a.output/"reverse-source"
  phase("apply",[sys.executable,"-I","-S","-B",str(applier),"--basis",str(a.basis),"--output",str(forward)],180)
  restored=tree(forward);assert restored==target
  phase("reverse",[sys.executable,"-I","-S","-B",str(applier),"--basis",str(forward),"--output",str(reverse),"--reverse"],180)
  assert tree(reverse)==base
  put(a.output/"roundtrip.json",enc({"status":"PASS","forward_files":47,"reverse_files":47,"complete_bytes_forward":True,"complete_bytes_reverse":True,"before":{n:pin(b)for n,b in base.items()},"after":{n:pin(b)for n,b in target.items()}}))
  builder=forward/"tools/current_runtime/build.py";assert pin(read(builder))["sha256"]=="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
  sr=forward/"tools/current_runtime/source"
  phase("cold",[sys.executable,"-I","-S","-B",str(builder),"--manifest",str(sr/"manifest.json"),"--source-root",str(sr),"--compiler",str(compiler),"--linker",str(linker),"--output",str(a.native_output)],1200)
  buildraw=(a.native_output/"build.json").read_bytes();build=json.loads(buildraw);image=pin((a.native_output/"heptatorch").read_bytes());assert build["native_sha256"]==image["sha256"]
  result.update(status="PASS_SOURCE_ROUNDTRIP_AND_COLD_ONLY",image=image,build=pin(buildraw),forward_files=47,reverse_files=47,runtime=pin(target["tools/current_runtime/source/runtime.hepta"]),manifest=pin(target["tools/current_runtime/source/manifest.json"]))
 except Exception:
  result["error"]=traceback.format_exc()
 finally:
  initial=dict(watched);changes=[]
  for path,identity in initial.items():
   try:
    raw=read(Path(path))
   except Exception as exc:changes.append({"path":path,"error":repr(exc)})
  result.update(phases=phases,all_inputs_unchanged=not changes,input_changes=changes,inputs=initial)
  if changes:result["status"]="FAIL"
  put(a.output/"report.json",enc(result));print(json.dumps({k:v for k,v in result.items()if k!="inputs"},sort_keys=True),flush=True)
 raise SystemExit(0 if result["status"]=="PASS_SOURCE_ROUNDTRIP_AND_COLD_ONLY"else 2)
if __name__=="__main__":main()
