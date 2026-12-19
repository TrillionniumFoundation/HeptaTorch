from pathlib import Path,PurePosixPath
import ast,hashlib,json,os,sys
ROOT=Path("/tmp/HeptaTorch-storage-growth3845-complete-controls-source-H-v1")
INDEX={"bytes":2777,"sha256":"497810df8d0a759c5428cc4a8641a6df2bc955673ab2d75afc17e381e4673bd8"}
CAPTURE={"bytes":12786,"sha256":"c10297f6ccfaa18af0721d82ab2abe8afd62f4a561404afc08b8d1880d4bbff7"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def save(p,raw):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as stream:stream.write(raw)
 p.chmod(0o644);need(p.read_bytes()==raw,"whole frozen source output")
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"isolated bounded complete raw capture")
os.umask(0o022);payload=json.load(sys.stdin);need(set(payload)=={"files"},"complete one source closure")
files=payload["files"];raw=files["source-index.json"].encode();need(pin(raw)==INDEX,"full capture source index")
index=json.loads(raw);need(set(files)==set(index["files"])|{"source-index.json"}and len(files)==18,"whole18 capture source namespace")
ROOT.mkdir(parents=True,exist_ok=False)
for name,body in files.items():
 rel=PurePosixPath(name);need(not rel.is_absolute()and".."not in rel.parts and str(rel)==name,"closed raw source path")
 b=body.encode();need(pin(b)==(INDEX if name=="source-index.json"else index["files"][name]),"whole source pin")
 save(ROOT/name,b)
old=files["basis-capture.py"];current=files["capture.py"];proof=json.loads(files["whole-archive-inverse.json"])
need(pin(old.encode())=={k:proof["original"][k]for k in("bytes","sha256")}and pin(current.encode())==CAPTURE=={k:proof["current"][k]for k in("bytes","sha256")},"both complete frozen archive sources")
forward=old;reverse=current
for e in proof["edits"]:
 need(forward.count(e["before"])==e["occurrences"],"whole archive forward occurrences");forward=forward.replace(e["before"],e["after"])
for e in reversed(proof["edits"]):
 need(reverse.count(e["after"])==e["occurrences"],"whole archive inverse occurrences");reverse=reverse.replace(e["after"],e["before"])
need(forward==current and reverse==old,"entire original archive writer both directions")
ast.parse(old);code=compile(ast.parse(current),str(ROOT/"capture.py"),"exec",dont_inherit=True,optimize=0)
save(ROOT/"actual-source-proof.json",encoded(dict(status="PASS_COMPLETE_CAPTURE_SOURCE_AND_WHOLE_OLD_WRITER_INVERSE",source=CAPTURE,index=INDEX,
 whole_file_inverse_edits=len(proof["edits"]),numerical_execution=False,Torch_executed=False)))
audit=dict(process_attempts=0,Torch_import_attempts=0)
def hook(event,args):
 if event in("subprocess.Popen","os.system","os.posix_spawn","os.exec","os.spawn"):
  audit["process_attempts"]+=1;raise AssertionError("read-only original capture")
 if event=="import"and str(args[0]).split(".")[0]=="torch":
  audit["Torch_import_attempts"]+=1;raise AssertionError("no Torch in original capture")
sys.addaudithook(hook)
exec(code,dict(__name__="__main__",__file__=str(ROOT/"capture.py")))
need(audit==dict(process_attempts=0,Torch_import_attempts=0),"complete original capture audit")
print(json.dumps(dict(status="PASS_COMPLETE_CURRENT_CONTROLS_AND_FIXED21422_RAW_CAPTURE",audit=audit),sort_keys=True),flush=True)
