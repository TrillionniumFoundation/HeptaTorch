#!/usr/bin/env python3
import argparse,hashlib,json,os,stat,sys,types
from pathlib import Path
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
watch={}
def need(ok,message):
 if not ok:raise AssertionError(message)
def pin(raw):return{"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def encode(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,expected=None):
 path=Path(path);need(path.is_absolute()and not any(p.is_symlink()for p in(path,*path.parents)),"direct absolute input")
 with os.fdopen(os.open(path,os.O_RDONLY|os.O_NOFOLLOW),"rb")as stream:
  s=os.fstat(stream.fileno());need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"one regular file");physical={k:str(getattr(s,k))for k in FIELDS};raw=stream.read();need(physical=={k:str(getattr(os.fstat(stream.fileno()),k))for k in FIELDS},"stable open input")
 need(physical=={k:str(getattr(path.lstat(),k))for k in FIELDS}and len(raw)==s.st_size,"stable whole input")
 value={**pin(raw),"physical":physical}
 if expected is not None:need(pin(raw)=={k:expected[k]for k in("bytes","sha256")},"complete input pin: "+str(path))
 if str(path)in watch:need(watch[str(path)]==value,"original input identity unchanged")
 watch[str(path)]=value;return raw
def relative(name):
 need(isinstance(name,str)and name and not name.startswith("/")and all(x not in("",".","..")for x in name.split("/")),"safe relative member");return name
def members(root):
 result=[]
 for directory,subdirs,files in os.walk(root,followlinks=False):
  for n in subdirs:need(not(Path(directory)/n).is_symlink(),"direct source directory")
  result.extend(str((Path(directory)/n).relative_to(root))for n in files)
 return sorted(result)
def write(path,raw):
 path.parent.mkdir(parents=True,mode=0o700,exist_ok=True)
 with path.open("xb")as stream:need(stream.write(raw)==len(raw),"whole output");stream.flush();os.fsync(stream.fileno())
 need(read(path)==raw,"whole output readback")
parser=argparse.ArgumentParser();parser.add_argument("--basis",required=True);parser.add_argument("--output",required=True);parser.add_argument("--report",required=True);parser.add_argument("--inputs-sha256",required=True);parser.add_argument("--reverse",action="store_true");args=parser.parse_args()
P=Path(__file__).absolute().parent;B=Path(args.basis).absolute();O=Path(args.output).absolute();R=Path(args.report).absolute()
need(not O.exists()and not R.exists()and O not in R.parents and B not in O.parents and P not in O.parents and B not in R.parents and P not in R.parents,"fresh independent output/report")
iraw=read(P/"INPUTS.json");need(pin(iraw)["sha256"]==args.inputs_sha256,"component inputs pin");index=json.loads(iraw);need(index["schema"]=="heptatorch.f64-copy-owned-history.component-inputs.r43.v1","component schema")
need(members(P)==sorted(list(index["files"])+["INPUTS.json"]),"complete immutable component membership")
data={name:read(P/relative(name),expected)for name,expected in index["files"].items()};contract=json.loads(data["CONTRACT.json"])
need(contract["schema"]=="heptatorch.f64-copy-owned-history.complete60-transform.r43.v1"and len(contract["before"])==len(contract["after"])==60,"complete transform contract")
expected=contract["after"if args.reverse else"before"];target=contract["before"if args.reverse else"after"];need(members(B)==sorted(expected),"complete source60 membership")
basis={name:read(B/relative(name),expected[name])for name in sorted(expected)}
builder_name="tools/current_runtime/build.py";builder=types.ModuleType("frozen_current_builder");builder.__file__=str(B/builder_name);exec(compile(basis[builder_name],str(B/builder_name),"exec"),builder.__dict__)
need(builder.LIMITS==contract["limits"]and len(builder.LIMITS)==14,"all original fourteen limits")
source="tools/current_runtime/source/";runtime_name=source+"runtime.hepta";manifest_name=source+"manifest.json"
def transform(files,reverse_mode):
 result=dict(files);raw=files[runtime_name];parsed=builder.parse_source(raw);old_defs=parsed["definitions"]
 patches=contract["patches"];helpers=contract["helpers"];new=raw
 if reverse_mode:
  for item in reversed(helpers):
   body=data[item["file"]];need(old_defs.get(item["function"])==body and new.endswith(body),"complete added suffix inverse");new=new[:-len(body)]
 for item in(reversed(patches)if reverse_mode else patches):
  a=data[item["after"]if reverse_mode else item["before"]];b=data[item["before"]if reverse_mode else item["after"]]
  need(old_defs.get(item["function"])==a and new.count(a)==1,"exact whole function basis");need(builder.signature(builder.HEADER.match(a))==builder.signature(builder.HEADER.match(b)),"same original ABI");new=new.replace(a,b,1)
 if not reverse_mode:
  for item in helpers:need(item["function"]not in old_defs,"fresh helper name");new+=data[item["file"]]
 future=builder.parse_source(new)["definitions"];result[runtime_name]=new
 for item in contract["units"]:
  meta=json.loads(data[item["record"]]);path=source+meta["path"];input_side="after"if reverse_mode else"before";output_side="before"if reverse_mode else"after";current=builder.parse_source(files[path],unit=True)
  prefix=data[meta[input_side]["prefix"]];need(list(current["definitions"])==meta[input_side]["order"]and files[path]==prefix+b"".join(current["definitions"].values()),"whole original unit and order")
  result[path]=data[meta[output_side]["prefix"]]+b"".join(future[n]for n in meta[output_side]["order"])
 m_in=data["manifest.after.json"if reverse_mode else"manifest.before.json"];m_out=data["manifest.before.json"if reverse_mode else"manifest.after.json"];need(files[manifest_name]==m_in,"whole original manifest");result[manifest_name]=m_out
 return result
