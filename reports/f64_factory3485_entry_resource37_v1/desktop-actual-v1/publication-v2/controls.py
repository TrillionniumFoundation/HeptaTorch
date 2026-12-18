import hashlib,json,pathlib,tempfile,types,subprocess,time
P=pathlib.Path(__file__).parent
raw=(P/"publisher-v2.py").read_bytes()
assert hashlib.sha256(raw).hexdigest()=="335876f9c3e856eef7641f33713bf82b0245aaa3de74454077e61ada5920f6d4"
compile(raw,str(P/"publisher-v2.py"),"exec",dont_inherit=True,optimize=0)
m=types.ModuleType("publisher_control");m.__file__=str(P/"publisher-v2.py")
exec(compile(raw,m.__file__,"exec",dont_inherit=True,optimize=0),m.__dict__)
old_sleep=m.time.sleep
old_which=m.shutil.which
old_popen=m.subprocess.Popen
observed=[]
def case(name,body,replies,expected_count,expected_success):
 with tempfile.TemporaryDirectory(prefix="resource37-read-retry-",dir="/tmp") as d:
  m.OUT=pathlib.Path(d);calls=[]
  class Process:
   def __init__(self,cmd,stdout,stderr,cwd):
    index=len(calls);calls.append(cmd)
    code,out,err=replies[min(index,len(replies)-1)]
    stdout.write(out);stderr.write(err);self.code=code
   def wait(self,timeout=None):return self.code
   def kill(self):raise AssertionError("unexpected kill")
  m.subprocess.Popen=Process
  m.shutil.which=lambda name:"/usr/bin/gh"
  m.time.sleep=lambda n:None
  success=False
  try:
   answer=m.api(name,["rate_limit"],body)
   assert answer=={"value":1}
   success=True
  except ValueError:
   pass
  assert len(calls)==expected_count and success==expected_success,(name,calls,success)
  receipts=list(m.OUT.rglob("terminal.json"))
  assert len(receipts)==len(calls)
  for p in receipts:
   item=json.loads(p.read_bytes());assert item["stdout"]["eof"] and item["stderr"]["eof"]
  observed.append({"name":name,"attempts":len(calls),"success":success,"all_attempt_originals_preserved":True})
try:
 case("transient-get",None,[(1,b"",b"TLS handshake timeout"),(0,b'{"value":1}',b"")],2,True)
 case("transient-post",{"encoding":"base64","content":""},[(1,b"",b"TLS handshake timeout")],1,False)
 case("403-get",None,[(1,b"",b"403 TLS handshake timeout")],1,False)
 case("429-get",None,[(1,b"",b"429 TLS handshake timeout")],1,False)
 case("bounded-get",None,[(1,b"",b"TLS handshake timeout")],3,False)
 case("ordinary-get",None,[(0,b'{"value":1}',b"")],1,True)
finally:
 m.time.sleep=old_sleep;m.shutil.which=old_which;m.subprocess.Popen=old_popen
report={"status":"PASS_6_PUBLICATION_ONLY_CONTROLS","source":{"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()},"cases":observed,
 "real_Git_or_H_calls":0,"source_proof_rerun":False,"native_executed":False,"Torch_executed":False}
out=P/"controls-result.json";assert not out.exists()
out.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
print(json.dumps(report,sort_keys=True))

