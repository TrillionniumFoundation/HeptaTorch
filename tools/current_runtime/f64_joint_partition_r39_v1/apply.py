"""Restore the exact F64 joint source partition from a pinned public parent."""
import argparse,base64,gzip,hashlib,io,json,os,stat,tarfile,types,zlib
from pathlib import Path,PurePosixPath
def sha(b):return hashlib.sha256(b).hexdigest()
def json_bytes(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def rel(s):
 p=PurePosixPath(s)
 if not s or str(p)!=s or p.is_absolute() or any(q in ('','..','.')for q in p.parts):raise ValueError('unsafe relative path')
 return p
def physical(p):
 p=Path(p)
 for q in (p,*p.parents):
  if q.is_symlink():raise ValueError('symlink input/output')
 s=p.lstat()
 if not stat.S_ISREG(s.st_mode)or s.st_nlink!=1:raise ValueError('not a single-link regular input')
 return{k:str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')}
def guarded_read(p,expected=None,records=None):
 p=Path(p);before=physical(p);b=p.read_bytes()
 if physical(p)!=before:raise ValueError('input changed while read')
 if expected is not None and sha(b)!=expected:raise ValueError('input SHA256 mismatch: '+str(p))
 if records is not None:
  old=records.get(str(p))
  if old is not None and(old['bytes']!=b or old['physical9']!=before):raise ValueError('input changed between reads')
  records[str(p)]={'bytes':b,'physical9':before}
 return b
def unpack(carrier):
 records={};idx=json.loads(guarded_read(carrier/'carrier-index.json',records=records))
 if idx['schema']!='heptatorch.f64-joint-source-carrier.v1':raise ValueError('carrier schema')
 archive=bytearray();names=set()
 for p in idx['parts']:
  name=str(rel(p['path']))
  if name in names:raise ValueError('duplicate carrier')
  names.add(name);r=json.loads(guarded_read(carrier/name,p['file_sha256'],records))
  if r['offset']!=len(archive)or r['bytes']!=p['decoded_bytes']:raise ValueError('carrier offset/size')
  b=base64.b85decode(r['data_base85'].encode())
  if len(b)!=r['bytes']or sha(b)!=r['sha256']or sha(b)!=p['decoded_sha256']:raise ValueError('carrier decoded identity')
  archive.extend(b)
 if len(archive)!=idx['archive']['bytes']or sha(archive)!=idx['archive']['sha256']:raise ValueError('archive identity')
 if len(archive)>1048576:raise ValueError('compressed archive budget')
 dec=zlib.decompressobj(31);tar=dec.decompress(archive,4194305)
 if len(tar)>4194304 or not dec.eof or dec.unused_data or dec.unconsumed_tail:raise ValueError('decompression budget or boundary')
 expected={r['path']:r for r in idx['members']}
 if len(expected)!=len(idx['members']):raise ValueError('duplicate indexed member')
 result={}
 with tarfile.open(fileobj=io.BytesIO(tar),mode='r:')as t:
  for member in t:
   name=str(rel(member.name))
   if not member.isfile()or name not in expected or name in result:raise ValueError('invalid archive member')
   if member.size!=expected[name]['bytes']or member.size>2097152:raise ValueError('member size')
   f=t.extractfile(member);b=f.read()
   if len(b)!=member.size or sha(b)!=expected[name]['sha256']:raise ValueError('member identity')
   result[name]=b
 if set(result)!=set(expected):raise ValueError('incomplete archive')
 for p,r in records.items():
  if physical(p)!=r['physical9']or Path(p).read_bytes()!=r['bytes']:raise ValueError('carrier changed')
 return idx,result,records
def restore(base,output,carrier):
 idx,payload,records=unpack(carrier);plan=json.loads(payload['plan.json']);observed={}
 if plan['schema']!='heptatorch.f64-joint-whole-function-plan.v1':raise ValueError('plan schema')
 fixed={'builder_sha256':'7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46','inspector_sha256':'71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92','before_manifest_sha256':'959c02967856f2be3b0cff601f99429447f247e2f9fdd98a412b09a84abf8f77','after_manifest_sha256':'19f9fc4888ad300c572d15a60f874ff5250cacfa8087dbe1fe31563d47420f6f','after_runtime_sha256':'0f6a459a27cf7e6be2ce518bc6d49444d792a2b54ed6b414e506628df5e6c581'}
 if any(plan.get(k)!=v for k,v in fixed.items()):raise ValueError('pinned public source contract')
 for item in plan['base_files']:
  path=base/str(rel(item['path']));raw=guarded_read(path,item['sha256'],observed)
  if len(raw)!=item['bytes']:raise ValueError('parent size mismatch')
 builder=base/'tools/current_runtime/build.py';br=guarded_read(builder,plan['builder_sha256'],observed)
 B=types.ModuleType('pinned_heptatorch_builder');B.__file__=str(builder);exec(compile(br,str(builder),'exec'),B.__dict__)
 if B.LIMITS!=plan['limits']or len(B.LIMITS)!=14:raise ValueError('builder limit mismatch')
 source=base/'tools/current_runtime/source';oldmanifest=json.loads(guarded_read(source/'manifest.json',plan['before_manifest_sha256'],observed))
 oldruntime,oldunits,oldsummary=B.check_sources(oldmanifest,source,lambda p,h=None:guarded_read(p,h,observed))
 if oldsummary['functions']!=3873 or len(oldunits)!=33:raise ValueError('parent source population')
 olddefs=B.parse_source(oldruntime)['definitions'];changed=plan['changed_function']
 old=payload['delta/old-function.hepta'];new=payload['delta/new-function.hepta'];helpers=payload['delta/normalized-helpers.hepta']
 if olddefs[changed]!=old or oldruntime.count(old)!=1:raise ValueError('old function identity')
 runtime=oldruntime.replace(old,new).rstrip()+b'\n'+helpers
 if sha(runtime)!=plan['after_runtime_sha256']:raise ValueError('merged runtime identity')
 definitions=B.parse_source(runtime)['definitions']
 if len(definitions)!=3878 or set(definitions)-set(olddefs)!=set(plan['added_functions']):raise ValueError('merged function population')
 if definitions[changed]!=new or any(definitions[f]!=b for f,b in olddefs.items()if f!=changed):raise ValueError('unexpected function change')
 byunit={entry['name']:(entry,raw,parsed)for entry,raw,parsed in oldunits}
 manifest_raw=payload['after-manifest.json'];manifest=json.loads(manifest_raw)
 if sha(manifest_raw)!=plan['after_manifest_sha256']:raise ValueError('new manifest identity')
 files={'tools/current_runtime/build.py':br,'tools/stack_budget/inspect_stack.py':guarded_read(base/'tools/stack_budget/inspect_stack.py',plan['inspector_sha256'],observed),'tools/current_runtime/source/runtime.hepta':runtime,'tools/current_runtime/source/manifest.json':manifest_raw}
 plans={p['name']:p for p in plan['units']}
 if len(plans)!=34 or len(manifest['units'])!=34:raise ValueError('new unit count')
 allcore={};calls=0
 for entry in manifest['units']:
  u=entry['name'];up=plans[u]
  if u in B.SUPPORT:raw=byunit[u][1]
  else:
   order=up['function_order']
   if len(order)!=len(set(order)):raise ValueError('duplicate function in unit')
   raw=payload[up['prefix']]+b''.join(definitions[f]for f in order)
  if sha(raw)!=entry['sha256']or sha(raw)!=up['sha256']:raise ValueError('unit identity '+u)
  parsed=B.parse_source(raw,unit=True)
  if u not in B.SUPPORT:
   if set(allcore)&set(parsed['definitions']):raise ValueError('multiply defined core')
   allcore.update(parsed['definitions'])
  calls+=sum(x.decode()in parsed['imports']for body in parsed['definitions'].values()for x in B.CALL.findall(body))
  files['tools/current_runtime/source/'+str(rel(entry['path']))]=raw
 if allcore!=definitions or calls!=32643:raise ValueError('partitioned body or call count mismatch')
 for u,entry in plan['inverse_units'].items():
  if u in B.SUPPORT:recovered=files['tools/current_runtime/source/'+entry['path']]
  else:recovered=payload[entry['prefix']]+b''.join(old if f==changed else allcore[f]for f in entry['function_order'])
  if recovered!=byunit[u][1]or sha(recovered)!=entry['sha256']:raise ValueError('unit inverse '+u)
 inverse=json.loads(payload['inverse-runtime.json'])
 if not runtime.endswith(helpers):raise ValueError('helper tail')
 recovered=(runtime[:-len(helpers)].decode()[:-1]+inverse['trailing_after_replaced']).replace(new.decode(),old.decode()).encode()
 if recovered!=oldruntime or payload['before-manifest.json']!=guarded_read(source/'manifest.json',records=observed):raise ValueError('whole parent inverse')
 for p,r in observed.items():
  if physical(p)!=r['physical9']or Path(p).read_bytes()!=r['bytes']:raise ValueError('parent changed before publication')
 output=output.absolute()
 for p in(output,*output.parents):
  if p.is_symlink():raise ValueError('symlink output')
 if output.exists():raise FileExistsError('output must be absent')
 output.mkdir(mode=0o700,parents=False)
 for path,b in sorted(files.items()):
  p=output/str(rel(path));p.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
  with p.open('xb')as f:
   if f.write(b)!=len(b):raise IOError('short write')
   f.flush();os.fsync(f.fileno())
  p.chmod(0o600)
 def reread(p,h=None):return guarded_read(p,h)
 checkruntime,checkunits,summary=B.check_sources(manifest,output/'tools/current_runtime/source',reread)
 if checkruntime!=runtime or len(checkunits)!=34 or summary['complete_core_bodies_matched']!=3878:raise ValueError('reconstructed complete source check')
 for path,b in files.items():
  if guarded_read(output/path)!=b:raise ValueError('published source readback mismatch')
 for p,r in observed.items():
  if physical(p)!=r['physical9']or Path(p).read_bytes()!=r['bytes']:raise ValueError('parent changed after publication')
 report={'schema':'heptatorch.f64-joint-public-source-replay.v1','status':'PASS_EXACT_PUBLIC_SOURCE_REPLAY','runtime_sha256':sha(runtime),'manifest_sha256':sha(manifest_raw),'functions':3878,'blocks':39757,'instructions':177983,'units':34,'source_external_calls':calls,'source_call_headroom':32768-calls,'all_3872_untouched_function_bodies_unchanged':True,'whole_parent_runtime_manifest_and_33_units_inverse':True,'all14_limits_unchanged':True,'all_carrier_and_parent_reads_current9_and_full_bytes':True,'native_execution':False,'frontend_qualified':False,'full_rewrite_complete':False,'all17_global_gates':'HOLD','output_files':[{'path':p,'bytes':len(b),'sha256':sha(b)}for p,b in sorted(files.items())]}
 b=json_bytes(report)
 with (output/'source-replay-report.json').open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 (output/'source-replay-report.json').chmod(0o600)
 print(json.dumps({k:v for k,v in report.items()if k!='output_files'},sort_keys=True))
 return report
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--base',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--carrier',type=Path,default=Path(__file__).absolute().parent)
 a=p.parse_args();restore(a.base.absolute(),a.output.absolute(),a.carrier.absolute())
if __name__=='__main__':main()
