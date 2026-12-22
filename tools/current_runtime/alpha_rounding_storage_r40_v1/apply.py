"""Reconstruct the finite F64 alpha rounding and storage-ownership candidate from the pinned d6dd source."""
import sys
if sys.flags.optimize:raise SystemExit("unoptimized interpreter required; no output created")
import argparse,hashlib,importlib.util,json,os,stat
from pathlib import Path,PurePosixPath
P=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise RuntimeError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def relative(s):
 p=PurePosixPath(s);need(isinstance(s,str)and s and not p.is_absolute()and str(p)==s and all(x not in("",".","..")for x in p.parts)and chr(92)not in s,"safe relative path");return p
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--basis",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);ap.add_argument("--inputs-sha256",required=True);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated -I -S -B")
 package=Path(__file__).absolute().parent;basis=Path(os.path.abspath(a.basis));out=Path(os.path.abspath(a.output))
 need(not out.exists()and not out.is_symlink()and basis.is_dir(),"create-only output and existing basis")
 need(not any(p.is_symlink()for p in(out.parent,*out.parents,basis,*basis.parents)),"no symlink roots")
 need(out!=basis and basis not in out.parents and out not in basis.parents,"disjoint output/basis roots")
 watch={};outputs={}
 def read(path,expected=None):
  p=Path(path);need(p.is_absolute()and not any(q.is_symlink()for q in(p,*p.parents)),"absolute nonsymlink input");st=p.stat();need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"single-link regular input");physical={k:str(getattr(st,k))for k in P};b=p.read_bytes()
  need(physical=={k:str(getattr(p.stat(),k))for k in P},"input identity changed")
  if expected is not None:need(sha(b)==expected,"whole source SHA256 "+str(p))
  row={"bytes":len(b),"sha256":sha(b),"physical":physical};need(str(p)not in watch or watch[str(p)]==row,"watched input changed");watch[str(p)]=row;return b
 def put(path,b):
  p=Path(path);need(out in p.parents and not any(q.is_symlink()for q in(p.parent,*p.parents)),"output rooted");p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb")as f:need(f.write(b)==len(b),"complete write");f.flush();os.fsync(f.fileno())
  p.chmod(0o600);need(p.read_bytes()==b,"complete output readback");outputs[str(p)]={"bytes":len(b),"sha256":sha(b),"physical":{k:str(getattr(p.stat(),k))for k in P}};return{"path":str(p),"bytes":len(b),"sha256":sha(b)}
 index=json.loads(read(package/"INPUTS.json",a.inputs_sha256));need(index["schema"]=="heptatorch.alpha-cross12-source-inputs.r40.v1","input schema")
 rows=index["files"];need(len({r["path"]for r in rows})==len(rows),"unique input paths")
 for row in rows:need(len(read(package/relative(row["path"]),row["sha256"]))==row["bytes"],"complete package pin")
 contract=json.loads(read(package/"CONTRACT.json"));need(contract["schema"]=="heptatorch.alpha-cross12-source-contract.r40.v1","contract schema")
 bp=basis/"tools/current_runtime/build.py";builder=read(bp,contract["builder"]["sha256"]);need(len(builder)==contract["builder"]["bytes"],"fixed builder")
 spec=importlib.util.spec_from_file_location("fixed_source_parser",bp);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 need(m.LIMITS==contract["limits"],"all14 compiler limits unchanged")
 inspect_path=basis/"tools/stack_budget/inspect_stack.py";inspector=read(inspect_path,m.INSPECTOR)
 source=basis/"tools/current_runtime/source";manifest_raw=read(source/"manifest.json",contract["basis"]["manifest"]["sha256"]);need(len(manifest_raw)==contract["basis"]["manifest"]["bytes"],"base manifest size")
 manifest=json.loads(manifest_raw,object_pairs_hook=m.unique_object);runtime,units,summary=m.check_sources(manifest,source,read)
 need(len(runtime)==contract["basis"]["runtime"]["bytes"]and sha(runtime)==contract["basis"]["runtime"]["sha256"],"exact complete d6dd basis")
 need(len(units)==contract["basis"]["units"]and summary["functions"]==contract["basis"]["functions"],"exact base population")
 out.mkdir(mode=0o700);os.umask(0o077);stages=[]
 for stage in contract["stages"]:
  base=runtime;definitions=m.parse_source(base)["definitions"];candidate=base;changed={};added={}
  for row in stage["replace"]:
   name=row["name"];old=read(package/relative(row["before"]));new=read(package/relative(row["after"]));need(definitions[name]==old and candidate.count(old)==1,"whole old function "+name);candidate=candidate.replace(old,new,1);changed[name]=(old,new)
  for row in stage["add"]:
   name=row["name"];body=read(package/relative(row["path"]));need(name not in definitions and name not in added,"fresh function");added[name]=body;candidate+=body
  parsed=m.parse_source(candidate);nf=parsed["definitions"];need(set(nf)==set(definitions)|set(added),"exact aggregate symbol set")
  need(all(nf[n]==(changed[n][1]if n in changed else definitions[n])for n in definitions),"unchanged full bodies")
  need(all(nf[n]==body for n,body in added.items()),"whole added bodies")
  inverse=candidate
  for name,body in reversed(list(added.items())):need(inverse.endswith(body),"added order inverse");inverse=inverse[:-len(body)]
  for name,(old,new)in reversed(list(changed.items())):need(inverse.count(new)==1,"unique inverse body");inverse=inverse.replace(new,old,1)
  need(inverse==base,"complete aggregate byte inverse")
  original={e["name"]:(e,raw,p)for e,raw,p in units};names=[e["name"]for e,raw,p in units]
  owners={n:e["name"]for e,raw,p in units if e["name"]not in m.SUPPORT for n in p["definitions"]}
  for row in stage["add"]:owners[row["name"]]=owners[row["owner_like"]]
  for move in stage["moves"]:
   functions=move.get("functions",[move.get("function")]);starts=move["from"]if isinstance(move["from"],list)else[move["from"]];ends=move["to"]if isinstance(move["to"],list)else[move["to"]]
   need(len(functions)==len(starts)==len(ends)and all(owners[n]==src for n,src in zip(functions,starts)),"exact whole-function placement origins")
   need(all(dest in names and dest not in m.SUPPORT for dest in ends),"ordinary destination units")
   for name,dest in zip(functions,ends):owners[name]=dest
  headers={}
  for e,raw,p in units:
   for name in p["exports"]:
    body=p["definitions"][name];match=m.HEADER.match(body);headers[name]=body[:match.start(5)]+b"external()"+body[match.end(5):match.end()]
  for name,body in added.items():
   match=m.HEADER.match(body);headers[name]=body[:match.start(5)]+b"external()"+body[match.end(5):match.end()]
  manifest_raw=read(package/relative(stage["manifest"]));manifest=json.loads(manifest_raw,object_pairs_hook=m.unique_object);need([e["name"]for e in manifest["units"]]==names,"exact target unit order")
  stage_repo=out/relative(stage["output"]);dest_source=stage_repo/"tools/current_runtime/source";table={}
  for entry in manifest["units"]:
   unit=entry["name"];oldentry,oldraw,p=original[unit]
   if unit in m.SUPPORT:body=oldraw
   else:
    local=[n for n in p["definitions"]if owners[n]==unit];local +=[n for n in nf if owners[n]==unit and n not in local]
    required={x.decode()for n in local for x in m.CALL.findall(nf[n])if x.decode()not in local}
    previous=list(p["imports"]);imports=[n for n in previous if n in required]+sorted(required-set(previous))
    body=oldraw.split(b"\n",1)[0]+b"\n"+b"exports("+",".join(local).encode()+b")\n"+b"".join(headers[n]for n in imports)+b"".join(nf[n]for n in local)
   need(sha(body)==entry["sha256"],"exact frozen target unit "+unit);put(dest_source/relative(entry["path"]),body);table[unit]={"bytes":len(body),"sha256":sha(body),"support_bytes_unchanged":body==oldraw if unit in m.SUPPORT else None}
  need(len(candidate)==stage["runtime"]["bytes"]and sha(candidate)==stage["runtime"]["sha256"],"exact frozen runtime")
  put(dest_source/"runtime.hepta",candidate);put(dest_source/"manifest.json",manifest_raw);put(stage_repo/"tools/current_runtime/build.py",builder);put(stage_repo/"tools/stack_budget/inspect_stack.py",inspector)
  runtime,units,summary=m.check_sources(manifest,dest_source,read);need(runtime==candidate,"fixed parser aggregate")
  calls=sum(1 for entry,raw,p in units for body in p["definitions"].values()for target in m.CALL.findall(body)if target.decode()not in p["definitions"])
  need(calls==stage["external_calls"]and calls<=32768,"all-support external call cap")
  need(len(units)==36 and summary["functions"]==3906,"exact target population")
  stages.append({"name":stage["name"],"output":str(stage_repo),"runtime":{"bytes":len(runtime),"sha256":sha(runtime)},"manifest":{"bytes":len(manifest_raw),"sha256":sha(manifest_raw)},"full_aggregate_inverse":True,"unchanged_previous_bodies":len(definitions)-len(changed),"modified":list(changed),"added":list(added),"whole_function_moves":stage["moves"],"unit_files":table,"external_calls":calls,"call_headroom":32768-calls,"fixed_parser_summary":summary})
 for path,row in list(watch.items()):read(path,row["sha256"]);need(watch[path]==row,"all source/package identities unchanged")
 for path,row in outputs.items():
  p=Path(path);b=p.read_bytes();need(len(b)==row["bytes"]and sha(b)==row["sha256"]and {k:str(getattr(p.stat(),k))for k in P}==row["physical"],"all emitted products exact stable")
 report={"schema":"heptatorch.alpha-cross12-source-reconstruction.r40.v1","status":"PASS_EXACT_SOURCE_RECONSTRUCTION_AND_INVERSE","stages":stages,"inputs":watch,"outputs":outputs,"all_input_output_bytes_and_nine_fields_unchanged":True,"support_units_full_bytes_unchanged":True,"fixed14limits":m.LIMITS,"native_build_executed":False,"native_qualification_transferred":False,"default_promoted":False,"production_oracle_qualified":False,"full_pytorch_rewrite_complete":False,"all17global_gates":"HOLD"}
 rp=put(out/"report.json",js(report));print(json.dumps({"status":report["status"],"report":rp,"candidate":str(out/"candidate"),"runtime":stages[-1]["runtime"],"manifest":stages[-1]["manifest"]},sort_keys=True))
 return 0
if __name__=="__main__":raise SystemExit(main())
