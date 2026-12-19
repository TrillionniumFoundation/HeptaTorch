#!/usr/bin/env python3
"""Reexecute the complete physical parent admission, then derive the exact3840 source."""
import argparse,ast,contextlib,gc,hashlib,importlib.util,io,json,os,runpy,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=12576479,sha256="59845fcaf77e9e1577d073106f699ef53fd3014a963938d713d8aed438c40dec")
SOURCE=dict(bytes=12592828,sha256="215c7185138cf782728dc0a919b3ff32193a6bf105134c28cb40fe72998daca1")
PROJECTION_LOCK=dict(bytes=2889,sha256="9fa5a8e17cfb2dbc16c69b5a5354537758c07702511d574f44b90dd0ffedc9c0")
PARENT_J=dict(bytes=38911,sha256="d759c182d7fe47d7e920d2bbf407c34f1edce8848443477761d6fd2a8fdd4821")
PARENT_J_LOCK=dict(bytes=7292,sha256="4eb34cf5bc45cdabb5382e3ac1f31525c5e9fd7a83c8e69d72b8ffb8e9dfa75f")
PARENT_REPORT=dict(bytes=3249894,sha256="58814b0b77d3fc0de6f78347e5dde1572c70c2fcfe540ee420ff1898461e826f")
PARENT_BINDING=dict(bytes=3710,sha256="8f8bf0fb74a632e0dd5ba5aeb611418bde7b32231d06c0e86e2363c06a591d07")
CANONICAL=dict(bytes=2664217,sha256="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c")
OLD_PROJECTION_LOCK=dict(bytes=2889,sha256="8d13ac2cbea9993c80e0f601d2afb78adc29f7d22e1e6851fddf7c1c3f8c2600")

