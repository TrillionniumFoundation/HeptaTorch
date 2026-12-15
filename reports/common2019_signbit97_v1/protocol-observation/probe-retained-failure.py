"""Observe assigned125 and unknown127/65535 with complete original rollback readers."""
import hashlib,json,stat,struct,sys,traceback
from pathlib import Path
root=Path("/home/qian-qi/heptatorch-1b03-invalid-suffix-protocol-observation-v1");root.mkdir(exist_ok=False)
repo=Path("/home/qian-qi/heptatorch-1b03-signbit97-current2019-src-v2/repository")
build=Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native")
inputs={}
def bind(p,wanted=None):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink()
 b=p.read_bytes();s=p.lstat();assert all(getattr(a,k)==getattr(s,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns"))
 pin=dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),mode=stat.S_IMODE(s.st_mode))
 assert wanted is None or pin["sha256"]==wanted
 assert str(p)not in inputs or inputs[str(p)]==pin
 inputs[str(p)]=pin;return b
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
(root/"observe.py").write_text(sys.argv[1])
bind(build/"heptatorch","babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c")
bind(repo/"tests/numeric_predicates/native.py","509884c3e827d3bd01ab11e087c832919ab3e0cacf8e08f549035c2f1e371070")
bind(repo/"tests/half_logical/native.py","9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f")
sys.path.insert(0,str(repo/"tests"))
from numeric_predicates.native import Observer,Live,Replay,load_wire
for m in list(sys.modules.values()):
 p=Path(getattr(m,"__file__","/absent"))
 if p.is_absolute()and p.is_relative_to(repo)and p.is_file():bind(p)
wire=load_wire(repo,bind)
def recipe(n):
 source=n.create(0,[2],struct.pack("<2I",0x80000000,0x3f800000))
 original=n.tensor(source)[0];statuses={};prefixes={}
 for opcode in(125,127,65534,65535):
  status,_,_,_=n.issue(wire.packet([(opcode,source)]));statuses[str(opcode)]=status
  n.check("original input survives complete rejected packet",n.tensor(source)[0],original)
 n.check("assigned125 no longer has unknown-opcode status",statuses["125"],7)
 for opcode in(127,65534,65535):n.check("actual unknown opcode rejects with4",statuses[str(opcode)],4)
 for operation,command in(("signbit",(126,source)),("index_select",(30,source,0,2,wire.Payload(struct.pack("<2Q",0,1))))):
  for suffix,expected in((125,7),(65535,4)):
   status,_,_,_=n.issue(wire.packet([command,(suffix,source)]))
   n.check("full successful prefix then assigned-or-unknown suffix status",status,expected)
   n.check("prefix allocation completely rolls back",n.tensor(source)[0],original)
   prefixes[operation+"-"+str(suffix)]=status
 n.one(41,source)
 return dict(single_commands=statuses,complete_prefix_rollbacks=prefixes,owner_rollback_predicates_unchanged=True,original127_is_retained=True,unknown65535_is_valid_successor=True)
session=None;report=dict(status="FAIL",original35_cases_added=0,numerical_Torch_oracle_executed=False)
try:
 session=Live(build/"heptatorch",wire,root/"native",bind);observer=Observer(session,wire,{})
 actual=recipe(observer);finish=session.finish();session=None
 replay=Replay(build/"heptatorch",wire,root/"native",bind);reader=Observer(replay,wire,{})
 repeated=recipe(reader);end=replay.finish()
 assert repeated==actual and end==finish and reader.checks==observer.checks
 for path,pin in list(inputs.items()):bind(Path(path),pin["sha256"])
 report.update(status="PASS_EXPLICIT_ASSIGNED125_AND_UNKNOWN65535_PROTOCOL_SUCCESSOR",
  actual=actual,physical_replay=True,native_sha256=inputs[str(build/"heptatorch")]["sha256"],
  finish=finish,assertions=observer.checks,inputs=inputs)
except BaseException as e:report.update(error=repr(e),traceback=traceback.format_exc());raise
finally:
 if session is not None:
  try:report["failed_finish"]=session.finish()
  except BaseException as e:report["finish_error"]=repr(e)
 dump(root/"report.json",report)
print(json.dumps({k:v for k,v in report.items()if k!="inputs"},sort_keys=True))
