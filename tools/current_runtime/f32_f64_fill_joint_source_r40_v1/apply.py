#!/usr/bin/env python3
"""Rebuild the fixed 3935-function fill union or its complete 3920-function parent inverse."""
import argparse,base64,gzip,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
if not(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):raise SystemExit("use python3 -I -S -B without -O")
CONTRACT={'bytes': 25898, 'sha256': '3cb8cc16a8014e4964ed1420029c9704e3cf9de9b5d31ce3b974b89f99ceefc7'}
P=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watched={};outputs={}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,expected=None):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute non-symlink input")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 with os.fdopen(fd,"rb")as f:
  st=os.fstat(f.fileno());before={k:str(getattr(st,k))for k in P};need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"single regular input");b=f.read()
  need(before=={k:str(getattr(os.fstat(f.fileno()),k))for k in P},"open identity changed")
 need(before=={k:str(getattr(p.lstat(),k))for k in P},"path identity changed")
 if isinstance(expected,str):need(pin(b)["sha256"]==expected,"whole expected SHA")
 elif expected is not None:need(pin(b)=={k:expected[k]for k in("bytes","sha256")},"whole expected pin "+str(p))
 state={**pin(b),"physical":before};need(str(p)not in watched or watched[str(p)]==state,"accepted input changed");watched[str(p)]=state;return b
def relative(name):
 p=Path(name);need(not p.is_absolute()and str(p)==name and all(x not in("..",".","")for x in p.parts),"normalized member")
 return p
ap=argparse.ArgumentParser(description=__doc__,allow_abbrev=False);ap.add_argument("--basis",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);ap.add_argument("--direction",choices=("forward","reverse"),default="forward");args=ap.parse_args()
B=args.basis.absolute();O=args.output.absolute();PACKET_ROOT=Path(__file__).absolute().parent
need(not O.exists()and not O.is_symlink()and not any(x.is_symlink()for x in(O.parent,*O.parents)),"fresh absent output")
read(Path(__file__).absolute());contract=json.loads(read(PACKET_ROOT/"contract.json",CONTRACT))
need(contract["schema"]=="heptatorch.f32-f64-fill-fixed-placement-source-contract.r40.v1","contract schema")
parts=b"".join(read(PACKET_ROOT/relative(r["path"]),r)for r in contract["parts"]);need(pin(parts)==contract["encoded"],"complete carrier")
compressed=base64.b64decode(parts,validate=True);need(pin(compressed)==contract["compressed"],"compressed carrier")
decoded=gzip.decompress(compressed);need(pin(decoded)==contract["decoded"],"complete decoded carrier");packet=json.loads(decoded)
need(packet["schema"]=="heptatorch.f32-f64-fill-fixed-placement-source-payload.r40.v1","payload schema")
forward=args.direction=="forward";from_key,to_key=("base","target")if forward else("target","base");source=packet[from_key];target=packet[to_key]
need(source["files"]==contract[from_key]and target["files"]==contract[to_key],"complete side source tables")
prefix="tools/current_runtime/source/"
def source_path(name):
 relative(name)
 if name.startswith(prefix):return B/name[len(prefix):]
 if name=="tools/current_runtime/build.py":return B.parent/"build.py"
 if name=="tools/stack_budget/inspect_stack.py":return B.parent.parent/"stack_budget/inspect_stack.py"
 raise ValueError("unexpected source file")
input_files={name:read(source_path(name),expected)for name,expected in source["files"].items()}
builder=source_path("tools/current_runtime/build.py")
need(pin(input_files["tools/current_runtime/build.py"])["sha256"]=="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46","fixed complete source parser")
spec=importlib.util.spec_from_file_location("fixed_source_parser",builder);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
need(m.LIMITS==contract["limits"],"all original fourteen limits")
manifest=json.loads(input_files[prefix+"manifest.json"],object_pairs_hook=m.unique_object)
original_runtime,original_units,original_summary=m.check_sources(manifest,B,read)
functions=m.parse_source(original_runtime)["definitions"];result=dict(functions)
for name,row in packet["changed"].items():
 before,after=(row["old"],row["new"])if forward else(row["new"],row["old"])
 need(name in result and result[name]==before.encode(),"complete changed parent body "+name);result[name]=after.encode()
