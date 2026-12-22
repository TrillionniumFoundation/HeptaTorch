import ast,base64,contextlib,gzip,hashlib,io,json,os,stat,sys,traceback
from pathlib import Path
q=json.load(sys.stdin);os.umask(0o077)
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watched={}
def need(v,m):
 if not v:raise RuntimeError(m)
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(path,e=None):
 p=Path(path);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute no links");s=p.stat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"regular single-link")
 before={k:str(getattr(s,k))for k in F};b=p.read_bytes();need(before=={k:str(getattr(p.stat(),k))for k in F},"read nine fields");row={**pin(b),"physical":before}
 if e:
  for k in("bytes","sha256","physical"):
   if k in e:need(row[k]==e[k],"exact "+k+" "+str(p))
 if str(p)in watched:need(watched[str(p)]==row,"unchanged input")
 watched[str(p)]=row;return b
def put(path,b):
 p=Path(path);p.parent.mkdir(parents=True,mode=0o700,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"write");f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"full written readback");return{"path":str(p),**pin(b)}
M=Path(q["binding_root"]);R=Path(q["root"]);need(not M.exists()and not R.exists(),"both new output roots absent");M.mkdir(mode=0o700);put(M/"controller.py",q["source"].encode());put(M/"request.json",js(q))
try:
 K=Path(q["original_package"]);rows={x["path"]:x for x in q["original_files"]}
 sdk_index=json.loads(read(K/"evidence/SDK_INPUTS.json",rows["evidence/SDK_INPUTS.json"]))
 def decode(name):
  r=sdk_index["files"][name];b=read(K/("evidence/"+name+"-SDK.json.gz.b64"),rows["evidence/"+name+"-SDK.json.gz.b64"]);compressed=base64.b64decode(b.strip(),validate=True);need(pin(compressed)==r["gzip"],"complete compressed SDK pin");raw=gzip.decompress(compressed);need(pin(raw)==r["raw"],"complete decoded original SDK");return json.loads(raw)
 p_sdk=decode("prepare");d_sdk=decode("driver");old_p=json.loads(p_sdk["start_request"]["stdin"])["after"];old_d=json.loads(d_sdk["start_request"]["stdin"])["after"]
 old_prepare=read(K/"source/prepare.py",rows["source/prepare.py"]).decode();old_driver=read(K/"source/native-driver.py",rows["source/native-driver.py"]).decode();assembler=read(K/"source/assemble.py",rows["source/assemble.py"]).decode()
 need(old_p["source"]==old_prepare and old_d["driver"]==old_driver and old_d["source"]==assembler,"published exact executed source")
 edits=[{"file":"prepare.py","old":'cold["actual_elf_external_calls"]==32768',"new":'cold["actual_elf_external_calls"]==32766'},{"file":"prepare.py","old":'"actual_elf_external_calls":32768',"new":'"actual_elf_external_calls":32766'},{"file":"native-driver.py","old":'prep["actual_elf_external_calls"]==32768',"new":'prep["actual_elf_external_calls"]==32766'}]
 def edit(text,name):
  out=text
  for e in edits:
   if e["file"]==name:need(out.count(e["old"])==1,"one exact call-census literal");out=out.replace(e["old"],e["new"])
  inverse=out
  for e in reversed(edits):
   if e["file"]==name:need(inverse.count(e["new"])==1,"one exact inverse literal");inverse=inverse.replace(e["new"],e["old"])
  need(inverse==text,"complete body inverse");ast.parse(out);return out
 prepare=edit(old_prepare,"prepare.py");driver=edit(old_driver,"native-driver.py");ast.parse(assembler)
 descriptor_raw=read(q["descriptor"]["path"],q["descriptor"]);descriptor=json.loads(descriptor_raw)
 need(set(descriptor["products"])=={"image","runtime","manifest","build"},"four explicit products")
 ci=descriptor.get("client_index",descriptor.get("client_inputs"));need(isinstance(ci,dict),"explicit complete client index")
 modules=json.loads(read(ci["path"],ci));need(len(modules)==13 and set(modules)==set(old_p["modules"]),"all original13")
 cold=json.loads(read(descriptor["cold_report"]["path"],descriptor["cold_report"]))
 need(cold["status"]=="PASS_ONE_COLD_BUILD"and cold["actual_elf_external_calls"]==32766 and cold["native_compiler_and_linker_processes"]==42 and cold["identical_whole_products"]==45 and cold["limits"]==old_p["limits"]and len(cold["limits"])==14,"actual new census and original limits")
 new_p=json.loads(json.dumps(old_p));new_p.update(root=str(R),cold_report=descriptor["cold_report"],cold_directory=cold["products"]["cold1"]["directory"],products=descriptor["products"],client=descriptor["client_root"],client_index=ci,modules=modules,source=prepare)
 changed=["root","cold_report","cold_directory","products","client","client_index","modules","source"]
 need(set(new_p)==set(old_p)and all(new_p[k]==old_p[k]for k in old_p if k not in changed),"no frozen input or helper change")
 inv=json.loads(json.dumps(new_p))
 for k in changed:inv[k]=old_p[k]
 need(inv==old_p and new_p["git_files"]==old_p["git_files"]and new_p["fixed_helpers"]==old_p["fixed_helpers"]and new_p["limits"]==old_p["limits"],"full binding inverse")
 put(M/"before.prepare.py",old_prepare.encode());put(M/"after.prepare.py",prepare.encode());put(M/"before.native-driver.py",old_driver.encode());put(M/"after.native-driver.py",driver.encode());put(M/"assembler.py",assembler.encode());put(M/"literal-edits.json",js(edits));put(M/"prepare-before.json",js(old_p));put(M/"prepare-after.json",js(new_p))
 def stage(name,program,value):
  put(M/(name+"-request.json"),js(value));out=io.StringIO()
  try:
   sys.stdin=io.StringIO(json.dumps(value,allow_nan=False))
   with contextlib.redirect_stdout(out):exec(compile(program,str(M/(name+".py")),"exec"),{"__name__":"__main__"})
  finally:
   raw=out.getvalue().encode();put(M/(name+".stdout"),raw);sys.stdout.write(raw.decode());sys.stdout.flush()
 stage("prepare",prepare,new_p)
 prep_raw=read(R/"preparation-report.json");prep=json.loads(prep_raw);need(prep["status"]=="PASS_COMPLETE_FROZEN_INPUTS_AND_NEW_BINDINGS"and prep["actual_elf_external_calls"]==32766,"real preparation")
 new_d=json.loads(json.dumps(old_d));new_d.update(root=str(R),preparation={"path":str(R/"preparation-report.json"),**pin(prep_raw)},driver=driver)
 need(all(new_d[k]==old_d[k]for k in old_d if k not in("root","preparation","driver"))and new_d["source"]==assembler,"unchanged assembler/frozen rows")
 put(M/"driver-before.json",js(old_d));put(M/"driver-after.json",js(new_d));stage("assemble",assembler,new_d)
 for path,e in list(watched.items()):read(path,e)
 run_raw=read(R/"driver-v1/run.py");need(run_raw==driver.encode(),"whole actual driver")
 inputs_raw=read(R/"driver-v1/RUN_INPUTS.json");inputs=json.loads(inputs_raw);need(inputs["products"]==prep["products"]and inputs["modules"]==modules,"actual binding")
 report={"schema":"heptatorch.sum-view-union.original2130.binding.r40.v1","status":"PASS_EXPLICIT_UNION_BINDING_AND_COMPLETE_SOURCE_INVERSE","original_expected_external_calls":32768,"actual_fixed_external_calls":32766,"global_external_call_capacity":32768,"all14_original_limits_unchanged":True,"edits":edits,"complete_source_body_forward_reverse":True,"all_original_fixtures_references_observers_comparators_and_helpers_unchanged":True,"original_package":str(K),"descriptor":q["descriptor"],"preparation":{"path":str(R/"preparation-report.json"),**pin(prep_raw)},"driver":{"path":str(R/"driver-v1/run.py"),**pin(run_raw)},"inputs":{"path":str(R/"driver-v1/RUN_INPUTS.json"),**pin(inputs_raw)},"modules":modules,"products":prep["products"],"original_inputs":watched,"native_matrix_executed":False,"global17gates":"HOLD"}
 rp=put(M/"report.json",js(report));print(json.dumps({"status":report["status"],"report":rp,"driver":report["driver"],"inputs":report["inputs"],"preparation":report["preparation"]},sort_keys=True),flush=True)
except BaseException as e:
 put(M/"failure.json",js({"error":str(e),"traceback":traceback.format_exc()}));raise
