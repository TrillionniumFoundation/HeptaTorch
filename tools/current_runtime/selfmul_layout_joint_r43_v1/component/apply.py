#!/usr/bin/env python3
"""Restore or reverse three self-multiplication layout functions over published source60."""
import argparse,hashlib,json,os,re,stat,sys,types
from pathlib import Path
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
watched={}
def need(v,m):
 if not v:raise AssertionError(m)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def direct(p):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"direct absolute path");return p
def read(p,expected=None):
 p=direct(p)
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  s=os.fstat(f.fileno());need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"ordinary single-link file")
  physical={k:str(getattr(s,k))for k in F};b=f.read();need(physical=={k:str(getattr(os.fstat(f.fileno()),k))for k in F},"stable open file")
 need(physical=={k:str(getattr(p.lstat(),k))for k in F}and len(b)==s.st_size,"stable path")
 v={**pin(b),"physical":physical}
 if expected is not None:
  if isinstance(expected,str):need(pin(b)["sha256"]==expected,"exact source SHA "+str(p))
  else:need(pin(b)=={k:expected[k]for k in("bytes","sha256")},"exact bytes and SHA "+str(p))
 if str(p)in watched:need(watched[str(p)]==v,"unchanged input "+str(p))
 watched[str(p)]=v;return b
def members(root):
 names=[]
 for directory,dirs,files in os.walk(root,followlinks=False):
  need(not any((Path(directory)/n).is_symlink()for n in dirs),"ordinary directory")
  names.extend(str((Path(directory)/n).relative_to(root))for n in files)
 return sorted(names)
def put(path,b):
 p=direct(path);p.parent.mkdir(parents=True,mode=0o700,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"complete write");f.flush();os.fsync(f.fileno())
 need(read(p)==b,"full output readback");return{"path":str(p),**pin(b)}
ap=argparse.ArgumentParser();ap.add_argument("--basis",required=True);ap.add_argument("--output",required=True);ap.add_argument("--report",required=True);ap.add_argument("--inputs-sha256",required=True);ap.add_argument("--direction",choices=("forward","reverse"),default="forward");a=ap.parse_args()
P=direct(Path(__file__).absolute().parent);ir=read(P/"INPUTS.json");need(hashlib.sha256(ir).hexdigest()==a.inputs_sha256,"fixed component INPUTS");index=json.loads(ir)
need(index["schema"]=="heptatorch.selfmul-layout.component-inputs.r43.v1","component schema")
need(members(P)==sorted(["INPUTS.json"]+list(index["files"])),"exact component membership")
package={n:read(P/n,v)for n,v in index["files"].items()}
C=json.loads(package["CONTRACT.json"]);owners=json.loads(package["OWNERSHIP.json"]);limits=C["limits"];need(len(limits)==14,"original fourteen limits")
B=direct(Path(a.basis).absolute());O=direct(Path(a.output).absolute());R=direct(Path(a.report).absolute());need(B!=O and not O.exists()and not R.exists()and B not in O.parents and O not in B.parents,"new independent output and report");need(R.parent!=O and O not in R.parents,"report outside exact60 source")
direction=a.direction;source_state="before"if direction=="forward"else"after";target_state="after"if direction=="forward"else"before"
expected=C["sources"][source_state];need(len(expected)==60 and members(B)==sorted(expected),"exact source60 membership")
data={n:read(B/n,p)for n,p in expected.items()};builder="tools/current_runtime/build.py";m=types.ModuleType("fixed_builder");m.__file__=str(B/builder);exec(compile(data[builder],m.__file__,"exec"),m.__dict__)
need(pin(data[builder])==C["builder"]and m.LIMITS==limits,"fixed builder and original limits")
prefix="tools/current_runtime/source/";runtime_name=prefix+C["runtime_path"]
def native_summary(mapping,manifest_bytes,state):
 manifest=json.loads(manifest_bytes);parsed=m.parse_source(mapping[runtime_name]);unit_rows=[];owner_map={};headers={};external=0
 for row in manifest["units"]:
  raw=mapping[prefix+row["path"]];p=m.parse_source(raw,unit=True);unit_rows.append((row,raw,p));external+=sum(c.decode()in p["imports"]for c in m.CALL.findall(raw))
  if row["name"]not in m.SUPPORT:owner_map[row["name"]]=list(p["definitions"])
  for name in p["exports"]:headers[name]=m.HEADER.match(p["definitions"][name])[0]
 need(parsed["functions"]==3966 and len(unit_rows)==42 and external==C["external_calls"][state],"fixed function, unit and call populations")
 need(owner_map==owners,"all owner positions including prior934 and scalar move")
 return manifest,parsed,unit_rows,headers,external
