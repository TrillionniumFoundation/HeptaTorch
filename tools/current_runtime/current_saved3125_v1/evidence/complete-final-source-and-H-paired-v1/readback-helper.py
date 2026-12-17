import gzip,hashlib,json,os,stat,sys,time
from pathlib import Path
D=Path("/tmp/HeptaTorch-current-saved3125-paired-H-v1")
G=D/"paired-cold";B=G/"build";OUT=Path("/tmp/HeptaTorch-current-saved3125-cold-readback-v1")
def need(v,m):
 if not v:raise ValueError(m)
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"ordinary complete file "+str(p))
 b=p.read_bytes();c=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(c,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable whole read");return b
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def filepin(p):return pin(read(p))
def save(p,b):
 with p.open("xb") as f:f.write(b)
def dump(p,v):save(p,(json.dumps(v,sort_keys=True,indent=2)+"\n").encode())
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"real isolated whole cold readback")
OUT.mkdir(exist_ok=False);started=time.monotonic()
outer_raw=read(G/"report.json");outer=json.loads(outer_raw)
need(outer["status"]=="PASS_COMPLETE_PAIRED_COLD_BUILD_ONLY" and outer["functions"]==3125 and outer["units"]==59 and outer["paired_artifacts"]==184 and outer["all_bound_inputs_unchanged"] and outer["complete_products_identical"],"complete original outer PASS")
paired_raw=read(B/"report.json");paired=json.loads(paired_raw)
need(pin(paired_raw)==dict(bytes=98318,sha256="f1f4b7ba4beccd0ea0ebed4538efa28a5d563b0b69c023161686257502a011e3"),"frozen entire original paired report")
need(paired["status"]=="PASS_CURRENT_SAVED3125_PAIRED_COLD_BUILD_ONLY" and paired["functions"]==3125 and paired["all_inputs_unchanged"] and paired["complete_products_identical"] and paired["complete_parent_inverse"],"all original paired predicates")
source=dict(bytes=10237090,sha256="16456ce6bc379aca3f721c98f5e2fd059d9549bf3faa7d0d5641967ea38f14d5")
native=dict(bytes=11718656,sha256="62dfee2efcd1be2e837b573221c3a92b04e13bac5db46e909bd7de4d6eaa7acb")
need(filepin(B/"composed/aggregate.hepta")==source and paired["source"]==source,"whole actual complete source")
before=json.loads(read(G/"inputs-before.json"));after=json.loads(read(G/"inputs-after.json"));need(before==after,"entire original controller before/after")
physical={}
for path,want in before.items():
 actual=filepin(path);need(actual==want,"current complete original input "+path);physical[path]=actual
for path,want in paired["inputs"].items():
 actual=filepin(path);need(actual==want,"every complete original paired input "+path)
 if path in physical:need(physical[path]==actual,"consistent complete input bindings")
 physical[path]=actual
for label,row in paired["child_reports"].items():
 need(filepin(row["path"])=={k:row[k] for k in ("bytes","sha256")},"complete original child report "+label)
products={}
native_reports={}
for label in ("native-first","native-second"):
 folder=B/label;original=json.loads(read(folder/"build.json"))
 need(original["status"]=="PASS_NATIVE_BUILD_ONLY" and original["functions"]==3125 and original["units_planned"]==59 and len(original["processes"])==60 and not original["objects_reused"] and original["all_inputs_unchanged"] and original["native_sha256"]==native["sha256"] and original["source_sha256"]==source["sha256"],"all complete original native predicates")
 now={}
 for p in sorted(folder.rglob("*")):
  need(not p.is_symlink(),"ordinary actual native products")
  if p.is_file() and p.relative_to(folder).as_posix()!="build.json":now[p.relative_to(folder).as_posix()]=filepin(p)
 need(len(now)==184 and now==paired["builds"][label]["artifacts"],"every complete actual object/source/tool/native product")
 need(filepin(folder/"heptatorch")==native,"whole actual ELF")
 for path,want in original["inputs"].items():
  actual=filepin(path);need(actual==want,"every complete native original input")
  if path in physical:need(physical[path]==actual,"consistent physical native input")
  physical[path]=actual
 products[label]=now;native_reports[label]=filepin(folder/"build.json")
need(products["native-first"]==products["native-second"],"physical 184-way equality")
rels=["transport-report.json","controller.py","paired-cold/report.json","paired-cold/request.json","paired-cold/startup-resource.json","paired-cold/inputs-before.json","paired-cold/inputs-after.json","paired-cold/control/runner.json","paired-cold/control/resource-report.json","paired-cold/control/complete-process-inverse.json","paired-cold/control/runner.stdout","paired-cold/control/runner.stderr","paired-cold/build/report.json","paired-cold/build/composed/source-admission.json","paired-cold/build/source/partition.json","paired-cold/build/native-first/build.json","paired-cold/build/native-second/build.json"]
for stage in ("compose","partition","native-first","native-second"):
 for name in ("stdout","stderr"):rels.append("paired-cold/build/processes/"+stage+"/"+name+".bin")
files=[]
for rel in rels:
 p=D/rel
 if not p.exists():
  need(rel.endswith(("/stdout.bin","/stderr.bin")),"all mandatory complete reports exist "+rel)
  continue
 b=read(p);files.append(dict(path=rel,content=b.decode(),**pin(b)))
for path,want in physical.items():need(filepin(path)==want,"all physically read complete inputs unchanged")
need(read(G/"report.json")==outer_raw and read(B/"report.json")==paired_raw,"both original final reports unchanged")
package=(json.dumps(dict(schema="heptatorch.current-saved3125.complete-original-cold-texts.v1",files=files),sort_keys=True,separators=(",",":"))+"\n").encode()
packed=gzip.compress(package,9,mtime=0);save(OUT/"complete-original-texts.json.gz",packed)
dump(OUT/"physical-inputs.json",physical);dump(OUT/"physical-paired-products.json",products)
summary=dict(schema="heptatorch.current-saved3125.physical-cold-readback.v1",status="PASS_COMPLETE_ORIGINAL_PAIRED_COLD_PHYSICAL_READBACK_ONLY",source=source,native=native,original_outer=pin(outer_raw),original_paired=pin(paired_raw),original_native_reports=native_reports,functions=3125,units_per_build=59,processes_per_build=60,complete_products_per_build=184,all_complete_products_identical=True,complete_physical_inputs=len(physical),complete_input_bytes=sum(x["bytes"] for x in physical.values()),all_complete_inputs_unchanged=True,texts=len(files),text_bytes=sum(x["bytes"] for x in files),compressed=pin(packed),expanded=pin(package),elapsed_seconds=time.monotonic()-started,native_executed=False,Torch_executed=False,numerical_qualification_claimed=False)
dump(OUT/"report.json",summary)
print(json.dumps(summary,sort_keys=True),flush=True)
