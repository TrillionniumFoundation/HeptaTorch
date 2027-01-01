#!/usr/bin/env python3
"""Restore both fixed complete evidence carriers, verify all bytes, never execute payloads."""
import argparse,base64,hashlib,io,json,resource,signal,struct,time,zipfile,zlib
from pathlib import Path
PINS={
 'run502-complete-carrier-v1':(83404,'8864799d5f4489f335651636b97bea414b9925ab95c6f1f351148550293ba788'),
 'controls-complete-carrier-v1':(372088,'003f0664209290a28ac027a09652bb36f0229fec8b3beac425ee48fd507fffaf')}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'whole create-only restore');f.flush()
 need(p.read_bytes()==b,'complete restored physical readback')
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--frozen',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(60);start,cpu=time.monotonic(),time.process_time();reports=[]
 for carrier,wanted in PINS.items():
  source=a.frozen/carrier;ir=(source/'INDEX.json').read_bytes();need((len(ir),pin(ir)['sha256'])==wanted,'fixed whole index')
  index=json.loads(ir);pieces=[];offset=0
  for n,item in enumerate(index['parts']):
   name='part-%04d.json'%n;need(item['path']==name,'entire sequential fixed part population');raw=(source/name).read_bytes();need(pin(raw)==item['content'],'whole part Git/bytes/SHA')
   part=json.loads(raw);b=base64.b64decode(part['base64'],validate=True);need(part['index']==n and part['offset']==item['offset']==offset and pin(b)==part['content']==item['decoded'],'exact decoded slice');pieces.append(b);offset+=len(b)
  archive=b''.join(pieces);need(pin(archive)==index['archive'],'complete exact archive inverse')
  rows={x['path']:x for x in index['files']};need(len(rows)==len(index['files']),'unique member population')
  total=0
  with zipfile.ZipFile(io.BytesIO(archive))as z:
   need(len(z.infolist())==len(rows)and set(z.namelist())==set(rows),'entire exact ZIP inventory')
   for info in z.infolist():
    name=info.filename;need(not name.startswith('/')and all(x not in('','.','..')for x in name.split('/')),'safe complete member name')
    b=z.read(info);need(pin(b)==rows[name]['content'],'complete CRC/SHA/Git member')
    header=struct.unpack_from('<IHHHHHIIIHH',archive,info.header_offset);need(header[0]==0x04034b50 and info.compress_type==8,'exact ordinary deflate local header')
    pos=info.header_offset+30+header[-2]+header[-1];d=zlib.decompressobj(-15);plain=d.decompress(archive[pos:pos+info.compress_size])+d.flush()
    need(d.eof and not d.unused_data and not d.unconsumed_tail and plain==b,'complete compressed EOF/CRC/body')
    put(a.output/carrier/name,b);total+=len(b)
  need(total==index['expanded_bytes'],'whole decoded-byte accounting')
  reports.append(dict(carrier=carrier,index=pin(ir),archive=pin(archive),files=len(rows),expanded_bytes=total,all_full_readback=True))
 signal.alarm(0);report=dict(status='PASS_COMPLETE633_FILE_RESTORATION_ONLY',payload_executed=False,native_or_Torch_executed=False,carriers=reports,files=sum(x['files']for x in reports),expanded_bytes=sum(x['expanded_bytes']for x in reports),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=30,wall=60,AS=1073741824));need(report['files']==633 and report['expanded_bytes']==18590054,'both complete fixed carriers')
 put(a.output/'RESTORATION_REPORT.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=='__main__':main()
