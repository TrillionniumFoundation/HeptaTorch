"""Whole ready27, all original helpers and actual local publication boundaries."""
import ast,base64,copy,hashlib,json,os,subprocess,sys,tempfile,zlib
from pathlib import Path
W=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def definitions(b):
 lines=b.splitlines(keepends=True)
 return{n.name:b''.join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(b).body if isinstance(n,ast.FunctionDef)}
def load_functions(raw):
 nodes=[]
 for n in ast.parse(raw).body:
  if isinstance(n,ast.Expr)and isinstance(n.value,ast.Call)and isinstance(n.value.func,ast.Name)and n.value.func.id=='need':break
  if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef,ast.Assign)):nodes.append(n)
 scope={'__name__':'pure_exact_installer_predicates','__file__':str(W/'installation/INSTALL.py')}
 exec(compile(ast.fix_missing_locations(ast.Module(body=nodes,type_ignores=[])),'whole-original-installer-definitions','exec',dont_inherit=True,optimize=0),scope)
 return scope
def fs_child(scenario,out):
 import resource,signal
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(256<<20,256<<20));signal.alarm(30)
 raw=(W/'installation/INSTALL.py').read_bytes();scope=load_functions(raw);q=json.loads((W/'installation/INSTALL_REQUEST.json').read_bytes());files=scope['decode_payload'](q);scope['check_control_relations'](files)
 out=Path(out);out.parent.mkdir(parents=True,exist_ok=True)
 if scenario=='existing':out.mkdir();(out/'sentinel').write_bytes(b'existing immutable output')
 elif scenario=='symlink':target=out.with_name(out.name+'-target');target.mkdir();out.symlink_to(target,target_is_directory=True)
 scope.update(out=out,phase='prepare');sys.addaudithook(scope['audit'])
 if scenario!='fresh':
  before={p.name:p.read_bytes()for p in out.iterdir()if p.is_file()}
  try:scope['need'](out.is_absolute()and out.parent.is_dir()and out.parent.resolve(strict=True)==out.parent and not os.path.lexists(out),'new exact control directory only')
  except ValueError as e:
   assert str(e)=='new exact control directory only';assert before=={p.name:p.read_bytes()for p in out.iterdir()if p.is_file()};print(json.dumps(dict(status='PASS_REFUSED_WITHOUT_OUTPUT_CHANGE',scenario=scenario,message=str(e)),sort_keys=True));return
  raise AssertionError('existing output accepted')
 scope['need'](out.is_absolute()and out.parent.is_dir()and out.parent.resolve(strict=True)==out.parent and not os.path.lexists(out),'new exact control directory only')
 scope['phase']='publish';out.mkdir(mode=0o700)
 written={n:scope['put'](out/n,b)for n,b in sorted(files.items())}
 for n,r in written.items():assert scope['read'](r['path'],r)==files[n]
 scope['tree'](out,{n:pin(b)for n,b in files.items()});scope['finish_watch']()
 first=next(iter(files));old=(out/first).read_bytes()
 try:scope['put'](out/first,b'overwrite')
 except FileExistsError:pass
 else:raise AssertionError('existing member overwritten')
 assert (out/first).read_bytes()==old
 outside=out.parent/'forbidden-outside-output'
 try:scope['put'](outside,b'escape')
 except ValueError:pass
 else:raise AssertionError('outside write accepted')
 assert not outside.exists();scope['tree'](out,{n:pin(b)for n,b in files.items()});scope['finish_watch']()
 print(json.dumps(dict(status='PASS_ALL27_REAL_PUBLICATION_AND_REFUSALS',scenario=scenario,files=len(files),bytes=sum(map(len,files.values())),all_files_whole_readback=True,existing_member_not_overwritten=True,outside_write_refused=True),sort_keys=True))
