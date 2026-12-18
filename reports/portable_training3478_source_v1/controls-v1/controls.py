"""Independent physical/source controls. Synthetic fixtures confer no runtime qualification."""
import argparse,copy,hashlib,importlib.util,io,json,lzma,os,re,sys,tarfile
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--package',type=Path,required=True);p.add_argument('--materialized',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir(exist_ok=False)
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
M=load(a.package/'materialize.py','controls_materialize');C=load(a.package/'common.py','controls_custody')
rows=[]
def reject(name,call):
 try:call()
 except (AssertionError,ValueError,FileNotFoundError,NotADirectoryError,tarfile.TarError,lzma.LZMAError)as e:rows.append(dict(name=name,outcome='REJECT',exception=type(e).__name__,message=str(e)));return
 raise AssertionError('negative control accepted: '+name)
def positive(name,call):
 value=call();rows.append(dict(name=name,outcome='PASS',scope='SOURCE_ONLY_OR_EXPLICIT_SYNTHETIC'));return value
lock_raw=(a.package/'inputs.json').read_bytes();lock=C.parse_json(lock_raw)
positive('complete pinned producer bootstrap',lambda:M.bootstrap(a.package,hashlib.sha256(lock_raw).hexdigest()))
reject('incorrect whole lock',lambda:M.bootstrap(a.package,'0'*64))
reject('duplicate JSON key',lambda:C.parse_json(b'{"a":1,"a":2}'))
reject('non-finite JSON',lambda:C.parse_json(b'{"a":NaN}'))
positive('strict JSON bool versus integer',lambda:C.need(not C.same({'a':True},{'a':1}),'strict JSON type'))
for name in ['../escape','/absolute','a/../b','a//b','a\\b','']:
 reject('unsafe path '+repr(name),lambda name=name:C.relative(name))
physical=a.output/'physical';physical.mkdir();file=physical/'original';C.save(file,b'actual small custody input\n',0o644)
raw,first=C.read(file);positive('full physical read',lambda:C.need(raw==b'actual small custody input\n','whole small file'))
reject('wrong size',lambda:C.read(file,dict(bytes=len(raw)+1,sha256=C.pin(raw)['sha256'])))
reject('wrong mode',lambda:C.read(file,mode=0o600))
symlink=physical/'symlink';symlink.symlink_to(file);reject('symlink input',lambda:C.read(symlink))
hard=physical/'hard';os.link(file,hard);reject('multiple-link input',lambda:C.read(file));hard.unlink()
replacement=physical/'replacement';C.save(replacement,raw,0o644);os.replace(replacement,file);_,second=C.read(file)
positive('same bytes new inode cannot inherit physical identity',lambda:C.need(not C.same(first,second),'new inode identity'))
def capsule(name,change=None):
 package=a.output/('synthetic-'+name);package.mkdir();files={'one.txt':{'bytes':1,'sha256':hashlib.sha256(b'x').hexdigest(),'mode':0o644,'git_blob':C.git(b'x'),'origin':{'kind':'explicit_synthetic'}}}
 manifest={'schema':'heptatorch.portable3478.complete-source-capsule.v1','profile':'SOURCE_ONLY','files':files,'file_count':1,'bytes':1,'source_roles':{},'original33_inputs':{},'qualification_transferred':False}
 members=[('one.txt',b'x',0o644,tarfile.REGTYPE,'')]
 if change:change(manifest,members)
 mr=C.json_bytes(manifest);buffer=io.BytesIO()
 with tarfile.open(fileobj=buffer,mode='w',format=tarfile.USTAR_FORMAT)as tar:
  for path,body,mode,kind,link in members+[('capsule-manifest.json',mr,0o644,tarfile.REGTYPE,'')]:
   m=tarfile.TarInfo(path);m.size=len(body);m.mode=mode;m.type=kind;m.linkname=link;tar.addfile(m,io.BytesIO(body))
 full=buffer.getvalue();packed=lzma.compress(full);C.save(package/'part',packed);C.save(package/'capsule-manifest.json',mr)
 lock={'ordered_parts':[dict(index=0,offset=0,path='part',**C.pin(packed),git_blob=C.git(packed))],'archive':C.pin(packed),'uncompressed_tar':C.pin(full),'manifest':C.pin(mr),'file_count':len(files),'raw_bytes':sum(x['bytes']for x in files.values()),'source_roles':{},'original33_inputs':{}}
 output=a.output/('synthetic-output-'+name);output.mkdir()
 return package,output,lock
