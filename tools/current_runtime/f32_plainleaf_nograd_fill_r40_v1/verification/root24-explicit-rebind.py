import ast,base64,difflib,gzip,hashlib,importlib.util,json,os,re,stat,sys
from pathlib import Path
q=json.load(sys.stdin);O=Path(q["root"]);P=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watched={};outputs={}
if not(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):raise SystemExit("isolated unoptimized")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def oid(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ph(p):return{k:str(getattr(p.stat(),k))for k in P}
def read(row):
 p=Path(row["path"]);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute nonsymlink input");a=ph(p);s=p.stat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"single regular input");b=p.read_bytes();need(pin(b)=={k:row[k]for k in("bytes","sha256")}and ph(p)==a,"complete input");need(row.get("physical",a)==a,"recorded physical identity changed");state={**pin(b),"physical":a};need(str(p)not in watched or watched[str(p)]==state,"input changed");watched[str(p)]=state;return b
need(not O.exists()and not any(x.is_symlink()for x in(O,*O.parents)),"fresh output");O.mkdir(mode=0o700)
def put(rel,b):
 p=O/rel;need(not Path(rel).is_absolute()and ".."not in Path(rel).parts,"relative output")
 missing=[];cur=p.parent
 while not cur.exists():missing.append(cur);cur=cur.parent
 for d in reversed(missing):d.mkdir(mode=0o700)
 with p.open("xb")as f:need(f.write(b)==len(b),"complete write");f.flush();os.fsync(f.fileno())
 p.chmod(0o600);need(p.read_bytes()==b,"complete readback");r={"path":str(p),**pin(b),"git_blob":oid(b),"physical":ph(p)};outputs[str(p)]=r;return r
put("run.py",q["script"].encode());put("request.json",js(q))

import io
cold=json.loads(read(q["cold_report"]));need(cold["status"]=="PASS_ONE_COLD_BUILD"and cold["actual_elf_external_calls"]==32765,"actual cold/census")
original=q["original_input"];old=q["controller"];need(original["source"]==old,"whole original controller source")
old_literal='O=Path("/home/qq/HeptaTorch-work/r40-joint3935-root24-native-v1")'
new_literal='O=Path('+json.dumps(q["output"])+')'
need(old.count(old_literal)==1,"one original output literal")
new=old.replace(old_literal,new_literal);need(new.replace(new_literal,old_literal)==old,"whole controller inverse")
a=ast.parse(old);b=ast.parse(new)
functions=lambda tree:{n.name:ast.dump(n,include_attributes=False)for n in ast.walk(tree)if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
need(functions(a)==functions(b),"all original comparison and controller functions unchanged")
put("original-controller.py",old.encode());code=put("controller.py",new.encode());put("controller-literal-delta.json",js({"old":old_literal,"new":new_literal,"all_functions_AST_equal":True,"full_byte_inverse":True}))
put("original-input.json",js(original))
d=json.loads(json.dumps(original));d["source"]=new;d["bindings"]=q["bindings"];d["products"]=q["products"];d["modules"]=q["modules"]
need(set(d["modules"])==set(original["modules"])and all({k:d["modules"][n][k]for k in("bytes","sha256")}=={k:original["modules"][n][k]for k in("bytes","sha256")}for n in d["modules"]),"all13 client bytes unchanged")
for key in("reference","reference_report"):
 raw=read(original[key]);r=put("frozen-reference/"+key+".json",raw);d[key]={k:r[k]for k in("path","bytes","sha256")}
for key in("checker","supervisor"):
 row=q[key];read(row);d[key]=row
for row in d["products"].values():read(row)
for name,row in d["modules"].items():read({"path":str(Path(d["bindings"])/name),**{k:row[k]for k in("bytes","sha256")}})
need(d["plan"]==original["plan"]and d["files"]==original["files"],"original24 all fixtures unchanged")
cfg=put("input.json",js(d));sys.stdin=io.StringIO(js(d).decode())
exec(compile(new,code["path"],"exec"),{"__name__":"__main__","__file__":code["path"]})
result_path=Path(q["output"])/"report.json";result_raw=result_path.read_bytes();result=json.loads(read({"path":str(result_path),**pin(result_raw)}))
cases_path=Path(q["output"])/"native/case-results.jsonl";cases_raw=cases_path.read_bytes();cases=[json.loads(x)for x in read({"path":str(cases_path),**pin(cases_raw)}).splitlines()]
errors=[{"id":r["case_id"],"status":r["semantic"]["status"],"error":r["semantic"].get("error")}for r in cases]
accepted={};tree=[]
for p in sorted(Path(q["output"]).rglob("*")):
 need(not p.is_symlink(),"no result symlinks")
 if p.is_file():
  raw=p.read_bytes();read({"path":str(p),**pin(raw)});accepted[str(p)]=watched[str(p)];tree.append(str(p.relative_to(q["output"])))
for p,r in watched.items():need(ph(Path(p))==r["physical"]and pin(Path(p).read_bytes())=={k:r[k]for k in("bytes","sha256")},"all before/after bytes and9fields")
need(tree==sorted(str(p.relative_to(q["output"]))for p in Path(q["output"]).rglob("*")if p.is_file()),"complete result tree unchanged")
r=put("receipt.json",js({"schema":"heptatorch.f32-plainleaf-original24-rebound.r40.v1","status":"COMPLETE_ORIGINAL24_DIAGNOSTIC","diagnostic_only":q["diagnostic_only"],"controller":code,"input":cfg,"native_report":{"path":str(result_path),**pin(result_raw)},"all_original_comparison_functions_AST_equal":True,"original_plan_source_and_reference_bytes_unchanged":True,"all13_client_bytes_unchanged":True,"all_input_output_bytes_and_nine_fields_unchanged":True,"accepted_output_files":len(accepted),"accepted_output_tree":tree,"inputs":watched,"rows":errors,"summary":{k:result[k]for k in("captured","raised","cases_with_observed_differences","observed_fields_equal_cases","unavailable_fields","compared_fields","lifetime_pass","native_frames","native_commands")}}))
print(json.dumps({"outer_receipt":r,"native_report":{"path":str(result_path),**pin(result_raw)},"rows":errors,"summary":{k:result[k]for k in("captured","raised","cases_with_observed_differences","observed_fields_equal_cases","unavailable_fields","lifetime_pass","native_frames")}},sort_keys=True),flush=True)
