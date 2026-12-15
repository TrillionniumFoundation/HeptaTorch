import ast,hashlib,json,os,stat,sys
from pathlib import Path
root=Path("/home/qian-qi/heptatorch-1b03-half264-12-execution-source-v1")
payload_raw=sys.stdin.buffer.read();payload=json.loads(payload_raw)
def sha(b):return hashlib.sha256(b).hexdigest()
def function(raw,name):
 lines=raw.splitlines(keepends=True);node=next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)and n.name==name)
 return "".join(lines[node.lineno-1:node.end_lineno])
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
os.umask(0o022);root.mkdir(exist_ok=False)
(root/"producer.py").write_text(sys.argv[1]);(root/"payload.json").write_bytes(payload_raw)
raw=payload["driver"].encode();authority=payload["authority"].encode()
assert len(raw)==14599 and sha(raw)=="0fb37c2b78c78fcb662652d41e7c111f9d16d6a5e49f3608d8c9d6ae02dfa031"
assert len(authority)==2817 and sha(authority)=="8855fe606c939d754568f60d7192735671c7615f9b3d8a4fd444a9d6ed6ef573"
ast.parse(raw);up=Path("/home/qian-qi/heptatorch-1b03-bf16copy280-driver.py").read_bytes()
assert sha(up)=="19f8024a056d7e4663aaf623f4ae8e4ae79911d743835ffca5a18812e1b8eef2"
names=("sha","read","pin","dump","load","census","phase")
for name in names:assert function(raw.decode(),name)==function(up.decode(),name),name
assert 'phase(GROUP,[sys.executable' in raw.decode()and 'str(REFERENCE)],budgets[GROUP])'in raw.decode()
(root/"driver.py").write_bytes(raw);(root/"authority.json").write_bytes(authority)
for p,b in ((root/"driver.py",raw),(root/"authority.json",authority)):
 assert p.read_bytes()==b and stat.S_IMODE(p.stat().st_mode)==0o644 and p.stat().st_nlink==1
report=dict(status="PASS_HALF264_12_DRIVER_AST_AND_UNCHANGED_PROCESS_HELPERS",driver=dict(bytes=len(raw),sha256=sha(raw)),authority=dict(bytes=len(authority),sha256=sha(authority)),unchanged_helpers=list(names),native_executed=False,Torch_executed=False,original_budgets=dict(half_logical264=1200,half_transactions12=600))
(root/"preflight.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(report,sort_keys=True),flush=True)
