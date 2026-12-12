#!/usr/bin/env python3
"""Package completed af66 without rerunning source, compiler, Torch, native or pure."""
import base64,hashlib,io,json,stat,sys,tarfile,zlib
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime";C=B/"continuation-inputs"
N=B/"softmin-final1300-original-native-and-pure-v1";Q=T/"softmin_f32_qualification_final1300_v3";OLD=T/"softmin_f32_qualification_exact1247_v1"
F=B/"integrated-retaintrue-math1300-draft-v1";D=B/"softmin-final1300-qualification-draft-v1"
O=B/"publication-softmin-final1300-original-native-pure-light-v2"
G="tools/current_runtime/softmin_f32_qualification_final1300_v3";E="evidence/softmin-final1300-original-native-pure-20261211"
SOURCE="3b747a4575a14809a43025ceafa3b87330a9b60bd93ea316f493af0901cb9d79";NATIVE="1d2a9172b5e34fb17ad5eda50fb290443ff9623cbd77cdbf92c9ea5b1055883a"
WATCH={};MEMBERS=[];PRODUCTION=[];SELECT={};CAS={};BINARY=[]
def sha(x):return hashlib.sha256(x).hexdigest()
def gitsha(x):return hashlib.sha1(b"blob "+str(len(x)).encode()+b"\0"+x).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def read(path,pin=None):
 path=Path(path);a=path.lstat();raw=path.read_bytes();z=path.lstat()
 sig=lambda q:(q.st_dev,q.st_ino,q.st_mode,q.st_nlink,q.st_size,q.st_mtime_ns,q.st_ctime_ns)
 need(path.is_absolute()and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode)and a.st_nlink==1 and sig(a)==sig(z)and len(raw)==a.st_size,"stable ordinary input "+str(path));need(pin is None or sha(raw)==pin,"whole input SHA "+str(path))
 if str(path)in WATCH:need(WATCH[str(path)]["sha256"]==sha(raw),"same input identity")
 WATCH[str(path)]=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(a.st_mode));return raw
def js(x):return(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=True,allow_nan=False)+"\n").encode()
def emit(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw)
def add(path,raw,origin=None,role="evidence",original_mode=420):
 need(path not in {q["path"]for q in MEMBERS},"unique payload path");raw.decode("utf-8")
 dest=O/"payload"/path;emit(dest,raw);dest.chmod(original_mode)
 need(read(dest,sha(raw))==raw and stat.S_IMODE(dest.stat().st_mode)==original_mode,"payload full bytes and mode")
 row=dict(path=path,physical_path=str(dest),bytes=len(raw),sha256=sha(raw),git_blob_sha1=gitsha(raw),mode="100755"if original_mode&0o111 else"100644",original_mode=original_mode,origin=str(origin)if origin else None,role=role);MEMBERS.append(row)
 if role=="production":PRODUCTION.append(path)
def copy(source,path,pin=None,role="evidence"):
 raw=read(source,pin);add(path,raw,source,role,WATCH[str(source)]["mode"]);return raw
def select_raw(name,raw,origin=None,mode=420):
 need(name not in SELECT and not Path(name).is_absolute()and ".."not in Path(name).parts,"unique bounded selected path")
 digest=sha(raw)
 if digest not in CAS:
  dest=O/"cas-staging"/digest;emit(dest,raw);CAS[digest]=dest
 else:need(CAS[digest].read_bytes()==raw,"whole duplicate CAS")
 SELECT[name]=dict(restore_path=name,origin=str(origin)if origin else None,bytes=len(raw),sha256=digest,mode=mode)
def select(path,name,pin=None):
 path=Path(path);raw=read(path,pin);select_raw(name,raw,path,WATCH[str(path)]["mode"]);return raw
def inverse(original,candidate,edits):
 back=candidate.decode()
 for e in reversed(edits):
  need(back.count(e["after"])==e["count"],"complete inverse edit count");back=back.replace(e["after"],e["before"])
 need(back.encode()==original,"whole original inverse")
 forward=original.decode()
 for e in edits:
  need(forward.count(e["before"])==e["count"],"complete forward edit count");forward=forward.replace(e["before"],e["after"])
 need(forward.encode()==candidate,"whole forward inverse")
