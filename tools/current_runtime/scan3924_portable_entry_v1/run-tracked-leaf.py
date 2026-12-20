#!/usr/bin/env python3
"""Fresh-input, complete-source, paired-cold scan3924 native entry."""
from pathlib import Path
import argparse,ast,hashlib,importlib.util,json,os,stat,sys,traceback
HERE=Path(__file__).resolve().parent
INPUTS={}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def ident(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,want=None):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,'ordinary complete entry input')
 b=p.read_bytes();need(ident(s)==ident(p.lstat())and len(b)==s.st_size,'whole stable entry input')
 if want is not None:need(pin(b)=={k:want[k]for k in('bytes','sha256')},'whole pinned entry input '+str(p))
 row=dict(**pin(b),mode=stat.S_IMODE(s.st_mode),identity=ident(s));key=str(p.resolve())
 need(key not in INPUTS or INPUTS[key]==row,'whole entry input unchanged');INPUTS[key]=row;return b
def save(p,v):
 b=v if isinstance(v,bytes)else enc(v);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,'complete fresh entry output')
def module(p,name):
 raw=read(p);m=importlib.util.module_from_spec(importlib.util.spec_from_file_location(name,p));sys.modules[name]=m;exec(compile(raw,str(p),'exec'),m.__dict__);return m
def verify_entry_derivation():
 original_index_raw=read(HERE/'entry-source-index.json',dict(bytes=2031,sha256='37b78de934bd9313ef132b0878fb830c8ecbd9f8853cefddeabe09fa0e42fd0b'))
 original_index=json.loads(original_index_raw);need(len(original_index['files'])==13,'all original13 entry sources')
 for name,want in original_index['files'].items():read(HERE/name,want)
 before=read(HERE/'run-rank5.py');after=read(HERE/'run-tracked-leaf.py');proof=json.loads(read(HERE/'tracked-leaf-entry-inverse.json'))
 need(pin(before)==proof['basis']and pin(after)==proof['derived'],'whole original and current entry identities');text=before.decode()
 for row in proof['edits']:
  need(text.count(row['before'])==1,'one whole entry forward');text=text.replace(row['before'],row['after'],1)
 need(text.encode()==after,'whole current entry forward equality')
 for row in reversed(proof['edits']):
  need(text.count(row['after'])==1,'one whole entry reverse');text=text.replace(row['after'],row['before'],1)
 need(text.encode()==before,'entire original v3 entry recovered')
 trees=[ast.parse(raw)for raw in(before,after)]
 for name in('need','pin','enc','ident','read','save','module','phase'):
  nodes=[next(n for n in ast.walk(t)if isinstance(n,ast.FunctionDef)and n.name==name)for t in trees]
  need(ast.dump(nodes[0],include_attributes=False)==ast.dump(nodes[1],include_attributes=False),'whole unchanged entry helper '+name)
 return dict(basis=pin(before),derived=pin(after),whole_original_inverse=True,original_source_index=pin(original_index_raw),original_phase_function_AST_unchanged=True,old_physical_qualification_transferred=False)

