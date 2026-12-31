import ast,base64,hashlib,io,json,lzma,tarfile,time
from pathlib import Path,PurePosixPath
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def inverse(j,n):
 a=j['before']['whole_utf8'];z=j['after']['whole_utf8'];assert pin(a.encode())==j['before']['pin'] and pin(z.encode())==j['after']['pin'] and len(j['edits'])==n;f=a
 for e in j['edits']:assert f.count(e['before'])==1;f=f.replace(e['before'],e['after'])
 assert f==z
 for e in reversed(j['edits']):assert f.count(e['after'])==1;f=f.replace(e['after'],e['before'])
 assert f==a;return a,z
start=time.monotonic();root=Path(__file__).parent;x=json.loads((root/'INPUT.json').read_bytes());by={}
for r in x['files']:
 b=r['content'].encode();assert pin(b)=={k:r[k]for k in('bytes','sha256')} and git(b)==r['sha'] and r['path']not in by;by[r['path']]=b
 if r['path'].endswith('.py'):ast.parse(b)
assert len(by)==32 and sum(map(len,by.values()))==735020
p='tools/current_runtime/scalar_result_contract_v1/runtime-readback-ci-v1/';f='tools/current_runtime/scalar_result_contract_v1/live-family-reader-v1/';q='reports/scalar_result_contract_v1/runtime-readback-ci-preflight-v1/'
a,z=inverse(json.loads(by[f+'COMPLETE_BASE_CONTEXT_REPAIR_INVERSE.json']),2);assert git(a.encode())=='a5c0c490818db423c445332c2290e137b46ac797' and z.encode()==by[f+'families.py']
parts=json.loads(by[q+'PARTS.json']);census=json.loads(by[q+'CENSUS.json']);archive=b''
for r in parts['parts']:
 b=by[q+'transport/'+r['name']];assert pin(b)=={k:r[k]for k in('bytes','sha256')} and git(b)==r['git_blob_sha'];j=json.loads(b);d=base64.b64decode(j['base64'],validate=True);assert j['index']==r['index'] and j['offset']==r['offset']==len(archive) and pin(d)==r['decoded']==j['decoded'];archive+=d
assert pin(archive)==parts['archive']==census['archive'];dec=lzma.LZMADecompressor();raw=dec.decompress(archive);assert dec.eof and not dec.unused_data
expected={r['path']:r for r in census['members']};assert len(expected)==len(census['members'])==131;seen=set();total=0;relations=[];terminals={}
with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as tar:
 for info in tar:
  name=PurePosixPath(info.name);assert info.isfile() and str(name)==info.name and not name.is_absolute() and '..'not in name.parts and info.name in expected and info.name not in seen
  b=tar.extractfile(info).read();r=expected[info.name];assert pin(b)=={k:r[k]for k in('bytes','sha256')} and git(b)==r['git_blob_sha'] and len(b)==info.size;seen.add(info.name);total+=len(b)
  if info.name.endswith('/WHOLE_RESOURCE_INVERSE.json'):
   a,z=inverse(json.loads(b),1);assert a.encode()==by[p+'basis/ORIGINAL_CI_CONTROLLER.py'];aa=ast.parse(a).body;zz=ast.parse(z).body;assert len(aa)==len(zz) and [getattr(n,'name',None)for n,m in zip(aa,zz)if ast.dump(n,include_attributes=False)!=ast.dump(m,include_attributes=False)]==['observe_limits'];relations.append({'path':info.name,'edits':1})
  if info.name.endswith('/COMPLETE_FORMAL_READER_INVERSE.json'):
   a,z=inverse(json.loads(b),8);assert a.encode()==by[p+'basis/ORIGINAL_ACTUAL_FORMAL_READER.py'];af={n.name:ast.dump(n,include_attributes=False)for n in ast.parse(a).body if isinstance(n,ast.FunctionDef)};zf={n.name:ast.dump(n,include_attributes=False)for n in ast.parse(z).body if isinstance(n,ast.FunctionDef)};assert set(af)==set(zf) and all(af[n]==zf[n]for n in af if n!='main');m="   source=obj('source/REPORT.json')['source_result'];";e="   report.update(status='PASS_COMPLETE_FORMAL_CAPTURE_AND_UNCHANGED_MACHINE_ALGORITHM_REPLAY'";assert a[a.index(m):a.index(e)]==z[z.index(m):z.index(e)];relations.append({'path':info.name,'edits':8})
  if info.name.endswith('/TERMINAL.json'):terminals[info.name]=json.loads(b)
assert seen==set(expected) and total==census['decoded_bytes']==2279587 and len(relations)==4
workflow=json.loads(by[p+'scalar-result-runtime-readback.yml']);assert by[p+'scalar-result-runtime-readback.yml']==by['.github/workflows/scalar-result-runtime-readback.yml'] and workflow['permissions']=={'contents':'read','actions':'read'}
tree=ast.parse(by[p+'basis/ORIGINAL_CI_CONTROLLER.py']);child=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='child');assert not any(isinstance(n,ast.Name)and n.id=='WALL_SECONDS'for n in ast.walk(child))
report={'schema':'heptatorch.root.scalar-complete-readback-ci-review.v1','status':'PASS_COMPLETE_SOURCE_INVERSES_AND_ALL_PREFLIGHT_ARCHIVE_MEMBERS','elapsed_seconds':time.monotonic()-start,'payloads':len(by),'payload_bytes':sum(map(len,by.values())),'parent_preconditions':x['preconditions'],'family_edits':2,'archive':pin(archive),'archive_members':len(seen),'decoded_member_bytes':total,'full_original_relations':relations,'actual_preserved_terminals':terminals,'all_member_full_body_SHA_Git_EOF_checked':True,'read_only_workflow':True,'original_child_has_no_extra_600_deadline':True,'inner_seconds':1500,'outer_seconds':1800,'aggregate_memory_bytes':4294967296,'native_executed':False,'formal_outer_readback_executed_here':False,'runtime_qualified':False,'production_registry_changed':False}
body=(json.dumps(report,indent=2,sort_keys=True)+'\n').encode();(root/'REPORT.json').write_bytes(body);assert(root/'REPORT.json').read_bytes()==body;print(json.dumps({'status':report['status'],'seconds':report['elapsed_seconds'],'members':len(seen),'bytes':total,'report':pin(body)}))
