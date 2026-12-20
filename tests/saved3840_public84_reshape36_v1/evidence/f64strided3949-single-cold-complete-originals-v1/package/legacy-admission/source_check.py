"""Complete3840 source gate, preserving the unchanged full3838 gate and native reader."""
from pathlib import Path
import ast,hashlib,importlib.util,json,stat
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(s):return [s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def function(raw,name):return ast.get_source_segment(raw,next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)and n.name==name)).encode()
def inverse(before,after,d):
 need(pin(before)==d.get('original',d.get('before'))and pin(after)==d.get('derived',d.get('after')),'whole inverse input identities');value=before
 for e in d['changes']:
  a,b=e['before'].encode(),e['after'].encode();need(value.count(a)==e['count'],'whole forward occurrence count');value=value.replace(a,b)
 need(value==after,'entire forward derived source')
 for e in reversed(d['changes']):
  a,b=e['before'].encode(),e['after'].encode();need(value.count(b)==e['count'],'whole reverse occurrence count');value=value.replace(b,a)
 need(value==before,'entire original source recovered')
def native_block(before,after):
 edits=[('capacity["external_call_sites"]==31568','capacity["external_call_sites"]==31609'),('summary["complete_core_bodies_matched"]==3634','summary["complete_core_bodies_matched"]==3636')]
 value=before
 for a,b in edits:need(value.count(a)==1,'one exact original native census clause');value=value.replace(a,b)
 need(value==after,'entire original native reader with only two observed census fields')
 for a,b in reversed(edits):need(value.count(b)==1,'one exact reverse census clause');value=value.replace(b,a)
 need(value==before,'entire original native reader recovered');return dict(before=pin(before.encode()),after=pin(after.encode()),changes=[dict(before=a,after=b,count=1)for a,b in edits])
def request_controls(E,data):
 raw=data['actual-source-request.json'];need(pin(raw)==dict(bytes=1376,sha256='8e38b51927bd2e43d8a2142b615e689c890f1fa0496af6925c59111bd621899f'),'entire actual9420 source request fixture')
 request=json.loads(raw);argv=request['argv'];source_root=Path(argv[-1]);runtime=Path(argv[4]).parent
 roots=dict(zip(('previous_source_root','previous_build_root','basis','previous_source_package','previous_admission_package','previous_admission_report','original_projection_package','canonical','source_root'),map(Path,argv[6::2]),strict=True))
 need(E.validate_source_request(request,source_root,runtime,roots)==argv,'actual23-argument four-key request accepted')
 refused=[]
 def reject(name,bad):
  try:E.validate_source_request(bad,source_root,runtime,roots)
  except (ValueError,KeyError,TypeError):refused.append(name)
  else:raise ValueError('bad current source request accepted '+name)
 def copy():return json.loads(raw)
 for seconds in(1199,1201,1200.0):
  bad=copy();bad['timeout_seconds']=seconds;reject('timeout-'+repr(seconds),bad)
 bad=copy();bad['extra']=0;reject('extra-key',bad)
 bad=copy();bad.pop('cwd');reject('missing-cwd',bad)
 bad=copy();bad['cwd']+='/other';reject('wrong-cwd',bad)
 bad=copy();bad['original_supervisor']['sha256']='0'*64;reject('supervisor',bad)
 for index,value in[(0,'python3'),(2,'-s'),(4,'relative.py'),(5,'--parent'),(6,'/different'),(22,'/different/output')]:
  bad=copy();bad['argv'][index]=value;reject('argv-'+str(index),bad)
 bad=copy();bad['argv'].append('extra');reject('extra-argument',bad)
 bad=copy();bad['argv'][5],bad['argv'][7]=bad['argv'][7],bad['argv'][5];reject('flag-order',bad)
 need(len(refused)==15,'all15 current source request negative controls');return dict(actual=pin(raw),negative_controls=refused)
