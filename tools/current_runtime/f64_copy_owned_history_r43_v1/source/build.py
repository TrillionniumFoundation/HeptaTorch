#!/usr/bin/env python3
import argparse,hashlib,json,os,stat,struct,subprocess,sys
from pathlib import Path
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,expected=None):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"direct absolute file")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"one regular file");ph={k:str(getattr(st,k))for k in F};b=f.read();need(ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F},"stable open")
 need(ph=={k:str(getattr(p.lstat(),k))for k in F}and len(b)==st.st_size,"whole stable file");v={**pin(b),"physical":ph}
 if expected is not None:need(pin(b)=={k:expected[k]for k in("bytes","sha256")},"complete input pin "+str(p))
 if str(p)in watch:need(watch[str(p)]==v,"identity stable")
 watch[str(p)]=v;return b
parser=argparse.ArgumentParser();parser.add_argument("--basis",required=True);parser.add_argument("--output",required=True);parser.add_argument("--compiler",required=True);parser.add_argument("--linker",required=True);parser.add_argument("--inputs-sha256",required=True);args=parser.parse_args()
P=Path(__file__).absolute().parent;B=Path(args.basis).absolute();O=Path(args.output).absolute();need(not O.exists()and B not in O.parents and P not in O.parents,"new independent build root");O.mkdir(parents=True,mode=0o700,exist_ok=False)
def put(name,b):
 p=O/name
 with p.open("xb")as f:need(f.write(b)==len(b),"whole write");f.flush();os.fsync(f.fileno())
 need(read(p)==b,"whole output readback");return{"path":str(p),**pin(b)}
put("REQUEST.json",enc(vars(args)));iraw=read(P/"INPUTS.json");need(pin(iraw)["sha256"]==args.inputs_sha256,"component pin");index=json.loads(iraw)
for name,want in index["files"].items():read(P/name,want)
expected=json.loads(read(P/"NATIVE_EXPECTED.json",index["files"]["NATIVE_EXPECTED.json"]));contract=json.loads(read(P/"CONTRACT.json",index["files"]["CONTRACT.json"]))
compiler=Path(args.compiler).absolute();linker=Path(args.linker).absolute();read(compiler,expected["tools"]["compiler"]);read(linker,expected["tools"]["linker"])
def run(name,argv):
 p=subprocess.run(argv,capture_output=True,timeout=600);sp=put(name+".stdout",p.stdout);ep=put(name+".stderr",p.stderr);put(name+".process.json",enc({"argv":argv,"exit_code":p.returncode,"stdout_EOF":True,"stderr_EOF":True,"stdout":sp,"stderr":ep}));need(p.returncode==0 and not p.stderr,"actual process "+name+": "+p.stderr.decode(errors="replace"));return p
C=O/"candidate";reverse=O/"restored-basis"
run("apply",[sys.executable,"-I","-S","-B",str(P/"apply.py"),"--basis",str(B),"--output",str(C),"--report",str(O/"apply-report.json"),"--inputs-sha256",args.inputs_sha256])
run("reverse",[sys.executable,"-I","-S","-B",str(P/"apply.py"),"--basis",str(C),"--output",str(reverse),"--report",str(O/"reverse-report.json"),"--inputs-sha256",args.inputs_sha256,"--reverse"])
a=json.loads(read(O/"apply-report.json"));r=json.loads(read(O/"reverse-report.json"));need(a["whole60_inverse"]and r["whole60_inverse"]and a["before"]==r["after"]==contract["before"]and a["after"]==r["before"]==contract["after"],"actual complete60 forward/reverse")
for n,p in contract["after"].items():read(C/n,p)
for n,p in contract["before"].items():read(B/n,p);read(reverse/n,p)
proof={"status":"PASS_SOURCE_ONLY","whole_function_inverse":True,"whole_runtime_inverse":True,"complete60_inverse":True,"before":contract["before"],"after":contract["after"],"changed_files":contract["changed_files"],"all14_limits_unchanged":True,"whole_owner_moves":contract["whole_owner_moves"],"native_executed":False,"apply_report":pin(read(O/"apply-report.json")),"reverse_report":pin(read(O/"reverse-report.json"))}
put("SOURCE_PROOF.json",enc(proof));D=O/"cold";run("cold",[sys.executable,"-I","-S","-B",str(C/"tools/current_runtime/build.py"),"--manifest",str(C/"tools/current_runtime/source/manifest.json"),"--source-root",str(C/"tools/current_runtime/source"),"--compiler",str(compiler),"--linker",str(linker),"--output",str(D)])
raw=read(D/"build.json");b=json.loads(raw);need(b["status"]=="PASS_NATIVE_BUILD_ONLY"and b["objects_reused"]is False and b["all_inputs_unchanged"]is True,"actual cold status")
need(b["functions"]==expected["functions"]and b["units_planned"]==42 and b["limits"]==contract["limits"],"all original14 limits and full population")
need(len(b["processes"])==43 and all(p.get("started")and p.get("exit_code")==0 and p.get("stdout_EOF")and p.get("stderr_EOF")and p.get("stderr_bytes")==0 for p in b["processes"]),"all43 real native processes")
objects={};external=0
for u in b["units"]:
 ob=read(D/(u["name"]+".o"),expected["objects"][u["name"]]);need(pin(ob)=={"bytes":u["object_bytes"],"sha256":u["object_sha256"]},"build object binding");objects[u["name"]]=pin(ob);need(ob[:6]==b"\x7fELF\x02\x01","ELF64");at=struct.unpack_from("<Q",ob,40)[0];size,count=struct.unpack_from("<HH",ob,58)
 for i in range(count):
  h=struct.unpack_from("<IIQQQQIIQQ",ob,at+i*size)
  if h[1]==4:need(h[9]==24 and h[5]%24==0,"RELA extent");external+=h[5]//24
need(len(objects)==42 and external==expected["external_calls"]==contract["external_calls_after"]and external<=32768,"complete42 objects and relocation limit")
image=read(D/"heptatorch",expected["native"]);need(pin(image)=={"bytes":b["native_bytes"],"sha256":b["native_sha256"]},"native build binding")
for path in list(watch):read(path)
report={"status":"PASS_F64_COPY_OWNED_HISTORY_NATIVE_COLD_BUILD","portable":True,"native":{"path":str(D/"heptatorch"),**pin(image)},"build":{"path":str(D/"build.json"),**pin(raw)},"functions":expected["functions"],"units":42,"native_processes":43,"actual_external_calls":external,"all42_objects_byte_identical":True,"objects":objects,"complete60_forward_and_inverse":True,"all14_limits_unchanged":True,"all_inputs_bytes_and_nine_fields_unchanged":True,"inputs":watch,"full_copy_contract_complete":False}
rp=put("COLD_REPORT.json",enc(report));print(json.dumps({k:v for k,v in report.items()if k not in("inputs","objects")}|{"report":rp},sort_keys=True),flush=True)