def exercise(name,change=None,lock_change=None):
 package,out,lk=capsule(name,change)
 if lock_change:lock_change(lk)
 return M.restore(package,out,lk,C)
positive('explicit synthetic complete physical restoration',lambda:exercise('valid'))
reject('boolean part index',lambda:exercise('boolean-index',lock_change=lambda l:l['ordered_parts'][0].update(index=False)))
reject('nonzero first offset',lambda:exercise('gap',lock_change=lambda l:l['ordered_parts'][0].update(offset=1)))
reject('whole Git part mismatch',lambda:exercise('git',lock_change=lambda l:l['ordered_parts'][0].update(git_blob='0'*40)))
reject('whole XZ pin mismatch',lambda:exercise('sha',lock_change=lambda l:l['archive'].update(sha256='0'*64)))
reject('extra complete member',lambda:exercise('extra',lambda d,m:m.append(('extra',b'x',0o644,tarfile.REGTYPE,''))))
reject('duplicate complete member',lambda:exercise('duplicate',lambda d,m:m.append(m[0])))
reject('missing complete member',lambda:exercise('missing',lambda d,m:m.clear()))
def unsafe(d,m):
 row=d['files'].pop('one.txt');d['files']['../escape']=row;m[0]=('../escape',b'x',0o644,tarfile.REGTYPE,'')
reject('traversal after refreshed outer hashes',lambda:exercise('traversal',unsafe))
reject('symlink member after refreshed outer hashes',lambda:exercise('symlink',lambda d,m:m.__setitem__(0,('one.txt',b'x',0o644,tarfile.SYMTYPE,'target'))))
reject('mode differs from entire member manifest',lambda:exercise('mode',lambda d,m:m.__setitem__(0,('one.txt',b'x',0o600,tarfile.REGTYPE,''))))
reject('boolean population count',lambda:exercise('count',lock_change=lambda l:l.update(file_count=True)))
# Verify real final3478 source semantics with the exact original parser/checker basis.
source=a.materialized/'source';module=source/'repository/tools/current_runtime/typed_overlap_training3476_v1'
basis=load(module/'basis-join3470.py','controls_original_basis');checker=load(module/'basis-source-checker.py','controls_original_checker')
runtime=(source/'sources/source3478.hepta').read_bytes();functions=basis.functions(runtime,3478)
positive('entire actual3478 graph and arity',lambda:basis.calls_and_arity(functions))
calls,external,total,arity=basis.calls_and_arity(functions)
mutated=None
for name,body in functions.items():
 for match in re.finditer(rb' = call\((.*?)\)\s+(\{[^\n]*\})',body):
  attrs=json.loads(match[2]);argc=len(match[1].split(b','))if match[1]else 0
  if argc==arity[name]:
   updated=dict(attrs,function=name);changed=body[:match.start(2)]+json.dumps(updated,separators=(',',':')).encode()+body[match.end(2):];mutated=dict(functions);mutated[name]=changed;break
 if mutated:break
assert mutated is not None
reject('real whole3478 self-cycle with valid call arity',lambda:basis.calls_and_arity(mutated))
broken=dict(functions)
name=next(n for n,b in functions.items()if re.search(rb' = call\(',b));body=functions[name];match=re.search(rb' = call\((.*?)\)\s+(\{[^\n]*\})',body);attrs=json.loads(match[2]);argc=len(match[1].split(b','))if match[1]else 0
target=next(n for n,value in arity.items()if value!=argc);attrs['function']=target;broken[name]=body[:match.start(2)]+json.dumps(attrs,separators=(',',':')).encode()+body[match.end(2):]
reject('real whole3478 call arity mismatch',lambda:basis.calls_and_arity(broken))
scope=C.source_only_audit();reject('synthetic forbidden process audit event',lambda:sys.audit('subprocess.Popen','not-executed',[],None,None));assert scope==['subprocess.Popen']
report={'schema':'heptatorch.portable3478.controls.v1','status':'PASS_SOURCE_AND_CUSTODY_CONTROLS_ONLY','positive':sum(x['outcome']=='PASS'for x in rows),'rejections':sum(x['outcome']=='REJECT'for x in rows),'rows':rows,'synthetic_cases_explicit':True,'synthetic_audit_event_only':True,'native_or_Torch_or_compiler_executed':False,'qualification_transferred':False}
C.save(a.output/'report.json',C.json_bytes(report));print(json.dumps({k:v for k,v in report.items()if k!='rows'},sort_keys=True),flush=True)
