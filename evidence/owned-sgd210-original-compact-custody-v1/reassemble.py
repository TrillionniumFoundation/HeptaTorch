#!/usr/bin/env python3
"""Reassemble original SGD210 ZIPs and receiver reports from frozen Git carriers.
No archive member extraction, network, candidate, Torch, or subprocess execution.
"""
import argparse,base64,hashlib,json,os,re,stat,zlib
from pathlib import Path
EXPECTED={
 'native-zip':(82995008,'d5209853fecc752dfd11b2ad49afabcfb639dd09a7e1d7c58237137736cfee1d'),
 'native-report':(8688427,'23faecff4650c1450d9f7c5b647329fdb3d86ce44fbcab9d4695761501aa7ed9'),
 'reference-zip':(19606943,'8b06526aedd8b06246da8894b6c73155a3e6330e503c0efc06e33e986e4ab1a0'),
 'reference-report':(2489460,'798267b2dbc95b2cebe7f220df08780a0bbc9490d18ae074ab5cf69b47cac737'),
}
RAW_REPORTS={
 'native-report':(52181394,'55c13132f8925568c01a8dc3c3fb9774b07a233ab74c659989de62c374c587f4','595fc800f10b8c5ad6c3093e0ebda37a3aa2b027'),
 'reference-report':(15770403,'b5290ea02b054e207c5a4cb1d6ac9cb7ce4f7df15ea378a73dc78b526851f5f5','23d962da34aba09edd84a9818133ca2e6e960084'),
}
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def state(s):return(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def read(path,limit):
 path=path.absolute();need(path.parent.resolve(strict=True)==path.parent,'canonical input parent')
 before=path.lstat();need(stat.S_ISREG(before.st_mode)and before.st_nlink==1 and before.st_size<=limit,'ordinary bounded input')
 with path.open('rb')as f:
  need(state(os.fstat(f.fileno()))==state(before),'same opened input');b=f.read(limit+1);need(state(os.fstat(f.fileno()))==state(before),'same final fd')
 need(len(b)==before.st_size and state(path.lstat())==state(before),'stable complete input')
 return b
def put(path,raw):
 with path.open('xb')as f:os.fchmod(f.fileno(),0o600);f.write(raw)
 need(read(path,len(raw))==raw,'complete new output readback')
 return pin(raw)
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--manifest',type=Path,required=True);p.add_argument('--expected-manifest-sha256',required=True)
 p.add_argument('--carriers',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 raw=read(a.manifest,1<<20);need(hashlib.sha256(raw).hexdigest()==a.expected_manifest_sha256,'immutable complete carrier index')
 index=json.loads(raw);need(index['schema']=='heptatorch.sgd210.physical-carrier-checkpoint.v1'and index['complete']is True,'partial publication cannot pass')
 specs={r['key']:r for r in index['specs']};need(len(specs)==len(index['specs'])==4 and set(specs)==set(EXPECTED),'exact four original byte streams')
 for k,(n,s)in EXPECTED.items():need(specs[k]['bytes']==n and specs[k]['sha256']==s,'exact independently known whole input')
 rows=index['segments'];need(len(rows)==57,'all original Git carrier objects')
 need(len({r['carrier']['git_blob_sha1']for r in rows})==len(rows),'unique carrier population')
 out=a.output.absolute();need(out.parent.resolve(strict=True)==out.parent and not out.exists()and not out.is_symlink(),'new output only');out.mkdir()
 verified=[];outputs={};original_part_count=0
 try:
  for key,(whole_bytes,whole_sha)in EXPECTED.items():
   parts=sorted((r for r in rows if r['key']==key),key=lambda r:r['offset']);offset=0
   target=out/(key+('.zip'if key.endswith('-zip')else'.json.zlib'))
   with target.open('xb')as sink:
    os.fchmod(sink.fileno(),0o600);digest=hashlib.sha256()
    for row in parts:
     carrier_pin=row['carrier'];git=carrier_pin['git_blob_sha1'];need(re.fullmatch('[0-9a-f]{40}',git)is not None,'safe immutable locator')
     b=read(a.carriers/(git+'.json'),4<<20);need(pin(b)==carrier_pin,'entire original carrier bytes/SHA/Git')
     c=json.loads(b);need(c['schema']=='heptatorch.complete-original-archive.segment-sdk-carrier.v1'and c['key']==key,'exact original segment role')
     need(c['whole_bytes']==whole_bytes and c['whole_sha256']==whole_sha and c['offset']==row['offset']==offset,'complete ordered segment coverage')
     start=offset
     for piece in c['pieces']:
      sdk=piece['original_local_sdk'];need(sdk['exit_code']==0 and sdk.get('session_id')is None,'actual completed original read')
      original=json.loads(sdk['output']);need(original['schema']=='heptatorch.original-artifact.local-byte-segment.v1','original complete read record')
      need(original['offset']==piece['offset']==offset and original['bytes']==piece['bytes']and original['whole_bytes']==whole_bytes and original['whole_sha256']==whole_sha,'exact original subrange')
      need(len(original['stable_local_state'])==7 and all(isinstance(x,str)for x in original['stable_local_state'])and original['historical_inode_claim']is False,'raw local metadata strings without invented archive inode')
      data=base64.b64decode(original['base64'],validate=True)
      need(0<len(data)<=350000 and len(data)==piece['bytes']and hashlib.sha256(data).hexdigest()==piece['sha256']==original['sha256'],'entire original binary part')
      sink.write(data);digest.update(data);offset+=len(data);original_part_count+=1
     need(offset-start==row['bytes']==c['bytes']and offset<=whole_bytes,'exact complete original segment length')
     verified.append(carrier_pin)
    need(offset==whole_bytes and digest.hexdigest()==whole_sha,'whole original byte stream from every piece')
   need(hashlib.sha256(read(target,whole_bytes)).hexdigest()==whole_sha,'full reconstructed physical readback')
   outputs[key]=dict(bytes=whole_bytes,sha256=whole_sha,path=target.name)
   if key in RAW_REPORTS:
    n,s,g=RAW_REPORTS[key];compressed=read(target,whole_bytes);decoder=zlib.decompressobj()
    body=decoder.decompress(compressed,n+1)
    need(len(body)==n and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and decoder.flush()==b'','complete bounded single zlib stream')
    need(pin(body)==dict(bytes=n,sha256=s,git_blob_sha1=g),'original whole report text, no numeric reserialization')
    outputs[key+'-decoded']=dict(put(out/(key+'.json'),body),path=key+'.json',standalone_raw_Git_blob_created=False)
  report=dict(schema='heptatorch.sgd210.complete-byte-reassembly.v1',status='PASS_TRANSPORT_ONLY',manifest=pin(raw),carrier_objects=len(verified),original_local_reads=original_part_count,outputs=outputs,all_carrier_pins=verified,archive_payloads_not_extracted=True,Torch_executed=False,native_executed=False,original_public_state283='OPEN_UNCHANGED')
  put(out/'reassembly-report.json',(json.dumps(report,sort_keys=True,indent=2)+'\n').encode())
  print(json.dumps(report,sort_keys=True))
 except BaseException as e:
  put(out/'reassembly-failure.json',(json.dumps(dict(status='FAIL_PARTIAL_OUTPUTS_PRESERVED',error_type=type(e).__name__,error=str(e),verified_carrier_objects=len(verified)),sort_keys=True,indent=2)+'\n').encode())
  raise
if __name__=='__main__':main()