def main():
 P=W/'installation';raw=(P/'INSTALL.py').read_bytes();scope=load_functions(raw);q=json.loads((P/'INSTALL_REQUEST.json').read_bytes());files=scope['decode_payload'](q);request,syntax,SB=scope['check_control_relations'](files)
 assert len(files)==27
 for n,b in files.items():assert b==(P/n).read_bytes()if n=='FROZEN_SOURCE_PREPARATION_PROOF.json'else b==(W/'ready'/n).read_bytes()
 launch=json.loads((P/'INSTALL_LAUNCH.json').read_bytes());assert launch['args']==['-I','-S','-B','-c',raw.decode()]and launch['stdin'].encode()==(P/'INSTALL_REQUEST.json').read_bytes()
 assert launch['timeout_seconds']==35 and launch['memory_max_bytes']==268435456 and launch['nice']==19
 assert scope['inverse_whole'](json.loads((P/'INSTALL_WHOLE_INVERSE.json').read_bytes()))==((W/'original/INSTALL.py').read_bytes(),raw)
 old=definitions((W/'original/INSTALL.py').read_bytes());new=definitions(raw);names=['alarm','need','pin','enc','read','put','tree','finish_watch','allowed_path','audit','inverse_whole'];assert all(old[n]==new[n]for n in names)
 failures=[]
 def reject(name,call):
  try:call()
  except(AssertionError,ValueError,KeyError,TypeError,UnicodeError,zlib.error)as e:failures.append(dict(name=name,type=type(e).__name__,message=str(e)));return
  raise AssertionError('accepted '+name)
 for key,value in [('root',q['root']+'-other'),('schema','other')]:
  bad=copy.deepcopy(q);bad[key]=value;reject(key,lambda b=bad:scope['decode_payload'](b))
 for key in q['resources']:
  bad=copy.deepcopy(q);bad['resources'][key]+=1;reject('original install budget '+key,lambda b=bad:scope['decode_payload'](b))
 package=json.loads(zlib.decompress(base64.b64decode(q['package']['data_base64'])))
 def packed(data,tail=b''):
  bad=copy.deepcopy(q);decoded=enc(data);z=zlib.compress(decoded,9)+tail;bad['package']=dict(compressed=pin(z),decoded=pin(decoded),data_base64=base64.b64encode(z).decode());return bad
 for tail in(b'junk',zlib.compress(b'{}')):
  bad=packed(package,tail);reject('trailing or second zlib stream',lambda b=bad:scope['decode_payload'](b))
 data=copy.deepcopy(package);del data['files']['COMPLEX_COPY_SOURCE_BINDING.py'];bad=packed(data);reject('missing full source binder',lambda:scope['decode_payload'](bad))
 data=copy.deepcopy(package);data['files']['../outside']=data['files'].pop('COMPLEX_COPY_SOURCE_BINDING.py');bad=packed(data);reject('path escape substituted member',lambda:scope['decode_payload'](bad))
 for repin in(False,True):
  data=copy.deepcopy(package);v=data['files']['COMPLEX_COPY_SOURCE_BINDING.py'];v['whole_utf8']+='\n'
  if repin:v.update(pin(v['whole_utf8'].encode()))
  bad=packed(data);reject('changed whole member repin='+str(repin),lambda b=bad:scope['decode_payload'](b))
 def mutation(name,file,change):
  bad=dict(files);v=json.loads(bad[file]);change(v);bad[file]=enc(v);reject(name,lambda:scope['check_control_relations'](bad))
 mutation('no native qualification','REQUEST.ready.json',lambda v:v.update(qualification=True))
 mutation('original600 bound','REQUEST.ready.json',lambda v:v['resource'].update(timeout_seconds=601))
 mutation('source job may not be inherited','REQUEST.ready.json',lambda v:v.update(actual_source_job='old'))
 mutation('all71 cumulative edits','COMPLETE_CONTROLLER_INVERSE.json',lambda v:v['edits'].pop())
 mutation('original3 whole compute blocks','COMPLETE_CONTROLLER_INVERSE.json',lambda v:v['preserved_blocks'][1].update(whole_utf8=''))
 mutation('whole source inverse','SOURCE_BINDING_WHOLE_INVERSE.json',lambda v:v['after'].update(sha256='0'*64))
 mutation('exact ready launch stdin','LAUNCH.ready.json',lambda v:v.update(stdin=v['stdin']+'\n'))
 mutation('original nice0','LAUNCH.ready.json',lambda v:v.update(nice=19))
 mutation('no introduced CPU quota','LAUNCH.ready.json',lambda v:v.update(cpu_quota_percent=100))
 mutation('all original61 parent edits','PARENT_COMPLETE_CONTROLLER_INVERSE.json',lambda v:v['edits'].pop())
 fs=[];temporary=Path(tempfile.mkdtemp(prefix='complex-copy-cold-install-check-'))
 for scenario in('fresh','existing','symlink'):
  cmd=[sys.executable,'-I','-S','-B',str(Path(__file__).resolve()),'--fs',scenario,str(temporary/scenario)]
  p=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=35,check=False)
  (P/('FS_'+scenario+'.stdout')).write_bytes(p.stdout);(P/('FS_'+scenario+'.stderr')).write_bytes(p.stderr)
  assert p.returncode==0 and not p.stderr,(scenario,p.returncode,p.stderr)
  fs.append(dict(scenario=scenario,argv=cmd,exit_code=p.returncode,stdout=pin(p.stdout),stderr=pin(p.stderr),result=json.loads(p.stdout)))
 complete=json.loads((W/'LOCAL_COMPLETE_SOURCE_BINDING_CHECK.json').read_bytes());assert complete['status']=='PASS_ALL_FIVE_COMPLETE110_PRODUCTION_SOURCE_BINDINGS'
 report=dict(schema='r54.copy112-complex-logical-not.exact-ready27-install-local-check.v1',status='PASS_ALL27_READY_CONTROLS_AND_CREATE_ONLY_FILESYSTEM',files=len(files),bytes=sum(map(len,files.values())),python_AST_and_compile=syntax,installer=pin(raw),original11_helpers={n:pin(old[n])for n in names},installer_inverse_steps=7,whole71_controller_edits=True,whole3_computational_blocks=True,genuine_source_job=request['actual_source_job'],complete_actual_five_source_binding=pin((W/'LOCAL_COMPLETE_SOURCE_BINDING_CHECK.json').read_bytes()),negative_count=len(failures),negative_results=failures,actual_local_filesystem=fs,local_scope='Complete production payload decoder and control relation checker; original filesystem publication/read/audit functions executed on all27 exact bytes in fresh temporary directories. Complete H tool-authority payload stage is reserved for actual installation.',actual_tool_authority_H_recheck_executed_locally=False,actual_H_filesystem_reobserved=False,H_operations=0,new_original65_execution=None,new_native=None,original112_native_qualification=None)
 (P/'LOCAL_INSTALL_CHECK.json').write_bytes(enc(report));print(json.dumps(dict(status=report['status'],files=27,AST=len(syntax),negative_count=len(failures),real_filesystem_cases=len(fs)),sort_keys=True))
if __name__=='__main__':
 if len(sys.argv)>1:assert sys.argv[1]=='--fs';fs_child(sys.argv[2],sys.argv[3])
 else:main()
