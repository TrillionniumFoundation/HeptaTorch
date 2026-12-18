import hashlib,json,os,stat,sys,traceback,urllib.request
from pathlib import Path
ROOT=Path("/tmp/heptatorch-e891-source-mode-controls-ai395-c10d-v1")
REF="cb56622c2fca278e0c48aaf8364703fffe07f8f6"
PREFIX="https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/"+REF+"/reports/portable_training3478_int64_source_v1/creation-umask-v1/inputs/"
MANIFEST_SHA="037610f74c28a75f9b551e5ab255451b96d51985da0a5957a01a956d7553bc13"
def need(value,message):
 if not value:raise AssertionError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def save(path,raw):
 need(not path.exists() and not path.is_symlink(),"fresh source-control file")
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as stream:stream.write(raw)
 path.chmod(0o644)
 need(path.read_bytes()==raw and stat.S_IMODE(path.stat().st_mode)==0o644 and path.stat().st_nlink==1,"complete fresh input readback")
def fetch(relative):
 need(not relative.startswith("/") and ".." not in relative.split("/"),"relative fixed input")
 url=PREFIX+relative
 with urllib.request.urlopen(url,timeout=20) as response:
  need(response.geturl()==url and response.status==200,"exact immutable source origin")
  raw=response.read(1048577)
 need(len(raw)<=1048576,"small complete source input")
 return raw
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated source controls")
need(ROOT.parent.resolve(strict=True)==ROOT.parent and not ROOT.exists() and not ROOT.is_symlink(),"fresh independent control root")
ROOT.mkdir()
save(ROOT/"executed.py",sys.orig_argv[sys.orig_argv.index("-c")+1].encode())
try:
 raw=fetch("inputs-manifest.json")
 need(pin(raw)=={"bytes":2655,"sha256":MANIFEST_SHA},"complete fixed11 control manifest")
 manifest=json.loads(raw)
 inputs=ROOT/"inputs";inputs.mkdir()
 save(inputs/"inputs-manifest.json",raw)
 rows=[]
 for relative,expected in manifest["files"].items():
  data=fetch(relative)
  need(pin(data)=={"bytes":expected["bytes"],"sha256":expected["sha256"]},"whole fixed source input")
  need(hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()==expected["git_blob"],"complete immutable Git object")
  save(inputs/relative,data)
  rows.append({"path":relative,**pin(data),"git_blob":expected["git_blob"],"mode":0o644})
 save(ROOT/"deployment.json",(json.dumps({"schema":"heptatorch.e891.creation-umask.finite-control-deployment.v1","ref":REF,"files":rows,"file_count":len(rows),"manifest":pin(raw),"python_path":sys.executable,"python_version":sys.version,"python":pin(Path(sys.executable).resolve().read_bytes()),"compiler_executed":False,"native_executed":False,"complete_source_chain_executed":False},sort_keys=True,indent=2)+"\n").encode())
 control=inputs/"controls.py"
 sys.argv=[str(control),"--inputs-manifest",str(inputs/"inputs-manifest.json"),"--expected-manifest-sha256",MANIFEST_SHA,"--output",str(ROOT/"controls-v1")]
 exec(compile(control.read_bytes(),str(control),"exec",dont_inherit=True,optimize=0),{"__name__":"__main__","__file__":str(control)})
except BaseException:
 save(ROOT/"failure.json",(json.dumps({"status":"FAIL_FINITE_MODE_CONTROLS","traceback":traceback.format_exc()},sort_keys=True,indent=2)+"\n").encode())
 raise
