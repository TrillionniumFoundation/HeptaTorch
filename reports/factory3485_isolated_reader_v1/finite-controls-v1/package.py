import base64,hashlib,json,pathlib,stat
ROOT=pathlib.Path("/tmp/heptatorch-factory3485-isolated-reader-c10d-v1")
def pin(b):
    return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_sha1":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
p=ROOT/"e891-archive-authority/readback.json"
b=p.read_bytes()
if len(b)==6510:
    assert b.endswith(b"\n\n") and hashlib.sha256(b[:-1]).hexdigest()=="618707bac693089a99c860bc30005e80f1b35d8b6bff3426817739172ba2060a"
    p.write_bytes(b[:-1])
assert pin(p.read_bytes())["sha256"]=="618707bac693089a99c860bc30005e80f1b35d8b6bff3426817739172ba2060a"
report=json.loads((ROOT/"controls-v1/report.json").read_bytes())
assert report["status"]=="PASS_BOUNDED_ISOLATION_AND_SYNTHETIC_CONTRACT_ONLY" and report["positive"]==7 and report["rejected"]==21
assert report["actual_ordinary_python_children"]==2 and all(report[n] is False for n in ("HIA_executed","Torch_executed","compiler_executed","full_binding_executed"))
for proc in report["original_processes"]:
    t=proc["terminal"]
    assert t["exit_code"]==0 and t["stdout_EOF"] is True and t["stderr_EOF"] is True
    for n in ("stdout","stderr"):
        q=pathlib.Path(t[n]["path"]);raw=q.read_bytes()
        assert len(raw)==t[n]["bytes"] and hashlib.sha256(raw).hexdigest()==t[n]["sha256"]
mapping={}
production=ROOT/"repository/tools/current_runtime/factory3485_isolated_reader_v1"
for p in sorted(production.iterdir()):
    assert p.is_file() and not p.is_symlink()
    mapping["tools/current_runtime/factory3485_isolated_reader_v1/"+p.name]=p
prefix="reports/factory3485_isolated_reader_v1/finite-controls-v1/"
mapping[prefix+"README.md"]=ROOT/"README.md"
mapping[prefix+"controls.py"]=ROOT/"controls.py"
mapping[prefix+"execution-original.json"]=ROOT/"controls-execution-original.json"
for p in sorted((ROOT/"controls-v1").rglob("*")):
    if p.is_file():mapping[prefix+"originals/"+str(p.relative_to(ROOT/"controls-v1"))]=p
rows=[]
for path,p in mapping.items():
    before=p.stat();b=p.read_bytes();after=p.stat()
    fields=("st_dev","st_ino","st_mode","st_size","st_nlink","st_mtime_ns","st_ctime_ns")
    assert tuple(getattr(before,k) for k in fields)==tuple(getattr(after,k) for k in fields)
    assert stat.S_ISREG(before.st_mode) and before.st_nlink==1
    rows.append({"path":path,"source":str(p),"mode":"100644","file_mode":stat.S_IMODE(before.st_mode),**pin(b),"content_base64":base64.b64encode(b).decode()})
out=ROOT/"isolated-publication.json"
out.write_text(json.dumps(rows,sort_keys=True)+"\n")
summary={"status":"PASS_COMPLETE_FINITE_CONTROL_INPUTS_AND_OUTPUTS_READ_ONLY","publication_files":len(rows),"publication_bytes":sum(r["bytes"] for r in rows),"positive":7,"rejected":21,"actual_ordinary_python_children":2,"full_binding_executed":False,"HIA_executed":False,"Torch_executed":False,"files":[{k:v for k,v in r.items() if k!="content_base64"} for r in rows]}
q=ROOT/"whole-readback.json";q.write_text(json.dumps(summary,sort_keys=True,indent=2)+"\n")
print(json.dumps({k:v for k,v in summary.items() if k!="files"}))

