#!/usr/bin/env python3
"""Losslessly package actual1443 SOURCE28 evidence and its bound cold plan; never run product."""
from pathlib import Path
import argparse,ast,base64,hashlib,io,json,lzma,re,stat,sys,tarfile,zlib
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
C=B/"continuation-inputs";T=B/"HeptaTorch/tools/current_runtime"
Q=T/"rankn_i64_cumextrema_v2";S=B/"rankn-i64-cumextrema-draft-v1/source-v2"
WATCH={}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def safe(n):
 p=Path(n);need(type(n)is str and n and not p.is_absolute()and ".."not in p.parts and "."not in p.parts and str(p)==n,"exact safe relative path");return p
def read(p,h=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input "+str(p))
 raw=p.read_bytes();b=p.lstat();fields=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns,x.st_ctime_ns,x.st_mode,x.st_nlink)
 need(fields(a)==fields(b)and len(raw)==a.st_size and(h is None or sha(raw)==h),"stable whole pinned input "+str(p))
 row=(raw,stat.S_IMODE(a.st_mode));need(str(p)not in WATCH or WATCH[str(p)]==row,"unchanged input bytes/mode");WATCH[str(p)]=row;return raw
def write(p,raw,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw)
 p.chmod(mode);need(p.read_bytes()==raw and stat.S_IMODE(p.stat().st_mode)==mode,"whole create-only bytes/mode")
def restore(catalog_path,archive_path,output):
 cat=json.loads(Path(catalog_path).read_bytes());need(cat["schema"]=="heptatorch.cumextrema1443.complete-review-catalog.v1","exact restore schema")
 ap=Path(archive_path);st=ap.lstat();need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"single-link regular archive");blob=ap.read_bytes();meta=cat["archive"]
 need(len(blob)==meta["bytes"]and sha(blob)==meta["sha256"]and git(blob)==meta["git_blob_sha1"],"entire archive hash")
 members=cat["members"];need(type(members)is dict and len(members)==cat["files"]and members,"exact nonempty member map")
 for n,m in members.items():
  safe(n);need(type(m["bytes"])is int and m["bytes"]>=0 and type(m["mode"])is int and 0<=m["mode"]<=0o777 and re.fullmatch("[0-9a-f]{64}",m["sha256"])and re.fullmatch("[0-9a-f]{40}",m["git_blob_sha1"]),"exact member metadata")
 hashes={m["sha256"]for m in members.values()};objects={}
 with tarfile.open(ap,"r:xz")as tf:
  all_members=tf.getmembers();need(len(all_members)==len(hashes)and{m.name for m in all_members}=={"objects/"+h for h in hashes},"exact CAS population without duplicate/missing/extra")
  for m in all_members:
   need(m.isfile()and not m.issym()and not m.islnk()and m.mode==0o444 and m.uid==m.gid==m.mtime==0,"regular deterministic CAS only")
   raw=tf.extractfile(m).read();h=m.name.split("/")[1];need(sha(raw)==h and len(raw)==m.size,"entire CAS bytes");objects[h]=raw
 out=Path(output);need(not out.exists(),"create-only restore");out.mkdir(parents=True)
 for n,m in members.items():
  raw=objects[m["sha256"]];need(len(raw)==m["bytes"]and git(raw)==m["git_blob_sha1"],"entire original bytes")
  p=out/safe(n);write(p,raw,m["mode"]);st=p.lstat();need(st.st_nlink==1 and stat.S_ISREG(st.st_mode),"regular restored output")
 need({p.relative_to(out).as_posix()for p in out.rglob("*")if p.is_file()}==set(members),"whole restored file census")
 return dict(status="PASS_COMPLETE_RESTORE_ONLY",files=len(members),objects=len(hashes),bytes=sum(m["bytes"]for m in members.values()),Tensor_executed=False)
