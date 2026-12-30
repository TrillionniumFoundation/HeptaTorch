"""Losslessly remove only JSON whitespace from an existing complete source proof."""
import os,signal,resource,stat,sys,time,traceback
from pathlib import Path
import codecs,hashlib,json,re,zlib
MAX_DECODED=134217728
SPACE=b" \t\r\n"
MARK=re.compile(rb'["\\\\]')
class TokenPreservingCompact:
 def __init__(self,emit):
  self.emit=emit;self.quoted=False;self.escaped=False;self.removed=0
 def feed(self,raw):
  pos=0
  if self.escaped and raw:
   self.emit(raw[:1]);pos=1;self.escaped=False
  while pos<len(raw):
   if not self.quoted:
    at=raw.find(b'"',pos)
    if at<0:at=len(raw)
    block=raw[pos:at];compact=block.translate(None,SPACE);self.removed+=len(block)-len(compact)
    if compact:self.emit(compact)
    if at==len(raw):return
    self.emit(b'"');self.quoted=True;pos=at+1
   else:
    match=MARK.search(raw,pos)
    if match is None:self.emit(raw[pos:]);return
    at=match.start();self.emit(raw[pos:at+1]);pos=at+1
    if raw[at]==34:self.quoted=False
    elif pos<len(raw):self.emit(raw[pos:pos+1]);pos+=1
    else:self.escaped=True
 def finish(self):
  if self.quoted or self.escaped:raise AssertionError("unterminated complete JSON string")
def strict_json_without_tree(raw):
 counts={"objects":0,"keys":0}
 def drop(pairs):
  keys=set()
  for key,value in pairs:
   if key in keys:raise AssertionError("duplicate JSON key")
   keys.add(key)
  counts["objects"]+=1;counts["keys"]+=len(keys);return None
 def bad(token):raise AssertionError("nonfinite JSON token: "+token)
 json.loads(raw,object_pairs_hook=drop,parse_int=lambda token:token,parse_float=lambda token:token,parse_constant=bad)
 return counts
def compact_stream(packed,expected):
 stream=zlib.decompressobj();decoder=codecs.getincrementaldecoder("utf-8")("strict")
 original_hash=hashlib.sha256();original_bytes=0;compact=bytearray()
 def emit(raw):
  if len(compact)+len(raw)>MAX_DECODED:raise AssertionError("original128MiB compact JSON bound")
  compact.extend(raw)
 transducer=TokenPreservingCompact(emit)
 def consume(raw):
  nonlocal original_bytes
  original_bytes+=len(raw)
  if original_bytes>expected["bytes"]:raise AssertionError("exact original full decoded bound")
  original_hash.update(raw);decoder.decode(raw,final=False);transducer.feed(raw)
 for offset in range(0,len(packed),65536):
  pending=packed[offset:offset+65536]
  while True:
   raw=stream.decompress(pending,65536);pending=stream.unconsumed_tail
   if raw:consume(raw)
   if stream.unused_data:raise AssertionError("trailing or concatenated compressed stream")
   if not pending and not raw:break
   if not pending and stream.eof:break
 tail=stream.flush()
 if tail:consume(tail)
 if not stream.eof or stream.unused_data or stream.unconsumed_tail:raise AssertionError("complete original zlib EOF")
 decoder.decode(b"",final=True);transducer.finish()
 if {"bytes":original_bytes,"sha256":original_hash.hexdigest()}!=expected:raise AssertionError("whole original176MiB decoded pin")
 if original_bytes-len(compact)!=transducer.removed:raise AssertionError("only removed external JSON whitespace")
 counts=strict_json_without_tree(compact)
 return bytes(compact),dict(original_decoded=expected,compact_decoded={"bytes":len(compact),"sha256":hashlib.sha256(compact).hexdigest()},removed_json_whitespace_bytes=transducer.removed,strict_json=counts,whole_original_UTF8_checked=True,all_nonwhitespace_token_and_string_bytes_retained=True,numeric_lexemes_not_converted=True,original_consumer_MAX_DECODED=MAX_DECODED)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(rows):
 d={}
 for k,v in rows:
  assert k not in d;d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
WATCH={}
def read(e):
 p=Path(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 c=p.lstat();assert all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)=={k:e[k]for k in("bytes","sha256")};WATCH[str(p)]=dict(e);return b
def put(p,x):
 b=x if isinstance(x,bytes)else enc(x)
 assert not any(x.is_symlink()for x in(p,*p.parents));p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def relative(n):
 p=Path(n);assert str(p)==n and not p.is_absolute()and ".."not in p.parts;return p
