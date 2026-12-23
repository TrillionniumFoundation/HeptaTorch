import argparse,hashlib,io,json,os,stat,subprocess,sys,types
from pathlib import Path
q={};F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"direct path")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"single regular file");ph={k:str(getattr(st,k))for k in F};b=f.read();need(ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F},"open stable")
 need(ph=={k:str(getattr(p.lstat(),k))for k in F}and len(b)==st.st_size,"path stable")
 return b,{**pin(b),"physical":ph}
def bind(p,expected=None):
 b,v=read(p)
 if expected is not None:need(v["sha256"]==expected if isinstance(expected,str)else pin(b)=={k:expected[k]for k in("bytes","sha256")},"bound input "+str(p))
 if str(p)in watch:need(watch[str(p)]==v,"bound identity stable")
 watch[str(p)]=v;return b
def members(p):
 out=[]
 for d,ds,fs in os.walk(p,followlinks=False):
  for n in ds:need(not(Path(d)/n).is_symlink(),"direct directory")
  out.extend(str((Path(d)/n).relative_to(p))for n in fs)
 return sorted(out)
ap=argparse.ArgumentParser(description="Expand byte-identical local state-word helpers under all original native limits.")
ap.add_argument("--parent",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);ap.add_argument("--inputs-sha256",required=True);a=ap.parse_args()
S=Path(__file__).absolute().parent;O=a.output.absolute();B=a.parent.absolute()
need(not O.exists()and B not in O.parents and O not in B.parents,"fresh independent output")
I=json.loads(bind(S/"SOURCE_INPUTS.json",a.inputs_sha256))
need(I["schema"]=="heptatorch.native-local-getw-expanded.public-source-inputs.r43.v1","source schema")
for name,p in I["files"].items():
 need(not Path(name).is_absolute()and ".."not in Path(name).parts,"relative source");bind(S/name,p)
E=json.loads(bind(S/"EXPECTED.json"));P=json.loads(bind(S/"BASE.json"))
need(members(B)==sorted(P["source60"]),"complete60 parent")
for name,p in P["source60"].items():bind(B/name,p)
producer=bind(S/"producer.py").decode()
q={"root":str(O),"parent":str(B),"files":P["source60"],"controller":producer,"original_functions":P["functions"],"expected_functions":E["functions"],"expected_new_helpers":len(E["new_helpers"]),"expected_rebound":E["calls_rebound"],"external_calls_before":P["external_calls"],"expected_external_calls":E["external_calls"],"existing_aliases":P["existing_aliases"],"plans":json.loads(bind(S/"PLAN.json")),"limits":E["limits"],"client_parent":str(S/"client-base"),"client_files":P["client14"]}
p=subprocess.run([sys.executable,"-I","-B","-S",str(S/"producer.py")],input=json.dumps(q,allow_nan=False).encode(),capture_output=True,timeout=180)
need(O.exists(),"producer failed before output: "+p.stderr.decode())
(O/"producer.stdout").write_bytes(p.stdout);(O/"producer.stderr").write_bytes(p.stderr)
need(p.returncode==0 and not p.stderr,"source producer: "+p.stderr.decode())
proof=json.loads(bind(O/"SOURCE_PROOF.json"));need(proof["after"]==E["source60"]and proof["external_calls_after"]==E["external_calls"]and proof["complete60_inverse"],"exact qualified source")
need(pin(bind(O/"SOURCE_PROOF.json"))==E["source_proof"]and proof["functions"]==E["functions"]and proof["new_helpers"]==E["new_helpers"]and proof["all_original_exports_unchanged"]and proof["only_new_helper_exports"],"exact whole expansion proof and helper population")
need(members(O/"candidate")==sorted(E["source60"]),"complete60 candidate")
for name,want in E["source60"].items():bind(O/"candidate"/name,want)
need(members(O/"client14")==sorted(E["client14"]),"all14 public modules")
for name,want in E["client14"].items():bind(O/"client14"/name,want)
for path,v in watch.items():need(read(path)[1]==v,"all source bytes and9fields stable")
(O/"PUBLIC_INPUTS.json").write_bytes(enc(watch));print(json.dumps({"status":"PASS_NATIVE_LOCAL_GETW_EXPANDED_FULL60_AND_PUBLIC14","functions":4041,"units":42,"external_calls":E["external_calls"],"native_executed":False}),flush=True)
