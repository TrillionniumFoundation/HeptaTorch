#!/usr/bin/env python3
"""Read-only complete1177 source/model evidence packaging; no build or qualification execution."""
import hashlib,io,json,lzma,re,shutil,stat,tarfile
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime"
O=B/"prelu1177-complete-source-model-evidence-v1"
P=T/"integrated_activation1173_prelu_layout"
CONTRACT="a254b819fff9744a85b4be807c0c90f6210672104221747326cf70ebcf3f8c15"
SOURCE="52bfc273abc353858d3296c434ce4add065803f777e01c656e65b14ca654c1a5"
DIRECTORIES=("prelu1173-layout-repair-v1","prelu1177-reduction-stress-v1","prelu1177-full-frozen-layout-census-v1",
 "prelu1177-full-frozen-backward-words-model-v1","prelu1177-full-frozen-backward-words-model-v2","prelu1177-full-frozen-backward-words-model-v3")
STEMS=("census-prelu1177-frozen-backward-layout-v1","model-prelu1177-full-frozen-backward-words-v1",
 "model-prelu1177-full-frozen-backward-words-v2","model-prelu1177-full-frozen-backward-words-v3")
sha=lambda b:hashlib.sha256(b).hexdigest()
def data(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode) and not p.is_symlink(),str(p)
 b=p.read_bytes();z=p.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 assert key(a)==key(z) and len(b)==a.st_size,str(p)
 return b,stat.S_IMODE(a.st_mode)