def transport(path,subdir,compress):
 raw=read(path);body=zlib.compress(raw,9)if compress else raw;rows=[];folder=O/subdir
 for i,off in enumerate(range(0,len(body),45000)):
  chunk=body[off:off+45000];text=base64.b64encode(chunk);name="chunk-%04d.txt"%i;emit(folder/name,text)
  rows.append(dict(path=name,offset=off,bytes=len(text),sha256=sha(text),raw_bytes=len(chunk),raw_sha256=sha(chunk)))
 idx=dict(source_path=str(path),source_bytes=len(raw),source_sha256=sha(raw),encoding="zlib+base64"if compress else"base64",compressed_bytes=len(body),compressed_sha256=sha(body),chunks=rows)
 if not compress:idx.update(bytes=len(raw),sha256=sha(raw),git_blob_sha1=gitsha(raw),base64_bytes=len(base64.b64encode(raw)))
 emit(folder/"index.json",js(idx));return dict(path=str(folder/"index.json"),bytes=(folder/"index.json").stat().st_size,sha256=sha(js(idx)),chunks=len(rows),source_bytes=len(raw),source_sha256=sha(raw))

RESTORE="#!/usr/bin/env python3\n\"\"\"Restore selected members with full bytes/mode verification; excluded raw remains external.\"\"\"\nimport hashlib,io,json,stat,sys,tarfile\nfrom pathlib import Path\ndef sha(x):return hashlib.sha256(x).hexdigest()\ndef need(x,m):\n if not x:raise ValueError(m)\ndef restore(base,destination):\n base=Path(base);destination=Path(destination);index=json.loads((base/\"selected-archive-index.json\").read_bytes());parts=[]\n for row in index[\"parts\"]:\n  raw=(base/row[\"name\"]).read_bytes();need(len(raw)==row[\"bytes\"]and sha(raw)==row[\"sha256\"],\"whole archive part\");parts.append(raw)\n raw=b\"\".join(parts);need(len(raw)==index[\"bytes\"]and sha(raw)==index[\"sha256\"],\"whole archive\")\n with tarfile.open(fileobj=io.BytesIO(raw),mode=\"r:xz\")as tar:\n  members=tar.getmembers();names=[m.name for m in members];need(len(names)==len(set(names))and all(m.isfile()and not m.issym()and not m.islnk()for m in members),\"ordinary unique exact tar members\")\n  data=tar.extractfile(\"catalog.json\").read();need(sha(data)==index[\"catalog_sha256\"],\"whole catalog\");catalog=json.loads(data)\n  expected={\"catalog.json\"}|{\"cas/\"+r[\"sha256\"]for r in catalog[\"selected_files\"]};need(set(names)==expected,\"full CAS census\")\n  destination.mkdir(parents=True,exist_ok=False);seen=set();total=0\n  for row in catalog[\"selected_files\"]:\n   rel=Path(row[\"restore_path\"]);need(not rel.is_absolute()and \"..\"not in rel.parts and str(rel)not in seen,\"bounded unique restore path\");seen.add(str(rel))\n   body=tar.extractfile(\"cas/\"+row[\"sha256\"]).read();need(len(body)==row[\"bytes\"]and sha(body)==row[\"sha256\"],\"whole original member\")\n   out=destination/rel;out.parent.mkdir(parents=True,exist_ok=True)\n   with out.open(\"xb\")as f:f.write(body)\n   out.chmod(row[\"mode\"]);need(out.read_bytes()==body and stat.S_IMODE(out.stat().st_mode)==row[\"mode\"],\"restored original bytes and mode\");total+=len(body)\n return dict(status=\"PASS_ALL_SELECTED_MEMBERS_BYTES_AND_MODES_RESTORED\",selected_files=len(seen),selected_bytes=total,cas_members=len(expected)-1,archive_sha256=sha(raw),catalog_sha256=sha(data),large_native_raw_archive_included=False)\nif __name__==\"__main__\":print(json.dumps(restore(Path(__file__).resolve().parent,sys.argv[1]),sort_keys=True))\n"

