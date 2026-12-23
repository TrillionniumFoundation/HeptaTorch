import base64,concurrent.futures,gzip,hashlib,json,os,stat,sys
from pathlib import Path
q=json.load(sys.stdin);R=Path(q["root"]);R.mkdir(parents=True,exist_ok=False);P=R/"repository/validation/original-r3-resource-native-r40-v1";P.mkdir(parents=True)
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,want=None,keep=True):
 p=Path(p);need(p.is_absolute()and not any(z.is_symlink()for z in(p,*p.parents)),"absolute ordinary input")
 with p.open("rb")as f:
  s=os.fstat(f.fileno());need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"ordinary unique input "+str(p));ph={k:str(getattr(s,k))for k in F};parts=[];h=hashlib.sha256();size=0
  while True:
   b=f.read(1<<20)
   if not b:break
   h.update(b);size+=len(b)
   if keep:parts.append(b)
  need(ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F},"stable descriptor")
 need(ph=={k:str(getattr(p.lstat(),k))for k in F},"stable path")
 row=dict(bytes=size,sha256=h.hexdigest(),mode=stat.S_IMODE(s.st_mode),physical=ph)
 if want:need(all(row[k]==v for k,v in want.items()if k in row),"exact complete input "+str(p))
 return b"".join(parts)if keep else None,row
def put(p,b,mode=0o644):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(mode);got,row=read(p);need(got==b,"whole written output");return dict(path=str(p),**row)
def files(root):
 out=[]
 for d,ds,fs in os.walk(root,followlinks=False):
  need(not any((Path(d)/n).is_symlink()for n in ds),"no directory links")
  out.extend(str((Path(d)/n).relative_to(root))for n in fs)
 need(len(out)==len(set(out)),"unique membership");return sorted(out)
def inventory(root):
 def one(rel):return rel,read(root/rel,keep=False)[1]
 with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:return dict(pool.map(one,files(root)))
def portable(row):return{k:row[k]for k in("bytes","sha256","mode")}
records={};sources={}
def record(name,path,want=None):
 need(name not in records and not Path(name).is_absolute()and".."not in Path(name).parts,"unique relative archive record")
 b,row=read(path,want);records[name]={"base64":base64.b64encode(b).decode(),"original":{"path":str(path),**row}};sources[str(path)]=row;return row
def generated(name,b,mode=0o644):
 need(name not in records,"unique generated record")
 records[name]={"base64":base64.b64encode(b).decode(),"original":{"bytes":len(b),"sha256":sha(b),"mode":mode,"generated":True}}
def copy(name,path,want=None):
 b,row=read(path,want);put(P/name,b,row["mode"]);sources[str(path)]=row;return row
C=Path(q["candidate"]);V=C.parent
raw,invrow=read(V/"complete-candidate-before-native.json",dict(bytes=3969264,sha256="e24fd4de44134ee59af266f5009cec388413f4067c5db7f12d8929e18e0d0c71"));target=json.loads(raw)
need(len(target)==18943,"whole qualified source denominator")
before_physical=inventory(C);need({k:portable(v)for k,v in before_physical.items()}==target,"all complete qualified source bytes and modes")
put(R/"CAPTURED_SOURCE_BEFORE.json",enc(before_physical))
r3=Path(q["domain"]);ir,ip=read(r3/"INPUTS.json",dict(bytes=6015,sha256="1baa9a30eb07d3b3d05d63d81b655a625b54c3af55129a3364db152f9831efad"));idx=json.loads(ir);need(len(idx["files"])==39,"all original source-domain members")
domain_files={**idx["files"],"INPUTS.json":dict(bytes=len(ir),sha256=sha(ir))}
added={}
for rel,want in domain_files.items():
 row=copy("source/domain/"+rel,r3/rel,want);dest="tests/current_runtime_resources/r3_budget_domain_v1/"+rel
 need(target[dest]==portable(row),"same actual new40 source");added[dest]={"package_path":"source/domain/"+rel,**portable(row)}
changes={}
for rel,leaf in [("tests/current_runtime_resources/adapter.py","adapter.py"),("tools/current_runtime/successor_admission/derivations.json","derivations.json"),("tools/current_runtime/successor_admission/run-config.json","run-config.json")]:
 bpath=V/"before"/("tests/current_runtime_resources/adapter.py"if leaf=="adapter.py"else leaf)
 old,oldpin=read(bpath);new,newpin=read(C/rel,target[rel]);need(old!=new,"one declared whole-source change")
 put(P/"source/before"/leaf,old);put(P/"source/after"/leaf,new)
 sources[str(bpath)]=oldpin
 changes[rel]={"before":{"package_path":"source/before/"+leaf,"bytes":len(old),"sha256":sha(old),"mode":target[rel]["mode"]},"after":{"package_path":"source/after/"+leaf,**target[rel]}}
