#!/usr/bin/env python3
"""Read exact complete source relations and installed client; no application execution."""
import argparse,ast,hashlib,json,stat,time,traceback
from pathlib import Path
def need(x,m):
 if not x:raise AssertionError(m)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def read(p,w=None):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),'ordinary complete input')
 before=tuple(getattr(s,k)for k in('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))
 b=p.read_bytes();a=p.lstat();need(before==tuple(getattr(a,k)for k in('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))and len(b)==s.st_size,'stable whole input')
 if w is not None:need(pin(b)==w,'exact whole input '+str(p))
 return b
def assignments(text):
 return{n.targets[0].id:ast.literal_eval(n.value)for n in ast.parse(text).body if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)}
def definitions(text):
 tree=ast.parse(text);return{n.name:ast.get_source_segment(text,n)for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef,ast.AsyncFunctionDef))}
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--controls',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 a.output.mkdir(parents=True,exist_ok=False);start=time.monotonic();cpu=time.process_time();report=dict(status='FAIL',native_executed=False,Torch_executed=False,source_VM_executed=False)
 try:
  need(a.controls.is_absolute()and a.output.is_absolute(),'absolute roles')
  manifest=json.loads(read(a.controls/'FIXED_INPUTS.json'));data={name:read(a.controls/name,p)for name,p in manifest['files'].items()}
  rel=json.loads(data['COMPLETE_CONTROL_RELATIONS.json']);need([x['role']for x in rel['files']]==['worker','outer','preparer'],'complete three roles')
  names=dict(worker='CHECK_NATIVE_SGD20.py',outer='RUN_NATIVE_SGD20_ONCE.py',preparer='PREPARE_NATIVE_SGD20_REQUEST.py');expected=dict(worker=3,outer=1,preparer=11);rows=[]
  for item in rel['files']:
   role=item['role'];before=item['before'];after=item['after']
   need(pin(before.encode())==item['before_pin']and pin(after.encode())==item['after_pin']and data[names[role]]==after.encode(),'entire original/new controller')
   need(len(item['edits'])==expected[role],'exact edit population')
   rebuilt=before
   for e in item['edits']:need(rebuilt.count(e['before'])==1,'unique forward edit');rebuilt=rebuilt.replace(e['before'],e['after'],1)
   need(rebuilt==after,'whole forward equals candidate')
   for e in reversed(item['edits']):need(rebuilt.count(e['after'])==1,'unique inverse edit');rebuilt=rebuilt.replace(e['after'],e['before'],1)
   need(rebuilt==before,'whole inverse equals original')
   compile(before,'original-'+role,'exec');compile(after,'new-'+role,'exec')
   bd,ad=definitions(before),definitions(after);need(set(bd)==set(ad),'all complete definition names retained')
   changed=[n for n in bd if bd[n]!=ad[n]];allowed={'worker':['process_identity'],'outer':['process_identity'],'preparer':['verify_native','main']}[role]
   need(set(changed)==set(allowed),'only declared complete definitions change')
   rows.append(dict(role=role,before=item['before_pin'],after=item['after_pin'],edits=len(item['edits']),definitions=len(bd),changed_definitions=changed,all_other_complete_definitions_byte_identical=True,full_forward_and_inverse=True))
  w=rel['files'][0];oldassign,newassign=assignments(w['before']),assignments(w['after'])
  for key in('CASES','REFERENCE','FIELDS','LABELS','GROUPS','ORIGINAL14','FORBIDDEN_IMAGES'):need(enc(oldassign[key])==enc(newassign[key]),'exact original case/reference/numerical/protocol/limit '+key)
  need(newassign['OPTIM']==tuple(newassign['CLIENT_PINS']['optim.py']),'matching two explicit client pins')
  need(len(newassign['CLIENT_PINS'])==14,'complete original client14')
  for name,p in oldassign['CLIENT_PINS'].items():
   if name!='optim.py':need(enc(p)==enc(newassign['CLIENT_PINS'][name]),'other13 original pins unchanged')
  proc=json.loads(data['ORIGINAL_PROC_RACE_RELATIONS.json'])
  original_proc_edit=w['edits'][0]
  need(original_proc_edit==rel['files'][1]['edits'][0],'same explicit process disappearance repair')
  need("except (FileNotFoundError, ProcessLookupError):"in original_proc_edit['after']and "raw = Path('/proc', str(pid), 'stat').read_text()"in original_proc_edit['before'],'narrow original proc-read boundary')
  client=Path(manifest['client'])/'heptatorch';need({p.name for p in client.glob('*.py')}==set(newassign['CLIENT_PINS']),'all14 installed source files')
  clientrows=[]
  for name,wanted in sorted(newassign['CLIENT_PINS'].items()):
   b=read(client/name);need((len(b),pin(b)['sha256'])==tuple(wanted),'whole installed client '+name);compile(b,str(client/name),'exec');clientrows.append(dict(name=name,content=pin(b)))
  oldopt=data['ORIGINAL_OPTIM.py'].decode();newopt=read(client/'optim.py',manifest['installed_optim']).decode()
  od,nd=definitions(oldopt),definitions(newopt);need(od['SGD']==nd['SGD'],'entire installed SGD class unchanged')
  need(set(od)==set(nd),'same original top-level client definitions')
  altered=[k for k in od if od[k]!=nd[k]];need(altered==['Adam'],'only previously published Adam gate differs')
  report.update(status='PASS_COMPLETE_CONTROL_INVERSES_AND_INSTALLED_CLIENT_ONLY',control_relations=rows,edit_count=sum(x['edits']for x in rows),client=clientrows,installed_SGD_class_complete_byte_equal=True,other13_client_complete_pins_equal=True,installed_optim=pin(newopt.encode()),original_optim=pin(oldopt.encode()),unchanged_original_numerical_and_protocol_constants=['CASES','REFERENCE','FIELDS','LABELS','GROUPS','ORIGINAL14','FORBIDDEN_IMAGES'],original_resources=manifest['original_resources'],scope='Static complete source/AST and actual installed client bytes only; no numerical, native or process-fixture execution.')
 except BaseException as e:report['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
 raw=enc(report);p=a.output/'REPORT.json'
 with p.open('xb')as f:need(f.write(raw)==len(raw),'complete create-only report')
 need(p.read_bytes()==raw,'whole report readback')
 print(json.dumps({k:report.get(k)for k in('status','edit_count','CPU_seconds','wall_seconds','failure')},sort_keys=True),flush=True)
 return int(report['status']!='PASS_COMPLETE_CONTROL_INVERSES_AND_INSTALLED_CLIENT_ONLY')
if __name__=='__main__':raise SystemExit(main())
