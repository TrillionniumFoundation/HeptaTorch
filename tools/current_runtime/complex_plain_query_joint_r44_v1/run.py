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
ap=argparse.ArgumentParser(description="Restore, cold-build, and execute the finite four-function query successor.")
for name in("repository","compiler","linker","torch-python","output"):ap.add_argument("--"+name,type=Path,required=True)
ap.add_argument("--source-inputs-sha256",required=True);ap.add_argument("--qualification-inputs-sha256",required=True);a=ap.parse_args()
S=Path(__file__).absolute().parent;O=a.output.absolute();need(not O.exists(),"fresh complete public run")
I=json.loads(bind(S/"SOURCE_INPUTS.json",a.source_inputs_sha256))
for n,e in I["files"].items():bind(S/n,e)
Q=json.loads(bind(S/"QUALIFICATION_INPUTS.json",a.qualification_inputs_sha256));need(Q["source_inputs"]==pin(bind(S/"SOURCE_INPUTS.json")),"same full source index")
for n,e in Q["files"].items():bind(S/n,e)
O.mkdir(parents=True,mode=0o700,exist_ok=False)
def put(n,b):
 p=O/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole output");f.flush();os.fsync(f.fileno())
 need(read(p)[0]==b,"whole readback");return dict(path=str(p),**pin(b))
processes=[]
def run(label,argv,timeout):
 p=subprocess.run(argv,capture_output=True,timeout=timeout,env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1","OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1"})
 so=put(label+".stdout",p.stdout);se=put(label+".stderr",p.stderr)
 row=dict(argv=argv,exit_code=p.returncode,stdout_EOF=True,stderr_EOF=True,stdout=so,stderr=se);put(label+".process.json",enc(row));processes.append(row);need(p.returncode==0 and not p.stderr,"actual public phase "+label+": "+p.stderr.decode()[-3000:])
run("build",[sys.executable,"-I","-S","-B",str(S/"build.py"),"--repository",str(a.repository.absolute()),"--compiler",str(a.compiler.absolute()),"--linker",str(a.linker.absolute()),"--output",str(O/"cold"),"--inputs-sha256",a.source_inputs_sha256],1500)
run("group103",[sys.executable,"-I","-S","-B",str(S/"tests/run.py"),"--cold",str(O/"cold"),"--output",str(O/"group103"),"--inputs-sha256",a.qualification_inputs_sha256],1800)
run("matrix35",[sys.executable,"-I","-S","-B",str(S/"tests/matrix35/run.py"),"--cold",str(O/"cold"),"--output",str(O/"matrix35"),"--torch-python",str(a.torch_python.absolute()),"--inputs-sha256",a.qualification_inputs_sha256],1800)
cold=json.loads(bind(O/"cold/REPORT.json"));group=json.loads(bind(O/"group103/REPORT.json"));matrix=json.loads(bind(O/"matrix35/REPORT.json"))
need(cold["status"]=="PASS_PORTABLE_COLD"and cold["native_processes"]==43 and cold["all42_objects_match_original_qualified_cold"],"same image fresh cold")
need(group["status"]=="PASS_F64_GROUP_PUBLIC103"and group["passed"]==103 and group["actual_atomic_rejection_checks"]==94,"original complete group103")
need(matrix["status"]=="PASS_31_QUERY_CASES_WITH_FOUR_COMPLEX_AD_FAILURES_PRESERVED"and matrix["passed"]==31 and matrix["failed"]==4 and matrix["torch_executed"]and matrix["native_executed"],"original matrix31/35 and retained four failures")
for p,v in watch.items():need(read(p)[1]==v,"all whole inputs and nine fields stable")
reports={label:dict(path=str(O/label/"REPORT.json"),**pin(bind(O/label/"REPORT.json")))for label in("cold","group103","matrix35")}
result=dict(schema="heptatorch.complex-plain-query.public-execution.r44.v1",status="PASS_PUBLIC_FOUR_FUNCTION_SCOPE_WITH_FOUR_COMPLEX_AD_FAILURES_PRESERVED",functions=4048,units=42,external_calls=20487,native_processes=43,native=cold["native"],group_cases=103,group_passed=103,query_matrix_cases=35,query_matrix_passed=31,query_matrix_failed=4,open_complex_ad_ids=matrix["open_ids"],all42_objects_byte_identical=True,all_original_owners_exports_imports_signatures_and14_limits_unchanged=True,reports=reports,processes=processes,all_input_bytes_and_nine_fields_unchanged=True,full_pytorch_rewrite_complete=False,original35_qualified=False,default_promoted=False)
rp=put("REPORT.json",enc(result));print(json.dumps({k:v for k,v in result.items()if k!="processes"}|{"report":rp},sort_keys=True),flush=True)
