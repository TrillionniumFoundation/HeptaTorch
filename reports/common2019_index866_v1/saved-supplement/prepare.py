import ast,hashlib,json,os,stat,sys
from pathlib import Path
root=Path("/home/qian-qi/heptatorch-1b03-saved-domain-supplements-v1");root.mkdir(exist_ok=False);os.umask(0o077)
raw=sys.stdin.buffer.read();(root/"prepare-inputs.json").write_bytes(raw);p=json.loads(raw)
assert set(p)=={"reader.py","offsets.py"}
pins={}
for name,text in p.items():
 body=text.encode();ast.parse(body);compile(body,str(root/name),"exec",dont_inherit=True,optimize=0)
 q=root/name;q.write_bytes(body);q.chmod(0o400)
 pins[name]={"bytes":len(body),"sha256":hashlib.sha256(body).hexdigest(),"mode":stat.S_IMODE(q.stat().st_mode)}
assert pins["offsets.py"]["sha256"]=="0a1b088241b61ae649d39bdfe27b209fe4e837eed80dd90d49c90130ba84280b"
report={"status":"PREPARED_COMPLETE_ORIGINAL_REPLAY_SAVED_OFFSET_SUPPLEMENT_NOT_RUN","files":pins,"native_executed":False,"Torch_executed":False,"original_source_modified":False,"original35_cases_added":0}
(root/"preparation.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n");(root/"prepare.py").write_text(sys.argv[1]);print(json.dumps(report,sort_keys=True))
