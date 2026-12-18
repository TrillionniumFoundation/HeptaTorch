#!/usr/bin/env python3
import sys
AUDIT={"process_attempts":0,"network_attempts":0}
def audit(event,args):
 if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):
  AUDIT["process_attempts"]+=1;raise RuntimeError("source intersection prohibits child processes")
 if event.startswith("socket."):
  AUDIT["network_attempts"]+=1;raise RuntimeError("source intersection prohibits networking")
sys.addaudithook(audit)
import base64,gzip,hashlib,json,re,stat,traceback
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gitpin(b):return dict(**pin(b),blob=hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest())
CAPTURE={}
def read(p,want=None):
 p=Path(p);a=p.lstat()
 need(p.is_absolute() and stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete input "+str(p))
 b=p.read_bytes();z=p.lstat()
 need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input "+str(p))
 identity=pin(b)
 if want is not None:need(identity==want,"frozen complete input "+str(p))
 need(CAPTURE.setdefault(str(p),identity)==identity,"complete unchanged input "+str(p))
 return b
def write(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 need(p.read_bytes()==b,"whole written output")
 return dict(path=str(p),**gitpin(b))
def save(p,v):return write(p,(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
FN=re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",re.M)
def bodies(raw,count,label):
 matches=list(FN.finditer(raw));m={x[1].decode():x[0] for x in matches}
 need(len(matches)==len(m)==len(re.findall(rb"^fn ",raw,re.M))==count,"all unique complete functions "+label)
 need(matches and not raw[matches[-1].end():].strip(),"no omitted suffix "+label)
 header=raw[:matches[0].start()]
 gaps=[raw[a.end():b.start()] for a,b in zip(matches,matches[1:])]
 need(all(not x.strip() for x in gaps),"no omitted declarations "+label)
 return m,header,gaps
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated whole source inspection")
request=sys.stdin.buffer.read(1048577);need(len(request)<=1048576,"bounded frozen request")
C=json.loads(request)
need(sys.orig_argv[sys.orig_argv.index("-c")+1]==C["controller_code"],"exact frozen controller executing")
OUT=Path(C["output_root"]);OUT.mkdir(parents=True,exist_ok=False)
write(OUT/"controller.py",C["controller_code"].encode());write(OUT/"config.json",request)
summary=dict(schema="heptatorch.combined-training-owner3397.parent-intersection.r148.v1",status="FAIL_COMPLETE_INTERSECTION_RETAINED",native_executed=False,Torch_executed=False,source_composed=False)
try:
 fma_proof_raw=read(C["training_fma_proof"]["path"],C["training_fma_proof"]["pin"])
 fma_proof=json.loads(fma_proof_raw)
 need(fma_proof["status"]=="PASS_COMPLETE_F32_TANH_VJP_FMA_SOURCE_ONLY" and fma_proof["functions"]==3395 and fma_proof["source"]==C["training_fma"]["pin"],"whole FMA source provenance")
 need(fma_proof["graft"]["whole_parent_inverse"] and fma_proof["graft"]["all3394_other_functions_unchanged"] and fma_proof["graft"]["whole_original_vjp_inverse"],"original FMA source inverse predicates")
 training_path=fma_proof["parent_source_path"];training_proof_path=fma_proof["parent_source_report_path"]
 training_proof_raw=read(training_proof_path,C["training_proof_pin"]);training_proof=json.loads(training_proof_raw)
 need(training_proof==fma_proof["parent_report"],"whole original training proof equals FMA parent report")
 need(training_proof["source"]==C["training_pin"] and training_proof["status"]=="PASS_COMPLETE_TRAINING_JOINT3395_SOURCE_ONLY" and training_proof["functions"]==3395,"original3395 training source provenance")
 need(training_proof["all3395_function_SSA_checked"] and training_proof["all_complete_inputs_unchanged"] and training_proof["graft"]["conflicts"]==[] and training_proof["graft"]["added_name_collisions"]==[],"original training predicates retained")
 qualified_proof_raw=read(C["qualified_proof"]["path"],C["qualified_proof"]["pin"])
 qualified_proof=json.loads(qualified_proof_raw)
 specs={"baseline3335":C["baseline"],"qualified3353":C["qualified"],"training3395":dict(path=training_path,pin=C["training_pin"],functions=3395),"training_fma3395":C["training_fma"]}
 raw={};maps={};headers={};gaps={}
 for label,row in specs.items():
  raw[label]=read(row["path"],row["pin"]);maps[label],headers[label],gaps[label]=bodies(raw[label],row["functions"],label)
 need(len(set(headers.values()))==1,"all complete source headers identical")
 base=maps["baseline3335"];qualified=maps["qualified3353"];training=maps["training3395"];fma=maps["training_fma3395"]
 need(set(base)<=set(qualified) and set(base)<=set(training) and list(training)==list(fma),"all complete ancestor populations")
 fma_changed=[n for n in training if training[n]!=fma[n]]
 need(fma_changed==["ranknf32nonleafmath_vjp_word"],"only complete original FMA derivative changes")
 old=training[fma_changed[0]];new=fma[fma_changed[0]]
 need(raw["training3395"].count(old)==1 and raw["training_fma3395"].count(new)==1 and raw["training3395"].replace(old,new,1)==raw["training_fma3395"] and raw["training_fma3395"].replace(new,old,1)==raw["training3395"],"whole original training/FMA source inverse")
 order=json.loads(C["training_order_text"]);delta=C["training_delta_text"].encode()
 need(pin(delta)==order["source"]==C["training_delta_pin"],"complete frozen training delta")
 delta_map,dh,dg=bodies(delta,55,"training-delta")
 need(dh==b"" and not any(dg) and list(delta_map)==order["changed"]+order["added"],"complete original55 delta source order")
 need(len(order["changed"])==11 and len(order["added"])==44,"original11 changes and44 additions")
 need(all(training[n]==delta_map[n] and fma[n]==delta_map[n] for n in delta_map),"all55 complete training delta functions retained")
 common=sorted(set(training)&set(qualified));training_only=[n for n in training if n not in qualified];qualified_only=[n for n in qualified if n not in training]
 differences=[n for n in common if training[n]!=qualified[n]]
 fma_differences=[n for n in common if fma[n]!=qualified[n]]
 tc=[n for n in base if training[n]!=base[n]];qc=[n for n in base if qualified[n]!=base[n]]
 overlap=[n for n in base if n in tc and n in qc];disagreements=[n for n in overlap if training[n]!=qualified[n]]
 added_shared=[n for n in common if n not in base]
 need(training_only==order["added"],"exact44 exclusive training functions")
 need(qualified_only==C["owner_helper_order"],"exact two exclusive Owner helpers")
 need(len(common)==3351 and len(set(training)|set(qualified))==3397,"exact3397 complete function union")
 need(all(qualified[n]==base[n] for n in order["changed"]),"all11 training replacement targets unchanged on qualified side")
 population=[]
 for name in sorted(set(training)|set(qualified)):
  row={"name":name}
  for label,m in maps.items():
   if name in m:row[label]=pin(m[name])
  row["training_equals_qualified"]=name in training and name in qualified and training[name]==qualified[name]
  population.append(row)
 full=dict(schema="heptatorch.full-four-parent-function-intersection.r148.v1",sources={label:dict(path=specs[label]["path"],**pin(raw[label])) for label in raw},
  headers={label:dict(identity=pin(headers[label]),text=headers[label].decode(),all_inter_function_gaps_empty=not any(gaps[label])) for label in raw},
  function_population=population,common_functions=common,training_only=training_only,qualified_only=qualified_only,
  whole_common_function_differences={n:{label:maps[label][n].decode() for label in ("training3395","training_fma3395","qualified3353")} for n in differences},
  source_proof_paths=dict(training=training_proof_path,training_fma=C["training_fma_proof"]["path"],qualified=C["qualified_proof"]["path"]),
  source_proof_pins=dict(training=pin(training_proof_raw),training_fma=pin(fma_proof_raw),qualified=pin(qualified_proof_raw)),original_training_order=order)
 full_row=save(OUT/"full-function-intersection.json",full)
 encoded=gzip.compress(Path(full_row["path"]).read_bytes(),compresslevel=9,mtime=0)
 need(gzip.decompress(encoded)==Path(full_row["path"]).read_bytes(),"whole compression inverse")
 gzip_row=write(OUT/"full-function-intersection.json.gz",encoded);parts=[]
 for index,start in enumerate(range(0,len(encoded),45000)):
  part=encoded[start:start+45000];row=write(OUT/("intersection-part-%04d.b64"%index),base64.b64encode(part)+b"\n");row["raw"]=gitpin(part);parts.append(row)
 for p,want in tuple(CAPTURE.items()):read(p,want)
 need(AUDIT=={"process_attempts":0,"network_attempts":0},"zero child process/network attempts")
 summary.update(status="PASS_COMPLETE_FOUR_PARENT_INTERSECTION_ONLY",sources=full["sources"],shared_functions=len(common),union_functions=3397,training_only=training_only,qualified_only=qualified_only,
  training_changed_from_baseline=tc,qualified_changed_from_baseline=qc,same_baseline_changed_by_both=overlap,baseline_overlap_body_disagreements=disagreements,
  added_shared=added_shared,added_shared_body_differences=[n for n in added_shared if training[n]!=qualified[n]],
  all_common_training_vs_qualified_differences=differences,all_common_fma_training_vs_qualified_differences=fma_differences,
  training_targets_changed_on_qualified=[n for n in order["changed"] if qualified[n]!=base[n]],
  all55_original_training_delta_functions_retained_in3395=True,whole_training_fma_inverse=True,
  full_intersection=full_row,gzip=gzip_row,parts=parts,source_proof_paths=full["source_proof_paths"],source_proof_pins=full["source_proof_pins"],
  all_complete_inputs_unchanged=True,inputs=CAPTURE,audit=AUDIT,semantic_resolution_not_yet_performed=True,qualification_transferred=False)
except BaseException:summary["error"]=traceback.format_exc()
row=save(OUT/"summary.json",summary)
print(json.dumps({k:summary.get(k) for k in ("status","shared_functions","union_functions","all_common_training_vs_qualified_differences","all_common_fma_training_vs_qualified_differences","baseline_overlap_body_disagreements","error")},sort_keys=True))
print(json.dumps({"summary":row},sort_keys=True))
raise SystemExit(int(summary["status"]!="PASS_COMPLETE_FOUR_PARENT_INTERSECTION_ONLY"))