def validate():
 lock_raw=(HERE/'source-lock.json').read_bytes();lock=json.loads(lock_raw);rows=lock['files'];names={r['path']for r in rows}|{'source-lock.json'}
 need(lock['schema']=='heptatorch.saved3840.complete-admission-source.v1'and len(rows)==77 and len(names)==78 and len(rows)+1==len(names)and not any(p.is_symlink()for p in HERE.rglob('*'))and{p.relative_to(HERE).as_posix()for p in HERE.rglob('*')if p.is_file()}==names,'entire declared closed current and original packages')
 data={};pins={}
 for name in sorted(names):
  p=HERE/name;s=p.lstat();raw=p.read_bytes();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644 and ident(s)==ident(p.lstat())and len(raw)==s.st_size,'whole ordinary0644 source '+name);data[name]=raw;pins[name]=pin(raw)
  if p.suffix=='.py':ast.parse(raw)
 for row in rows:need(pins[row['path']]=={k:row[k]for k in('bytes','sha256')}and row['mode']==0o644,'whole declared source pin')
 parent=load(HERE/'basis3838/source_check.py','saved3840_entire_unchanged3838_source_gate').validate();need(parent['source_files']==38,'entire original38 source package')
 before,after=data['basis3838/admission.py'],data['admission.py'];record=json.loads(data['admission-inverse.json']);inverse(before,after,record)
 old,new=before.decode(),after.decode();oldE=data['basis3838/source_evidence.py'].decode();newE=data['source_evidence.py'].decode()
 for name in('need','pin','ident','load','explicit_functions','original_adapter_controls'):need(function(old,name)==function(new,name),'whole unchanged original native helper '+name)
 preflight=json.loads(data['preflight-inverse.json']);inverse(function(oldE,'validate_preflight'),function(newE,'validate_preflight'),preflight)
 block=old[old.index(' adapter_lock=json.loads('):old.index(' expected_pair_inputs=')]
 newfunc=function(newE,'verify_projection_records').decode();derived=newfunc[newfunc.index(' adapter_lock=json.loads('):newfunc.index(' return dict(original=projection')]
 projection=json.loads(data['projection-reader-inverse.json']);inverse(block.encode(),derived.encode(),projection)
 need(function(old,'original_adapter_controls')==function(newE,'original_adapter_controls'),'all six original projection negative controls unchanged')
 marker=' partition_root=build_root/"partition";';stop=' phases=[]'
 old_native=old[old.index(marker):old.index(stop,old.index(marker))];new_native=new[new.index(marker):new.index(stop,new.index(marker))];native=native_block(old_native,new_native)
 controls=[]
 def reject(name,fn):
  try:fn()
  except (ValueError,KeyError,TypeError):controls.append(name)
  else:raise ValueError('invalid source accepted '+name)
 reject('current-J-byte',lambda:inverse(before,after+b'\n',record));reject('original-J-byte',lambda:inverse(before+b'\n',after,record))
 for name,key in [('J-count','count'),('J-edit','after')]:
  bad=json.loads(data['admission-inverse.json']);bad['changes'][0][key]=bad['changes'][0][key]+(1 if key=='count'else' ');reject(name,lambda bad=bad:inverse(before,after,bad))
 for name,body in [('old-core',new_native.replace('==3636','==3634')),('wrong-calls',new_native.replace('==31609','==31608')),('extra-native-byte',new_native+' ')]:reject(name,lambda body=body:native_block(old_native,body))
 oldJ=load(HERE/'basis3838/admission.py','saved3840_original_J_constants');J=load(HERE/'admission.py','saved3840_new_J_constants');E=load(HERE/'source_evidence.py','saved3840_new_source_reader')
 need(J.SOURCE==E.SOURCE and J.PROJECTED==E.PROJECTED and J.ORIGINAL_PROJECTED==E.ORIGINAL_PROJECTION and J.PROJECTION_LOCK==E.PROJECTION_LOCK and J.SOURCE_EVIDENCE==pin(data['source_evidence.py']),'all complete current identity bindings')
 need(J.LIMITS==E.LIMITS==oldJ.LIMITS and J.BAD==E.BAD==oldJ.BAD and J.LINKER_DERIVATION==oldJ.LINKER_DERIVATION and J.BASIS_LOCK==oldJ.BASIS_LOCK,'all original limits and linker/failed-process predicates')
 paths=[n.right.value for n in ast.walk(ast.parse(new))if isinstance(n,ast.BinOp)and isinstance(n.op,ast.Div)and isinstance(n.left,ast.Name)and n.left.id=='HERE'and isinstance(n.right,ast.Constant)and isinstance(n.right.value,str)]
 need(len(paths)==4 and set(paths)=={'source_check.py','source_evidence.py','basis3838/admission.py','basis3838/basis3837/basis-lock.json'}and all(n in data for n in paths),'all four exact local reader paths physically closed')
 need(data['run_admission.py']==data['basis3838/run_admission.py'],'whole original no-process standalone CLI')
 stage=load(HERE/'runtime/source_stage.py','saved3840_whole_runtime_package');need(stage.package(lambda p:p.read_bytes())==E.RUNTIME_LOCK,'entire original30 production closure');builder=stage.native_inverse(lambda p:p.read_bytes())
 need({n:pin(data['runtime/native-package/'+n])for n in J.CONTROLLERS}==J.CONTROLLERS,'all four actual native source identities')
 current_requests=request_controls(E,data)
 for name,raw in data.items():need((HERE/name).read_bytes()==raw,'every complete source reread unchanged')
 return dict(schema='heptatorch.saved3840.complete-admission-source-check.v1',status='PASS_COMPLETE_SOURCE_PACKAGE_AND_WHOLE_PARENT_INVERSES_ONLY',files=pins,source_files=len(names),complete_original3838_source_gate=parent,whole_admission_edits=len(record['changes']),whole_preflight_inverse=preflight,whole_projection_reader_inverse=projection,whole_original_native_reader_inverse=native,all_original14_limits_preserved=True,all_original800_controls_preserved=True,whole_original_CLI_unchanged=True,complete_original30_production_source=True,native_controller_inverse=builder,current_source_request_controls=current_requests,negative_controls=controls,new_native_executed=False,Torch_executed=False,numeric_qualification_granted=False)
