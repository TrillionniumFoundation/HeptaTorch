import hashlib,json,stat,struct,sys,traceback
from pathlib import Path
req=json.load(sys.stdin);O=Path(req["output"]);O.mkdir(exist_ok=False);B=Path(req["bindings"]);N=Path(req["native"])
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def save(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.open("xb").write(enc(x))
def ident(p):
 s=p.lstat();q=[s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink];assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
 b=p.read_bytes();t=p.lstat();assert q==[t.st_dev,t.st_ino,t.st_mode,t.st_size,t.st_mtime_ns,t.st_ctime_ns,t.st_nlink]
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),physical=q)
inputs={str(N):ident(N)};assert inputs[str(N)]["sha256"]==req["image_sha256"]
for p in sorted((B/"heptatorch").glob("*.py")):inputs[str(p)]=ident(p)
assert len(inputs)==11
inputs[str(Path(__file__).resolve())]=ident(Path(__file__).resolve());save(O/"inputs-before.json",inputs)
fixtures=[{"id":"temporary-right","temporary_left":False},{"id":"temporary-left","temporary_left":True}]
save(O/"frozen-reference-cases.json",dict(real=[1.,2.],temporary=[3.,4.],expected_words=struct.pack("<4d",4.,4.,5.,4.).hex(),operation=257,commands=[97,2,41],cases=fixtures))
sys.path.insert(0,str(B));import heptatorch as ht
from heptatorch._native import reference
from heptatorch._tensor import _literal
rows=[]
for case in fixtures:
 D=O/"cases"/case["id"];D.mkdir(parents=True);owned=[];row={"id":case["id"],"passed":False}
 s=ht.TensorSession(N,expected_sha256=req["image_sha256"],trace_directory=D/"trace")
 try:
  x=s.tensor([1.,2.],dtype=ht.float64);owned.append(x);before=x.to_bytes()
  lit=_literal(struct.pack("<2d",3.,4.),(),ht.complex128,False,command_count=3)
  left,right=(reference(1),s._handle(x))if case["temporary_left"]else(s._handle(x),reference(1))
  actual=s.native.request([lit,(2,257,left,right),(41,reference(1))])
  assert len(actual)==3 and actual[0].value and actual[2].value==1
  z=s._wrap(actual[1]);owned.append(z);raw=z.to_bytes();m=z.metadata()
  assert raw==struct.pack("<4d",4.,4.,5.,4.)and m.dtype is ht.complex128 and m.shape==(2,)
  assert x.to_bytes()==before and s.audit()
  row.update(passed=True,words=raw.hex(),temp_handle=actual[0].value,output_handle=actual[1].value,release_value=actual[2].value)
 except BaseException:row["error"]=traceback.format_exc()
 finally:
  for t in reversed(owned):
   if not t._released:
    try:t.release()
    except BaseException as e:row.setdefault("cleanup_errors",[]).append(repr(e));row["passed"]=False
  try:s.close()
  except BaseException as e:row["close_error"]=repr(e);row["passed"]=False
 tr=json.loads((D/"trace/transport.json").read_bytes());assert tr["exit_code"]==0 and tr["clean_eof"]and not tr["cleanup_errors"]
 events=[json.loads(l)for l in(D/"trace/frames.jsonl").read_text().splitlines()]
 qr=(D/"trace/requests.frames.bin").read_bytes();rr=(D/"trace/responses.frames.bin").read_bytes();qi=ri=0;found=[]
 for event in events:
  nq=event["request"]["bytes"];nr=event["response"]["bytes"];q=qr[qi:qi+nq];r=rr[ri:ri+nr];qi+=nq;ri+=nr
  assert hashlib.sha256(q).hexdigest()==event["request"]["sha256"]and hashlib.sha256(r).hexdigest()==event["response"]["sha256"]
  assert q[:8]==b"HTOWNR01"and r[:8]==b"HTOWNS01"and event["status"]==0
  count=struct.unpack_from("<Q",q,24)[0];commands=[list(struct.unpack_from("<8Q",q,48+64*j))for j in range(count)]
  if any(c[0]==2 and c[1]==257 for c in commands):
   assert [c[0]for c in commands]==[97,2,41]
   assert commands[2][1]==reference(1) and commands[1][2 if case["temporary_left"]else 3]==reference(1)
   found.append(dict(request_sha256=event["request"]["sha256"],response_sha256=event["response"]["sha256"],commands=commands))
 assert qi==len(qr)and ri==len(rr)and len(found)==1
 row.update(frames=len(events),native_exit_code=0,clean_eof=True,actual_atomic_frame=found[0])
 save(D/"observation.json",row);rows.append(row)
after={p:ident(Path(p))for p in inputs};assert inputs==after
save(O/"inputs-after.json",after);save(O/"case-results.json",rows)
report=dict(status="PASS_SAME_FRAME_REFERENCES"if all(x["passed"]for x in rows)else"FAIL_SAME_FRAME_REFERENCES",passed=sum(x["passed"]for x in rows),cases=2,frames=sum(x["frames"]for x in rows),all_inputs_physically_unchanged=True,source33_qualified=False,original35_qualified=False,default_promoted=False)
save(O/"report.json",report);print(json.dumps(report),flush=True);raise SystemExit(0 if report["passed"]==2 else 1)
