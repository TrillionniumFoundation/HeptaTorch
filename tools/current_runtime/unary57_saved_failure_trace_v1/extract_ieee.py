import base64,hashlib,json,struct,tarfile
from pathlib import Path
D=Path("/workspace/scratch/d5c0a953b5f8/HeptaTorch-relu-sqrt-peer-edge-durable-v1")
R=Path("/tmp/HeptaTorch-unary-error-prefix-peer-v1")
archive=D/"native/originals.tar.gz";raw=archive.read_bytes()
assert len(raw)==118569 and hashlib.sha256(raw).hexdigest()=="d110161edb14dc8c924c553c586e2bb7678b397073717b30e6c15c10e3325a7a"
def enc(x):return (json.dumps(x,indent=2,sort_keys=True)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
E=R/"evidence";E.mkdir(exist_ok=True)
cases=[];inputs=[]
with tarfile.open(archive) as t:
 original_members=json.loads((D/"native/metadata/members.json").read_bytes())
 def take(name,destination,b64=False):
  b=t.extractfile(name).read();m=t.getmember(name);p=E/destination;p.parent.mkdir(parents=True,exist_ok=True)
  p.write_bytes(base64.b64encode(b)+b"\n" if b64 else b)
  inputs.append(dict(original=name,destination=destination,encoding="base64" if b64 else "raw",mode=m.mode,**pin(b)))
  return b
 take("bindings/heptatorch/_native.py","frozen_native.py")
 for case in ["relu_saved_output_mutation","sqrt_saved_output_mutation"]:
  base="native-v1/"+case+"/"
  index=take(base+"frames.jsonl",case+"/frames.jsonl")
  requests=take(base+"requests.frames.bin",case+"/requests.frames.b64",True)
  responses=take(base+"responses.frames.bin",case+"/responses.frames.b64",True)
  rq=rs=0;rows=[json.loads(x) for x in index.splitlines()]
  for row in rows:
   a=requests[rq:rq+row["request"]["bytes"]];b=responses[rs:rs+row["response"]["bytes"]]
   assert pin(a)==row["request"] and pin(b)==row["response"]
   if row["status"]==6:
    assert row["frame"]==49 and a[16:24]==b"HTORCH03" and struct.unpack_from("<Q",a,48)[0]==57
    cases.append(dict(case=case,frame=row["frame"],request_offset=rq,response_offset=rs,request=pin(a),response=pin(b),request_hex=a.hex(),response_hex=b.hex()))
   rq+=len(a);rs+=len(b)
  assert rq==len(requests) and rs==len(responses)
assert len(cases)==2
report=dict(schema="heptatorch.peer.unary-error-prefix.frozen-IEEE-excerpts.v1",status="PASS_WHOLE_SELECTED_STREAMS_AND_FRAME_PINS",parent_unreferenced_commit="a548a3382d9f8d8fe06b4ebfe36b3dd691244930",parent_main_merge="7caf4ef796763bc71c4c2016d23196c215635fe9",parent_namespace="tools/current_runtime/f64_unary_ieee_peer_v1",parent_archive=pin(raw),extracted_inputs=inputs,cases=cases,total_complete_stream_frames=140,new_native_executed=False)
(E/"actual-failure-frames.json").write_bytes(enc(report))
(E/"source-members.json").write_bytes((D/"native/metadata/members.json").read_bytes())
print(json.dumps(dict(status=report["status"],inputs=len(inputs),frames=140,failed_cases=2,parser=inputs[0]),sort_keys=True))
