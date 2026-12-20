"""Independently bind the fresh cold build to the frozen source, tools and products."""
import hashlib,importlib.util,json,stat,struct
from pathlib import Path
W=Path(__file__).resolve().parent
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def physical(p):
 s=p.lstat();return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 a=physical(p);assert stat.S_ISREG(a[2]);b=p.read_bytes();assert a==physical(p);return b
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 assert read(p)==b
def load(name,p,sha):
 assert pin(read(p))['sha256']==sha
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 out=W/'native-first-v1';old=W/'restored/native-first-v1';src=W/'materialized-source-v1';frozen=W/'restored';report=json.loads(read(out/'build.json'));prior=json.loads(read(old/'build.json'));baseline=json.loads(read(frozen/'frozen/build.json'))
 assert report['status']==prior['status']==baseline['status']=='PASS_NATIVE_BUILD_ONLY'
 assert report['limits']==prior['limits']==baseline['limits']and len(report['limits'])==14
 assert report['all_inputs_unchanged']and report['objects_reused']is False and len(report['units'])==31 and len(report['processes'])==32
 assert all(p['started']and p['exit_code']==0 and p['stdout_EOF']and p['stderr_EOF']and p['stderr_bytes']==0 for p in report['processes'])
 builder=load('peer_frozen_builder',frozen/'candidate/tools/current_runtime/build.py','7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46')
 inspector=load('peer_frozen_inspector',frozen/'candidate/tools/stack_budget/inspect_stack.py','71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92')
 resource=load('peer_original_resource_helpers',frozen/'verify_resources.py','238ddf13154f7a58fed2aaca35f0c5a0555bc46d426025041c280a98fe65da31')
 assert builder.LIMITS==report['limits'];manifest_raw=read(src/'manifest.json');manifest=json.loads(manifest_raw,object_pairs_hook=builder.unique_object)
 runtime,units,sourceproof=builder.check_sources(manifest,src,builder.read_file)
 assert pin(runtime)['sha256']==report['source_sha256']=='d6669f15cb2d25234434ff8ba48c1bcd2339d5c814adedbf8c528eccaafa2a53'
 assert pin(manifest_raw)['sha256']==report['manifest_sha256']=='e63ac98b67b684c4459c64e254f65996a6365eeff3ef0868faa3ad921ed09052'
 assert sourceproof['functions']==3748 and sourceproof['units_planned']==31
 inputs=[]
 for path,want in report['inputs'].items():
  p=Path(path);b=read(p);assert pin(b)==want;inputs.append(dict(path=path,physical=physical(p),mode=stat.S_IMODE(p.stat().st_mode),**pin(b)))
 rows=[];objects=[];views=[];oldsource=frozen/'frozen/original-paths/var/tmp/HeptaTorch-root-original35-NG-direct-v1/actual-v1/candidate/tools/current_runtime/source'
 for entry,source,parsed in units:
  name=entry['name'];b=read(out/(name+'.o'));oldb=read(old/(name+'.o'));assert b==oldb;stored=next(x for x in report['units']if x['name']==name)
  assert pin(b)['sha256']==stored['object_sha256']and pin(source)['sha256']==stored['source_sha256'];calls=resource.relocations(b);assert calls==resource.external_calls(source)
  assert len(b)<=report['limits']['object_bytes'];views.append(inspector.inspect(source,b));objects.append(b)
  row=dict(name=name,source=pin(source),object=pin(b),fresh_object_physical=physical(out/(name+'.o')),whole_object_matches_archived=True,basis_external_calls=resource.external_calls(read(oldsource/entry['path'])),candidate_external_calls=calls,functions_with_imports=len(parsed['signatures']),blocks=parsed['blocks'],instructions=parsed['instructions']);rows.append(row)
  process=next(x for x in report['processes']if x['name']==name);assert pin(b)==dict(bytes=process['stdout_bytes'],sha256=process['stdout_sha256']);assert read(out/(name+'.stderr'))==b''
 stack={k:v for k,v in inspector.longest(views).items()if k!='per_function_path_bytes'};assert stack==report['stack']==prior['stack'];assert stack['maximum_path_bytes']<=report['limits']['stack_path_bytes']and stack['required_stack_bytes']<=report['limits']['stack_bytes']
 link=b'HIACGS01'+struct.pack('<3Q',len(objects),4,0)+b'step'+b''.join(struct.pack('<Q',len(o))+o for o in objects)
 assert link==read(out/'link.request.bin')==read(old/'link.request.bin')and len(link)<=report['limits']['link_bytes']
 image=read(out/'heptatorch');assert image==read(old/'heptatorch')and pin(image)==dict(bytes=13803520,sha256='69b2bb5bab65c6b917da22b7e9f61ba7bf9d07be3ef9fd297d5e6aea73cce39b')
 assert stat.S_IMODE((out/'heptatorch').stat().st_mode)==0o500 and len(image)<=report['limits']['image_bytes'];assert read(out/'link.stderr')==b''
 linkprocess=next(x for x in report['processes']if x['name']=='link');assert pin(image)==dict(bytes=linkprocess['stdout_bytes'],sha256=linkprocess['stdout_sha256'])
 assert sum(r['basis_external_calls']for r in rows)==32382 and sum(r['candidate_external_calls']for r in rows)==32403<=32768
 before=json.loads(read(W/'verification/materialized-before.json'));after=[]
 for row in before:
  p=Path(row['path']);b=read(p);after.append(dict(path=row['path'],relative=row['relative'],physical=physical(p),mode=stat.S_IMODE(p.stat().st_mode),**pin(b)))
 assert before==after;save(W/'verification/materialized-after-build.json',enc(after));save(W/'verification/fresh-build-inputs.json',enc(inputs))
 result=dict(status='PASS_INDEPENDENT_COLD32_AND_COMPLETE33_PRODUCTS',cold_processes=32,units=31,whole_equal_products=33,source=pin(runtime),manifest=pin(manifest_raw),native=pin(image),native_physical=physical(out/'heptatorch'),build=pin(read(out/'build.json')),objects_reused=False,all32_exit0_eof_zero_stderr=True,unchanged14_limits=report['limits'],stack=stack,basis_external_calls=32382,candidate_external_calls=32403,external_call_limit=32768,units_detail=rows,build_inputs=len(inputs),source33_qualified=False,original35_qualified=False,default_image_changed=False,full_pytorch_rewrite_complete=False,old_physical_qualification_transferred=False)
 save(W/'verification/cold-report.json',enc(result));print(json.dumps({k:result[k]for k in('status','cold_processes','units','whole_equal_products','native','build_inputs')},sort_keys=True),flush=True)
if __name__=='__main__':main()