basis=dict(target)
for rel in added:del basis[rel]
for rel,row in changes.items():basis[rel]={k:row["before"][k]for k in("bytes","sha256","mode")}
need(len(basis)==18903,"exact original full basis denominator")
pr_raw,pr_pin=read(V/"request.json",dict(bytes=8195,sha256="1e47519327ed836fa938560bba72592d3b06bcb43ddb90840f16414b02cc3563"));pr=json.loads(pr_raw)
reference_before=json.loads(read(Path(pr["source33"])/"complete-candidate-before.json")[0])
restored=json.loads(read(Path(pr["previous"]).parent/"ORIGINAL_INPUTS_RESTORED.json")[0])
for row in restored["restored"]:
 need(row["relative"]not in reference_before,"only declared original restoration")
 reference_before[row["relative"]]={k:row[k]for k in("bytes","sha256","mode")}
need(reference_before==basis,"complete recovered basis equals original preparation membership/bytes/modes")
bindex=enc(basis);aindex=enc(target);generated("indexes/v20.json",bindex);generated("indexes/v21.json",aindex)
derraw,derpin=read(V/"R3_ADAPTER_DERIVATION.json",dict(bytes=8395,sha256="259fc4168266e213842557e8aaba9914f9fb47e123c7bf75f1158375debb7c03"));der=json.loads(derraw)
put(P/"source/ADAPTER_DERIVATION.json",derraw)
fullnew=(P/"source/after/adapter.py").read_bytes();fullold=(P/"source/before/adapter.py").read_bytes();inverse=fullnew
for edit in reversed(der["edits"]):
 a,b=edit["before"].encode(),edit["after"].encode();need(inverse.count(b)==edit["count"]==1,"one whole method inverse");inverse=inverse.replace(b,a,1)
need(inverse==fullold and not der["original_native_recipe_changed"]and not der["original_numeric_budget_changed"]and not der["original_owner_and_wire_assertions_changed"],"complete adapter inverse")
contract=dict(schema="heptatorch.r3-resource.full-source-transform.r40.v1",basis={"record":"indexes/v20.json","bytes":len(bindex),"sha256":sha(bindex),"files":18903,"source_bytes":sum(v["bytes"]for v in basis.values())},target={"record":"indexes/v21.json","bytes":len(aindex),"sha256":sha(aindex),"files":18943,"source_bytes":sum(v["bytes"]for v in target.values())},added=added,changed=changes,whole_existing_files_changed=3,new_files=40,original_native_recipes_unchanged=True,original_numeric_budget_unchanged=True,original_owner_wire_and_recovery_predicates_unchanged=True,all_full18943_inputs_publicly_distributed=False,external_frozen_basis_required=True,basis_git_commit=None)
contractpin=put(P/"source/CONTRACT.json",enc(contract))
for which in("native","cold"):
 root=Path(q[which+"_root"])
 for src,dest in[("controller.py",which+"_controller.py"),("REQUEST.json",which+"_request.json"),("DERIVATION.json",which+"_derivation.json")]:copy("original/"+dest,root/src,q["pins"][which+"_"+src])
# Exact preexisting cold receipt and all original source inputs. Toolchain remains a separately pinned external input.
hist,hr=read(Path(q["historical_build"]),dict(bytes=68861,sha256="fc867b19b8c494d90b66e69feddd020b3b0ccd7f4fbb8d5a34a9815c17556117"));history=json.loads(hist);put(P/"original/historical-build.json",hist)
native_root=Path(q["native_source"])
native_source={}
toolchain={}
for spelling,want in history["inputs"].items():
 path=Path(spelling)
 if path.is_relative_to(native_root):
  rel=path.relative_to(native_root).as_posix();row=record("native-source/"+rel,path,want);native_source[rel]=portable(row)
 else:
  _,row=read(path,want,False);toolchain[spelling]=portable(row)
