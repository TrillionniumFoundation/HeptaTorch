#!/usr/bin/env python3
"""Restore all252 frozen source/native files and independently check their full relations."""
import argparse,base64,hashlib,io,json,os,resource,runpy,signal,tarfile,time,zlib
from pathlib import Path
EP=dict(bytes=9753,sha256='d278f237dbaccbab2f3e090d2be79558da0b76a5059075e8c6f82333e475f025')
TARGET='native_f32_graph_external_owner_r46_v1'
RT='source82/tools/current_runtime/source/runtime.hepta'
U='source82/tools/current_runtime/source/units/scan3920v1_27.hepta'
MF='source82/tools/current_runtime/source/manifest.json'
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def parse(b):
 def pairs(xs):
  o={}
  for k,v in xs:need(k not in o,'duplicate JSON key');o[k]=v
  return o
 return json.loads(b,object_pairs_hook=pairs)
def read(p,w=None):
 need(p.is_file()and not p.is_symlink(),'ordinary input');a=p.stat();b=p.read_bytes();c=p.stat();need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(c.st_dev,c.st_ino,c.st_size,c.st_mtime_ns,c.st_ctime_ns),'stable whole input')
 if w is not None:need(pin(b)=={k:w[k]for k in ('bytes','sha256')},'full input length and SHA256')
 return b