for name,body in packet["added"].items():
 if forward:need(name not in result,"new name already exists");result[name]=body.encode()
 else:need(result.get(name)==body.encode(),"complete added reverse body");del result[name]
def from_layout(layout,bodies):
 order=layout["order"];gaps=layout["gaps"]
 need(len(gaps)==len(order)+1 and len(order)==len(set(order)),"complete distinct layout")
 return b"".join(bytes.fromhex(gaps[i])+bodies[n]for i,n in enumerate(order))+bytes.fromhex(gaps[-1])
def render(side,bodies):
 files={"tools/current_runtime/build.py":input_files["tools/current_runtime/build.py"],"tools/stack_budget/inspect_stack.py":input_files["tools/stack_budget/inspect_stack.py"],prefix+"manifest.json":side["manifest"].encode(),prefix+"runtime.hepta":from_layout(side["runtime_layout"],bodies)}
 need(set(side["runtime_layout"]["order"])==set(bodies),"all global function bodies")
 for unit in side["units"]:
  name=prefix+unit["path"]
  if unit["role"]=="support":
   need(name in input_files and packet["base"]["files"][name]==packet["target"]["files"][name],"unchanged support byte identity");files[name]=input_files[name]
  else:
   need(unit["role"]=="core","unit role");files[name]=from_layout(unit["layout"],bodies)
 need(set(files)==set(side["files"]),"complete file set")
 for name,raw in files.items():need(pin(raw)==side["files"][name],"complete reconstructed source "+name)
 return files
result_files=render(target,result)
back=dict(result)
for name,row in packet["changed"].items():
 before,after=(row["new"],row["old"])if forward else(row["old"],row["new"])
 need(back[name]==before.encode(),"inverse whole changed body");back[name]=after.encode()
for name,body in packet["added"].items():
 if forward:need(back[name]==body.encode(),"inverse whole added body");del back[name]
 else:need(name not in back,"reverse-forward addition");back[name]=body.encode()
inverse_files=render(source,back);need(inverse_files==input_files,"all complete input file inverse")
O.mkdir(mode=0o700,parents=True,exist_ok=False)
def write(name,raw):
 p=O/relative(name);p.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(raw)==len(raw),"complete write");f.flush();os.fsync(f.fileno())
 b=read(p);need(b==raw,"complete output readback");outputs[str(p)]=watched[str(p)];return{"path":str(p),**pin(b)}
for name,raw in result_files.items():write("candidate/"+name,raw)
out_source=O/"candidate/tools/current_runtime/source"
out_manifest=json.loads(result_files[prefix+"manifest.json"],object_pairs_hook=m.unique_object)
new_runtime,new_units,new_summary=m.check_sources(out_manifest,out_source,read)
need(m.parse_source(new_runtime)["definitions"]==result,"all target complete core bodies")
new_external_calls=sum(1 for e,ur,u in new_units for body in u["definitions"].values()for t in m.CALL.findall(body)if t.decode()not in u["definitions"])
need(new_external_calls==contract[to_key+"_external_calls"]and new_external_calls<=32768,"support-inclusive external calls")
for p,s in list(watched.items()):read(p,s)
report={"schema":"heptatorch.f32-f64-fill-fixed-placement-source-replay.r40.v1","status":"PASS_EXACT_SOURCE_REPLAY_AND_FULL_INVERSE","direction":args.direction,"from":original_summary,"to":new_summary,"output_source":str(out_source),"complete_output_files":len(result_files),"complete_inverse_files":len(inverse_files),"changed_whole_functions":len(packet["changed"]),"added_functions":len(packet["added"]),"support_local_function_names_preserved":True,"all_original_fourteen_limits_unchanged":True,"source_external_calls_including_support":new_external_calls,"source_external_headroom":32768-new_external_calls,"whole_source_inverse":True,"search_reexecuted":False,"native_build_or_Torch_executed":False,"numerical_qualification_transferred":False,"inputs_and_outputs":watched,"all_full_bytes_and_nine_fields_unchanged":True,"all17_full_rewrite_gates":"HOLD","defaults_changed":False}
rp=write("report.json",enc(report));print(json.dumps({"status":report["status"],"report":rp,"output_source":str(out_source),"complete_output_files":len(result_files),"complete_inverse_files":len(inverse_files),"functions":new_summary["functions"],"units":len(new_units),"calls":new_external_calls},sort_keys=True),flush=True)
