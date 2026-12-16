from pathlib import Path
import json,hashlib,struct,importlib.util
root=Path('/data/heptatorch-26f138-typedrelu776-v1')
p=root/'repository/tests/differentiable_view_native_review/protocol.py'
raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=='7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9'
spec=importlib.util.spec_from_file_location('original_packet_protocol',p);protocol=importlib.util.module_from_spec(spec);spec.loader.exec_module(protocol)
def frames(path,magic):
 raw=path.read_bytes();result=[];at=0
 while at<len(raw):
  assert at+16<=len(raw)
  actual,n=struct.unpack_from('<8sQ',raw,at);assert actual==magic and at+16+n<=len(raw)
  result.append(raw[at+16:at+16+n]);at+=16+n
 assert at==len(raw)
 return result,{'path':str(path),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
rows=[]
for name in ('case-403','case-404','case-774','case-775'):
 d=root/'actual-v1/native'/name/'raw'
 requests,rq=frames(d/'requests.frames.bin',b'HTOWNR01')
 responses,rs=frames(d/'responses.frames.bin',b'HTOWNS01');assert len(requests)==len(responses)
 decoded=[]
 for i,(q,r) in enumerate(zip(requests,responses)):
  status,records=protocol.parse(r);commands=[list(struct.unpack_from('<8Q',q,32+64*j)) for j in range(struct.unpack_from('<Q',q,8)[0])]
  decoded.append(dict(frame=i+1,commands=commands,status=status,records=len(records)))
 rows.append(dict(name=name,all_frames=len(decoded),last=decoded[-1],recent=decoded[-16:],request_stream=rq,response_stream=rs))
assert p.read_bytes()==raw
print(json.dumps(dict(original_parser_unchanged=True,sessions=rows)))
