#!/usr/bin/env python3
"""Restore one complete immutable 8e108 application archive. No application execution."""
import argparse,base64,hashlib,io,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path,PurePosixPath
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def same(b,w):
 q=pin(b);need(all(q[k]==w[k]for k in('bytes','sha256','git_blob_sha')),'whole content pin');return q
def physical(path):
 st=path.stat();need(stat.S_ISREG(st.st_mode)and not path.is_symlink(),'regular immutable input')
 return [str(getattr(st,k))for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')]
def safe(text):
 name=PurePosixPath(text);need(not name.is_absolute()and text not in('','.')and'..'not in name.parts and'\\'not in text and not text.endswith('/'),'safe relative name');return name
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)));signal.alarm(15)
wall=time.monotonic();cpu=time.process_time()
p=argparse.ArgumentParser();p.add_argument('--index',type=Path,required=True);p.add_argument('--index-sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
inputs={}
def read_input(path):
 before=physical(path);b=path.read_bytes();need(physical(path)==before,'input stable while reading');inputs[str(path)]=(before,pin(b));return b
raw=read_input(a.index);need(hashlib.sha256(raw).hexdigest()==a.index_sha256,'fixed whole index');index=json.loads(raw);root=a.index.parent
need(index['schema']=='heptatorch.8e108.complete-original-application-custody.v1','exact index schema')
parts=[];at=0
for part in index['parts']:
 name=safe(part['path']);b=read_input(root/Path(*name.parts));same(b,part['content']);need(b.endswith(b'\n')and b.count(b'\n')==1,'exact base64 text')
 d=base64.b64decode(b[:-1],validate=True);same(d,part['raw_content']);need(part['offset']==at,'ordered exact part join');parts.append(d);at+=len(d)
whole=b''.join(parts);same(whole,index['archive']);need(at==len(whole),'whole ZIP extent')
end=len(whole)-22;need(end>=0,'EOCD extent');e=struct.unpack_from('<IHHHHIIH',whole,end);need(e[0]==0x06054b50 and e[1]==e[2]==e[7]==0 and e[3]==e[4]==index['member_count'] and e[5]+e[6]==end,'exact central/EOCD span')
need(not a.output.exists(),'new independent output');a.output.mkdir(parents=True,exist_ok=False);restored=[];local_end=0;central=e[6]
with zipfile.ZipFile(io.BytesIO(whole))as z:
 infos=z.infolist();need(len(infos)==index['member_count']==len(index['members'])and len({x.filename for x in infos})==len(infos),'all unique members')
 for row,info in zip(index['members'],infos):
  name=safe(row['path']);need(info.filename=='originals/'+str(name),'exact original name')
  need(info.file_size==row['content']['bytes']and info.compress_type==8 and info.flag_bits==0,'exact original extent/method/flags')
  mode=info.external_attr>>16;need(stat.S_ISREG(mode)and stat.S_IMODE(mode)==row['mode'],'original mode')
  b=z.read(info);same(b,row['content']);need(zlib.crc32(b)&0xffffffff==info.CRC,'whole CRC')
  need(info.header_offset==local_end,'contiguous original local records')
  h=struct.unpack_from('<IHHHHHIIIHH',whole,info.header_offset)
  need(h[0]==0x04034b50 and h[2]==0 and h[3]==8 and h[6]==info.CRC and h[7]==info.compress_size and h[8]==info.file_size,'complete local header')
  start=info.header_offset+30+h[-2]+h[-1];stop=start+info.compress_size
  need(whole[info.header_offset+30:info.header_offset+30+h[-2]].decode('utf-8')==info.filename and stop<=central,'exact local filename/body')
  d=zlib.decompressobj(-15);rebuilt=d.decompress(whole[start:stop])+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and rebuilt==b,'whole raw DEFLATE inverse');local_end=stop
  target=a.output/'originals'/Path(*name.parts);target.parent.mkdir(parents=True,exist_ok=True)
  with target.open('xb')as f:need(f.write(b)==len(b),'whole write')
  os.chmod(target,row['mode']);need(isinstance(row['mtime_ns'],str),'lossless original mtime');os.utime(target,ns=(int(row['mtime_ns']),int(row['mtime_ns'])))
  same(target.read_bytes(),row['content']);st=target.stat();need(stat.S_IMODE(st.st_mode)==row['mode']and str(st.st_mtime_ns)==row['mtime_ns'],'restored original mode/time')
  restored.append(dict(path=row['path'],content=row['content'],new_physical_decimal_strings=physical(target)))
need(local_end==central and sum(x['content']['bytes']for x in restored)==index['expanded_bytes'],'complete expanded population')
for name,(before,w)in inputs.items():
 path=Path(name);same(path.read_bytes(),w);need(physical(path)==before,'complete input content/physical stability')
report=dict(schema='heptatorch.8e108.complete-original-custody.restore.v1',status='PASS_COMPLETE_ORIGINAL_BYTES_AND_MODE_MTIME_RESTORED',original_application_status=index['application_status_as_observed'],original_terminal_status=index['terminal_status_as_observed'],original_job_id=index['original_job_id'],archive=index['archive'],members=restored,inputs_before_after_equal=True,physical_identity_inherited=False,new_native_execution=False,new_model_execution=False,new_Torch_execution=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-wall,limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456,nice=19))
raw=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode()
with(a.output/'RESTORE_REPORT.json').open('xb')as f:need(f.write(raw)==len(raw),'whole report')
print(json.dumps(dict(status=report['status'],members=len(restored),original_application_status=index['application_status_as_observed'],report=pin(raw))))
