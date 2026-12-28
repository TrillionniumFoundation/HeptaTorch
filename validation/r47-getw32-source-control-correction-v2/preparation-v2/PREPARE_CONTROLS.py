"""Create-only exact getw32 controls and full parent-file preflight; execute no SOURCE or model."""
import argparse,ast,base64,concurrent.futures,hashlib,json,os,pathlib,re,stat,time,traceback
P=pathlib.Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,expected,seen):
 p=P(path);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute regular source")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"one regular source");b=f.read();z=os.fstat(f.fileno())
 keys=("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")
 need(all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in keys),"stable complete source")
 need(pin(b)==ident(expected),"whole expected source "+str(p))
 e=dict(path=str(p),**pin(b),physical={k:getattr(z,k)for k in keys})
 need(str(p)not in seen or seen[str(p)]==e,"stable repeated source");seen[str(p)]=e;return b
def put(path,b):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(path.read_bytes()==b,"complete create-only write/readback")
 return dict(path=str(path),**pin(b))
def inverse(old,new,proof):
 need(pin(old)==proof["before"]and pin(new)==proof["after"],"whole controller endpoints")
 x=old
 for e in proof["edits"]:
  a=e["before_utf8"].encode();b=e["after_utf8"].encode();need(x.count(a)==1,"one forward control edit");x=x.replace(a,b,1)
 need(x==new,"complete control forward")
 for e in reversed(proof["edits"]):
  a=e["before_utf8"].encode();b=e["after_utf8"].encode();need(x.count(b)==1,"one reverse control edit");x=x.replace(b,a,1)
 need(x==old,"complete control reverse")
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--bundle",required=True,type=P);a=ap.parse_args()
 raw=a.bundle.read_bytes();q=json.loads(raw);out=P(q["output"]);out.mkdir(parents=True,exist_ok=False)
 R=dict(schema="r47.getw32.control-preparation.v1",status="STARTING",started_time_ns=time.time_ns(),bundle=dict(path=str(a.bundle),**pin(raw)),SOURCE_executed=False,model_executed=False,compiler_executed=False,native_executed=False,Torch_executed=False)
 seen={};errors=[];values={};written={}
 try:
  need(q["schema"]=="r47.getw32.control-materialization.v1","fixed materialization scope")
  controls=P(q["controls"]);need(not controls.exists()and controls.is_absolute(),"fresh controls")
  need(all(q[k]is False for k in("source_execution_requested","model_execution_requested","compiler_execution_requested","native_execution_requested")),"metadata-only operation")
  need(len(q["files"])==105,"complete105 control population")
  for name,e in q["files"].items():
   need(not P(name).is_absolute()and ".."not in P(name).parts,"relative unique control")
   try:
    if "origin"in e:b=read(e["origin"],e,seen)
    elif "parts"in e:b=b"".join(read(part["path"],part,seen)for part in e["parts"])
    else:b=base64.b64decode(e["data_base64"],validate=True)
    need(pin(b)==ident(e),"complete control "+name)
    if name.endswith(".py"):ast.parse(b,name);compile(b,name,"exec")
    values[name]=b
   except BaseException as ex:errors.append(dict(member=name,expected=ident(e),origin=e.get("origin"),type=type(ex).__name__,text=str(ex)))
  need(not errors,"all complete control inputs required")
  cm=json.loads(values["CONTROL_MANIFEST.json"])
  need(set(cm["files"])==set(values)-{"CONTROL_MANIFEST.json"},"complete control manifest")
  for name,e in cm["files"].items():need(pin(values[name])==e,"complete manifest member")
  fixed=json.loads(values["FIXED_INPUTS.json"])
  need(len(fixed["files"])==101,"complete source dependency population")
  for name,e in fixed["files"].items():need(pin(values[name])==e,"whole fixed source dependency")
  for old,new,proof in(("SOURCE.original.py","SOURCE.py","GETW32_SOURCE_CONTROL_INVERSE.json"),("RUN_SOURCE.original.py","RUN_SOURCE.py","GETW32_RUNNER_CONTROL_INVERSE.json"),("GETW7_MODEL.original.py","GETW7_MODEL_REPLAY.py","GETW7_MODEL_CONTROL_INVERSE.json")):
   inverse(values[old],values[new],json.loads(values[proof]))
  sp=json.loads(values["GETW32_SOURCE_CONTROL_INVERSE.json"]);core=sp["whole_original_semantic_core"].encode()
  need(pin(core)==sp["semantic_core"]and values["SOURCE.original.py"].count(core)==values["SOURCE.py"].count(core)==1,"complete original semantic core")
  gp=json.loads(values["GETW7_MODEL_CONTROL_INVERSE.json"]);core=gp["whole_original_predicate_core"].encode()
  need(pin(core)==gp["predicate_core"]and values["GETW7_MODEL.original.py"].count(core)==values["GETW7_MODEL_REPLAY.py"].count(core)==1,"complete original seven-function model core")
  config=json.loads(values["RUN_SOURCE_INPUTS.json"]);stage=config["stage"]
  need(stage["timeout_seconds"]==180 and stage["memory_max_bytes"]==2147483648 and stage["command"][:4]==["/usr/bin/python3","-I","-S","-B"],"original SOURCE resource/executable contract")
  need(re.fullmatch("[a-z0-9-]+",stage["name"]) and stage["unit"]=="heptatorch-r47-c188-"+stage["name"]+"-followupv2.service","exact original supervisor unit contract before dispatch")
  need(stage["command"][4]==str(controls/"SOURCE.py")and stage["command"][8]==str(controls/"PARENT_SOURCE_INDEX.json"),"exact new controller and original index argv")
  base=P(stage["command"][6]);I=json.loads(values["PARENT_SOURCE_INDEX.json"]);parent_rows={}
  for group,directory,count in(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14)):
   p=base/directory;need(p.is_dir(),"complete physical parent directory")
   need({x.relative_to(p).as_posix()for x in p.rglob("*")if x.is_file()}==set(I[group])and len(I[group])==count,"exact parent membership")
   for name,e in I[group].items():
    path=p/name
    try:read(path,e,seen);parent_rows[str(path)]=ident(e)
    except BaseException as ex:errors.append(dict(parent_member=group+"/"+name,path=str(path),expected=ident(e),type=type(ex).__name__,text=str(ex)))
  need(not errors and len(parent_rows)==110,"all complete original110 input identities")
  controls.mkdir(parents=True,exist_ok=False)
  tasks=[(name,controls/name,b)for name,b in values.items()]
  need(len({str(p)for n,p,b in tasks})==105,"unique independent targets")
  with concurrent.futures.ThreadPoolExecutor(max_workers=4,thread_name_prefix="getw32-control")as executor:
   futures=[executor.submit(put,path,b)for name,path,b in tasks]
   for (name,path,b),future in zip(tasks,futures):
    e=future.result();need(e["path"]==str(path)and ident(e)==pin(b),"ordered materialization identity");written[name]=e
  for name,e in written.items():need((controls/name).read_bytes()==values[name],"all105 complete postwrite")
  for path,e in list(seen.items()):read(path,e,seen)
  R.update(status="PASS_COMPLETE105_CONTROL_AST_INVERSE_AND_PARENT110_PREFLIGHT",controls=str(controls),control_count=105,complete_parent_count=110,control_files=written,parent_files=parent_rows,inputs=seen,all_original_control_relations_exact=True,all105_AST_and_complete_bytes=True,all110_parent_bytes=True,all_inputs_unchanged=True,actual_SOURCE=None,actual_cold=None,actual_native=None)
 except BaseException as e:R.update(status="FAIL_GETW32_CONTROL_PREPARATION",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()),input_errors=errors,written_files=written,verified_control_count=len(values))
 R["finished_time_ns"]=time.time_ns();rp=put(out/"REPORT.json",enc(R));print(json.dumps(dict(status=R["status"],report=rp,errors=R.get("input_errors"),actual_SOURCE=None),sort_keys=True),flush=True)
 return 0 if R["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
