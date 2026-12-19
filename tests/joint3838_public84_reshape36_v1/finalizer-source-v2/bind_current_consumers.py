#!/usr/bin/env python3
"""Bind frozen84/36 consumers only after complete actual3838 J; no runtime execution."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,os,stat,sys
SOURCE=dict(bytes=12576479,sha256='59845fcaf77e9e1577d073106f699ef53fd3014a963938d713d8aed438c40dec')
NATIVE=dict(bytes=13365248,sha256='616260077276cc99de3aaeb30ef8aad03a3f6e226805e7b738f7efee127fa7ff')
LOCKS={
 'observer':(29,4492,'430c5ded12e30907751d180ed59f462912b365abfa2d10919f3eb2f8945763af'),
 'comparison84':(5,786,'a6a1927be54b659b54d781e3f90501a9f9e44bf07c68b276181473631e9a0902'),
 'native36':(17,2555,'dfa6a68732746e7104b7fb850a860bfa509173cc47d2dc521e70ffe8ca51611c'),
 'comparison36':(12,2052,'0b9243056e709d3d362218118bbb94ba2196e990d61b7c895800e6bb3eae0de9'),
 'admission':(38,7292,'4eb34cf5bc45cdabb5382e3ac1f31525c5e9fd7a83c8e69d72b8ffb8e9dfa75f')}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def ident(s):return[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
def read(p,want=None):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644,'whole ordinary0644 input')
 b=p.read_bytes();need(ident(s)==ident(p.lstat())and len(b)==s.st_size,'whole stable physical read')
 if want is not None:need(pin(b)=={k:want[k]for k in('bytes','sha256')},'complete fixed input '+str(p))
 return b
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644);need(read(p)==b,'whole create-only readback')
def module(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def closed(root,key):
 count,size,sha=LOCKS[key];raw=read(root/'source-lock.json',dict(bytes=size,sha256=sha));lock=json.loads(raw);rows=lock['files'];names={r['path']for r in rows}|{'source-lock.json'}
 need(len(rows)==count-1 and len(names)==count and not any(p.is_symlink()for p in root.rglob('*'))and{p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}==names,'complete closed source '+key)
 files={r['path']:read(root/r['path'],r)for r in rows};files['source-lock.json']=raw;return files
def inverses(files):
 result=[]
 for name,raw in sorted(files.items()):
  if not name.endswith('.json'):continue
  d=json.loads(raw)
  if not isinstance(d,dict)or not {'original','derived','changes'}<=set(d):continue
  before=[n for n,b in files.items()if pin(b)==d['original']];after=[n for n,b in files.items()if pin(b)==d['derived']]
  for first in before:
   for last in after:
    x=files[first].decode()
    for e in d['changes']:need(x.count(e['before'])==e['count'],'whole forward occurrence');x=x.replace(e['before'],e['after'])
    need(x.encode()==files[last],'whole forward equality')
    for e in reversed(d['changes']):need(x.count(e['after'])==e['count'],'whole reverse occurrence');x=x.replace(e['after'],e['before'])
    need(x.encode()==files[first],'whole original recovered');result.append(dict(before_file=first,after_file=last,derivation_file=name))
 need(any(r['after_file']=='admission.py'and r['derivation_file']=='admission-inverse.json'for r in result),'whole current J inverse')
 need(any(r['after_file']=='source_evidence.py'and r['derivation_file']=='source-evidence-inverse.json'for r in result),'whole current E inverse')
 return result
def bind(args,report,jfiles):
 need(report['status']=='PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION'and report['source']==SOURCE and report['native']==NATIVE,'complete actual3838 source/image admission')
 need(report['units']==31 and report['products_per_side']==66 and report['processes']==64 and report['external_call_sites']==31568 and report['original_global_patch_capacity']==32768 and report['all_inputs_whole_bytes_and_identity_rechecked'],'all current original count/physical predicates')
 need(report['audit']==dict(process_attempts=0,Torch_import_attempts=0)and not report['new_native_executed']and not report['Torch_executed'],'actual standalone pure admission audit')
 evidence=report['complete3838_source_capacity_evidence'];roots=evidence['portable_binding']['roots']
 for name,p in [('source_root',args.source_root),('source_package',args.source_package),('build_root',args.build_root),('basis',args.basis)]:need(Path(roots[name]).resolve(strict=True)==p.resolve(strict=True),'actual physical root '+name)
 av=evidence['complete_source_phase_request']['argv'];flags=['--parent','--parent-source-package','--joint-package','--incoming-package','--verifier-package','--parent-admission-original','--output']
 need(len(av)==19 and av[1:4]==['-I','-S','-B']and av[5::2]==flags,'entire current19 source arguments');sa=dict(zip(av[5::2],av[6::2],strict=True))
 need(Path(sa['--incoming-package']).resolve(strict=True)==args.source_package.resolve(strict=True),'actual current12 component package')
 old=report['original_parent_admission']['complete3837_source_capacity_evidence']['complete_source_phase_request']['argv']
 need(old[1:4]==['-I','-S','-B']and len(old[5:])%2==0 and len(set(old[5::2]))==len(old[5::2]),'entire distinct parent source arguments');oa=dict(zip(old[5::2],old[6::2],strict=True))
 joint=Path(sa['--joint-package']);incoming=args.source_package
 parts={n:str(incoming/f)for n,f in [('metadata_before','before-metadata.hepta'),('metadata_after','metadata.hepta'),('incoming_added','incoming.hepta'),('incoming_original','before-incoming.hepta')]}
 parts.update({n:str(joint/f)for n,f in [('reshape_before','reshape/before-to_command.hepta'),('reshape_after','reshape/to_command.hepta'),('fill_before','fill/before-admit.hepta'),('fill_after','fill/admit.hepta')]})
 provenance=dict(previous=str(args.source_root/'joint3837/aggregate.hepta'),parent=sa['--parent'],historical=str(Path(oa['--parent-source-root'])/'metadata3815/aggregate.hepta'),components=parts)
 value=dict(schema='heptatorch.ad84.exact3838-admission-inputs.v1',ready=True,source=SOURCE,native=NATIVE,aggregate_relative='joint3838/aggregate.hepta',files=[dict(path=n,**pin(b))for n,b in sorted(jfiles.items())],whole_inverses=inverses(jfiles),provenance=provenance,reference_reexecuted=False,comparison_changed=False,actual_complete_admission_report=dict(bytes=args.admission_report_bytes,sha256=args.admission_report_sha256))
 B=module(args.draft/'source_binding.py','completed3838_original_source_binding');_,_,_,proof=B.bind(args,read,report,value);return value,proof
def recover_original24(draft,files,output):
 files=dict(files);files['run.py']=files['basis-run-v8.py'];files['runtime-admission-inputs.json']=files['basis-runtime-admission-inputs-v8.json']
 for n in ['basis-run-v8.py','basis-runtime-admission-inputs-v8.json','incoming-runtime-inverse.json','incoming-input-binding-inverse.json','source_binding.py']:del files[n]
 lock=json.loads(files.pop('source-lock.json'));lock['files']=[dict(path=n,**pin(b),mode=420)for n,b in sorted(files.items())];raw=encode(lock)
 expected=dict(bytes=4120,sha256='71bbc17511632a0eb6cde69f6e5a25f760be59a03381437a8d66ae8884b7b8b4')
 need(pin(raw)=={k:expected[k]for k in('bytes','sha256')}and len(files)==23,'complete original24 source lock recovered byte-for-byte')
 files['source-lock.json']=raw
 for n,b in files.items():save(output/n,b)
 return pin(raw)
def check_guard(before,after,raw):
 d=json.loads(raw);need(pin(before)==d['original'] and pin(after)==d['derived'] and d['original_phase_seconds']==1200 and d['original_outer_seconds']==3600,'whole guard original pins and budgets')
 text=before.decode()
 for e in d['changes']:need(text.count(e['before'])==e['count'],'whole guard forward count');text=text.replace(e['before'],e['after'])
 need(text.encode()==after,'entire guard forward')
 for e in reversed(d['changes']):need(text.count(e['after'])==e['count'],'whole guard reverse count');text=text.replace(e['after'],e['before'])
 need(text.encode()==before and len(d['changes'])==11,'entire original guard recovered')
 import ast
 trees=[ast.parse(x)for x in(before,after)]
 for name in d['complete_original_functions']:
  nodes=[next(n for n in ast.walk(t)if isinstance(n,ast.FunctionDef)and n.name==name)for t in trees]
  need(ast.get_source_segment(before.decode(),nodes[0])==ast.get_source_segment(after.decode(),nodes[1])and ast.dump(nodes[0],include_attributes=False)==ast.dump(nodes[1],include_attributes=False),'whole unchanged guard function '+name)
 return dict(edits=len(d['changes']),unchanged=d['complete_original_functions'],original=d['original'],derived=d['derived'])
def copy_files(root,files):
 for name,b in files.items():
  p=Path(name);need(not p.is_absolute()and '..'not in p.parts,'bounded package relative file');save(root/p,b)
def stage_lock(root):
 rows=[]
 for p in sorted(root.rglob('*')):
  if p.is_file():rows.append(dict(path=p.relative_to(root).as_posix(),**pin(read(p)),mode=420))
 need(not any(p.is_symlink()for p in root.rglob('*')),'whole ordinary source stage')
 raw=encode(dict(schema='heptatorch.exact3838.public-consumer-stage.v1',files=rows));save(root/'stage-lock.json',raw);return dict(files=len(rows)+1,**pin(raw))
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated checked finalizer')
 os.umask(0o022);p=argparse.ArgumentParser(allow_abbrev=False)
 for n in('draft','native36','comparison36','admission-package','source-root','source-package','build-root','basis','admission-report','reshape-guard','reshape-guard-inverse','output'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--admission-report-bytes',type=int,required=True);p.add_argument('--admission-report-sha256',required=True);a=p.parse_args()
 inputs={'observer':closed(a.draft/'observer','observer'),'comparison84':closed(a.draft/'comparison','comparison84'),'native36':closed(a.native36,'native36'),'comparison36':closed(a.comparison36,'comparison36'),'admission':closed(a.admission_package,'admission')}
 read(a.draft/'prepare.py',dict(bytes=8731,sha256='67457f1eb3ef8328a294bb75cb808ec18d0599c49601545e9f0f18b403818dda'));need(read(a.draft/'source_binding.py')==inputs['observer']['source_binding.py'],'whole frozen source-binding helper')
 oldguard=read(a.draft/'basis-guard.py',dict(bytes=5985,sha256='925821a8d4d9c5061c043ed7e1b798ead93b648d0d075a2f61bda8a1ef9b65f9'))
 process=read(a.draft/'basis-process.py',dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'))
 guard=read(a.reshape_guard,dict(bytes=6275,sha256='a456b7b8495d2cc8894c8e4657d6f2bed3367a6e512d0150824aee8e3e3b0363'))
 guard_inverse=read(a.reshape_guard_inverse);guard_proof=check_guard(oldguard,guard,guard_inverse)
 actual_raw=read(a.admission_report,dict(bytes=a.admission_report_bytes,sha256=a.admission_report_sha256));actual=json.loads(actual_raw)
 source_check=module(a.admission_package/'source_check.py','finalizer_current3838_source_check').validate()
 binding,source_proof=bind(a,actual,inputs['admission'])
 out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);save(out/'actual-complete-admission.json',actual_raw);save(out/'binding.json',encode(binding));save(out/'source-projections.json',encode(source_proof));save(out/'admission-source-check.json',encode(source_check))
 original_lock=recover_original24(a.draft,inputs['observer'],out/'basis-observer24')
 P=module(a.draft/'basis-process.py','original_consumer_preparation_supervisor');control=out/'observer-preparation-control';control.mkdir()
 argv=[sys.executable,'-I','-S','-B',str(a.draft/'prepare.py'),'--basis-observer',str(out/'basis-observer24'),'--output',str(out/'ad84/package/observer'),'--binding-file',str(out/'binding.json')]
 save(control/'request.json',encode(dict(argv=argv,cwd=str(out),timeout_seconds=1200)))
 terminal=P.execute(argv,control,1200,cwd=out,mirror_stderr=False);save(control/'terminal.json',encode(terminal))
 bad=('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
 need(terminal.get('started')and terminal.get('exit_code')==0 and terminal.get('stdout_EOF')and terminal.get('stderr_EOF')and terminal.get('stderr_bytes')==0 and not any(terminal.get(k)for k in bad),'whole original preparer success with original budget')
 for label,obs,comp,g in [('ad84',None,inputs['comparison84'],oldguard),('reshape36',inputs['native36'],inputs['comparison36'],guard)]:
  stage=out/label/'package'
  if obs is not None:copy_files(stage/'native',obs);save(stage/'runtime-binding.json',encode(binding))
  copy_files(stage/'comparison',comp);copy_files(stage/'admission',inputs['admission']);save(stage/'guard.py',g);save(stage/'basis-process.py',process)
  if obs is not None:save(stage/'guard-inverse.json',guard_inverse);save(stage/'basis-guard.py',oldguard)
 locks={n:stage_lock(out/n/'package')for n in('ad84','reshape36')}
 source_checks={}
 for n,sub in [('ad84','observer'),('reshape36','native')]:
  stage=out/n/'package';source_checks[n]=module(stage/sub/'run.py','frozen_'+n+'_source_only').source();module(stage/'comparison/compare.py','frozen_'+n+'_pure_source_only').source()
 for key,root in [('observer',a.draft/'observer'),('comparison84',a.draft/'comparison'),('native36',a.native36),('comparison36',a.comparison36),('admission',a.admission_package)]:need(closed(root,key)==inputs[key],'complete original sources unchanged')
 need(read(a.admission_report)==actual_raw,'whole actual J report unchanged')
 report=dict(status='PASS_ACTUAL3838_PUBLIC84_AND_RESHAPE36_SOURCE_BINDING_ONLY',source=SOURCE,native=NATIVE,actual_complete_admission=pin(actual_raw),stage_locks=locks,source_projections=source_proof,original24_lock=original_lock,original_guard_inverse=guard_proof,source_checks=source_checks,original_phase_seconds=1200,original_outer_seconds=3600,reference_reexecuted=False,native_executed=False,Torch_executed=False,original84_qualified=False,reshape36_qualified=False)
 save(out/'report.json',encode(report));print(json.dumps({k:v for k,v in report.items()if k not in('source_projections','source_checks')},sort_keys=True))
if __name__=='__main__':main()

