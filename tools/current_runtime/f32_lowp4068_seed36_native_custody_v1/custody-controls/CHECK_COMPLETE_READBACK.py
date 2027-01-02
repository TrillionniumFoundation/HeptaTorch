import base64,hashlib,io,json,resource,signal,struct,time,zipfile,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
P=Path("/workspace/library-files/heptatorch-execution-cp175/precision/f32-lowp-explicit-seed-v1/native4068-three-custody")
start=time.monotonic();cpu=time.process_time()
raw=(P/"PACKET.json").read_bytes();packet=json.loads(raw);ir=packet["index_raw"].encode()
assert len(ir)==195167 and hashlib.sha256(ir).hexdigest()=="152789f558f13c529bbcbd5c81a6ee52a63875b637c0b2e9340de75c4c9e3caa"
idx=json.loads(ir);out=bytearray()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def token(b):return json.loads(b,parse_int=lambda v:("int",v),parse_float=lambda v:("real",v))
for part in packet["archive"]:
 b=base64.b64decode(part["base64"],validate=True)
 assert part["offset"]==len(out)and len(b)==part["bytes"]and hashlib.sha256(b).hexdigest()==part["sha256"]
 out.extend(b)
assert pin(out)==idx["zip"]
e=struct.unpack_from("<4s4H2LH",out,len(out)-22)
assert e[0]==b"PK\x05\x06"and e[1:3]==(0,0)and e[3]==e[4]==360 and e[5]+e[6]==len(out)-22 and e[7]==0
exports=[];comparisons=[]
with zipfile.ZipFile(io.BytesIO(out))as z:
 assert z.namelist()==[r["path"]for r in idx["files"]]and z.comment==b""
 for row in idx["files"]:
  b=z.read(row["path"]);assert pin(b)=={k:row[k]for k in("bytes","sha256","git_blob_sha")}
 for role in("lowp","f64-leaf","f64-view"):
  rb=z.read(role+"/result/REPORT.json");tb=z.read(role+"/process/TERMINAL.json")
  actual=token(rb);reference=token(z.read(role+"/prepared/FIXED_REFERENCE12_REPORT.json"))
  assert len(actual["cases"])==len(reference["cases"])==12
  for i,(a,b)in enumerate(zip(actual["cases"],reference["cases"])):
   assert a["spec"]==b["spec"]and len(a["stages"])==len(b["stages"])==4
   for j,(x,y)in enumerate(zip(a["stages"],b["stages"])):assert x==y;comparisons.append([role,i,j])
  for name,b in((role+"/result/REPORT.json",rb),(role+"/process/TERMINAL.json",tb)):
   packed=zlib.compress(b,9);d=zlib.decompressobj();back=d.decompress(packed)+d.flush()
   assert back==b and d.eof and not d.unused_data and not d.unconsumed_tail
   exports.append(dict(path=name,content=pin(b),zlib_content=pin(packed),zlib_base64=base64.b64encode(packed).decode()))
assert len(comparisons)==144 and (P/"PACKET.json").read_bytes()==raw
carrier=enc(dict(schema="heptatorch.lowp4068.six-complete-original-reports.zlib-carrier.v1",archive=idx["zip"],files=exports))
with(P/"CORE_REPORTS_CARRIER.json").open("xb")as f:f.write(carrier)
report=dict(schema="heptatorch.lowp4068.independent-complete360-inverse.v1",status="PASS",archive=pin(out),members=360,total_original_bytes=idx["total_bytes"],complete_stages_recompared=144,complete_cases=36,whole_member_CRC_and_bytes_equal=True,whole_archive_EOF=True,core_carrier=pin(carrier),original_numeric_tokens_equal=True,physical_identity_inherited=False,native_reexecuted=False,Torch_reexecuted=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
assert report["CPU_seconds"]<=10 and report["wall_seconds"]<=15
b=enc(report)
with(P/"COMPLETE_READBACK.json").open("xb")as f:f.write(b)
print(b.decode(),end="")
