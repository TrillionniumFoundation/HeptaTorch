#!/usr/bin/env python3
"""Create a whole inverse-preserving compiler-TMPDIR package; source-only admission."""
from pathlib import Path
import ast,copy,hashlib,json,stat,sys,types
B=Path('/home/qq/heptatorch-work/20261210-96be4b2d')
P=B/'default-runtime1445-integration-v1/complete206-prepared-generator-identity-v2/candidate'
OLD=B/'default-runtime1445-integration-v1/actual-original35-complete16365-after-F64-12426-v1/native/generator131-source'
WORK=B/'default-runtime1445-generator-reference-tmpdir-repair-v2'
Q=WORK/'source-v1';OUT=WORK/'source-admission-v1'
OLD_MANIFEST='f37f049ca7e1b446b0ec7f5807b333e58d37c16f36477b1c8313ec2277f86952'
NEW_MANIFEST='2ca5e3597b8196e8ddbd530289c2da23099f527679aa4f6efd96367cd4fc06fe'
QUALIFY='55b5607db471720e939c73705d05f4755a7f5285ba25d823fc964fd85094387c'
ADAPTATION='8c01d188d5d38877a6480f33745fc208dc6cf93439d9bfe56b11d7197c6e8661'
WATCH={}
def need(x,m):
 if not x:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(x):return(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def read(path,pin=None,size=None,mode=None):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,'regular single-link source')
 raw=path.read_bytes();b=path.lstat();fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(fields(a)==fields(b)and len(raw)==a.st_size and(pin is None or sha(raw)==pin)and(size is None or len(raw)==size)and(mode is None or stat.S_IMODE(a.st_mode)==mode),'whole source identity '+str(path))
 row=(raw,stat.S_IMODE(a.st_mode));need(str(path)not in WATCH or WATCH[str(path)]==row,'unchanged source');WATCH[str(path)]=row;return raw
def put(path,raw,mode=0o600):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as f:f.write(raw)
 path.chmod(mode);need(path.read_bytes()==raw and stat.S_IMODE(path.stat().st_mode)==mode,'exact create-only bytes/mode')
 return dict(path=str(path),bytes=len(raw),sha256=sha(raw),mode=mode)