def compact_controls():
 fixtures=[{"integer":2**100+7,"u64":2**64-1,"zero":-0.0},
  {"str":"a \" b \\ c\t\n \u4e2d","nested":[True,None,False,{},[]]},
  {"long":("x"*65530)+"\\"+'"'+"\u4e2d"+("y"*50)},
  {"keys with spaces":{"typed":{"type":"tuple","items":[{"type":"bytes","hex":"00ff"}]}}}]
 positives=[]
 for number,value in enumerate(fixtures):
  original=(json.dumps(value,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
  expected=json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
  for width in(1,2,7,64,65536):
   parts=[];c=TokenPreservingCompact(parts.append)
   for at in range(0,len(original),width):c.feed(original[at:at+width])
   c.finish();assert b"".join(parts)==expected and c.removed==len(original)-len(expected)
  actual,proof=compact_stream(zlib.compress(original,9),pin(original));assert actual==expected
  assert json.loads(actual)==json.loads(original)
  positives.append(dict(number=number,original=pin(original),compact=pin(actual),chunk_widths=[1,2,7,64,65536],whole_zlib=True))
 invalid_raw=[b'{"x":1,"x":2}',b'{"x":"bad}',b'{"x":"bad\nraw"}',b'{"x":1,}',b'{"x":NaN}',b'{"x":"\xff"}',b'{"x":01}',b'{"x":"bad\\']
 invalid=[(zlib.compress(raw,9),pin(raw))for raw in invalid_raw]
 valid=b'{"x":1}';z=zlib.compress(valid,9)
 corrupt=bytearray(z);corrupt[-1]^=1
 invalid.extend([(z+b"x",pin(valid)),(z[:-1],pin(valid)),(bytes(corrupt),pin(valid)),(z,{"bytes":len(valid),"sha256":"0"*64})])
 negatives=[]
 for number,(packed,expected)in enumerate(invalid):
  try:compact_stream(packed,expected)
  except(AssertionError,ValueError,UnicodeError,zlib.error)as error:negatives.append(dict(number=number,rejected=True,type=type(error).__name__))
  else:raise AssertionError("invalid JSON or zlib accepted")
 assert len(positives)==4 and len(negatives)==12
 return dict(positive=positives,negative=negatives,chunked_cases=20,number_lexemes_preserved=True)
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
resource.setrlimit(resource.RLIMIT_CPU,(15,15))
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
signal.alarm(30)
request_raw=sys.stdin.buffer.read();q=parse(request_raw)
assert q["schema"]=="r54.c8fd.source-relation-whitespace-compaction-request.v1"and q["ready"]is True
assert q["resource"]==dict(cpu_seconds=15,wall_alarm_seconds=30,outer_timeout_seconds=35,memory_max_bytes=536870912)
assert q["source_relation"]["decoded"]==dict(bytes=176246585,sha256="9ca1d3ab3df76e3ed5f005c7d2d5d4f43787c526ce8974d0743e214502a0beec")
O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
put(O/"REQUEST.raw.json",request_raw);put(O/"CONTROLLER.py",read(q["controller"]))
started=time.monotonic();cpu=time.process_time();error=None;result={}
try:
 controls=compact_controls()
 cold=parse(read(q["cold_report"]))
 assert cold["status"]=="PASS_FRESH_ORIGINAL65_DIAGNOSTIC_BUILD"and cold["error"]is None
 assert cold["original65_child_argv_cwd_env_runtime_observed"]is True and cold["complete_source_relation"]==q["source_relation"]
 packed=read(q["source_relation"]["compressed"])
 compact,relation=compact_stream(packed,q["source_relation"]["decoded"])
 assert len(compact)<=MAX_DECODED
 compressed=zlib.compress(compact,9)
 decoded=zlib.decompressobj();check=decoded.decompress(compressed,MAX_DECODED+1)
 assert decoded.eof and not decoded.unused_data and not decoded.unconsumed_tail and check==compact
 artifact=dict(compressed=put(O/"COMPLETE110_SOURCE_RELATION.compact.json.zlib",compressed),decoded=pin(compact))
 result.update(original_source_relation=q["source_relation"],compact_source_relation=artifact,complete_relation=relation,controls=controls,all_original_176246585_bytes_processed=True,original128MiB_consumer_limit_unchanged=True,only_whitespace_removed=True,source_fields_removed=False,source_fields_reordered=False,source_values_or_types_normalized=False,original_artifact_retained=True)
 del packed,compact,compressed,check
except BaseException as exc:error=dict(type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc())
try:
 for row in list(WATCH.values()):read(row)
except BaseException as exc:error=dict(type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc())
report=dict(schema="r54.c8fd.source-relation-whitespace-compaction.v1",status="PASS_COMPLETE_JSON_WHITESPACE_COMPACTION_ONLY"if error is None else"FAIL_COMPLETE_JSON_WHITESPACE_COMPACTION",**result,error=error,watched_inputs=WATCH,elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,original_controller=q["controller"],resource=q["resource"],original_cold_report=q["cold_report"],native_execution=False,SOURCE_admission=None,machine_qualification=None)
row=put(O/"REPORT.json",report)
print(json.dumps(dict(status=report["status"],report=row,compact_source_relation=result.get("compact_source_relation"),error=error),sort_keys=True),flush=True)
raise SystemExit(0 if error is None else 1)
