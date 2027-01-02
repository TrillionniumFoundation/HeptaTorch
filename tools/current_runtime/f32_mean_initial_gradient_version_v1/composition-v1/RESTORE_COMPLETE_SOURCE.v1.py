#!/usr/bin/env python3
"""Independent exact full capsule restore; validates all bytes without execution."""
import argparse,base64,hashlib,io,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path,PurePosixPath
INDEX_PIN={'bytes':9146,'sha256':'0cdff33a5b90425c1a160be4531f82144915a812756eb82f8640188b4e7eec8a','git_blob_sha':'ed57f040d357aefef4881daa52e7387f4e776d6f'}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def safe(root,name):
 p=PurePosixPath(name);need(not p.is_absolute()and str(p)==name and '..'not in p.parts and '\\'not in name,'canonical relative member')
 r=root.joinpath(*p.parts);need(all(not x.is_symlink()for x in(r,*r.parents)),'no symlink path');return r
def main():
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument('--frozen',type=Path,required=True);a.add_argument('--output',type=Path,required=True);q=a.parse_args()
 t=time.monotonic();cpu=time.process_time();resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(512<<20,512<<20))
 def expired(*a):raise TimeoutError('original90 archive bound')
 signal.signal(signal.SIGALRM,expired);signal.alarm(90)
 need(q.output.is_absolute()and not q.output.exists()and all(not p.is_symlink()for p in q.output.parents),'fresh ordinary restore root')
 ib=(q.frozen/'INDEX.json').read_bytes();need(pin(ib)==INDEX_PIN,'fixed complete INDEX');index=json.loads(ib);pieces=[];offset=0
 for i,row in enumerate(index['parts']):
  body=safe(q.frozen,row['path']).read_bytes();need(pin(body)==row['transport'],'whole transport JSON identity');j=json.loads(body)
  need(row['index']==j['index']==i and row['offset']==j['offset']==offset,'complete ordered contiguous transport')
  b=base64.b64decode(j['base64'],validate=True);need(pin(b)==row['data']==j['data'],'whole decoded transport identity');pieces.append(b);offset+=len(b)
 archive=b''.join(pieces);need(pin(archive)==index['archive']and offset==len(archive),'complete archive pin')
 end=archive.rfind(b'PK\x05\x06');need(end>=0 and end+22<=len(archive),'whole EOCD')
 e=struct.unpack_from('<4s4H2IH',archive,end);need(end+22+e[-1]==len(archive)and e[1]==e[2]==0 and e[3]==e[4]==index['member_count']and e[5]+e[6]==end,'whole central count/EOF')
 q.output.mkdir();restored=q.output/'restored';restored.mkdir();seen=set();expanded=0;actual={};local_end=0
 with zipfile.ZipFile(io.BytesIO(archive))as z:
  infos=z.infolist();need(len(infos)==index['member_count'],'whole member population')
  manifest_raw=z.read('MANIFEST.json');need(pin(manifest_raw)==index['manifest'],'complete original manifest')
  manifest=json.loads(manifest_raw);wanted={r['path']:r for r in manifest['files']};need(len(wanted)==index['payload_files'],'distinct original payload population')
  for inf in infos:
   need(inf.filename not in seen and inf.filename in set(wanted)|{'MANIFEST.json'},'exact member population');seen.add(inf.filename)
   need(not inf.is_dir()and inf.compress_type==8 and inf.flag_bits==0 and stat.S_ISREG(inf.external_attr>>16),'ordinary original deflated member')
   at=inf.header_offset;need(at==local_end,'contiguous original local records');h=struct.unpack_from('<4s5H3I2H',archive,at)
   need(h[0]==b'PK\x03\x04'and h[2]==0 and h[3]==8 and h[6]==inf.CRC and h[7]==inf.compress_size and h[8]==inf.file_size,'complete local/central binding')
   name=archive[at+30:at+30+h[-2]];need(name.decode()==inf.filename,'complete local name binding')
   start=at+30+h[-2]+h[-1];compressed=archive[start:start+inf.compress_size];local_end=start+inf.compress_size
   d=zlib.decompressobj(-15);raw=d.decompress(compressed)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail,'whole deflate EOF')
   need(len(raw)==inf.file_size and(zlib.crc32(raw)&0xffffffff)==inf.CRC and z.read(inf)==raw,'complete CRC/size/independent ZIP read')
   want=index['manifest']if inf.filename=='MANIFEST.json'else wanted[inf.filename]['content'];need(pin(raw)==want,'whole original SHA/Git identity')
   target=safe(restored,inf.filename);target.parent.mkdir(parents=True,exist_ok=True)
   with target.open('xb')as f:need(f.write(raw)==len(raw),'full new member write')
   os.chmod(target,stat.S_IMODE(inf.external_attr>>16));need(target.read_bytes()==raw,'complete persisted readback');s=target.lstat()
   actual[inf.filename]=dict(content=pin(raw),new_physical_decimal_strings={k:str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')});expanded+=len(raw)
  need(local_end==e[6]and seen==set(wanted)|{'MANIFEST.json'}and expanded==index['expanded_bytes'],'complete local/central/end membership')
 need(len([n for n in actual if n.startswith('package/')])==113 and len([n for n in actual if n.startswith('client/heptatorch/')])==16,'complete113/client16 restored')
 report=dict(schema='heptatorch.mean-broadcast.source113-client16-independent-readback.v1',status='PASS_COMPLETE146_SOURCE_AND_CLIENT',archive=index['archive'],index=INDEX_PIN,members=len(actual),expanded_bytes=expanded,all_CRC_SHA_Git_DEFLATE_EOF_readback=True,all113_source_and16_client=True,old_physical_identity_inherited=False,HIA_VM_native_Torch_executed=False,limits=dict(CPU=60,wall=90,AS=512<<20),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-t,files=actual)
 need(report['CPU_seconds']<=60 and report['wall_seconds']<=90,'observed original readback bounds')
 (q.output/'REPORT.json').write_bytes(enc(report));signal.alarm(0);print(json.dumps({k:report[k]for k in('status','members','expanded_bytes','CPU_seconds','wall_seconds')}),flush=True)
if __name__=='__main__':main()
