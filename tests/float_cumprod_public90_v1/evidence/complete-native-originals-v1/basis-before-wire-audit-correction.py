"""Restore all original bytes and independently reconstruct every successful wire frame."""
import argparse,base64,hashlib,io,json,lzma,stat,struct,tarfile
from pathlib import Path,PurePosixPath
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b and stat.S_IMODE(p.stat().st_mode)==0o644,'whole restored bytes and mode')
def frames(raw,magic):
 out=[];offset=0
 while offset<len(raw):
  need(offset+16<=len(raw),'whole frame envelope');m,n=struct.unpack_from('<8sQ',raw,offset)
  need(m==magic and 32<=n and offset+16+n<=len(raw),'exact bounded envelope')
  out.append(raw[offset:offset+16+n]);offset+=16+n
 need(offset==len(raw),'whole frame stream consumed');return out
def wire(directory,terminal):
 req=frames((directory/'requests.frames.bin').read_bytes(),b'HTOWNR01')
 res=frames((directory/'responses.frames.bin').read_bytes(),b'HTOWNS01')
 events=[json.loads(b)for b in(directory/'frames.jsonl').read_bytes().splitlines()]
 need(len(req)==len(res)==len(events)==terminal['attempted_frames']==terminal['completed_frames'],'all attempted/completed original frames')
 statuses=[];last=[]
 for i,(q,s,e)in enumerate(zip(req,res,events),1):
  need(e==dict(frame=i,request=pin(q),response=pin(s),status=e['status']),'entire event matches original stream bytes')
  magic,count,length,version=struct.unpack_from('<8s3Q',q,16)
  need(magic in(b'HTORCH03',b'HTINSP01',b'HTSTOR01') and length==len(q)-16 and length>=32+64*count,'whole original request extent')
  need(version==(0 if magic==b'HTORCH03'else 1),'original request version')
  commands=[struct.unpack_from('<8Q',q,48+64*j)for j in range(count)]
  magic,version,n,status=struct.unpack_from('<8s3Q',s,16)
  need(magic==b'HTORSP03'and version==3 and status==e['status'],'complete original response header')
  pos=48;responses=[]
  if status:need(n==0 and len(s)==48,'atomic refusal contains no trial result')
  else:
   need(n==count,'every requested opcode answered')
   for j in range(n):
    need(pos+32<=len(s),'complete record');op,error,value,length=struct.unpack_from('<4Q',s,pos);pos+=32
    need(op==commands[j][0]and error==0 and pos+length<=len(s),'whole requested result opcode and payload')
    responses.append((op,value,s[pos:pos+length]));pos+=length
  need(pos==len(s),'whole response stream consumed');statuses.append(status);last=responses
 need(len(last)==1 and last[0][1]==0 and last[0][2]==b'','final original object audit is zero')
 return dict(frames=len(events),refusals=sum(x!=0 for x in statuses),statuses=sorted(set(statuses)),final_audit_opcode=last[0][0])
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 idx_raw=(a.input/'index.json').read_bytes()
 need(pin(idx_raw)==dict(bytes=935715,sha256='1dc54d37a26d14a336b4d47099150e96eb5adde2777471a296afcbfd6e0628e9'),'entire original index including integer nanoseconds')
 idx=json.loads(idx_raw);need(idx['original_files']==len(idx['files'])==1803 and idx['original_bytes']==6281383,'complete original population')
 parts=sorted(a.input.glob('archive-part-*.b64'));need(len(parts)==2,'all compressed transport parts')
 packed=b''.join(base64.b64decode(p.read_text().strip(),validate=True)for p in parts)
 need(pin(packed)==idx['archive']==dict(bytes=116484,sha256='b7bab0e7cf29da61458dad939b0dcb6d231791a59c7710fa3ebd5928c201b532'),'complete archive bytes')
 decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);raw=decoder.decompress(packed)
 need(decoder.eof and not decoder.unused_data and decoder.check==lzma.CHECK_CRC64 and pin(raw)==idx['tar'],'whole original tar with XZ CRC64 and EOF')
 a.output.mkdir(exist_ok=False);out=a.output/'originals';out.mkdir();rows={r['path']:r for r in idx['files']}
 need(len(rows)==1803,'unique whole original names');restored=[]
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as f:
  members=f.getmembers();need(len(members)==len(rows)and{m.name for m in members}==set(rows),'entire tar population matches full original index')
  for m in members:
   rel=PurePosixPath(m.name);r=rows[m.name]
   need(m.isfile()and not m.issym()and not m.islnk()and not rel.is_absolute()and '..'not in rel.parts
    and m.mode==r['mode']==0o644 and m.size==r['bytes'],'ordinary exact-mode original member')
   ident=r['physical_identity'];need(len(ident)==9 and all(type(x)is int for x in ident)and ident[2]==stat.S_IFREG|0o644
    and ident[3]==1 and ident[6]==r['bytes'],'original full integer physical metadata retained')
   data=f.extractfile(m).read();need(pin(data)=={k:r[k]for k in('bytes','sha256')},'every complete original member')
   save(out/m.name,data);restored.append(m.name)
 totals={};terminals={}
 for label,expected_native,expected_frames in [('native3844',dict(bytes=13398016,sha256='918b1bdf51d933aac6b056b02892d7a57eaccfccdce7841f012ef6cf6e9cdf8f'),3184),('parent3838',dict(bytes=13365248,sha256='6162602111f60812bb0950d1533843fd8216d7ad7929aad62980cc1bc790d3b4'),2014)]:
  report=json.loads((out/label/'actual/report.json').read_bytes());cases=report['cases'];need(report['status']=='PASS'and len(cases)==90,'complete original ninety cases')
  need(expected_native['bytes']==report['native']['bytes'],'whole pinned native size');expected_native=report['native']
  checked=[]
  for case in cases:
   d=out/label/'actual'/case['name'];b=(d/'transport.json').read_bytes();t=json.loads(b)
   need(pin(b)==case['transport']and t['exit_code']==0 and t['process_stopped']and t['clean_eof']and not t['cleanup_errors']
     and t['error']is None and not t['automatic_request_retry']and t['binary_before']==t['binary_after']==expected_native,'complete actual clean native terminal')
   for name in('frames.jsonl','requests.frames.bin','responses.frames.bin'):need(pin((d/name).read_bytes())==t[name],'entire original protocol stream')
   need((d/'stderr.bin').read_bytes()==(d/'stdout-after-responses.bin').read_bytes()==b'','complete empty terminal streams')
   result=wire(d,t);need(result['frames']==case['frames'],'whole original case frame count')
   need(result['statuses']==([0]if label=='native3844'else[0,7])and result['refusals']==(0 if label=='native3844'else 1),'exact success or single atomic dtype refusal')
   checked.append(dict(name=case['name'],**result))
  need(sum(x['frames']for x in checked)==report['frames']==expected_frames,'entire original frame denominator')
  totals[label]=dict(cases=90,frames=expected_frames);terminals[label]=checked
 failed=list((out/'failed-parent-v1').rglob('transport.json'));need(len(failed)==72,'every original failed-run process retained')
 failed_summary=[]
 for p in failed:
  t=json.loads(p.read_bytes());failed_summary.append(dict(path=p.relative_to(out).as_posix(),exit_code=t['exit_code'],clean_eof=t['clean_eof'],frames=t['completed_frames'],error=t['error']))
 need(sum(t['exit_code']!=0 for t in failed_summary)==1,'original aborted parent transpose case retained')
 for r in idx['files']:need(pin((out/r['path']).read_bytes())=={k:r[k]for k in('bytes','sha256')},'every restored original reread')
 result=dict(status='PASS_COMPLETE1803_ORIGINALS_AND_ALL5198_SUCCESSFUL_WIRE_FRAMES',original_index=pin(idx_raw),archive=pin(packed),tar=pin(raw),
  files=1803,bytes=6281383,original_integer_physical_metadata_preserved=True,whole_original_modes_preserved=True,originals=totals,
  complete_wire_reconstruction=terminals,failed_original_processes=failed_summary,native_executed=False,Torch_executed=False,new_numerical_qualification=False)
 save(a.output/'report.json',(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode());print(json.dumps({k:v for k,v in result.items()if k not in('complete_wire_reconstruction','failed_original_processes')},sort_keys=True))
if __name__=='__main__':main()
