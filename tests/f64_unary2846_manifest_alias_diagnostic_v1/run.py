#!/usr/bin/env python3
import collections,hashlib,json,os,stat,sys
from pathlib import Path
M=Path("/data/heptatorch-root-f64-unary2846-persistent-v1-complete-originals-v1/manifest.json")
R=Path("/data/heptatorch-root-f64-unary2846-persistent-v1")
S=R/"source"
OUT=Path("/data/heptatorch-root2846-manifest-alias-diagnostic-v1")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated readonly diagnostic")
a=M.lstat();raw=M.read_bytes();need(pin(raw)==dict(bytes=8943796,sha256="d077198a481b3c03bc4e194846f50d93d982c5b1519c9bb3ecb0c083f9b86302"),"entire original capture manifest")
manifest=json.loads(raw);rows=manifest["files"];directories=manifest["directories"]
need(len(rows)==16075 and len(directories)==837,"complete original manifest populations")
blocked={r["path"] for r in rows};audit=dict(original_path_open_attempts=0,process_attempts=0,Torch_import_attempts=0)
def observe(event,args):
 if event=="open" and args and isinstance(args[0],(str,bytes,os.PathLike)) and os.fsdecode(args[0]) in blocked:
  audit["original_path_open_attempts"]+=1;raise RuntimeError("no original execution-file reads")
 if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):
  audit["process_attempts"]+=1;raise RuntimeError("no subprocess")
 if event=="import" and args and str(args[0]).split(".")[0]=="torch":
  audit["Torch_import_attempts"]+=1;raise RuntimeError("no Torch import")
sys.addaudithook(observe)
by_member=collections.defaultdict(list);by_path=collections.defaultdict(list);by_inode=collections.defaultdict(set)
for r in rows:
 by_member[r["member"]].append(r);by_path[r["path"]].append(r);by_inode[tuple(r["identity"][:2])].add(r["path"])
 need(len(r["identity"])==7 and stat.S_ISREG(r["identity"][2]) and r["identity"][3]==1 and r["mode"]==stat.S_IMODE(r["identity"][2]) and r["bytes"]==r["identity"][4],"entire original regular single-link identity")
duplicate_members={m:v for m,v in by_member.items() if len(v)>1}
aliases=[];errors=[]
for path,group in sorted(by_path.items()):
 if len(group)==1:continue
 members=sorted(x["member"] for x in group);relative=None
 try:relative=Path(path).relative_to(S).as_posix()
 except ValueError:pass
 allowed=relative is not None and len(group)==2 and members==sorted(["runtime/source/"+relative,"source/"+relative])
 same=all(all(row[k]==group[0][k] for k in ("path","mode","identity","bytes","sha256")) for row in group)
 record=dict(path=path,members=members,allowed_original_nested_source_alias=allowed,identical_original_bytes_mode_and_7_field_identity=same,records=group)
 aliases.append(record)
 if not allowed or not same:errors.append(record)
scope={}
for label,prefix in (("native54_source","runtime/native-source/"),("native216_source","runtime/unary216-source/")):
 selected=[x for x in rows if x["member"].startswith(prefix)]
 scope[label]=dict(count=len(selected),records=selected,physical_alias_groups=[by_path[x["path"]] for x in selected if len(by_path[x["path"]])>1])
reports=[r for r in rows if r["member"] in ("runtime/clone54/report.json","runtime/unary216/report.json")]
dirs=collections.defaultdict(list)
for member,data in directories.items():dirs[data["path"]].append(dict(member=member,**data))
directory_aliases=[]
for path,group in sorted(dirs.items()):
 if len(group)<2:continue
 rel=Path(path).relative_to(S).as_posix();suffix="" if rel=="." else "/"+rel
 members=sorted(g["member"] for g in group)
 allowed=len(group)==2 and members==sorted(["runtime/source"+suffix,"source"+suffix]) and len({g["mode"] for g in group})==1
 directory_aliases.append(dict(path=path,records=group,allowed_original_nested_source_alias=allowed))
 if not allowed:errors.append(dict(directory_path=path))
need(not duplicate_members,"original archive member names remain injective")
need(not any(len(paths)>1 for paths in by_inode.values()),"no distinct original paths share an inode")
need(not errors,"all physical-path aliases are exactly original nested source captures")
need(scope["native54_source"]["count"]==19 and scope["native216_source"]["count"]==21 and len(reports)==2,"entire original observer and report scope")
need(M.read_bytes()==raw and all(getattr(a,k)==getattr(M.lstat(),k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"original manifest unchanged")
report=dict(schema="heptatorch.root2846.original-manifest-alias-diagnostic.v1",status="PASS_EXACT_ORIGINAL_NESTED_SOURCE_ALIASES",manifest=pin(raw),members=len(rows),unique_members=len(by_member),unique_physical_paths=len(by_path),physical_alias_groups=aliases,physical_alias_group_count=len(aliases),additional_alias_members=sum(len(v)-1 for v in by_path.values()),directory_alias_groups=directory_aliases,source_scopes=scope,native_reports=reports,audit=audit,original_execution_reperformed=False,full_pytorch_rewrite_complete=False)
OUT.mkdir()
with (OUT/"report.json").open("x") as f:f.write(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps({k:report[k] for k in ("status","manifest","members","unique_members","unique_physical_paths","physical_alias_group_count","additional_alias_members","audit")}|dict(report=pin((OUT/"report.json").read_bytes())),sort_keys=True),flush=True)