def inflate(b,e,identity=True,limit=None):
 if identity:need(pin(b)==e['compressed'],'whole compressed pin')
 n=e['decoded_tar']['bytes']if limit is None else limit;d=zlib.decompressobj(31);v=d.decompress(b,n+1);need(len(v)<=n,'decoded limit');need(d.eof and not d.unused_data and not d.unconsumed_tail,'single complete gzip EOF');need(pin(v)==e['decoded_tar'],'whole decoded tar');return v
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--capsule',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));os.nice(19);signal.alarm(90);start=time.monotonic()
 eraw=read(a.capsule/'ENVELOPE.json',EP);e=parse(eraw);parts=[];offset=0
 need(len(e['parts'])==24 and e['logical_files']==252 and e['unique_payloads']==130,'fixed complete population')
 for i,row in enumerate(e['parts']):
  raw=read(a.capsule/row['name'],row);need(git(raw)==row['git_blob_sha'],'whole transport Git object');p=parse(raw);b=base64.b64decode(p['data_base64'],validate=True);need(base64.b64encode(b).decode()==p['data_base64']and p['index']==i and p['offset']==offset and pin(b)==p['raw']==row['raw'],'whole ordered canonical part');parts.append(b);offset+=len(b)
 compressed=b''.join(parts);decoded=inflate(compressed,e);content={}
 with tarfile.open(fileobj=io.BytesIO(decoded),mode='r:')as tar:
  for item in tar:
   need(item.isfile()and not item.sparse and item.name not in content,'unique ordinary member');b=tar.extractfile(item).read();need(len(b)==item.size,'complete member EOF');content[item.name]=b
 mraw=content.pop('MANIFEST.json');need(pin(mraw)==e['complete_manifest']and mraw==read(a.capsule/'MANIFEST.json',e['complete_manifest']),'full embedded and external manifest');m=parse(mraw)
 need(len(m['files'])==252 and len(content)==130 and set(content)=={r['member']for r in m['files']},'all logical and unique files');logical={}
 for row in m['files']:
  name=row['path'];rel=Path(name);need(name==rel.as_posix()and not rel.is_absolute()and '..'not in rel.parts and name not in logical,'unique safe relative path');b=content[row['member']];need(pin(b)=={k:row[k]for k in ('bytes','sha256')}and git(b)==row['git_blob_sha'],'whole logical body');logical[name]=b
 out=a.output.resolve();need(not out.exists(),'fresh restoration');out.mkdir(parents=True)
 for name,b in logical.items():
  p=out/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);need(read(p)==b,'all materialized bytes')
 expected=parse(logical['controls/source/inputs/EXPECTED_PARENT112.json'])
 inv=parse(logical['controls/source/successor-v1/COMPLETE_INVERSE.json'])
 profiles={};parsed={};checks={}
 for label in ('parent112','successor112'):
  root=out/label;p=parse(logical[label+'/PROFILE.json']);profiles[label]=p;need(len(p['files'])==110 and p['source_origin_index']is None and p['expected_native_sha256']is None and p['runtime_qualified']is False,'independent source only profile')
  for name,w in p['files'].items():read(root/name,w)
  builder=read(root/p['builder']['path'],p['builder']);need(pin(builder)==dict(bytes=18797,sha256='e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c'),'unchanged active builder')
  M=runpy.run_path(str(root/p['builder']['path']),run_name='_original_builder');need(M['LIMITS']==p['original14_limits'],'all14 limits');mf=root/p['source_manifest'];manifest=parse(read(mf));runtime,units,summary=M['check_sources'](manifest,mf.parent,M['read_file'])
  need({k:summary[k]for k in ('functions','blocks','instructions','units_planned')}==p['source_counts'],'exact source counts');checks[label]=summary;parsed[label]=M['parse_source'](runtime)
 before={r['path']:logical['parent112/'+r['path']]for r in expected['files']};after={r['path']:logical['successor112/'+r['path']]for r in expected['files']};need(len(before)==112 and len(after)==112,'whole112 pair')
 for row in expected['files']:need(pin(before[row['path']])=={k:row[k]for k in ('bytes','sha256')}and git(before[row['path']])==row['git_blob_sha'],'whole original parent112 identity')
 pb,pa=parsed['parent112'],parsed['successor112'];need(pb['signatures']==pa['signatures']and [n for n in pb['definitions']if pb['definitions'][n]!=pa['definitions'][n]]==[TARGET],'all4483 ABI and one body')
 old,new=pb['definitions'][TARGET],pa['definitions'][TARGET]
 restored=dict(after)
 for path in (RT,U):
  need(before[path].count(old)==1 and after[path].count(new)==1 and before[path].replace(old,new)==after[path],'whole forward source relation');restored[path]=after[path].replace(new,old)
 for row in inv['metadata']:
  need(row['before_utf8'].encode()==before[row['path']]and row['after_utf8'].encode()==after[row['path']]and pin(before[row['path']])==row['before']and pin(after[row['path']])==row['after'],'whole metadata relation');restored[row['path']]=row['before_utf8'].encode()
 need(restored==before and sorted(k for k in before if before[k]!=after[k])==sorted([RT,U,MF,'PROFILE.json']),'entire112 inverse exact')
 for k in ('original14_limits','original_supervised_gate','original_tool_calls'):need(profiles['parent112'][k]==profiles['successor112'][k],'all original gates unchanged')
 iraw=logical['controls/native/inspect_stack.py'];need(pin(iraw)==dict(bytes=4962,sha256='71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'),'fixed original inspector');I={};exec(compile(iraw,'<original-fixed-inspector>','exec'),I)
 machine={}
 for side in ('before','after'):
  source=logical['native-unit27/SOURCE.'+side+'.hepta'];obj=logical['native-unit27/OBJECT.'+side+'.o'];v=I['inspect'](source,obj);need(enc(v)==logical['native-unit27/MACHINE.'+side+'.json'],'whole machine reader output exact');need(v['function_count']==254,'all254 records');machine[side]=dict(source=pin(source),object=pin(obj),full_machine_report=pin(enc(v)),records=len(v['records']))
 negative=[]
 tests=[('truncated_gzip',compressed[:-1],None),('trailing_byte',compressed+b'x',None),('second_gzip_member',compressed+compressed,None),('wrong_crc',compressed[:-8]+bytes([compressed[-8]^1])+compressed[-7:],None),('decoded_bound',compressed,e['decoded_tar']['bytes']-1)]
 for label,b,limit in tests:
  try:inflate(b,e,identity=False,limit=limit)
  except (ValueError,zlib.error)as error:negative.append(dict(name=label,rejected=True,error_type=type(error).__name__,error=str(error)))
  else:raise AssertionError('stream negative accepted '+label)
 report=dict(schema='heptatorch.external-owner.independent-complete-source-native-reader.v1',status='PASS_ALL252_COMPLETE112_INVERSE_AND_ORIGINAL_MACHINE_READER',elapsed_seconds=time.monotonic()-start,envelope=pin(eraw),compressed=pin(compressed),decoded_tar=pin(decoded),manifest=pin(mraw),logical_files=252,unique_payloads=130,logical_bytes=sum(len(b)for b in logical.values()),complete112_forward_inverse_equal=True,whole254_machine_record_readback=machine,source_checks=checks,stream_negatives=negative,all_original14_limits=profiles['successor112']['original14_limits'],native_tools_executed=False,model_execution_repeated=False,aggregate_cgroup_qualification=False,runtime_qualified=False,recorded_old_file_versions_not_assigned=True)
 (out/'READBACK_REPORT.json').write_bytes(enc(report));signal.alarm(0);print(json.dumps({k:v for k,v in report.items()if k not in ('source_checks','stream_negatives')},sort_keys=True))
if __name__=='__main__':main()