def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated checked Python')
 need(os.uname().machine in('x86_64','amd64')and sys.byteorder=='little','original native ELF64 host')
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',required=True,type=Path);p.add_argument('--source-lock-sha256',required=True);p.add_argument('--capsule',type=Path,default=HERE/'capsule');a=p.parse_args();os.umask(0o022)
 indexraw=read(HERE/'entry-v4-source-index.json');need(pin(indexraw)['sha256']==a.source_lock_sha256,'entire explicit entry source identity');index=json.loads(indexraw)
 expected={'run-rank5.py','restore-inputs.py','prepare-source.py','prepare-rank5-source.py'}|{'rank5-source-basis/'+n for n in('after.hepta','before.hepta','build-paired-inverse.json','build-paired.py','check.py','inverse.json','parent-build-paired.py','parent-check.py','source-index.json')}|{'entry-source-index.json','prepare-tracked-leaf-source.py','run-tracked-leaf.py','tracked-leaf-entry-inverse.json'}|{'tracked-leaf-source-basis/'+n for n in('after.hepta','before.hepta','build-paired-inverse.json','build-paired.py','check.py','checker-inverse.json','inverse.json','parent-build-paired.py','parent-check.py','source-index.json')}
 need(index['schema']=='scan3924.portable-tracked-leaf-entry-source.v4'and set(index['files'])==expected and len(expected)==27,'exact27 complete v4 entry sources')
 for name,want in index['files'].items():read(HERE/name,want)
 derivation=verify_entry_derivation()
 need({p.name for p in(HERE/'tracked-leaf-source-basis').iterdir()}=={n.split('/',1)[1]for n in expected if n.startswith('tracked-leaf-source-basis/')},'closed original10 tracked-leaf source basis')
 need({p.name for p in(HERE/'rank5-source-basis').iterdir()}=={n.split('/',1)[1]for n in expected if n.startswith('rank5-source-basis/')},'closed original9 rank5 source basis')
 out=a.output.absolute();need(not out.exists()and not out.is_symlink(),'fresh complete portable output');out.mkdir(parents=True)
 save(out/'request.json',dict(argv=sys.argv,source_index=pin(indexraw),capsule=str(a.capsule.absolute()),output=str(out),phase_timeout_seconds=1200))
 phases=[];report=dict(schema='scan3924.portable-tracked-leaf-entry.v4',status='RUNNING',scope='NEW_PHYSICAL_INPUTS_AND_COLD_BUILD_ONLY',entry_source_index=pin(indexraw),original_phase_timeout_seconds=1200,old_physical_qualification_transferred=False,Torch_executed=False,reference_reexecuted=False,numerical_qualification_granted=False,production_qualification_granted=False,full_pytorch_rewrite_complete=False)
 try:
  restored=module(HERE/'restore-inputs.py','rank5_portable_restore').restore(a.capsule,out/'inputs')
  need(restored['records']==177 and restored['objects']==167 and not restored['old_physical_qualification_transferred'],'whole independent177-input restore')
  parent=module(HERE/'prepare-source.py','rank5_portable_prepare_v2').prepare(out/'inputs',out/'parent-v2')
  supervisor=out/'inputs/tree/tmp/HeptaTorch-scan3924-native-H-v2/projection-package/basis-process.py'
  read(supervisor,dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'));P=module(supervisor,'rank5_original1200_supervisor')
  def phase(name,args):
   control=out/(name+'-control');control.mkdir();argv=[sys.executable,'-I','-S','-B',*map(str,args)]
   save(control/'request.json',dict(argv=argv,cwd=str(out),timeout_seconds=1200))
   receipt=P.execute(argv,control,1200,cwd=out,mirror_stderr=False);save(control/'terminal.json',receipt);phases.append(dict(name=name,receipt=receipt))
   save(out/('phases-through-'+name+'.json'),phases)
   need(receipt['exit_code']==0 and receipt['stdout_EOF']and receipt['stderr_EOF']and not receipt['forced_cleanup']and not receipt['cleanup_errors']and not receipt['running_descendants_after_cleanup'],'complete original1200 phase '+name)
  phase('parent-source',[out/'parent-v2/source/check.py','--source-lock-sha256',parent['source_index']['sha256'],'--prepare','--output',out/'parent-source.json'])
  current=module(HERE/'prepare-rank5-source.py','rank5_portable_prepare_v3').prepare(out/'inputs',out/'parent-v2',HERE/'rank5-source-basis',out/'rank5-v3')
  phase('rank5-source',[out/'rank5-v3/source/check.py','--source-lock-sha256',current['source_index']['sha256'],'--prepare','--output',out/'rank5-source.json'])
  source_raw=read(out/'rank5-source.json');source=json.loads(source_raw)
  need(source['status']=='PASS_COMPLETE_PARENT_AND_RANK5_VIEW_AUDIT_SOURCE_ONLY'and source['external_calls']==31898 and source['unit_count']==31,'whole actual rank5 source gate')
  need(source['source']==dict(bytes=12854503,sha256='41a6dbef4b37d58df498b299510cc48de7046b121919da03e83208aa45092398')and source['projected']==dict(bytes=11713524,sha256='23776d1aed3f3e5a8c8a5bb0cbb8581ea094578223a7179ede0e8ba0a13753b4'),'whole unchanged formal rank5 HIA')
  rank5=current;rank5_source_raw=source_raw
  current=module(HERE/'prepare-tracked-leaf-source.py','tracked_leaf_portable_prepare_v4').prepare(out/'inputs',out/'rank5-v3',HERE/'tracked-leaf-source-basis',out/'tracked-leaf-v4')
  phase('tracked-leaf-source',[out/'tracked-leaf-v4/source/check.py','--source-lock-sha256',current['source_index']['sha256'],'--prepare','--output',out/'tracked-leaf-source.json'])
  source_raw=read(out/'tracked-leaf-source.json');source=json.loads(source_raw)
  need(source['status']=='PASS_COMPLETE_PARENT_AND_TRACKED_LEAF_SOURCE_ONLY'and source['external_calls']==31898 and source['unit_count']==31
       and source['changed_functions']==['rankn_descriptor_valid']and source['added_import_units']==[],'whole actual tracked-leaf source gate')
  need(source['source']==dict(bytes=12854820,sha256='64f3cdb5d211eb9e3f3b4fe9ebb543a0d2fdc05e50e674fdc906985bf37f75d5')
       and source['projected']==dict(bytes=11713841,sha256='c5f1ce5c1cc325f8e6731d042d0ee6644759f0655be3d7f04730aa6476b3ab72'),'whole unchanged formal v4 HIA')
  phase('paired',[out/'tracked-leaf-v4/source/build-paired.py','--partition',out/'tracked-leaf-v4/partition','--manifest-sha256',source['candidate_manifest']['sha256'],'--external-calls','31898','--output',out/'paired-native','--source-lock-sha256',current['source_index']['sha256']])
  paired_raw=read(out/'paired-native/paired.json');paired=json.loads(paired_raw)
  need(paired['status']=='PASS_COMPLETE_SOURCE_AND_IDENTICAL_PAIRED_NATIVE_BUILD_ONLY'and paired['tool_processes']==64 and paired['products_count']==66 and paired['all_products_whole_bytes_and_modes_identical']and paired['all_inputs_unchanged'],'whole actual paired cold build')
  need(paired['native']==dict(bytes=13639680,sha256='c0d3543464a91c785d41c74d490796b789fc6febff9830335733d319ef7971bf'),'complete independently rebuilt formal tracked-leaf native image')
  for path,row in list(INPUTS.items()):read(path,row)
  report.update(status='PASS_COMPLETE_PORTABLE_V4_PAIRED_BUILD_ONLY',entry_derivation=derivation,rank5_source_index=rank5['source_index'],rank5_source_report=pin(rank5_source_raw),immutable_inputs=177,unique_immutable_objects=167,parent_source_index=parent['source_index'],source_index=current['source_index'],source=source['source'],projected=source['projected'],candidate_manifest=source['candidate_manifest'],source_report=pin(source_raw),paired_report=pin(paired_raw),binary=str(out/'paired-native/native-first/heptatorch'),native=paired['native'],tool_processes=64,paired_products=66,all_entry_inputs_unchanged=True)
 except BaseException as exc:
  report.update(status='FAIL_PORTABLE_V4_ENTRY',failure=dict(type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc()));traceback.print_exc()
 report.update(inputs=INPUTS,phases=phases);save(out/'report.json',report);print(json.dumps({k:v for k,v in report.items()if k not in('inputs','phases')},sort_keys=True),flush=True)
 return 0 if report['status']=='PASS_COMPLETE_PORTABLE_V4_PAIRED_BUILD_ONLY'else 1
if __name__=='__main__':raise SystemExit(main())
