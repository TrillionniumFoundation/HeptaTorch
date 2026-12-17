"""Replay every original request/response and complete Owner; no native child."""
import gzip,json,struct
from pathlib import Path
import common
need=common.need
pin=common.pin
read=common.read

class RecordedSession:
 def __init__(self,binary,*,directory,source_root,output_root):
  self.executable=Path(binary).resolve();self.binary_sha256=common.identity(self.executable)["sha256"]
  relative=Path(directory).resolve().relative_to(Path(output_root).resolve())
  need(relative.name=="raw" and len(relative.parts)==2 and relative.parts[0].isdigit(),"one original whole case path")
  self.directory=Path(source_root)/relative
  self.case=self.directory.parent
  self.rows=json.loads(read(self.case/"frames.json"))
  self.transport=json.loads(read(self.directory/"transport.json"))
  self.requests=read(self.directory/"requests.frames.bin")
  self.responses=read(self.directory/"responses.frames.bin")
  t=self.transport;self.pid=t["pid"];self.exit_code=None;self.at=0;self.phase=0;self.req_at=self.res_at=0;self.finished=False
  need(type(self.pid) is int and self.pid>0 and t["exit_code"]==0 and t["responses_before_stdin_eof"] is True
       and t["executable_sha256"]==self.binary_sha256 and t["frames"]==len(self.rows)==len(t["rows"]),"whole original native transport")
  need(set(t)=={"pid","frames","executable_sha256","rows","exit_code","responses_before_stdin_eof"},"complete transport field census")
  for i,(frame,wire) in enumerate(zip(self.rows,t["rows"]),1):
   need(frame["frame"]==wire["frame"]==i and wire["pid"]==self.pid and wire["stdin_open"] is True and 32<=wire["response_bytes"]<=1<<20,"all original ordered actual PID frames")
  self.archives={}
  for frame in self.rows:
   for endpoint in ("before","after"):
    row=frame[endpoint];p=Path(row["archive"]["path"])
    need(p==self.case/"owners"/(row["raw"]["sha256"]+".gz"),"original absolute complete Owner archive")
    old=self.archives.setdefault(str(p),row["archive"])
    need(old==row["archive"],"one complete archive identity per digest")
  actual={str(p) for p in (self.case/"owners").iterdir()}
  need(actual==set(self.archives),"all and only original Owner CAS members")
  for name,w in self.archives.items():need(pin(read(name))=={k:w[k] for k in ("bytes","sha256")},"whole compressed CAS bytes")
 def owner(self):
  need(not self.finished and self.at<len(self.rows) and self.phase in (0,2),"exact owner-before/exchange/owner-after order")
  row=self.rows[self.at]["before" if self.phase==0 else "after"]
  raw=gzip.decompress(read(row["archive"]["path"]))
  need(pin(raw)==row["raw"] and len(raw)==row["length"]<=64*(1<<20) and row["live"]==1 and (row["pointer"]==0)==(len(raw)==0),"complete original Owner bytes and mapping")
  value=dict(pointer=row["pointer"],length=row["length"],bytes=raw,live=row["live"])
  if self.phase==0:self.phase=1
  else:self.phase=0;self.at+=1
  return value
 def exchange(self,body):
  need(not self.finished and self.at<len(self.rows) and self.phase==1,"one generated packet per original frame")
  need(self.req_at+16<=len(self.requests),"complete request header")
  magic,n=struct.unpack_from("<8sQ",self.requests,self.req_at);start=self.req_at+16;end=start+n
  need(magic==b"HTOWNR01" and 32<=n<=1<<20 and end<=len(self.requests),"whole original framed request")
  request=self.requests[start:end]
  need(request==body and pin(body)==self.rows[self.at]["request"],"all generated original command and payload bytes")
  need(self.res_at+16<=len(self.responses),"complete response header")
  magic,n=struct.unpack_from("<8sQ",self.responses,self.res_at);start=self.res_at+16;end=start+n
  need(magic==b"HTOWNS01" and 32<=n<=1<<20 and end<=len(self.responses),"whole original framed response")
  response=self.responses[start:end]
  need(pin(response)==self.rows[self.at]["response"] and n==self.transport["rows"][self.at]["response_bytes"],"every complete response and transport length")
  self.req_at+=16+len(body);self.res_at=end;self.phase=2
  return response
 def finish(self,expected=0,release_probe=True):
  need(not self.finished and expected==0 and release_probe is True and self.at==len(self.rows) and self.phase==0,"all original Owner endpoints consumed")
  need(self.req_at==len(self.requests) and self.res_at==len(self.responses),"exact full raw request and response EOF")
  self.exit_code=self.transport["exit_code"];self.finished=True
  need(common.identity(self.executable)["sha256"]==self.binary_sha256,"captured ELF unchanged during pure replay")