need(len(native_source)==46 and len(toolchain)==2,"complete original native46 and external2 toolchain")
generated("indexes/native-source.json",enc(native_source));generated("indexes/toolchain.json",enc(toolchain))
# Freeze the exact static external dependency closure actually read by both original reports.
nr=Path(q["native_root"])/"run-v1"
external={}
for relative,want in[("qualification/report.json",dict(bytes=738059,sha256="ea9352361173a4f7e6b62289df5ed28e7fc9ce35ea0dc5ae9c1c83decf9fc3fe")),("qualification/r3/actual/report.json",dict(bytes=962156,sha256="8b2b0183c5a0a701a22eb7d99461e4066814a25d8f6fccda3ee00ab8aaa6002a"))]:
 report=json.loads(read(nr/relative,want)[0])
 for spelling,want in report["inputs"].items():
  p=Path(spelling)
  if any(p.is_relative_to(z)for z in(C,nr,Path(q["cold_root"])/"run-v1")):continue
  need(spelling not in external or external[spelling]==want,"same original external declaration")
  external[spelling]=want
for spelling,want in toolchain.items():
 if spelling not in external:external[spelling]=want
external= dict(sorted(external.items()));generated("indexes/frozen-external-inputs.json",enc(external))
# Preserve the complete original native run, including every physical owner and wire record.
for rel in files(Path(q["native_root"])):record("recorded/native-v2/"+rel,Path(q["native_root"])/rel)
# Preserve every original cold record except generated image/object/runtime copies: complete source and all output pins are retained.
for rel in files(Path(q["cold_root"])):
 if not rel.startswith("run-v1/cold1/"):record("recorded/cold-v2/"+rel,Path(q["cold_root"])/rel)
for rel in("controller.py","request.json","REPORT.json","R3_ADAPTER_DERIVATION.json","complete-candidate-before-native.json"):
 record("recorded/source-v21/"+rel,V/rel)
record("recorded/domain-v2/REPORT.json",r3/"source-run-v1/REPORT.json")
history_counts={}
for label,root in q["histories"].items():
 root=Path(root);need(root.is_dir(),"historical failure root "+str(root));names=files(root);history_counts[label]=len(names)
 for rel in names:
  need(not rel.startswith("candidate/"),"no full frozen candidate in failure archive")
  record("history/"+label+"/"+rel,root/rel)
files_index={name:{"bytes":row["original"]["bytes"],"sha256":row["original"]["sha256"],"mode":row["original"]["mode"]}for name,row in sorted(records.items())}
body=enc(dict(schema="heptatorch.r3-resource.material-records.r40.v1",records=records))
compressed=gzip.compress(body,compresslevel=6,mtime=0);base64data=base64.b64encode(compressed)
parts={}
order=[]
for i in range(0,len(base64data),64000):
 name="materials/archive/part-%04d.b64"%(i//64000);chunk=base64data[i:i+64000];put(P/name,chunk);parts[name]=dict(bytes=len(chunk),sha256=sha(chunk));order.append(name)
archive=dict(schema="heptatorch.r3-resource.material-archive.r40.v1",record_count=len(records),raw_json=dict(bytes=len(body),sha256=sha(body)),gzip=dict(bytes=len(compressed),sha256=sha(compressed)),files=files_index,parts=parts,part_order=order,
 full_original_native_root_archived=True,cold_generated_binaries_archived=False,all_complete_native_source46_archived=True,external_basis_distributed=False)
archivepin=put(P/"materials/ARCHIVE.json",enc(archive))
after_physical=inventory(C);need(before_physical==after_physical,"qualified source all bytes and nine fields unchanged after preparation");put(R/"CAPTURED_SOURCE_AFTER.json",enc(after_physical))
for spelling,pin in sources.items():need(read(Path(spelling),keep=False)[1]==pin,"all collected frozen sources remain unchanged")
summary=dict(schema="heptatorch.r3-resource.public-source-staging.r40.v1",status="PASS_SOURCE_STAGE_ONLY",package=str(P),source_basis=contract["basis"],source_target=contract["target"],contract=contractpin,archive=archivepin,
 source_files_written=len(files(P)),source_bytes_written=sum((P/x).stat().st_size for x in files(P)),native_source_count=len(native_source),external_dependency_count=len(external),external_dependency_bytes=sum(v["bytes"]for v in external.values()),archived_records=len(records),archive_raw_bytes=len(body),archive_gzip_bytes=len(compressed),archive_parts=len(order),historical_counts=history_counts,
 source_all18943_bytes_modes_and_nine_fields_stable=True,native_rerun=False,all_resource7_qualified=False,full_pytorch_rewrite_complete=False)
rp=put(R/"STAGING.json",enc(summary));print(json.dumps({"status":summary["status"],"report":rp,"package":str(P),"archive_records":len(records),"gzip_bytes":len(compressed),"parts":len(order)},sort_keys=True),flush=True)