def put(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 p.chmod(mode)
def main():
 cr,_=read(P/"source-contract.json");assert sha(cr)==CONTRACT
 contract=json.loads(cr)
 assert contract["source_sha256"]==SOURCE and contract["functions"]==1177
 assert contract["native_execution_performed"] is False and contract["numerical_qualification_transferred"] is False
 assert contract["changed_functions"]==["native_prelu_backward_order"] and len(contract["added_functions"])==4
 production=set(contract["local_inputs"])|{"source-contract.json"};assert len(production)==18
 for name,pin in contract["local_inputs"].items():assert sha(read(P/name)[0])==pin
 extras={x.name for x in P.iterdir()}-production
 for name in extras:
  raw,mode=read(P/name);assert re.fullmatch(r"\.hepta-lock-[0-9a-f]{24}",name) and raw==b"" and mode==0o600,name
 origins={};censuses={}
 def collect(d,prefix):
  assert d.is_dir() and not d.is_symlink(),str(d)
  paths=list(sorted(d.rglob("*")));files=[]
  for p in paths:
   assert not p.is_symlink(),str(p)
   if p.is_file():files.append(p)
   else:assert p.is_dir(),str(p)
  censuses[str(d)]=[str(p.relative_to(d)) for p in files]
  for p in files:
   name=prefix+"/"+str(p.relative_to(d));assert name not in origins
   origins[name]=p
 collect(P,"HeptaTorch/tools/current_runtime/integrated_activation1173_prelu_layout")
 for name in DIRECTORIES:collect(B/name,"evidence/"+name)
 requested_scripts=[]
 for stem in STEMS:
  required=B/(stem+".py");read(required);requested_scripts.append(required)
  derivative=B/(stem+"-derivation.json")
  if derivative.exists():requested_scripts.append(derivative)
 for p in requested_scripts:origins["executed-inputs/"+p.name]=p
 originals={}
 for version in (1,2,3):
  p=B/("prelu1177-full-frozen-backward-words-model-v"+str(version))/"authoritative-terminal.json"
  raw,_=read(p);wrapper=json.loads(raw);state=json.loads(wrapper["status"]["content"][0]["text"])
  output=json.loads(wrapper["read"]["content"][0]["text"])
  assert state["job_id"]==wrapper["job_id"]==output["job_id"]
  assert state["exit_code"]==(0 if version==3 else 1) and state["state"]==("succeeded" if version==3 else "failed")
  assert state["output_complete"] is True and state["output_durable"] is True
  assert not state["timed_out"] and not state["cancelled"] and wrapper["native_executed"] is False
  for channel in ("stdout","stderr"):
   part=output[channel];raw_output=bytes.fromhex(part["bytes_hex"])
   assert part["offset"]==0 and part["eof"] is True and len(raw_output)==part["size"]==part["next_offset"]
   assert len(raw_output)==state["log_bytes"][channel]["seen"]==state["log_bytes"][channel]["stored"]
  originals["model-v"+str(version)]=dict(path=str(p),sha256=sha(raw),job_id=state["job_id"],state=state["state"],exit_code=state["exit_code"],complete_actual_output=True)
 final_raw,_=read(B/"prelu1177-full-frozen-backward-words-model-v3/report.json")
 assert sha(final_raw)=="2df75f6a84a88036a4105925bf1cb7090d2a8a0d9e779f1a55ea39d8e2ef8461"
 rows={};objects={}
 for name,p in origins.items():
  raw,mode=read(p);h=sha(raw);rows[name]=dict(bytes=len(raw),sha256=h,mode=mode,source_path=str(p))
  if h in objects:assert read(objects[h])[0]==raw
  else:objects[h]=p
 manifest=dict(schema="heptatorch.complete-prelu1177-source-model-evidence-cas.v1",files=rows,files_count=len(rows),
  raw_bytes=sum(v["bytes"] for v in rows.values()),unique_objects=len(objects),production_files=18,
  production_directory_sidecar_files=len(extras),source_sha256=SOURCE,source_contract_sha256=CONTRACT,functions=1177,
  scope_directories=[str(B/name) for name in DIRECTORIES],requested_input_scripts=[str(p) for p in requested_scripts],
  original_failed_and_successful_model_terminals=originals,
  no_input_files_modified=True,native_executed=False,Torch_executed=False,compiler_executed_by_packager=False,
  source_models_are_not_native_qualification=True,external_parent_source_tree_recursively_repacked=False,
  all_requested_model_failure_versions_preserved=True,github_binary_uploads_completed=False)
 assert shutil.disk_usage(B).free>2*manifest["raw_bytes"]+2**30
 O.mkdir(exist_ok=False);mraw=data(manifest);put(O/"complete-members.json",mraw);archive=O/"complete.cas.tar.xz"
 print(json.dumps(dict(stage="compress-complete-source-models",files=len(rows),raw_bytes=manifest["raw_bytes"],unique=len(objects))),flush=True)
 with lzma.open(archive,"wb",preset=3) as comp:
  with tarfile.open(fileobj=comp,mode="w|",format=tarfile.PAX_FORMAT) as tar:
   for name,p in [("manifest.json",None)]+[("cas/"+h,objects[h]) for h in sorted(objects)]:
    raw=mraw if p is None else read(p)[0]
    if p is not None:assert sha(raw)==name[4:]
    info=tarfile.TarInfo(name);info.size=len(raw);info.mode=0o444;info.mtime=0;info.uid=info.gid=0;info.uname=info.gname=""
    tar.addfile(info,io.BytesIO(raw))
 print(json.dumps(dict(stage="full-physical-CAS-and-original-mode-roundtrip",archive_bytes=archive.stat().st_size)),flush=True)
 objects_dir=O/"verified-cas";objects_dir.mkdir();seen=set()
 with tarfile.open(archive,"r:xz") as tar:
  for member in tar:
   assert member.isfile() and member.name not in seen;seen.add(member.name)
   raw=tar.extractfile(member).read();assert len(raw)==member.size
   if member.name=="manifest.json":assert raw==mraw
   else:
    h=member.name.removeprefix("cas/");assert member.name=="cas/"+h and h in objects and sha(raw)==h and read(objects[h])[0]==raw
    put(objects_dir/h,raw,0o444)
 assert seen=={"manifest.json"}|{"cas/"+h for h in objects}
 for name,row in rows.items():
  raw=(objects_dir/row["sha256"]).read_bytes();p=O/"roundtrip"/name;put(p,raw,row["mode"])
  current,mode=read(origins[name]);restored,rmode=read(p)
  assert raw==current==restored and len(raw)==row["bytes"] and sha(raw)==row["sha256"] and mode==rmode==row["mode"]
 for name,files in censuses.items():
  d=Path(name);assert not any(p.is_symlink() for p in d.rglob("*"))
  assert [str(p.relative_to(d)) for p in sorted(d.rglob("*")) if p.is_file()]==files,str(d)
 with archive.open("rb") as f:
  h=hashlib.sha256()
  while block:=f.read(1048576):h.update(block)
 result=dict(status="PASS_COMPLETE_PRELU1177_SOURCE_MODEL_BYTES_MODES_CAS_AND_FAILURE_READBACK",
  files=len(rows),raw_bytes=manifest["raw_bytes"],unique_objects=len(objects),archive_bytes=archive.stat().st_size,
  archive_sha256=h.hexdigest(),manifest_sha256=sha(mraw),source_sha256=SOURCE,source_contract_sha256=CONTRACT,
  production_files=18,functions=1177,all_complete_requested_scopes_included=True,
  preserved_model_versions=[1,2,3],original_model_terminal_states=originals,native_execution_performed=False,
  compiler_or_Torch_reexecuted=False,full_pytorch_rewrite_complete=False,github_binary_uploads_completed=False,
  git_tree_created=False,git_commit_or_ref_updated=False)
 put(O/"report.json",data(result));print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