result=transform(basis,args.reverse);need(sorted(result)==sorted(target),"output60 membership")
for name,raw in result.items():need(pin(raw)==target[name],"complete target source pin: "+name)
need(transform(result,not args.reverse)==basis,"complete full60 inverse")
changed=[name for name in sorted(basis)if basis[name]!=result[name]];need(changed==contract["changed_files"],"only declared whole source changes")
O.mkdir(parents=True,mode=0o700,exist_ok=False)
for name,raw in result.items():write(O/name,raw)
need(members(O)==sorted(target),"exact emitted60 membership")
manifest=json.loads(result[manifest_name]);runtime,units,summary=builder.check_sources(manifest,O/source,lambda path,want=None:read(path,{"bytes":target[str(Path(path).relative_to(O))]["bytes"],"sha256":want}if isinstance(want,str)else want))
need(runtime==result[runtime_name]and len(units)==42,"complete original source admission")
calls=sum(x.decode()in parsed["imports"]for entry,unit,parsed in units for x in builder.CALL.findall(unit));wanted_calls=contract["external_calls_before"if args.reverse else"external_calls_after"];need(calls==wanted_calls and calls<=32768,"exact external relocation population")
for path in list(watch):read(path)
report={"schema":"heptatorch.f64-copy-owned-history.complete60-transform-result.r43.v1","status":"PASS_COMPLETE60_INVERSE_SOURCE_ONLY","reverse":args.reverse,"basis":str(B),"output":str(O),"inputs_sha256":args.inputs_sha256,"before":{n:pin(b)for n,b in basis.items()},"after":{n:pin(b)for n,b in result.items()},"changed_files":changed,"whole60_inverse":True,"original_source_admission":summary,"actual_external_calls":calls,"all14_limits_unchanged":True,"source_membership_stable":members(B)==sorted(expected),"all_bound_bytes_and_nine_fields_unchanged":True,"inputs":watch,"native_executed":False,"full_copy_contract_complete":False}
write(R,encode(report));print(json.dumps({"status":report["status"],"report":{"path":str(R),**pin(R.read_bytes())},"functions":summary["functions"],"units":42,"external_calls":calls},sort_keys=True))