def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated unoptimized read-only packaging")
 O.mkdir(parents=True,exist_ok=False)
 mr=json.loads(copy(N/"report.json",E+"/master/report.json","7e4472eba6dcf660067ffae602bf1738ca7dd8337900971d72f6451a54176cfd"))
 pr=json.loads(copy(N/"readback/report.json",E+"/pure/report.json","c794b560aa7724d2721e023e7dc8cf67c45824c9a88a4c590a1181ab5921d92d"))
 need(mr["status"]=="PASS_SOFTMIN1576_SAVED40_LIFECYCLE110_NATIVE_AND_PURE"and pr["status"]=="PASS_COMPLETE1576_40_110_NUMERICAL_AND_PHYSICAL_REPLAY","own completed actual result")
 need(mr["source_sha256"]==pr["source_sha256"]==SOURCE and mr["native_sha256"]==pr["native_sha256"]==NATIVE,"exact actual source/image")
 need((pr["cases"],pr["successful_forwards"],pr["forward_dimension_refusals"],pr["first_leaf_backwards"],pr["repeat_leaf_backwards"],pr["alias_cases"],pr["lifecycle_cases"],pr["native_processes"],pr["frames"])==(1576,1440,136,1296,1296,40,110,101,73099),"all original denominators")
 need(pr["complete_numerical_checks"]==dict(audits=6188,backwards=2747,captures=15638,frames=72796,identity_returns=35,physical_reads=15143,refusals=216,words=253800),"all original counters")
 st=json.loads(copy(N/"authoritative-terminal.json",E+"/master/authoritative-terminal.json","508487815641bc3299ccd1cfa09195251608e1885aac17382f93ef08eabf5ec8"))
 out=json.loads(copy(N/"authoritative-output.json",E+"/master/authoritative-output.json","5912b67ac3813bb8df8552a0d145b9ed7389d0968991d1b11f04f59e2896a145"))
 need(st["job_id"]=="1a267545eab-10ced-af66"and st["state"]=="succeeded"and st["exit_code"]==0 and st["output_complete"]is st["output_durable"]is True and st["timed_out"]is st["cancelled"]is False,"original successful complete durable terminal")
 for key,size in(("stdout",7436),("stderr",0)):
  stream=out[key];raw=bytes.fromhex(stream["bytes_hex"]);need(stream["offset"]==0 and stream["size"]==size and stream["eof"]is True and len(raw)==size and raw.decode()==stream["text"],"full original stream bytes")
 copy(N/"actual-authority-raw-v1.json",E+"/master/actual-authority-raw-v1.json","9797b3034343307bbf993234f6fcb2a7f0728b8262a19d95acdafdb5adfaa5ad")
 copied={"report.json","authoritative-terminal.json","authoritative-output.json","actual-authority-raw-v1.json"}
 for p in sorted(N.iterdir()):
  if p.is_file()and p.name not in copied:copy(p,E+"/master/"+p.name)
 for phase in("all-native-gates","complete-physical-and-numeric-replay"):
  process=json.loads(copy(N/phase/"process.json",E+"/processes/"+phase+"/process.json"));need(process["exit_code"]==0 and process["timed_out"]is False,"actual child exit")
  for fn in("stdout","stderr"):copy(N/phase/fn,E+"/processes/"+phase+"/"+fn)
 contract=json.loads(copy(Q/"source-contract.json",G+"/source-contract.json","f2680fe2e0cdfc7cd75456e57f63f8407079249e5609a40037468b96696e87c8","production"))
 for name,pin in contract["local_inputs"].items():copy(Q/name,G+"/"+name,pin,"production")
 der=json.loads(read(Q/"derivation.json"))
 for name,row in der["files"].items():inverse(read(Path(row["origin_path"]),row["original_sha256"]),read(Q/name,row["derived_sha256"]),row["edits"])
 old=json.loads(copy(OLD/"source-contract.json",E+"/original-observer/source-contract.json",contract["original_qualification_contract_sha256"]))
 need(len(old["local_inputs"])==17 and old["scope"]==contract["scope"],"complete original17 observer and scope")
 for name,pin in old["local_inputs"].items():copy(OLD/name,E+"/original-observer/"+name,pin)
 for path,pin in contract["profile_inputs"].items():copy(Path(path),E+"/profile/"+Path(path).name,pin)
 cd=json.loads(copy(C/"run-softmin-final1300-original-native-and-pure-v1-derivation.json",E+"/controller/complete-derivation.json","5f7c594906e460122b60bea5301325c7be25d75528aa8d20f4799819c425a3c6"))
 ctl=copy(C/"run-softmin-final1300-original-native-and-pure-v1.py",E+"/controller/run.py","da316d7d5825195b1181b425f3b1229412d757ecc52cb8245e6fdcd4a8f5d783")
 original=copy(Path(cd["original_path"]),E+"/controller/original-run.py",cd["original_sha256"]);inverse(original,ctl,cd["edits"])
 need((cd["producer_budget_seconds"],cd["pure_budget_seconds"],cd["outer_budget_seconds"])==(10800,7200,21600),"all original budgets")

 for fn in("softmin-final1300-native-and-pure-launch-intent-v1.json","softmin-final1300-native-and-pure-launch-receipt-v1.json","verify-softmin-final1300-controller-v1.py","prepare-softmin-final1300-observer-draft-v1.py","prepare-softmin-final1300-observer-draft-v2.py","prepare-softmin-final1300-observer-draft-v2-derivation.json"):copy(C/fn,E+"/preparation/programs/"+fn)
 for fn in("softmin-final1300-observer-draft-v1.json","softmin-final1300-observer-draft-v2.json","softmin-final1300-observer-draft-v3.json"):select(C/fn,"source-bundles/"+fn)
 for area in("preparation-v1","preparation-v2","preparation-v3","source-controls-v1","source-controls-v3","controller-static-v1"):
  root=D/area;need(root.is_dir(),"complete frozen preparation directory "+area)
  for p in sorted(root.rglob("*")):
   if p.is_file():select(p,"preparation/"+area+"/"+p.relative_to(root).as_posix())
 for root in(B/"final1300-full800-v3-independent-normalization-controls-v1",B/"final1300-full800-v3-real-two-run-controls-v2"):
  need(root.is_dir(),"profile normalization controls")
  for p in sorted(root.rglob("*")):
   if p.is_file():select(p,"profile-controls/"+root.name+"/"+p.relative_to(root).as_posix())
 for fn,pin in(("evidence-files.json",pr["evidence_files_manifest_sha256"]),("read-files.json",pr["read_files_manifest_sha256"])):select(N/"readback"/fn,"pure/"+fn,pin)
 evidence=json.loads(read(N/"readback/evidence-files.json",pr["evidence_files_manifest_sha256"]))
 current={p.relative_to(N/"native").as_posix()for p in(N/"native").rglob("*")if p.is_file()};need(current==set(evidence),"complete actual native census")
 sessions={q["path"]for q in pr["rows"]};need(len(sessions)==101,"complete process roles")
 raw_rows=[];excluded=[]
 for relative,row in sorted(evidence.items()):
  p=N/"native"/relative;raw=read(p,row["sha256"]);need(len(raw)==row["bytes"],"whole original raw file")
  full=dict(path=relative,physical_path=str(p),bytes=len(raw),sha256=sha(raw),mode=WATCH[str(p)]["mode"]);raw_rows.append(full)
  head=Path(relative).parts[0];include=head not in sessions|{"owners","source-inputs"}
  if head=="reference-capsule"and len(raw)>2000000 and p.suffix not in(".json",".jsonl"):include=False
  if include:select_raw("native/"+relative,raw,p,full["mode"])
  else:excluded.append(full)
 sources=json.loads(read(N/"native/source-input-manifest.json"));python_inputs=[]
 for spelling,row in sorted(sources.items()):
  if not spelling.endswith(".py"):continue
  raw=read(Path(spelling),row["sha256"]);frozen=read(N/"native"/row["snapshot"],row["sha256"])
  need(raw==frozen and len(raw)==row["bytes"]and WATCH[spelling]["mode"]==row["mode"],"all complete executed Python bytes and snapshots")
  rel="executed-python/"+row["sha256"]+"-"+format(row["mode"],"04o")+".py"
  if rel not in SELECT:select_raw(rel,raw,spelling,row["mode"])
  python_inputs.append(dict(path=spelling,restore_path=rel,**row))
 build=json.loads(copy(F/"native-build-v1/cold/build.json",E+"/build/build.json","584b5f7502248ebc16f076a85db6ba8c71dfd3d5874b8ef9b78a6b372f288ca1"))
 select(F/"native-build-v1/cold/heptatorch","build/heptatorch",NATIVE)
 for spelling,pin in sorted(build["inputs"].items()):
  p=Path(spelling)
  if p.suffix in(".py",".hepta",".json"):
   raw=read(p,pin["sha256"]);need(len(raw)==pin["bytes"],"complete build input size");rel="build-inputs/"+sha(raw)+p.suffix
   if rel not in SELECT:select_raw(rel,raw,p,WATCH[str(p)]["mode"])
 for fn in("report.json","authoritative-terminal.json","authoritative-output.json","actual-authority-raw-v1.json"):select(F/"native-build-v1"/fn,"build/"+fn)
 select(F/"source-v1/report.json","source/report.json","c372261308abd84fea4badd62761a45de4831ba2c2e9a5295475d5881aada0b5")
 pp=N/"native/single-cold-admission.json";proof=read(pp,"640f0f2c35564bda3c1d5e7a0aadf70db90a928b4245a6f5cf9e75402a4500e9")
 need(json.loads(proof)["source_inverse"]["whole_actual_to_original800_source_chain_verified"]is True,"whole source proof")
 proof_ids=dict(profile_module=contract["profile_module"],physical_file=dict(path=str(pp),bytes=len(proof),sha256=sha(proof)),producer_process=mr["processes"][0],pure_process=mr["processes"][1],both_fresh_full800_required_by_complete_sources=True,pure_recomputed_complete_physical_and_compared_full_dictionaries=True,second_physical_file_was_not_emitted=True,no_synthetic_second_capture_created=True,independent_cold_builds_bound=1,separate_second_cold_not_retroactively_added=True)
 add(E+"/profile/source-proof-identities.json",js(proof_ids))
 oldroot=B/"softmin1247-original-native-and-pure-v1";failures=[]
 for p in sorted(oldroot.rglob("failure.json")):
  select(p,"prior-failures/original1247/"+p.relative_to(oldroot).as_posix());failures.append(dict(path=str(p),**WATCH[str(p)]))
 need(failures,"original1247 numerical failure retained")
 hist=B/"publication-softmax-backward1300-source-native-history-v1"
 select(hist/"manifest.json","prior-failures/f72-complete-history-manifest.json","0a7a83c37b9d70c9c493e53bc45c62942d229d20a7d5f4b9cc88bb05b7eb23ff")
 copy(hist/"report.json",E+"/prior-history/f72-package-report.json","e438178f9371b4da3d5da58f732d15761eaadfc641eff1fb17568d7d389f381f")
 deps=dict(full_prior_failure_history_package=str(hist),complete_prior_history_archive_sha256="aa8f2bd2e3ed7d2cf524799819b8774bd6098767a883b0e3a7f915dd5b445db0",complete_prior_history_archive_bytes=76498724,original1247_failures_included=failures,all_other_original_failure_records_preserved_in_existing_package=True,no_failure_reclassified=True)
 add(E+"/prior-history/dependencies.json",js(deps))
 copy(Path(__file__).resolve(),E+"/preparation/package.py")
 copy(C/"package-softmin-final1300-original-native-pure-light-v1.py",E+"/preparation/package-v1.py","16723788f24eb784a80bf509878e05cdcdecc5a56551a3728914a81ef558172b")
 copy(C/"package-softmin-final1300-original-native-pure-light-v2-derivation.json",E+"/preparation/package-v2-derivation.json")
 copy(C/"softmin-final1300-light-pack-v1-actual-failure.json",E+"/preparation/package-v1-actual-failure.json")
 helper=copy(C/"package-negative-softmax1265-code-model-increment-v1.py",E+"/preparation/complete-helper-origin.py","cd36283726d6b8ae5c985f3be2678e7a477b7e7ecbe69cf417fa9eaafa4a232f")
 own=read(Path(__file__).resolve());need(own[own.index(b"def sha(x):"):own.index(b"def select_raw(")]==helper[helper.index(b"def sha(x):"):helper.index(b"def raw_authority(")],"full original stable file/copy/metadata helpers unchanged")

 catalog=dict(schema="heptatorch.softmin-final1300.selected-light-cas.v1",selected_files=sorted(SELECT.values(),key=lambda x:x["restore_path"]),complete_native_raw_census=raw_rows,excluded_native_raw_files=excluded,executed_python_inputs=python_inputs,source_proof_identities=proof_ids,prior_failure_dependencies=deps,large_owner_request_response_bytes_included=False,external_owner_files=pr["physical_owner_files"],external_uncompressed_owner_bytes=pr["physical_owner_bytes"],official_wheel_full_bytes_included=False)
 cat=js(catalog);emit(O/"complete-selected-members.json",cat);archive=O/"selected-evidence.cas.tar.xz"
 with tarfile.open(archive,"x:xz",preset=6)as tar:
  info=tarfile.TarInfo("catalog.json");info.size=len(cat);info.mode=420;info.mtime=0;tar.addfile(info,io.BytesIO(cat))
  for digest,path in sorted(CAS.items()):
   raw=path.read_bytes();need(sha(raw)==digest,"whole CAS member");info=tarfile.TarInfo("cas/"+digest);info.size=len(raw);info.mode=420;info.mtime=0;tar.addfile(info,io.BytesIO(raw))
 raw=read(archive);parts=[]
 for i,off in enumerate(range(0,len(raw),9000000)):
  piece=raw[off:off+9000000];name="selected-evidence.cas.tar.xz.part-%04d"%i;path=E+"/archive/"+name;dest=O/"payload"/path;emit(dest,piece)
  row=dict(path=path,physical_path=str(dest),bytes=len(piece),sha256=sha(piece),git_blob_sha1=gitsha(piece),mode="100644",original_mode=420,origin=str(archive),role="selected-binary-archive");MEMBERS.append(row);BINARY.append(row)
  parts.append(dict(name=name,bytes=len(piece),sha256=sha(piece),git_blob_sha1=gitsha(piece)))
 index=dict(schema="heptatorch.selected-light-archive-index.v1",bytes=len(raw),sha256=sha(raw),catalog_sha256=sha(cat),parts=parts,large_raw_archive_included=False)
 add(E+"/archive/selected-archive-index.json",js(index));add(E+"/archive/restore.py",RESTORE.encode())
 ns={"__name__":"selected_restore"};exec(compile(RESTORE,"selected_restore.py","exec"),ns);restored=ns["restore"](O/"payload"/E/"archive",O/"restoration-check");add(E+"/archive/restoration-check.json",js(restored))
 summary=dict(status=mr["status"],source_sha256=SOURCE,native_sha256=NATIVE,functions=1300,cases=1576,successful_forwards=1440,forward_refusals=136,first_backwards=1296,repeat_backwards=1296,alias_cases=40,lifecycle_cases=110,native_processes=101,frames=73099,physical_owner_files=33811,physical_owner_bytes=24263671328,all_original_checks_and_complete_dictionaries_preserved=True,fresh_full800_executed_in_both_actual_processes=True,one_independent_cold_bound=True,two_cold_qualification_in_this_record=False,axis36_separate=True,allocation_resource_qualification=False,cross_edge_targeted_gradient_API_executed=False,direct_gradient_return_metadata_independently_observed=False,large_raw_archive_included=False)
 add(E+"/RESULTS.json",js(summary))
 readme="""# Final1300 original Softmin native and pure qualification\n\nActual job 1a267545eab-10ced-af66 succeeded with complete durable 7436-byte stdout and empty stderr. The producer and pure reader each freshly executed the full original800 admission using the exact v3 profile. Complete original numeric, metadata, identity, Saved, lifetime and physical Owner predicates remained in their original source loops.\n\nThe executed scope is all 1576 main cases (1440 forward successes, 136 dimension refusals), 1296 first and 1296 repeat main backwards, 40 Saved-alias cases and 110 lifetime cases. The pure reader consumed all 101 processes and 73099 frames, including 33811 Owner files representing 24263671328 uncompressed bytes. All original11 provenance checks and12567 installed-member custody checks passed.\n\nThe source is 3b747a4575a14809a43025ceafa3b87330a9b60bd93ea316f493af0901cb9d79 /1300 functions and the actual image is 1d2a9172b5e34fb17ad5eda50fb290443ff9623cbd77cdbf92c9ea5b1055883a. The frozen qualifier binds one independent cold; the later second cold remains separate. Axis36, allocation/OOM, cross-edge targeted gradient API and direct returned-gradient metadata are outside this result.\n\nThis light increment contains every final observer/profile module, complete observer/controller inverses, original raw H authority and complete logs, producer/pure reports, all expected-case and alias/lifetime reference/results, complete executed Python sources, runtime/build HIA inputs and ELF, and full raw/source identity censuses. The selected CAS archive was restored and every selected byte and physical mode verified.\n\nLarge per-frame request/response and Owner bytes, duplicate source snapshots and the complete official wheel remain external at their original locations and hashes. This is not a complete offline raw-evidence archive. The catalog identifies every native file and exclusion. The pure reader recomputed and compared the whole physical proof; it did not emit a second separate proof file. Both actual process identities and the complete unchanged equality check are included. No second proof capture was invented.\n\nOriginal1247 failures remain included. Complete later scalar/vector failures remain preserved in the separately identified f72 source/native/history archive. Packaging reran no Torch, source admission, compiler, native gate or pure reader and transferred no other candidate qualification.\n"""
 add(G+"/README.md",readme.encode(),role="production");add(E+"/README.md",readme.encode())
 inventory={p:q for p,q in WATCH.items()if not p.startswith(str(O)+"/")and not p.startswith(str(N/"native")+"/")}
 add(E+"/preparation/selected-input-inventory.json",js(dict(inputs=inventory,complete_native_raw_inventory_in_selected_archive_catalog=True,large_raw_archive_included=False)))
 for p,row in list(WATCH.items()):
  if not p.startswith(str(O)+"/"):read(p,row["sha256"])
 need({p.relative_to(N/"native").as_posix()for p in(N/"native").rglob("*")if p.is_file()}==current,"native complete census unchanged")
 MEMBERS.sort(key=lambda x:x["path"]);binary_paths={x["path"]for x in BINARY};entries=[]
 for row in MEMBERS:
  body=read(Path(row["physical_path"]),row["sha256"]);need(gitsha(body)==row["git_blob_sha1"],"exact complete Git object")
  entry=dict(path=row["path"],mode=row["mode"],type="blob")
  if row["path"]in binary_paths:entry["sha"]=row["git_blob_sha1"]
  else:entry["content"]=body.decode()
  entries.append(entry)
 manifest=dict(schema="heptatorch.small-code-and-actual-report-increment.v1",files=MEMBERS,production_files=sorted(PRODUCTION),source_sha256=SOURCE,native_sha256=NATIVE,functions=1300,selected_archive=index,restoration=restored,whole_original_observer_inverse_verified=True,whole_original_controller_inverse_verified=True,all_selected_bytes_and_modes_verified=True,full_native_raw_census_rehashed=True,large_raw_archive_included=False,qualification_scope=summary,binary_objects_uploaded=False,git_tree_or_ref_mutated=False)
 emit(O/"manifest.json",js(manifest));emit(O/"tree-entries.json",js(entries));need((O/"tree-entries.json").stat().st_size<16*1024*1024,"inline tree below16MiB")
 transports={name:transport(O/name,"text-transport/"+name,True)for name in("manifest.json","tree-entries.json","complete-selected-members.json")}
 binaries=[transport(Path(row["physical_path"]),"binary-transport/object-%04d"%i,False)for i,row in enumerate(BINARY)]
 report=dict(status="PASS_SELECTED_FINAL1300_CODE_NATIVE_AND_PURE_LIGHT_PACKET",source_sha256=SOURCE,native_sha256=NATIVE,functions=1300,payload_files=len(MEMBERS),production_files=len(PRODUCTION),payload_bytes=sum(x["bytes"]for x in MEMBERS),selected_files=len(SELECT),selected_bytes=sum(x["bytes"]for x in SELECT.values()),complete_raw_census_files=len(raw_rows),excluded_native_files=len(excluded),binary_blob_count=len(BINARY),archive=index,manifest=dict(path=str(O/"manifest.json"),bytes=(O/"manifest.json").stat().st_size,sha256=sha((O/"manifest.json").read_bytes())),tree=dict(path=str(O/"tree-entries.json"),bytes=(O/"tree-entries.json").stat().st_size,sha256=sha((O/"tree-entries.json").read_bytes())),catalog=dict(path=str(O/"complete-selected-members.json"),bytes=len(cat),sha256=sha(cat)),text_transports=transports,binary_transports=binaries,restoration=restored,large_raw_archive_included=False,compiler_native_torch_or_pure_rerun=False,git_tree_or_ref_mutated=False)
 emit(O/"report.json",js(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
