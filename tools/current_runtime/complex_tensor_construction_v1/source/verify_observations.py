"""Read complete frozen records and wire frames; execute no native or Torch."""
import argparse,hashlib,json,math,stat,struct,sys,time,types
from pathlib import Path
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def phy(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink()
 return[s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
class Reader:
 def __init__(self):self.inputs={}
 def read(self,p):
  p=Path(p);before=phy(p);b=p.read_bytes();assert phy(p)==before
  row=dict(**pin(b),physical=before);assert str(p)not in self.inputs or self.inputs[str(p)]==row;self.inputs[str(p)]=row;return b
 def js(self,p):return json.loads(self.read(p))
 def finish(self):
  for f,r in self.inputs.items():
   p=Path(f);assert phy(p)==r["physical"]and pin(p.read_bytes())=={k:r[k]for k in("bytes","sha256")}
def obskey(r):return json.dumps({k:r[k]for k in("shape","strides","numel","dtype","requires_grad","is_leaf","storage_offset","storage_bytes","storage_id","version","words")},sort_keys=True)
def check_frames(rd,folder,spec,case,image,parser):
 t=rd.js(folder/"transport.json");assert t["exit_code"]==0 and t["clean_eof"]and t["process_stopped"]and not t["cleanup_errors"]and t["error"]is None and not t["automatic_request_retry"]
 expected={k:image[k]for k in("bytes","sha256")};assert t["binary_before"]==t["binary_after"]==expected
 parts={name:rd.read(folder/name)for name in("frames.jsonl","requests.frames.bin","responses.frames.bin")}
 for name,b in parts.items():assert pin(b)==t[name]
 assert rd.read(folder/"stderr.bin")==rd.read(folder/"stdout-after-responses.bin")==b""
 frames=[json.loads(x)for x in parts["frames.jsonl"].splitlines()];assert len(frames)==t["attempted_frames"]==t["completed_frames"]
 qoff=roff=0;handles={};meta={};observed=set();errors=[];constructors=audits=0
 for i,f in enumerate(frames,1):
  assert f["frame"]==i and "transport_error"not in f;nq=f["request"]["bytes"];nr=f["response"]["bytes"]
  q=parts["requests.frames.bin"][qoff:qoff+nq];r=parts["responses.frames.bin"][roff:roff+nr];qoff+=nq;roff+=nr
  assert pin(q)==f["request"]and pin(r)==f["response"]
  assert q[:8]==b"HTOWNR01"and struct.unpack_from("<Q",q,8)[0]+16==nq
  assert r[:8]==b"HTOWNS01"and struct.unpack_from("<Q",r,8)[0]+16==nr
  body=q[16:];magic,count,extent,version=struct.unpack_from("<8s3Q",body)
  assert extent==len(body) and 32+64*count<=extent
  commands=[struct.unpack_from("<8Q",body,32+64*j)for j in range(count)]
  if magic==b"HTINSP01":
   assert spec.get("operation")=="rankn_query" and version==1 and count==1 and commands[0][0]==96 and commands[0][2]==2
  else:assert magic==b"HTORCH03" and version==0
  reply=r[16:];magic,version,n,status=struct.unpack_from("<8s3Q",reply)
  assert magic==b"HTORSP03"and version==3 and status==f["status"]
  if status:
   assert n==0 and len(reply)==32 and "operation"in spec and status==spec["status"]
   try:parser._parse_response(reply)
   except parser.NativeError as e:assert e.status==status
   else:raise AssertionError("error frame accepted")
   errors.append(dict(frame=i,status=status,commands=[list(c)for c in commands]));continue
  rows=parser._parse_response(reply);assert len(rows)==len(commands)and [x.opcode for x in rows]==[c[0]for c in commands]
  for j,(c,z)in enumerate(zip(commands,rows,strict=True)):
   if c[0]==97:
    constructors+=1;assert c[1]in(7,8);config=struct.unpack_from("<8Q",body,c[2]);rank,requires=config[:2];shape=config[2:2+rank];start,length=config[6:]
    width=8 if c[1]==7 else 16
    assert rank<=4 and requires==0 and all(x==0 for x in config[2+rank:6])and length==math.prod(shape)*width
    assert c[2]>=32+64*len(commands)and start>=32+64*len(commands)and start+length<=len(body)
    raw=body[start:start+length]
    if "operation"in spec:assert rank==0 and raw.hex()==spec["words"]
    else:
     pattern=bytes.fromhex(spec["pattern_words"]);wanted=(pattern*((length+len(pattern)-1)//len(pattern)))[:length]
     assert list(shape)==spec["shape"]and raw==wanted and pin(raw)==spec["expected_raw"]
    assert z.value not in handles and z.payload==b"";handles[z.value]=dict(raw=raw,shape=list(shape),code=c[1])
   elif c[0]==13:
    assert j+1<len(commands)and commands[j+1][:3]==(96,c[1],0)and c[1]in handles
    typed=rows[j+1];w=struct.unpack("<16Q",z.payload);code,width,incarnation,leaf=struct.unpack("<4Q",typed.payload)
    rank,n,requires=w[:3];h=handles[c[1]]
    assert z.value==c[1]and typed.value==code==h["code"]and width==(8 if code==7 else 16)and incarnation and leaf==1 and requires==0
    assert list(w[3:3+rank])==h["shape"]and n==math.prod(h["shape"])and w[14]%width==0
    meta[c[1]]=dict(shape=list(w[3:3+rank]),strides=list(w[7:7+rank]),numel=n,dtype="complex64"if code==7 else"complex128",requires_grad=False,is_leaf=True,
     storage_offset=w[14]//width,storage_bytes=w[15],storage_id=w[11],version=w[13])
   elif c[0]==96:assert c[2]==0
   elif c[0]==98:
    h=handles[c[1]];m=meta[c[1]];width=8 if h["code"]==7 else 16;start,count=c[2:4]
    assert start<=m["numel"]and count<=m["numel"]-start and z.value==count and z.payload==h["raw"][start*width:(start+count)*width]
    if start==0 and count==m["numel"]:observed.add(obskey({**m,"words":z.payload.hex()}))
   elif c[0]==41:assert c[1]in handles and z.value==1 and not z.payload;del handles[c[1]]
   elif c[0]==53:assert z.value==1 and not z.payload;audits+=1
   else:raise AssertionError(("unexpected successful opcode",spec["id"],c[0]))
 assert qoff==len(parts["requests.frames.bin"])and roff==len(parts["responses.frames.bin"])and audits
 if "operation"in spec:
  assert len(errors)==(1 if spec["exception"]=="NativeError"else 0)
  observations=[case["control"][k]for k in("before","after")if k in case["control"]]
 else:
  assert not errors and constructors==2 and not handles
  observations=[case[k]for k in("first","second","survivor")]
 for row in observations:assert obskey(row)in observed,(spec["id"],"observation missing from actual wire")
 return dict(id=spec["id"],frames=len(frames),constructors=constructors,error_frames=errors,observations=len(observations),clean_eof=True)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--root",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 rd=Reader();rd.read(Path(__file__).resolve());Q=a.root;old=rd.js(Q/"frozen-v3/matrix.json");new=rd.js(Q/"frozen-v4/matrix.json");inverse=rd.js(Q/"frozen-v4/matrix-control-inverse.json")
 assert pin(rd.read(Q/"frozen-v3/matrix.json"))==inverse["before"]and pin(rd.read(Q/"frozen-v4/matrix.json"))==inverse["after"]
 assert old["success_cases"]==new["success_cases"]and len(new["success_cases"])==55 and len(new["native_controls"])==20
 oldrows={x["id"]:x for x in old["native_controls"]};changes=[]
 for row in new["native_controls"]:
  before=oldrows[row["id"]]
  if before!=row:
   assert row["operation"]=="complex_pair"and before|{"status":5}==row and before["status"]==7;changes.append(row["id"])
 assert len(changes)==2
 T=Q/"torch-v1";N=Q/"candidate-native-v1";tr=rd.js(T/"report.json");nr=rd.js(N/"report.json")
 assert tr["status"]==nr["status"]=="PASS_FINITE_CONSTRUCTION"and tr["passed"]==tr["cases"]==55 and nr["passed"]==nr["cases"]==75
 assert tr["fixture"]==inverse["before"]and nr["fixture"]==inverse["after"]and tr["worker"]==nr["worker"]
 for folder,report in[(T,tr),(N,nr)]:
  assert rd.js(folder/"inputs-before.json")==rd.js(folder/"inputs-after.json")and report["inputs_unchanged"]
  assert pin(rd.read(folder/"executed-source/run.py"))==report["worker"]
  assert pin(rd.read(folder/"executed-source/matrix.json"))==report["fixture"]
 trows=rd.js(T/"cases-result.json");nrows=rd.js(N/"cases-result.json");assert len(trows)==55 and len(nrows)==75
 profile=rd.js(N/"executed-source/profile.json");assert profile["image"]==nr["image"]
 for name,p in profile["bindings"].items():assert pin(rd.read(N/"executed-source/bindings"/name))==p
 native_source=N/"executed-source/bindings/_native.py";parser=types.ModuleType("complex_construction_wire_parser");parser.__file__=str(native_source);sys.modules[parser.__name__]=parser;exec(compile(rd.read(native_source),str(native_source),"exec"),parser.__dict__)
 fields=("shape","strides","numel","dtype","requires_grad","is_leaf","storage_offset","version","words","raw")
 details=[];start=time.monotonic();field_count=0;word_bytes=0;terminals=[]
 for i,spec in enumerate(new["success_cases"]+new["native_controls"]):
  case=nrows[i];assert case["id"]==spec["id"]and case["status"]=="PASS"and case==rd.js(N/"cases"/spec["id"]/"observation.json")
  terminals.append(check_frames(rd,N/"cases"/spec["id"],spec,case,nr["image"],parser))
  if "operation"in spec:
   assert case["control"]["exception"]==spec["exception"]and case["control"]["status"]==spec.get("status")
   continue
  reference=trows[i];assert reference["id"]==spec["id"]and reference["status"]=="PASS"and reference==rd.js(T/"cases"/spec["id"]/"observation.json")
  for phase in("first","second","survivor"):
   for field in fields:assert case[phase][field]==reference[phase][field],(spec["id"],phase,field);field_count+=1
   word_bytes+=len(bytes.fromhex(case[phase]["words"]))
  details.append(dict(id=spec["id"],passed=True,exact_observation_phases=3,exact_fields=list(fields),raw=case["first"]["raw"]))
 assert len(details)==55 and sum(x["frames"]for x in terminals)==nr["frames"]
 original=rd.js(Q/"baseline-native-v1/report.json");assert original["passed"]==22 and original["failed"]==53 and original["cases"]==75
 rd.finish();a.output.mkdir(parents=True,exist_ok=False)
 result=dict(status="PASS_CONSTRUCTION_TORCH55_AND_NATIVE75_WHOLE_WIRE",torch_cases=55,native_cases=75,native_controls=20,exact_metadata_and_word_fields=field_count,paired_observed_bytes=word_bytes,
  frames=sum(x["frames"]for x in terminals),native_observations=sum(x["observations"]for x in terminals),all_inputs_physically_unchanged=True,
  fixture_original=inverse["before"],fixture_corrected=inverse["after"],original_native_passed=22,original_native_failed=53,
  explicit_two_control_code_corrections=changes,source_sha256=nr["source_sha256"],image=nr["image"],native_executed=False,torch_executed=False,
  source33_qualified=False,original35_qualified=False,default_promoted=False,elapsed_seconds=time.monotonic()-start)
 for name,obj in[("report.json",result),("case-comparisons.json",details),("wire-replay.json",terminals),("checked-inputs.json",rd.inputs)]: (a.output/name).write_bytes(enc(obj))
 print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
