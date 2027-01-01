#!/usr/bin/env python3
"""Lossless complete actual88f4 application custody; never executes archived payloads."""
import argparse,base64,binascii,hashlib,io,json,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def identity(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),'regular original file')
 return {k:getattr(s,k)for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')}
def restore(frozen,index_sha,output):
 raw=(frozen/'INDEX.json').read_bytes();need(pin(raw)['sha256']==index_sha,'whole explicit frozen index');I=json.loads(raw)
 need(I['schema']=='heptatorch.native88f4.complete-application-evidence-carrier.v1'and I['expanded_bytes']<=67108864 and len(I['files'])<=10000,'bounded complete source-only carrier')
 parts=[];at=0
 for number,row in enumerate(I['parts']):
  pr=(frozen/row['name']).read_bytes();need(pin(pr)==row['content'],'complete part identity');p=json.loads(pr)
  b=base64.b64decode(p['base64'],validate=True);need(p['index']==number and p['offset']==at and pin(b)==p['content'],'whole ordered raw transport');parts.append(b);at+=len(b)
 archive=b''.join(parts);need(pin(archive)==I['archive'],'complete reconstructed archive')
 expected={r['name']:r for r in I['files']};need(len(expected)==len(I['files']),'unique full member population')
 output.mkdir(parents=True,exist_ok=False);total=0;rows=[]
 with zipfile.ZipFile(io.BytesIO(archive))as z:
  infos=z.infolist();need([i.filename for i in infos]==list(expected),'complete original ordered ZIP population')
  for info in infos:
   n=info.filename;need(not n.startswith('/')and all(x not in('','.','..')for x in n.split('/'))and not info.flag_bits&1 and info.compress_type==8,'safe regular unencrypted deflate member')
   raw=z.read(info);row=expected[n];need(pin(raw)==row['content']and (binascii.crc32(raw)&0xffffffff)==info.CRC,'whole CRC/SHA/Git member')
   h=info.header_offset;need(archive[h:h+4]==b'PK\x03\x04','actual local ZIP header')
   nl,el=struct.unpack_from('<HH',archive,h+26);start=h+30+nl+el;comp=archive[start:start+info.compress_size]
   d=zlib.decompressobj(-15);body=d.decompress(comp)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and body==raw,'whole raw deflate EOF and body')
   p=output/n;p.parent.mkdir(parents=True,exist_ok=True)
   with p.open('xb')as f:need(f.write(raw)==len(raw),'full new restored write')
   need(p.read_bytes()==raw,'whole independent restored file readback');total+=len(raw);rows.append(dict(name=n,content=pin(raw)))
 need(total==I['expanded_bytes'],'complete expanded byte population')
 return dict(status='PASS_COMPLETE_RESTORATION_ONLY',files=len(rows),expanded_bytes=total,index=pin((frozen/'INDEX.json').read_bytes()),archive=I['archive'],all_CRC_SHA_Git_deflate_EOF_and_written_body_equal=True,archived_payload_executed=False)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--restore',action='store_true');ap.add_argument('--frozen',type=Path);ap.add_argument('--index-sha256');ap.add_argument('--output',type=Path);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(60);t,cpu=time.monotonic(),time.process_time()
 if a.restore:
  need(a.frozen is not None and a.output is not None and a.index_sha256 is not None,'explicit full restore identity');r=restore(a.frozen,a.index_sha256,a.output);(a.output/'CARRIER_RESTORATION_REPORT.json').write_bytes(enc(r));print(json.dumps(r));return 0
 root=Path(__file__).resolve().parent;files=sorted(p for p in root.rglob('*')if p.is_file());need(all('carrier-v1'not in p.parts and 'restored-v1'not in p.parts for p in files),'fresh package-only first custody pass')
 payload={};rows=[]
 for p in files:
  st=identity(p);b=p.read_bytes();need(identity(p)==st,'stable source-only input');n=str(p.relative_to(root));payload[n]=b;rows.append(dict(name=n,content=pin(b),original_physical=st))
 total=sum(len(b)for b in payload.values());need(total<=67108864,'bounded whole source evidence')
 out=root/'carrier-v1';out.mkdir(exist_ok=False);bio=io.BytesIO()
 with zipfile.ZipFile(bio,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for n,b in payload.items():
   info=zipfile.ZipInfo(n,(2020,1,1,0,0,0));info.compress_type=8;info.create_system=3;info.external_attr=0o100644<<16;z.writestr(info,b,compress_type=8,compresslevel=6)
 archive=bio.getvalue();(out/'COMPLETE_PREPARATION.zip').write_bytes(archive);parts=[]
 for number,offset in enumerate(range(0,len(archive),196608)):
  b=archive[offset:offset+196608];name='part-%04d.json'%number;raw=enc(dict(index=number,offset=offset,content=pin(b),base64=base64.b64encode(b).decode()));(out/name).write_bytes(raw);parts.append(dict(name=name,content=pin(raw)))
 index=dict(schema='heptatorch.native88f4.complete-application-evidence-carrier.v1',status='PASS_COMPLETE_BYTES_ONLY',archive=pin(archive),archive_is_new_evidence_carrier=True,not_original_CI_ZIP=True,files=rows,expanded_bytes=total,parts=parts,native_image_included=False,native_or_VM_or_Torch_executed_by_packager=False,application_request_created_by_packager=False)
 ir=enc(index);(out/'INDEX.json').write_bytes(ir);r=restore(out,pin(ir)['sha256'],root/'restored-v1')
 for row in rows:
  p=root/row['name'];need(identity(p)==row['original_physical']and p.read_bytes()==payload[row['name']],'all original bytes and identity remain unchanged')
 r.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-t,limits=dict(CPU_seconds=30,wall_seconds=60,AS_bytes=1073741824),whole_original_before_after_equal=True)
 need(r['CPU_seconds']<=30 and r['wall_seconds']<=60,'actual packaging bound');(root/'CARRIER_RESTORATION_REPORT.json').write_bytes(enc(r));print(json.dumps(r,sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
