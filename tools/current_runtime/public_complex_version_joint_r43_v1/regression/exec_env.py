"""Restore only the original phase's two explicit environment bindings, then exec its unchanged argv."""
import argparse,hashlib,json,os,sys
from pathlib import Path
p=argparse.ArgumentParser(allow_abbrev=False)
p.add_argument("--request",type=Path,required=True);p.add_argument("--request-sha256",required=True);p.add_argument("--receipt",type=Path,required=True);a=p.parse_args()
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
assert a.request.is_absolute() and a.receipt.is_absolute() and not a.receipt.exists()
raw=a.request.read_bytes();assert hashlib.sha256(raw).hexdigest()==a.request_sha256
request=json.loads(raw);explicit=request["explicit_environment"]
assert set(explicit)=={"HEPTATORCH_GRAD_TEST_BINARY","HEPTATORCH_GRAD_TEST_SHA256"}
assert all(type(k)is str and type(v)is str and "\x00"not in k+v for k,v in explicit.items())
argv=request["argv"];assert type(argv)is list and argv and all(type(x)is str and "\x00"not in x for x in argv)
assert Path(argv[0]).is_absolute() and argv[1:4]==["-I","-S","-B"]
assert Path(request["cwd"]).is_absolute()
environment=os.environ.copy();environment.update(explicit);os.chdir(request["cwd"])
receipt={"request":{"bytes":len(raw),"sha256":a.request_sha256},"argv":argv,"cwd":str(Path.cwd()),"explicit_environment":{k:environment[k]for k in explicit},"original_argv_unchanged":True,"same_owned_pid_exec":True}
data=(json.dumps(receipt,sort_keys=True,indent=2)+"\n").encode()
with a.receipt.open("xb")as f:f.write(data);f.flush();os.fsync(f.fileno())
assert a.receipt.read_bytes()==data
os.execve(argv[0],argv,environment)