def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(s):return [s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def save(p,raw):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(raw)
 p.chmod(0o644);need(p.read_bytes()==raw,'whole output readback')
def module(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m

def package(read):
 need(not any(p.is_symlink()for p in HERE.rglob('*')),'no package symlinks')
 lock_raw=read(HERE/'package-lock.json');need(stat.S_IMODE((HERE/'package-lock.json').lstat().st_mode)==0o644,'exact package lock mode');lock=json.loads(lock_raw)
 need(lock['schema']=='heptatorch.saved3840.closed-production-package.v1','exact package schema')
 rows=lock['files'];names=[r['path']for r in rows]
 need(len(names)==len(set(names))==29 and {p.relative_to(HERE).as_posix()for p in HERE.rglob('*')if p.is_file()}==set(names)|{'package-lock.json'},'closed30 whole production sources')
 for row in rows:
  need(row['mode']==0o644 and stat.S_IMODE((HERE/row['path']).lstat().st_mode)==0o644 and pin(read(HERE/row['path']))=={k:row[k]for k in('bytes','sha256')},'entire frozen production source '+row['path'])
 return pin(lock_raw)

def execute_main(path,args,output):
 before=sys.argv;stdout=io.StringIO();stderr=io.StringIO();code=0
 try:
  sys.argv=[str(path),*map(str,args)]
  with contextlib.redirect_stdout(stdout),contextlib.redirect_stderr(stderr):
   try:runpy.run_path(str(path),run_name='__main__')
   except SystemExit as error:code=0 if error.code is None else error.code
 finally:sys.argv=before
 rawout=stdout.getvalue().encode();rawerr=stderr.getvalue().encode()
 save(output.with_suffix('.stdout'),rawout);save(output.with_suffix('.stderr'),rawerr)
 need(code==0 and rawerr==b'','complete original main succeeds without stderr')
 return dict(argv=[str(path),*map(str,args)],execution='whole_frozen_main_in_same_isolated_checked_process',exit_code=code,stdout=pin(rawout),stderr=pin(rawerr),globals_rewritten=False,source_rewritten=False)

def native_inverse(read):
 root=HERE/'native-package';before=read(root/'basis-build.py');after=read(root/'build.py');d=json.loads(read(root/'build-inverse.json'));lock=json.loads(read(root/'source-lock.json'))
 need(lock['schema']=='heptatorch.joint3840.native-builder-source.v1' and len(lock['files'])==3,'whole native source lock')
 need({p.name for p in root.iterdir()}=={'basis-build.py','build.py','build-inverse.json','source-lock.json'},'closed four native sources')
 for row in lock['files']:need(row['mode']==0o644 and pin(read(root/row['path']))=={k:row[k]for k in('bytes','sha256')},'entire native source pin')
 need(pin(before)==d['original']and pin(after)==d['derived']and len(d['changes'])==3,'whole three-change native derivation pins')
 current=before
 for e in d['changes']:
  a=e['before'].encode();b=e['after'].encode();need(current.count(a)==e['count'],'unique complete native forward edit');current=current.replace(a,b)
 need(current==after,'entire native controller forward')
 for e in reversed(d['changes']):
  a=e['before'].encode();b=e['after'].encode();need(current.count(b)==e['count'],'unique complete native reverse edit');current=current.replace(b,a)
 need(current==before,'entire native controller inverse')
 def run(t):return next(n for n in ast.walk(ast.parse(t))if isinstance(n,ast.FunctionDef)and n.name=='run')
 a=run(before.decode());b=run(after.decode())
 need(ast.dump(a,include_attributes=False)==ast.dump(b,include_attributes=False) and ast.get_source_segment(before.decode(),a)==ast.get_source_segment(after.decode(),b),'whole unchanged1200 phase implementation and AST')
 return dict(original=pin(before),derived=pin(after),inverse=pin(encode(d)),changes=3,phase_AST_and_whole_source_identical=True)

def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'checked isolated source process')
 os.umask(0o022)
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in('parent-source-root','parent-build-root','basis','parent-source-package','parent-admission-package','parent-admission-original','parent-projection-package','canonical-source','output'):ap.add_argument('--'+n,type=Path,required=True)
 a=ap.parse_args();out=a.output.absolute();need(not out.exists(),'new independent source output only')
 ledger={}
 def read(path):
  p=Path(path);s=p.lstat();mode=stat.S_IMODE(s.st_mode)
  need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1 and mode in(0o644,0o500),'whole ordinary source/executable input')
  raw=p.read_bytes();need(type(raw)is bytes and ident(s)==ident(p.lstat())and len(raw)==s.st_size,'stable whole input')
  row=dict(**pin(raw),mode=mode,physical=ident(s));key=str(p.resolve())
  if key in ledger:need(ledger[key]==row,'same complete input identity')
  ledger[key]=row;return raw
 def checked(path,want):
  raw=read(path);need(pin(raw)==want,'whole expected input '+str(path));return raw
 own_lock=package(read);native=native_inverse(read)
 parent_package=a.parent_admission_package.resolve(strict=True)
 checked(parent_package/'source-lock.json',PARENT_J_LOCK);checked(parent_package/'admission.py',PARENT_J)
 J=module('saved3840_complete_parent3838_admission',parent_package/'admission.py')
 first=J.admit(a.parent_source_root,a.parent_build_root,a.basis,read,source_package=a.parent_source_package)
 need(first['source']==PARENT and first['units']==31 and first['products_per_side']==66 and first['processes']==64 and first['external_call_sites']==31568 and first['original_global_patch_capacity']==32768,'entire actual3838 parent qualification')
 original=checked(a.parent_admission_original,PARENT_REPORT);wrapped=dict(first,audit=dict(process_attempts=0,Torch_import_attempts=0))
 need(json.loads(original)==wrapped and encode(wrapped)==original,'entire standalone actual parent report with original CLI audit')
 binding_raw=checked(a.parent_build_root/'../portable-admission-inputs.json',PARENT_BINDING);binding=json.loads(binding_raw)
 need(Path(binding['roots']['projection_package']).resolve(strict=True)==a.parent_projection_package.resolve(strict=True)and Path(binding['roots']['canonical']).resolve(strict=True)==a.canonical_source.resolve(strict=True),'actual parent physical projection/canonical paths')
 checked(a.canonical_source,CANONICAL);checked(a.parent_projection_package/'source-lock.json',OLD_PROJECTION_LOCK)
 parent=a.parent_source_root/'joint3838/aggregate.hepta';parent_raw=checked(parent,PARENT)
 out.mkdir(parents=True);save(out/'parent-admission-original.json',original)
 save(out/'parent-physical-binding.json',binding_raw)
 source=out/'grafted';execution=[]
 execution.append(execute_main(HERE/'source-package/derive.py',['--parent',parent,'--output',source],out/'derive'))
 candidate=source/'aggregate.hepta';checked(candidate,SOURCE)
 execution.append(execute_main(HERE/'source-package/source_check.py',['--parent',parent,'--candidate',candidate,'--output',out/'focused-source.json'],out/'focused-source'))
 focused=json.loads(read(out/'focused-source.json'));need(focused['status']=='PASS_FOCUSED_SOURCE_ONLY'and focused['functions']==3840 and focused['unchanged_functions']==3836 and len(focused['domains']['cases'])==54 and len(focused['negative_controls'])==17 and focused['whole_parent_inverse'],'complete original focused source domains and allcontrols')
 projection=out/'projection-package'
 execution.append(execute_main(HERE/'prepare_projection.py',['--package',a.parent_projection_package,'--parent',parent,'--candidate',candidate,'--basis',a.basis,'--source-package',HERE/'source-package','--output',projection],out/'prepare-projection'))
 expected=HERE/'expected-projection-package';names={p.name for p in expected.iterdir()};need(len(names)==14 and {p.name for p in projection.iterdir()}==names,'whole14 derived projection sources')
 for name in names:need(read(projection/name)==read(expected/name),'whole exact derived projection source '+name)
 checked(projection/'source-lock.json',PROJECTION_LOCK)
 gc.collect();second=J.admit(a.parent_source_root,a.parent_build_root,a.basis,read,source_package=a.parent_source_package)
 need(second==first and encode(dict(second,audit=dict(process_attempts=0,Torch_import_attempts=0)))==original,'full original parent admission before/after exact')
 need(checked(parent,PARENT)==parent_raw and package(read)==own_lock,'whole originalparent and sourcepackage reread unchanged')
 for name,row in list(ledger.items()):need(pin(read(Path(name)))=={k:row[k]for k in('bytes','sha256')},'whole input reread')
 report=dict(schema='heptatorch.saved3840.complete-parent-and-source.v1',status='PASS_COMPLETE_ORIGINAL_PARENT_AND_CURRENT_SOURCE_ONLY',source=SOURCE,parent=PARENT,parent_admission=first,parent_admission_original=PARENT_REPORT,parent_package_lock=PARENT_J_LOCK,parent_physical_binding=PARENT_BINDING,own_package_lock=own_lock,projection_package=PROJECTION_LOCK,canonical=CANONICAL,focused_source=pin(read(out/'focused-source.json')),whole_focused_report=focused,whole_projection_derivation=json.loads(read(out/'projection-package-derivation.json')),native_controller_inverse=native,executions=execution,inputs=ledger,whole_inputs_unchanged=True,whole_parent_inverse=True,all_original_parent_gates_reexecuted_twice=True,compiler_executed=False,linker_executed=False,native_executed=False,Torch_executed=False,numeric_qualification_granted=False,original14_qualified=False,original35_qualified=False)
 save(out/'report.json',encode(report))
 print(json.dumps(dict(status=report['status'],source=SOURCE,parent=PARENT,report=pin((out/'report.json').read_bytes()),input_count=len(ledger),domains=54,controls=17,projection_package=PROJECTION_LOCK,native_executed=False),sort_keys=True),flush=True)
if __name__=='__main__':main()