def install(modules,source_root,output_root):
 wire=modules[0];sessions=[]
 def session(binary,*,directory):
  value=RecordedSession(binary,directory=directory,source_root=source_root,output_root=output_root);sessions.append(value);return value
 wire.Session=session
 return sessions

def compare_frames(original_root,replay_root,case_count):
 total=0;endpoints=0
 for i in range(case_count):
  left=json.loads(read(Path(original_root)/str(i)/"frames.json"))
  right=json.loads(read(Path(replay_root)/str(i)/"frames.json"))
  need(len(left)==len(right),"every original frame replayed")
  for actual,wanted in zip(right,left):
   for endpoint in ("before","after"):
    old=Path(wanted[endpoint]["archive"]["path"]);new=Path(actual[endpoint]["archive"]["path"])
    need(new==Path(replay_root)/str(i)/"owners"/old.name,"exact explicit archive output relocation")
    need(pin(read(new))=={k:actual[endpoint]["archive"][k] for k in ("bytes","sha256")},"entire replayed compressed Owner")
    actual[endpoint]["archive"]["path"]=str(old)
    endpoints+=1
   need(actual==wanted,"all original frame labels/status/bytes/Owner metadata without projection")
  total+=len(left)
 return dict(frames=total,complete_Owner_endpoints=endpoints,only_output_archive_paths_relocated=True)

def negative_controls(original_root,binary,output_root):
 """Corrupt only private copies of real captured bytes; original files stay whole."""
 def fresh():
  return RecordedSession(binary,directory=Path(output_root)/"0/raw",source_root=original_root,output_root=output_root)
 def body(s):
  magic,n=struct.unpack_from("<8sQ",s.requests,0)
  need(magic==b"HTOWNR01","real first request")
  return s.requests[16:16+n]
 def rejected(name,action):
  try:action()
  except (ValueError,AssertionError) as exc:return dict(name=name,rejected=True,error_type=type(exc).__name__,message=str(exc))
  raise ValueError("corruption admitted: "+name)
 rows=[]
 s=fresh();s.owner();b=body(s);changed=b[:-1]+bytes([b[-1]^1]);need(changed!=b,"actual request mutation")
 rows.append(rejected("one actual request payload byte",lambda:s.exchange(changed)))
 s=fresh();old=s.rows[0]["before"]["raw"]["sha256"];s.rows[0]["before"]["raw"]["sha256"]=("0" if old[0]!="0" else "1")+old[1:]
 rows.append(rejected("one complete Owner digest byte",s.owner))
 s=fresh();s.owner();old=s.rows[0]["response"]["sha256"];s.rows[0]["response"]["sha256"]=("0" if old[0]!="0" else "1")+old[1:]
 rows.append(rejected("one complete response digest byte",lambda:s.exchange(body(s))))
 s=fresh()
 for _ in s.rows:
  s.owner();start=s.req_at;magic,n=struct.unpack_from("<8sQ",s.requests,start)
  need(magic==b"HTOWNR01","entire real framed request")
  s.exchange(s.requests[start+16:start+16+n]);s.owner()
 s.requests+=b"\0"
 rows.append(rejected("one trailing original request byte",s.finish))
 return dict(status="PASS_ALL_FOUR_ACTUAL_RAW_CORRUPTIONS_REJECTED",controls=rows,original_files_modified=False,native_or_Torch_executed=False)