def main(a):
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"unchanged isolated packaging")
 own=read(Path(__file__),a.expected_self_sha256);plan_raw=read(a.plan,a.expected_plan_sha256);plan=json.loads(plan_raw)
 O=a.output;need(not O.exists(),"new review output");O.mkdir(parents=True)
 ct=json.loads(read(Q/"source-contract.json",plan["source_contract_sha256"]));report=json.loads(read(S/"report.json",plan["source_report_sha256"]))
 au=json.loads(read(S/"actual-authority-raw-v1.json",plan["source_authority_sha256"]));terminal=json.loads(au["terminal_raw"])
 need(au["job_id"]==terminal["job_id"]=="1a26a5b9221-10ced-efbd"and au["request"]==plan["source_request"]and terminal["state"]=="succeeded"and terminal["exit_code"]==0 and terminal["output_complete"]and terminal["output_durable"]and not terminal["timed_out"]and not terminal["cancelled"],"exact original SOURCE completion")
 need(ct["functions"]==report["functions"]==1443 and report["source_variants"]==20 and report["source_refusals"]==40 and report["units_planned"]==28 and ct["source_sha256"]==report["source_sha256"]==plan["source_sha256"]and not report["native_executed"]and not report["compiler_executed"]and not report["HIA_interpreted"],"actual source-only scope")
 members={};objects={};inline={}
 def add(n,raw,mode,original=None,role=None,as_text=True):
  safe(n);need(n not in members,"distinct archive path");h=sha(raw);need(h not in objects or objects[h]==raw,"CAS whole collision check");objects[h]=raw
  m=dict(bytes=len(raw),sha256=h,git_blob_sha1=git(raw),mode=mode,source_path=None if original is None else str(original),role=role);members[n]=m
  if as_text:inline[n]=dict(m,encoding="utf8",text=raw.decode("utf-8"))
 def take(n,p,h=None,role=None,as_text=True):
  raw=read(p,h);add(n,raw,WATCH[str(Path(p))][1],p,role,as_text);return raw
 local=set(ct["local_inputs"])|{"source-contract.json"}
 need(len(local)==46 and{p.relative_to(Q).as_posix()for p in Q.rglob("*")if p.is_file()}==local,"exact46 production files")
 for n in sorted(local):take("production/"+n,Q/n,plan["source_contract_sha256"]if n=="source-contract.json"else ct["local_inputs"][n],"complete-production")
 names=["aggregate.hepta","source-proof.json","source-controls.json","partition.stdout","partition.stderr","partition-process.json","source-contract.json","source-controller.py","source-controller-origin.py","source-controller-derivation.json","reference-actual-authority.json","reference-observation-census-actual-authority.json","input-inventory.json","report.json","actual-authority-raw-v1.json"]
 for n in names:take("actual-source/"+n,S/n,role="actual-SOURCE-original",as_text=n not in("aggregate.hepta","input-inventory.json"))
 for p in sorted((S/"partition").rglob("*")):
  if p.is_file():take("actual-source/partition/"+p.relative_to(S/"partition").as_posix(),p,role="actual28-partition-original",as_text=p.suffix!=".hepta")
 candidate=read(S/"aggregate.hepta",plan["source_sha256"]);pattern=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M);bodies={m[1].decode():m[0]for m in pattern.finditer(candidate)}
 need(len(bodies)==1443,"complete function set")
 tail=b"".join(read(Q/"added"/(n+".hepta"),ct["local_inputs"]["added/"+n+".hepta"])for n in ct["added_functions"]);before=read(Q/"before/command.hepta");after=read(Q/"after/command.hepta")
 need(candidate.endswith(tail)and candidate[:-len(tail)].count(after)==1,"whole inverse boundary")
 parent=candidate[:-len(tail)].replace(after,before,1)
 need(parent==read(B/"rankn-i64-cumprod-draft-v1/source-v1/aggregate.hepta","8a70a54369e2e41e2b74ca2ee1965032b0a2eeb89534f17e4114ec65792a20c9"),"whole published1437 inverse")
 pb={m[1].decode():m[0]for m in pattern.finditer(parent)};need(len(pb)==1437 and[n for n in pb if pb[n]!=bodies[n]]==["command"],"all1436 other bodies unchanged")
 original_controller=read(S/"source-controller.py",ct["source_controller_sha256"]);tree=ast.parse(original_controller)
 assignment=[n for n in ast.walk(tree)if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="mutations"for t in n.targets)];need(len(assignment)==1,"one full actual mutation expression")
 def variant_read(p,h=None):
  p=Path(p);need(p.is_relative_to(Q),"only original bound mutation input");return read(p,h)
 env=dict(candidate=candidate,after=after,lane=bodies["rankn_i64_cumextrema_lane"],command=bodies["rankn_i64_cumextrema_command"],fill=bodies["rankn_i64_cumextrema_fill"],output=bodies["rankn_i64_cumextrema_output"],emit=bodies["rankn_i64_cumextrema_emit_response"],bodies=bodies,parent_bodies=pb,read=variant_read,Q=Q)
 variants=eval(compile(ast.Expression(assignment[0].value),str(S/"source-controller.py"),"eval"),{"__builtins__":{}},env)
 controls=json.loads(read(S/"source-controls.json"));need(len(variants)==len(controls)==20,"complete20 original variants")
 rebuilt=[]
 for (name,raw),m in zip(variants,controls,strict=True):
  need(name==m["name"]and raw!=candidate and len(raw)==m["bytes"]and sha(raw)==m["sha256"]and len(m["refusals"])==2,"whole original variant hash/refusals")
  n="reconstructed-actual-variants/"+name+".hepta";add(n,raw,0o644,role="reconstruction-of-original-in-memory-variant",as_text=False);rebuilt.append(dict(m,archive_path=n))
 add("reconstructed-actual-variants/manifest.json",js(dict(schema="heptatorch.cumextrema1443.full-variant-reconstruction.v1",controller_sha256=sha(original_controller),actual_variants=20,actual_refusals=40,rows=rebuilt,SOURCE_checkers_rerun=False)),0o644,role="exact20-variant-manifest")
 for row in plan["extra_files"]:take(row["archive_path"],row["path"],row["sha256"],row["role"],row.get("inline",True))
 for row in plan["complete_roots"]:
  root=Path(row["path"]);raw=read(root/row["contract_name"],row["contract_sha256"]);contract=json.loads(raw);all_names=set(contract["local_inputs"])|{row["contract_name"]}
  need(len(all_names)==row["files"]and{p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==all_names,"complete pinned source directory")
  for n in sorted(all_names):take(row["archive_prefix"]+"/"+n,root/n,sha(raw)if n==row["contract_name"]else contract["local_inputs"][n],row["role"])
 cold=json.loads(read(plan["cold_intent"]["path"],plan["cold_intent"]["sha256"]))
 need(cold["source_sha256"]==plan["source_sha256"]and cold["source_contract_sha256"]==plan["source_contract_sha256"]and cold["source_job"]=="1a26a5b9221-10ced-efbd"and cold["request"]["timeout_seconds"]==3600 and cold["request"]["cpu_quota_percent"]==100 and cold["request"]["memory_max_bytes"]==17179869184 and not cold["result_executable_will_run"],"exact owncold intent and unchanged budgets")
 take("packaging/prepare-and-restore.py",Path(__file__),a.expected_self_sha256,"whole-packager-restorer")
 take("packaging/plan.json",a.plan,a.expected_plan_sha256,"whole-pinned-plan")
 archive=O/"complete-source.cas.tar.xz"
 with lzma.open(archive,"wb",format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=6)as xz:
  with tarfile.open(fileobj=xz,mode="w|",format=tarfile.USTAR_FORMAT)as tf:
   for h,raw in sorted(objects.items()):
    m=tarfile.TarInfo("objects/"+h);m.mode=0o444;m.uid=m.gid=m.mtime=0;m.uname=m.gname="";m.size=len(raw);tf.addfile(m,io.BytesIO(raw))
 blob=archive.read_bytes();am=dict(path=str(archive),bytes=len(blob),sha256=sha(blob),git_blob_sha1=git(blob))
 cat=dict(schema="heptatorch.cumextrema1443.complete-review-catalog.v1",files=len(members),objects=len(objects),original_bytes=sum(m["bytes"]for m in members.values()),archive=am,members=members)
 cr=js(cat);write(O/"complete-members.json",cr);write(O/"prepare-and-restore.py",own)
 rt=restore(O/"complete-members.json",archive,O/"roundtrip")
 for n,m in members.items():
  p=O/"roundtrip"/n;need(p.read_bytes()==objects[m["sha256"]]and stat.S_IMODE(p.stat().st_mode)==m["mode"],"all restored bytes and modes equal original")
 for p,(raw,mode)in list(WATCH.items()):need(read(p,sha(raw))==raw and WATCH[p][1]==mode,"every original retained unchanged")
 handoff=dict(schema="heptatorch.cumextrema1443.complete-source-owncold-review.v1",status="ACTUAL_SOURCE_AND_COLD_PLAN_ONLY_NO_COLD_RESULT_CREDIT",source_sha256=plan["source_sha256"],source_contract_sha256=plan["source_contract_sha256"],production_files=46,reference_files=41,source_variants=20,source_refusals=40,partitions=28,files=inline,archive=am,complete_catalog=cat,archive_only_paths=[n for n in members if n not in inline],whole_restore=rt,external_boundaries=plan["external_boundaries"],new_SOURCE_gates_rerun=False,compiler_executed=False,Tensor_executed=False,Torch_executed=False)
 hr=js(handoff);write(O/"handoff.json",hr);compressed=zlib.compress(hr,9);need(zlib.decompress(compressed)==hr,"full handoff zlib inverse")
 D=O/"transport";D.mkdir();write(D/"complete-original.zlib",compressed);chunks=[]
 for i,start in enumerate(range(0,len(compressed),45000)):
  raw=compressed[start:start+45000];b64=base64.b64encode(raw);name="chunk-%04d.txt"%i;write(D/name,b64);need(base64.b64decode(b64,validate=True)==raw,"full transport chunk inverse");chunks.append(dict(name=name,bytes=len(raw),sha256=sha(raw),base64_bytes=len(b64),base64_sha256=sha(b64)))
 index=dict(bytes=len(compressed),sha256=sha(compressed),chunk_directory=str(D),chunks=chunks,codec="zlib-deflate",compressed_path=str(D/"complete-original.zlib"),name="cumextrema1443-complete-source-owncold-review",original_path=str(O/"handoff.json"),original_bytes=len(hr),original_sha256=sha(hr))
 ir=js(index);write(D/"index.json",ir)
 result=dict(status="PASS_COMPLETE_1443_SOURCE_HANDOFF_AND_RESTORE_ONLY",source_sha256=plan["source_sha256"],production_files=46,reference_source_files=41,source_variants=20,source_refusals=40,partitions=28,files=len(members),objects=len(objects),original_bytes=cat["original_bytes"],archive=am,handoff=dict(path=str(O/"handoff.json"),bytes=len(hr),sha256=sha(hr)),catalog=dict(path=str(O/"complete-members.json"),bytes=len(cr),sha256=sha(cr)),index=dict(path=str(D/"index.json"),bytes=len(ir),sha256=sha(ir)),whole_restore=rt,all_original_bytes_modes_unchanged=True,SOURCE_gates_rerun=False,compiler_executed=False,Tensor_executed=False,Torch_executed=False,cold_result_not_evaluated=True,external_boundaries=plan["external_boundaries"])
 write(O/"report.json",js(result));print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--restore",action="store_true");p.add_argument("--catalog",type=Path);p.add_argument("--archive",type=Path);p.add_argument("--plan",type=Path);p.add_argument("--expected-plan-sha256");p.add_argument("--expected-self-sha256");p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 if a.restore:print(json.dumps(restore(a.catalog,a.archive,a.output),sort_keys=True))
 else:main(a)
