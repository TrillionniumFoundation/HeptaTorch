#!/usr/bin/env python3
import base64,hashlib,json,re,struct,time,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PARTS={"part-011.json":"1695695f8fd6d92aa07fc56574cfcd2b1811edb7","part-012.json":"7f6d70c174150ac449adf3ef856ff85d7280bcb6","part-013.json":"882e7c54cc4edfbc9bceb9df84e82378df416cb6","part-014.json":"4bc051c7e3ac2cec934f3d0b0e659d4f7fad13cf","part-015.json":"b7f469ef7bbb255887c0cd154f96418c5e1c94e5"}
ENTRY={"name":"native/result/cold/runtime.hepta","compression":8,"CRC32":620750346,"compressed_bytes":2775171,"bytes":15710801,"local_offset":9156257,"central_offset":31472476}
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def dump(p,j):
 b=(json.dumps(j,sort_keys=True,indent=2)+'\n').encode()
 with p.open('xb')as f:f.write(b)
 assert p.read_bytes()==b
started=time.monotonic();pieces=[];part_rows=[]
for name,wanted in PARTS.items():
 raw=(ROOT/name).read_bytes();assert git(raw)==wanted
 j=json.loads(raw);b=base64.b64decode(j['data_base64'],validate=True);assert pin(b)=={k:j[k]for k in('bytes','sha256')};pieces.append((j['offset'],b));part_rows.append({'file':name,'git_blob_sha':wanted,**pin(raw),'whole_binary_part':pin(b),'offset':j['offset']})
pieces.sort();start=pieces[0][0]
for i in range(1,len(pieces)):assert pieces[i][0]==pieces[i-1][0]+len(pieces[i-1][1])
region=b''.join(x[1]for x in pieces);a=ENTRY['local_offset']-start
assert region[a:a+4]==b'PK\x03\x04'
flags,method=struct.unpack_from('<HH',region,a+6);assert method==8 and not(flags&1)
fn,extra=struct.unpack_from('<HH',region,a+26);assert region[a+30:a+30+fn].decode()==ENTRY['name'];at=a+30+fn+extra
packed=region[at:at+ENTRY['compressed_bytes']];assert len(packed)==ENTRY['compressed_bytes']
d=zlib.decompressobj(-15);source=d.decompress(packed,ENTRY['bytes']+1);source+=d.flush()
assert d.eof and not d.unused_data and not d.unconsumed_tail and len(source)==15710801
assert pin(source)['sha256']=='647d8692ce816fc8dba2bb034b53ee0387850ac30bb86c25db75dabe2c270451'and git(source)=='ef9cd4f2840c14be099dea65ecc721252b82d0bd'
assert zlib.crc32(source)&0xffffffff==620750346
(ROOT/'runtime.hepta').write_bytes(source);assert(ROOT/'runtime.hepta').read_bytes()==source
text=source.decode();functions={}
for m in re.finditer(r'^fn (\w+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\(\w+\)\n[\s\S]*?^end\n',text,re.M):
 name=m.group(1);assert name not in functions;functions[name]=m.group(0)
assert len(functions)==4482
roots=['purescalar_command_v1','purescalar_reply_matches_v1','purescalar_default_header_valid_v1']
assert all(n in functions for n in roots)
calls={n:re.findall(r'"function":"(\w+)"',b)for n,b in functions.items()}
direct={n:[k for k,v in calls.items()if n in v]for n in roots}
selected=set(roots)
while True:
 more={n for n,v in calls.items()if set(v)&selected}
 if more<=selected:break
 selected|=more
bodies=''.join(functions[n]for n in sorted(selected)).encode();(ROOT/'COMPLETE_CALLER_BODIES.hepta').write_bytes(bodies)
report={'schema':'heptatorch.scalar-result.fixed-formal-source-caller-recovery.v1','whole_original_archive':{'bytes':31513520,'sha256':'501f921e4ff9f14518dfe1e91efc75c8acb2b0bd1095942e7b46fe1e8f936eb3'},'current_read_scope':'five complete previously full-Git-frozen transport parts and the entire fixed runtime.hepta member; other ZIP member payloads not reread in this recovery','whole_source':{**pin(source),'git_blob_sha':git(source),'CRC32':620750346},'all_functions':len(functions),'parts':part_rows,'central_entry':ENTRY,'whole_raw_deflate_EOF':True,'compressed':pin(packed),'source_member_data_offset':start+at,'direct_callers':direct,'all_transitive_callers':sorted(selected),'caller_bodies':{**pin(bodies),'git_blob_sha':git(bodies)},'functions':{n:{'source':functions[n],**pin(functions[n].encode()),'calls':calls[n]}for n in sorted(selected)},'elapsed_seconds':time.monotonic()-started,'native_or_model_execution':False,'runtime_qualified':False}
dump(ROOT/'REPORT.json',report)
print(json.dumps({k:v for k,v in report.items()if k not in('functions','parts')}))
