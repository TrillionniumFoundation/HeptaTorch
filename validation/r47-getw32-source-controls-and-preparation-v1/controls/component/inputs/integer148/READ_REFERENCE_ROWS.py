import base64,hashlib,json,os,pathlib,resource,signal,stat,sys,time,zlib
P=pathlib.Path
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
resource.setrlimit(resource.RLIMIT_CPU,(60,60))
signal.alarm(60)
cfg=json.loads(sys.argv[1]);started=time.monotonic()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(e):
 p=P(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode);b=f.read();z=os.fstat(f.fileno())
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)=={k:e[k]for k in("bytes","sha256")}
 return b
def enc(o):return(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
out=P(cfg["output"]);assert not out.exists();out.mkdir()
def put(name,b):
 if not isinstance(b,bytes):b=enc(b)
 p=out/name
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
def guard(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("record extraction only")
sys.addaudithook(guard)
put("READ_REFERENCE_ROWS.py",cfg["source_code"].encode());put("INPUTS.json",cfg)
wanted=set(cfg["case_ids"]);assert len(wanted)==148
D=json.JSONDecoder()
def skip(s,i):
 while i<len(s)and s[i]in" \t\r\n":i+=1
 return i
def select_array(s,i,idfield):
 i=skip(s,i);assert s[i]=="[";i+=1;found={};seen=[]
 while True:
  i=skip(s,i)
  if s[i]=="]":return found,seen,i+1
  start=i;v,i=D.raw_decode(s,i);identity=v["case"]["id"]if idfield=="case.id"else v[idfield]
  seen.append(identity)
  if identity in wanted:
   assert identity not in found
   raw=s[start:i].encode();found[identity]=dict(whole_utf8=raw.decode(),**pin(raw))
  i=skip(s,i)
  if s[i]==",":i+=1
  else:assert s[i]=="]"
def select(e,kind):
 raw=read(e);s=raw.decode("utf-8");i=skip(s,0)
 if kind=="plan":
  assert s[i]=="{";i+=1;keys=[];selected=None
  while True:
   i=skip(s,i)
   if s[i]=="}":i+=1;break
   k,i=D.raw_decode(s,i);assert isinstance(k,str)and k not in keys;keys.append(k);i=skip(s,i);assert s[i]==":";i+=1;i=skip(s,i)
   if k=="cases":selected,seen,i=select_array(s,i,"id")
   else:unused,i=D.raw_decode(s,i)
   i=skip(s,i)
   if s[i]==",":i+=1
   else:assert s[i]=="}"
  assert selected is not None and seen==list(range(3043))
 else:
  selected,seen,i=select_array(s,i,"case.id"if kind=="differences"else"case_id")
  if kind=="differences":assert len(seen)==2499 and len(set(seen))==2499
  else:assert seen==list(range(3043))
 assert skip(s,i)==len(s)and set(selected)==wanted
 return selected
selected={}
for role in("plan","reference","observed","differences"):selected[role]=select(cfg["inputs"][role],role)
rows=[]
for i in sorted(wanted):
 row=dict(case_id=i,**{role:selected[role][i]for role in selected})
 case=json.loads(row["plan"]["whole_utf8"]);expected=json.loads(row["reference"]["whole_utf8"]);actual=json.loads(row["observed"]["whole_utf8"]);difference=json.loads(row["differences"]["whole_utf8"])
 assert difference["case"]==case and difference["expected"]==expected and difference["actual"]==actual
 rows.append(row)
record=dict(schema="r47.original3043.selected-whole-records.v1",source_inputs=cfg["inputs"],selected_ids=sorted(wanted),rows=rows,selection_only=True,original_record_value_utf8_preserved=True,reference_executed=False,native_executed=False)
raw=enc(record);r=put("SELECTED_ORIGINAL_RECORDS.json",raw)
packed=zlib.compress(raw,9);assert zlib.decompress(packed)==raw
z=put("SELECTED_ORIGINAL_RECORDS.json.zlib.b64",base64.b64encode(packed)+b"\n")
report=dict(schema="r47.original3043.selected-records.actual.v1",status="PASS_COMPLETE_ORIGINAL_INPUTS_AND148_EXACT_RECORD_VALUES",source_inputs=cfg["inputs"],case_ids=sorted(wanted),records=r,compressed=pin(packed),transport=z,elapsed_seconds=time.monotonic()-started,pid=os.getpid(),native_executed=False,Torch_executed=False,original_files_modified=False,memory_limit_kind="POSIX_RLIMIT_AS",memory_limit_bytes=2147483648,timeout_seconds=60)
rp=put("REPORT.json",report)
print(json.dumps(dict(status=report["status"],report=rp,records=r,transport=z,elapsed_seconds=report["elapsed_seconds"]),sort_keys=True),flush=True)