def definitions(raw):
 lines=raw.splitlines(keepends=True)
 return {n.name:b''.join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),'isolated original Python3.12')
 cfgraw=sys.stdin.buffer.read();cfg=json.loads(cfgraw)
 need(cfg['schema']=='heptatorch.generator131.compiler-tmpdir-source-config.v1'and cfg['source_directory']==str(Q)and cfg['output_directory']==str(OUT),'exact source namespace')
 need(not WORK.exists(),'fresh separate source preparation')
 old_manifest_raw=read(OLD/'package-manifest.json',OLD_MANIFEST,26203);old_manifest=json.loads(old_manifest_raw)
 files=old_manifest['files'];need(len(files)==125,'whole125 old source census')
 paths=list(OLD.rglob('*'));need(all(not p.is_symlink()and(p.is_file()or p.is_dir())for p in paths),'regular complete source tree')
 need({str(p.relative_to(OLD))for p in paths if p.is_file()}==set(files)|{'package-manifest.json'},'whole original source census equality')
 originals={}
 for name,row in files.items():
  rel=Path(name);need(not rel.is_absolute()and '..'not in rel.parts and str(rel)==name,'safe source relative name')
  originals[name]=read(OLD/name,row['sha256'],row['bytes'],row['mode'])
 need(set(cfg['new_files'])=={'qualify.py','adaptation.json','package-manifest.json'},'exact two source changes and manifest')
 new={n:row['text'].encode()for n,row in cfg['new_files'].items()}
 for name,pin in [('qualify.py',QUALIFY),('adaptation.json',ADAPTATION),('package-manifest.json',NEW_MANIFEST)]:
  row=cfg['new_files'][name];need(sha(new[name])==pin==row['sha256']and len(new[name])==row['bytes'],'fixed whole new source')
 before,after=cfg['one_source_edit']['before'].encode(),cfg['one_source_edit']['after'].encode()
 need(originals['qualify.py'].count(before)==1 and new['qualify.py'].count(after)==1 and originals['qualify.py'].replace(before,after,1)==new['qualify.py']and new['qualify.py'].replace(after,before,1)==originals['qualify.py'],'complete unique compiler environment edit inverse')
 aa,bb=definitions(originals['qualify.py']),definitions(new['qualify.py'])
 need(aa.keys()==bb.keys()and[n for n in aa if aa[n]!=bb[n]]==['main'],'only original main compile environment block')
 adapted=json.loads(new['adaptation.json']);old_adapted=json.loads(originals['adaptation.json'])
 inverse=new['qualify.py']
 for row in reversed(adapted['files']['qualify.py']['changes']):
  x,y=row['before'].encode(),row['after'].encode();need(inverse.count(y)==1,'original qualifier whole inverse site');inverse=inverse.replace(y,x,1)
 need(inverse==originals['frozen/qualify.py'],'all original13758 qualifier bytes and numerical predicates recovered')
 restore=copy.deepcopy(adapted);restore['files']['qualify.py']=old_adapted['files']['qualify.py'];need(restore==old_adapted,'only declared adaptation row changed')
 derived=json.loads(new['package-manifest.json']);restore=copy.deepcopy(derived)
 del restore['reference_compiler_environment_successor']
 for name in('qualify.py','adaptation.json'):restore['files'][name]=files[name]
 need(restore==old_manifest and set(derived['files'])==set(files),'complete old manifest inverse and125 retained paths')
 for name in('qualify.py','adaptation.json'):
  need(derived['files'][name]==dict(bytes=len(new[name]),sha256=sha(new[name]),mode=files[name]['mode']),'exact derived source row')
 failed_path=OLD.parent/'generator131-execution/runner.json'
 failed_raw=read(failed_path,'3bc11fff8e1ea8b66ad467f35385f91b8de9035f29fba2f97ed56a73e9f03364',3333)
 failed=json.loads(failed_raw);need(failed['timeout_seconds']==600 and failed['exit_code']==1 and failed['stdout_EOF']and failed['stderr_EOF'],'actual old600 failure retained')
 need(cfg['old_execution_argv']==failed['argv'],'full actual old argument list unchanged')
 need(failed['argv'][1]=='-B'and failed['argv'][2]==str(OLD/'run.py'),'exact old generator entry')
 need(read(OLD.parent/'generator131/native11/original/reference-build.stderr','d9009d0fe442d9e8f8b937a4e0dd8c1dcd7944f993a90012ec96e6ed93a95298',287).find(b'Disk quota exceeded')>=0,'exact original compiler resource failure')
 process_path=P/'tests/current_runtime_process.py'
 process_raw=read(process_path,'36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523',9586)
 process=types.ModuleType('original_generator_source_supervisor');process.__file__=str(process_path)
 exec(compile(process_raw,str(process_path),'exec',dont_inherit=True,optimize=0),process.__dict__)
 WORK.mkdir();Q.mkdir();OUT.mkdir();put(OUT/'source-config.json',cfgraw)
 for name,raw in originals.items():put(Q/name,new.get(name,raw),files[name]['mode'])
 put(Q/'package-manifest.json',new['package-manifest.json'],stat.S_IMODE((OLD/'package-manifest.json').stat().st_mode))
 need({str(p.relative_to(Q))for p in Q.rglob('*')if p.is_file()}==set(files)|{'package-manifest.json'},'complete126-file successor source tree')
 for name,row in derived['files'].items():read(Q/name,row['sha256'],row['bytes'],row['mode'])
 argv=[sys.executable,'-B',str(Q/'run.py'),*failed['argv'][3:]]
 need(argv.count('--output')==argv.count('--group')==1 and argv[argv.index('--group')+1]=='all','original all-groups source entry')
 argv[argv.index('--output')+1]=str(OUT/'prepared');argv.append('--prepare-only')
 execution=OUT/'preparation-execution';execution.mkdir()
 receipt=process.execute(argv,execution,300,cwd=P,mirror_stderr=True)
 need(receipt['exit_code']==0 and receipt['stdout_EOF']and receipt['stderr_EOF']and not receipt.get('timed_out',False)and not receipt['forced_cleanup']and receipt['running_descendants_after_cleanup']==[],'complete source-only original preparation child')
 report_raw=read(OUT/'prepared/report.json');report=json.loads(report_raw)
 need(report['status']=='PREPARED_NOT_RUN'and report['selected_group']=='all'and report['groups']=={}and report['native_executed']is False and report['Torch_executed']is False and report['all_inputs_unchanged'],'original source preparation only, no numeric qualification')
 need(report['source_sha256']=='a888d4c66207dda86a25d742fce803eff28ac0c2c89932825113d881b76fab08'and report['native_sha256']=='d346f0159c5be0b326bbc4a8ef9143f21caf40df87a2e2a22adc022f6271a78c','same actual source/image identity')
 for path,(raw,mode)in list(WATCH.items()):need(read(path,sha(raw),len(raw),mode)==raw,'second full original and prepared byte/mode verification')
 inventory=put(OUT/'input-inventory.json',js({p:dict(bytes=len(raw),sha256=sha(raw),mode=mode)for p,(raw,mode)in WATCH.items()}))
 result=dict(schema='heptatorch.generator131.compiler-tmpdir-source-result.v1',status='PASS_SOURCE_PREPARATION_ONLY',old_package_manifest_sha256=OLD_MANIFEST,new_package_manifest_sha256=NEW_MANIFEST,new_qualify_sha256=QUALIFY,old125_file_census_unchanged=True,unchanged_source_members=123,changed_source_members=2,original_numerical_case_bodies_and_predicates_unchanged=True,original600_numerical_budget_seconds=600,native_executed=False,Torch_executed=False,compiler_executed=False,old_original131_FAIL_preserved=True,old_tmp_quota_cleared=False,actual_preparation=dict(path=str(OUT/'prepared/report.json'),bytes=len(report_raw),sha256=sha(report_raw)),execution=receipt,input_inventory=inventory,all_inputs_unchanged=True)
 put(OUT/'report.json',js(result));print(json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':main()
