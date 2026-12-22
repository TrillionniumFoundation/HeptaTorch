"""Reconstruct the bounded F64 retained-view history source from the exact 98b7 parent."""
import sys
if sys.flags.optimize:raise SystemExit("unoptimized interpreter required; no output created")
import argparse,base64,collections,hashlib,importlib.util,json,lzma,os,re,stat
from pathlib import Path,PurePosixPath
P=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise RuntimeError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def relative(s):
 need(isinstance(s,str)and s and chr(92)not in s,"relative string");p=PurePosixPath(s);need(not p.is_absolute()and str(p)==s and all(x not in("..",".","")for x in p.parts),"safe relative");return p
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--basis",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);ap.add_argument("--inputs-sha256",required=True);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated -I -S -B")
 package=Path(__file__).absolute().parent;basis=Path(os.path.abspath(a.basis));out=Path(os.path.abspath(a.output))
 need(basis.is_dir()and not out.exists()and not out.is_symlink(),"existing basis and create-only output")
 need(not any(p.is_symlink()for p in(basis,*basis.parents,out.parent,*out.parents)),"no symlink roots")
 need(out!=basis and basis not in out.parents and out not in basis.parents,"disjoint basis/output")
 watch={};outputs={}
 def physical(p):
  st=p.stat();need(stat.S_ISREG(st.st_mode)and st.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),"single regular nonsymlink");return{k:str(getattr(st,k))for k in P}
 def read(path,expected=None):
  p=Path(path);need(p.is_absolute(),"absolute input");before=physical(p);b=p.read_bytes();need(physical(p)==before,"input stable")
  if expected is not None:need(sha(b)==expected,"whole SHA "+str(p))
  row={"bytes":len(b),"sha256":sha(b),"physical":before};need(str(p)not in watch or watch[str(p)]==row,"watched input changed");watch[str(p)]=row;return b
 def put(name,b):
  p=out/relative(name);p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb")as f:need(f.write(b)==len(b),"whole write");f.flush();os.fsync(f.fileno())
  p.chmod(0o600);need(p.read_bytes()==b,"whole output readback");outputs[str(p)]={"bytes":len(b),"sha256":sha(b),"physical":physical(p)};return{"path":str(p),"bytes":len(b),"sha256":sha(b)}
 index=json.loads(read(package/"INPUTS.json",a.inputs_sha256));need(index["schema"]=="heptatorch.f64history.source-inputs.r40.v1","source index")
 rows=index["files"];need(len(rows)==len({r["path"]for r in rows}),"unique package files")
 for row in rows:need(len(read(package/relative(row["path"]),row["sha256"]))==row["bytes"],"full package bytes")
 c=json.loads(read(package/"SOURCE_CONTRACT.json"));need(c["schema"]=="heptatorch.f64history.source-contract.r40.v1","contract")
 required={"apply.py","SOURCE_CONTRACT.json","manifests/basis.json","manifests/target.json"}|{r["path"]for r in c["layout_transport"]["parts"]}|{r[k]for r in c["replace"]for k in("before","after")}|{r["path"]for r in c["add"]}
 need({r["path"]for r in rows}==required,"closed exact package input set")
 need(len(c["replace"])==20 and len(c["add"])==6 and c["basis"]["functions"]==3906 and c["basis"]["units"]==36 and c["target"]["functions"]==3912 and c["target"]["units"]==39 and c["target"]["external_calls"]==32765,"fixed bounded source population")
 bp=basis/"tools/current_runtime/build.py";builder=read(bp,c["builder"]["sha256"]);need(len(builder)==c["builder"]["bytes"],"fixed builder bytes")
 spec=importlib.util.spec_from_file_location("fixed_source_parser",bp);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);need(m.LIMITS==c["limits"]and len(m.LIMITS)==14,"all14 unchanged limits")
 inspector=read(basis/"tools/stack_budget/inspect_stack.py",m.INSPECTOR)
 source=basis/"tools/current_runtime/source";bmraw=read(source/"manifest.json",c["basis"]["manifest"]["sha256"]);need(len(bmraw)==c["basis"]["manifest"]["bytes"]and bmraw==read(package/"manifests/basis.json"),"whole exact basis manifest")
 bm=json.loads(bmraw,object_pairs_hook=m.unique_object);br,bu,bs=m.check_sources(bm,source,read)
 need(len(br)==c["basis"]["runtime"]["bytes"]and sha(br)==c["basis"]["runtime"]["sha256"]and len(bu)==36 and bs["functions"]==3906,"whole exact98b7 parent")
 base_defs=m.parse_source(br)["definitions"];defs=dict(base_defs);old={};added={}
 for row in c["replace"]:
  name=row["name"];before=read(package/relative(row["before"]));after=read(package/relative(row["after"]));need(name not in old and base_defs[name]==before,"exact whole before "+name);need(m.HEADER.match(after)[1].decode()==name,"same function name")
  old[name]=before;defs[name]=after
 for row in c["add"]:
  name=row["name"];body=read(package/relative(row["path"]));need(name not in defs and m.HEADER.match(body)[1].decode()==name,"fresh named function");defs[name]=body;added[name]=body
 need(len(defs)==3912 and set(defs)==set(base_defs)|set(added),"exact modified and added symbol set")
 need(all(defs[n]==base_defs[n]for n in base_defs if n not in old),"all3886 other core bodies unchanged")
 lt=c["layout_transport"];parts=[]
 for row in lt["parts"]:
  enc=read(package/relative(row["path"]),row["encoded"]["sha256"]);need(len(enc)==row["encoded"]["bytes"]and enc.endswith(b"\n")and enc.count(b"\n")==1,"canonical part")
  b=base64.b64decode(enc[:-1],validate=True);need(len(b)==row["decoded"]["bytes"]and sha(b)==row["decoded"]["sha256"],"full decoded layout part");parts.append(b)
 compressed=b"".join(parts);need(len(compressed)==lt["compressed"]["bytes"]and sha(compressed)==lt["compressed"]["sha256"],"full layout compressed")
 need(0<lt["raw"]["bytes"]<16777216,"bounded layout")
 de=lzma.LZMADecompressor();raw=de.decompress(compressed,max_length=lt["raw"]["bytes"]+1);need(de.eof and not de.unused_data and len(raw)==lt["raw"]["bytes"]and sha(raw)==lt["raw"]["sha256"],"full decoded layout")
 layouts=json.loads(raw,object_pairs_hook=m.unique_object);need(layouts["schema"]=="heptatorch.f64history.exact-unit-layouts.r40.v1","layout schema")
 support={e["name"]:b for e,b,p in bu if e["name"]in m.SUPPORT}
 def assemble(layout,functions):
  result={}
  for row in layout:
   path=str(relative(row["path"]));need(path not in result,"unique layout path")
   if "support" in row:need(row["support"]in support,"known exact support");b=support[row["support"]]
   else:
    need(len(row["order"])==len(set(row["order"]))and set(row["order"])<=set(functions),"exact ordered function list")
    b=row["prefix"].encode()+b"".join(functions[n]for n in row["order"])
   need(len(b)==row["bytes"]and sha(b)==row["sha256"],"exact whole layout "+path);result[path]=b
  return result
 original=assemble(layouts["basis"],base_defs);need(set(original)=={bm["runtime"]["path"]}|{e["path"]for e in bm["units"]},"complete original source closure")
 for path,b in original.items():need(read(source/relative(path))==b,"whole base unit exact")
 target=assemble(layouts["target"],defs);tmraw=read(package/"manifests/target.json",c["target"]["manifest"]["sha256"]);need(len(tmraw)==c["target"]["manifest"]["bytes"],"whole target manifest");tm=json.loads(tmraw,object_pairs_hook=m.unique_object)
 need(set(target)=={tm["runtime"]["path"]}|{e["path"]for e in tm["units"]},"complete target source closure")
 tsrc=out/"candidate/tools/current_runtime/source"
 def memory_bind(path,expected=None):
  rel=str(path.relative_to(tsrc));need(rel in target,"known target source path");b=target[rel]
  if expected is not None:need(sha(b)==expected,"target manifest source SHA")
  return b
 tr,tu,summary=m.check_sources(tm,tsrc,memory_bind)
 need(len(tr)==c["target"]["runtime"]["bytes"]and sha(tr)==c["target"]["runtime"]["sha256"]and summary["functions"]==3912 and len(tu)==39,"exact whole target")
 parsed=m.parse_source(tr);need(parsed["definitions"]==defs,"every target function full bytes")
 for name,body in defs.items():
  h=m.HEADER.match(body);entry=h[5][6:-1];ma=re.search(rb"^block "+re.escape(entry)+rb"\(([^\n]*)\)$",body,re.M);need(ma is not None and ma[1]==h[2],"exact entry names/types "+name)
  names=[]
  for line in body.decode().splitlines():
   if line.startswith("block "):part=line[line.index("(")+1:-1]
   elif " = "in line:part=line.split(" = ",1)[0]
   else:continue
   names.extend(re.findall(r"\b([A-Za-z_][A-Za-z_0-9]*):[A-Za-z_][A-Za-z_0-9]*",part))
  need(len(names)==len(set(names)),"all SSA names unique "+name)
 providers={n:(e["name"],n)for e,b,p in tu for n in p["exports"]};edges={}
 for e,b,p in tu:
  for name,body in p["definitions"].items():
   edges[(e["name"],name)]={(e["name"],t.decode())if t.decode()in p["definitions"]else providers[t.decode()]for t in m.CALL.findall(body)}
 done=set();active=set();order=[]
 def visit(key):
  need(key not in active,"recursive function graph")
  if key in done:return
  active.add(key)
  for child in sorted(edges[key]):visit(child)
  active.remove(key);done.add(key);order.append(list(key))
 for key in edges:visit(key)
 calls=sum(1 for e,b,p in tu for body in p["definitions"].values()for t in m.CALL.findall(body)if t.decode()not in p["definitions"])
 need(calls==32765 and calls<=32768,"support-inclusive relocation cap")
 inverse_defs=dict(defs)
 for name in added:del inverse_defs[name]
 inverse_defs.update(old);need(inverse_defs==base_defs,"full body inverse")
 inverse=assemble(layouts["basis"],inverse_defs);need(inverse==original and inverse[bm["runtime"]["path"]]==br,"whole aggregate and all36 original units inverse")
 for name,b in support.items():need(next(raw for e,raw,p in tu if e["name"]==name)==b,"support private namespace bytes unchanged")
 for path,row in list(watch.items()):before=dict(row);read(path,row["sha256"]);need(watch[path]==before,"all source input bytes and9 unchanged before output")
 out.mkdir(mode=0o700);os.umask(0o077)
 for path,b in target.items():put("candidate/tools/current_runtime/source/"+path,b)
 put("candidate/tools/current_runtime/source/manifest.json",tmraw);put("candidate/tools/current_runtime/build.py",builder);put("candidate/tools/stack_budget/inspect_stack.py",inspector)
 for path,b in inverse.items():put("inverse/tools/current_runtime/source/"+path,b)
 put("inverse/tools/current_runtime/source/manifest.json",bmraw)
 put("function-dag-order.json",js(order))
 check_runtime,check_units,check_summary=m.check_sources(tm,tsrc,read);need(check_runtime==tr and check_summary==summary,"whole written target reparse")
 for path,row in list(watch.items()):before=dict(row);read(path,row["sha256"]);need(watch[path]==before,"all input and accepted output bytes9 unchanged")
 for path,row in outputs.items():p=Path(path);b=p.read_bytes();need(len(b)==row["bytes"]and sha(b)==row["sha256"]and physical(p)==row["physical"],"all output bytes9 unchanged")
 result={"schema":"heptatorch.f64history.source-reconstruction.r40.v1","status":"PASS_EXACT_F64_HISTORY_SOURCE_AND_COMPLETE_INVERSE","basis":c["basis"],"target":c["target"],"modified_functions":[r["name"]for r in c["replace"]],"added_functions":list(added),"unmodified_core_functions":3886,"whole_parent_source_files_reconstructed":len(inverse)+1,"whole_target_source_files":len(target)+1,"complete_aggregate_and_all36_unit_inverse":True,"support_private_units_unchanged":True,"exact_entry_parameter_names_types":True,"all_core_ssa_names_unique":True,"scoped_function_DAG_nodes":len(order),"module_DAG_checked":True,"actual_source_external_calls":calls,"external_call_headroom":32768-calls,"all14_limits":m.LIMITS,"source_summary":summary,"inputs":watch,"outputs":outputs,"all_full_bytes_and_nine_fields_unchanged":True,"native_build_executed":False,"native_qualification_transferred":False,"default_promoted":False,"production_oracle_qualified":False,"full_pytorch_rewrite_complete":False,"all17gates":"HOLD"}
 rp=put("report.json",js(result));print(json.dumps({"status":result["status"],"report":rp,"candidate":str(out/"candidate"),"runtime":c["target"]["runtime"],"manifest":c["target"]["manifest"]},sort_keys=True),flush=True)
 return 0
if __name__=="__main__":raise SystemExit(main())