def transform(mapping,direction):
 state="before"if direction=="forward"else"after";target="after"if direction=="forward"else"before";need({n:pin(b)for n,b in mapping.items()}==C["sources"][state],"complete transform source60 pins")
 manifest,parsed,units,headers,external=native_summary(mapping,mapping[prefix+"manifest.json"],state)
 runtime=mapping[runtime_name];changed=runtime;patches={}
 for row in C["functions"]:
  name=row["function"];before=package[row[state+"_file"]];after=package[row[target+"_file"]]
  need(parsed["definitions"][name]==before and changed.count(before)==1,"unique complete "+name)
  need(m.signature(m.HEADER.match(before))==m.signature(m.HEADER.match(after)),"original complete ABI "+name)
  changed=changed.replace(before,after,1);patches[name]=(before,after)
 cp=m.parse_source(changed);need(set(cp["definitions"])==set(parsed["definitions"]),"same entire function population")
 need({n for n,b in parsed["definitions"].items()if cp["definitions"][n]!=b}==set(patches),"only the three entire native bodies")
 result=dict(mapping);result[runtime_name]=changed;changes=[]
 for row,raw,p in units:
  local=set(p["definitions"])
  if not local&set(patches):continue
  suffix=b"".join(p["definitions"].values());need(raw.endswith(suffix),"complete declaration prefix")
  declaration_prefix=raw[:-len(suffix)];imports=C["added_imports"][row["name"]];declarations=[]
  for name in imports:
   need(name in headers,"existing exported callee")
   declaration=re.sub(rb"entry\([A-Za-z_]\w*\)\n$",b"external()\n",headers[name]);need(declaration.endswith(b"external()\n"),"original ABI import")
   declarations.append(declaration)
  extra=b"".join(declarations)
  if direction=="forward":
   needed={c.decode()for n in local for c in m.CALL.findall(cp["definitions"][n])}-local-set(p["imports"])
   need(needed==set(imports),"exact required added declarations")
   new_prefix=declaration_prefix+extra
  else:
   need(set(imports)<=set(p["imports"]),"exact reverse declarations exist")
   need(not extra or declaration_prefix.endswith(extra),"exact full appended import bytes")
   new_prefix=declaration_prefix[:-len(extra)]if extra else declaration_prefix
  rebuilt=new_prefix+b"".join(cp["definitions"][n]for n in p["definitions"]);rp=m.parse_source(rebuilt,unit=True)
  need(list(rp["definitions"])==list(p["definitions"]),"all owner definition order")
  need(set(rp["imports"])==(set(p["imports"])|set(imports)if direction=="forward"else set(p["imports"])-set(imports)),"only declared imports")
  for n in set(rp["imports"])&set(p["imports"]):need(rp["imports"][n]==p["imports"][n],"original callee signature")
  result[prefix+row["path"]]=rebuilt;changes.append(row["name"])
 need(sorted(changes)==sorted(C["changed_units"]),"exact affected owner units")
 result[prefix+"manifest.json"]=package["manifest."+target+".json"];newman=json.loads(result[prefix+"manifest.json"])
 restored=json.loads(result[prefix+"manifest.json"]);restored["name"]=manifest["name"]
 for key in("sha256","functions","blocks","instructions"):restored["runtime"][key]=manifest["runtime"][key]
 for after_row,before_row in zip(restored["units"],manifest["units"]):
  need(after_row["name"]==before_row["name"],"all unit ordering");after_row["sha256"]=before_row["sha256"]
 need(enc(restored)==mapping[prefix+"manifest.json"],"complete manifest inverse and no other field changes")
 need({n:pin(b)for n,b in result.items()}==C["sources"][target],"all60 transformed exact pins")
 native_summary(result,result[prefix+"manifest.json"],target)
 return result
changed=transform(data,direction);reverse=transform(changed,"reverse"if direction=="forward"else"forward");need(reverse==data,"all60 exact forward and inverse byte equality")
client_names=sorted(n for n in data if n.startswith("client/heptatorch/"));need(len(client_names)==13 and all(changed[n]==data[n]for n in client_names)and changed["CLIENT_INPUTS.json"]==data["CLIENT_INPUTS.json"],"all13 client and index unchanged")
O.mkdir(mode=0o700)
for name,b in changed.items():put(O/name,b)
need(members(O)==sorted(expected),"output exact60")
runtime,unit_rows,summary=m.check_sources(json.loads(changed[prefix+"manifest.json"]),O/"tools/current_runtime/source",read)
need(runtime==changed[runtime_name]and summary["functions"]==3966 and summary["units_planned"]==42,"full fixed builder source gate")
need({e["name"]:list(p["definitions"])for e,b,p in unit_rows if e["name"]not in m.SUPPORT}==owners,"all complete owner positions after physical output")
need(members(B)==sorted(expected)and members(O)==sorted(expected),"source and output membership unchanged")
for path in list(watched):read(path)
report={"schema":"heptatorch.selfmul-layout.portable-apply.r43.v1","status":"PASS_SOURCE60_FORWARD_AND_FULL_INVERSE","direction":direction,"basis":str(B),"output":str(O),"files":60,"source_before":C["sources"][source_state],"source_after":C["sources"][target_state],"all60_exact_inverse":True,"all_other3963_functions_byte_identical":True,"functions":[row["function"]for row in C["functions"]],"functions_total":3966,"units":42,"external_calls":C["external_calls"][target_state],"call_headroom":32768-C["external_calls"][target_state],"limits":limits,"source_summary":summary,"owner_moves":[],"all_owner_positions_unchanged":True,"original934_capacity_destinations_retained":True,"prior_scalar_owner_move_retained":True,"all13_client_modules_unchanged":True,"all_bytes_and_nine_fields_unchanged":True,"actual_compiler_executed":False,"native_qualification_inherited":False,"full_pytorch_rewrite_complete":False,"component_inputs":pin(ir),"changed_files":C["changed_files"],"added_imports":C["added_imports"]}
rp=put(R,enc(report));print(json.dumps({"status":report["status"],"report":rp,"output":str(O),"direction":direction}),flush=True)
