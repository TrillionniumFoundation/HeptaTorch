#!/usr/bin/env python3
"""Regenerate both complete original producers before emitting their fixed HIA union."""
import argparse,importlib.util,json,stat,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(HERE))
import graft
def read(p):
 p=Path(p);a=p.lstat();graft.need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary whole producer input')
 raw=p.read_bytes();b=p.lstat();graft.need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns')),'stable whole producer input');return raw
def save(p,v):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x') as f:f.write(json.dumps(v,sort_keys=True,indent=2)+'\n')
def main():
 graft.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated source execution')
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in ('parent','training-source','rankn-source','base3112','training-repository','rankn-repository','training-arguments','output'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--math-profile',choices=('avx2_ha',),default='avx2_ha');a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 started=time.monotonic();lockraw=read(HERE/'full-inputs-lock.json');lock=json.loads(lockraw);before={str(HERE/'full-inputs-lock.json'):graft.pin(lockraw)}
 for relative,want in lock['local_files'].items():
  path=ROOT/relative;graft.need(graft.pin(read(path))==want,'whole local source '+relative);before[str(path)]=want
 for label,repository in (('training',a.training_repository),('rankn',a.rankn_repository)):
  spec=lock[label];lp=repository/spec['path'];raw=read(lp);graft.need(graft.pin(raw)==spec['identity'],'whole original parent producer lock '+label);before[str(lp)]=graft.pin(raw)
  files=json.loads(raw)['files'];graft.need(len(files)==spec['files'],'whole parent producer population')
  for relative,want in files.items():
   graft.need(not Path(relative).is_absolute() and '..' not in Path(relative).parts,'contained full source input')
   path=repository/relative;graft.need(graft.pin(read(path))==want,'every whole original producer '+relative);before[str(path)]=want
 args_raw=read(a.training_arguments);graft.need(graft.pin(args_raw)==lock['training_arguments'],'fixed complete fifteen parent argument list')
 arguments=json.loads(args_raw);graft.need(len(arguments)==15 and len({n for n,_ in arguments})==15,'all fifteen distinct original parent options')
 before[str(a.training_arguments)]=graft.pin(args_raw)
 for _,path in arguments:before[path]=graft.pin(read(path))
 for path,expected in ((a.training_source,graft.PINS['training']),(a.rankn_source,graft.PINS['rankn']),(a.base3112,graft.PINS['base']),(a.parent,lock['canonical3128'])):
  graft.need(graft.pin(read(path))==expected,'complete actual original source parent');before[str(path)]=expected
 process_path=ROOT/'tests/current_runtime_process.py';sp=importlib.util.spec_from_file_location('rankn_training_original_process',process_path);process=importlib.util.module_from_spec(sp);sp.loader.exec_module(process)
 phases=[]
 def run(label,script,arguments):
  output=a.output/'processes'/label;output.mkdir(parents=True,exist_ok=False)
  argv=[sys.executable,'-I','-S','-B',str(script),*map(str,arguments)]
  save(output/'request.json',dict(argv=argv,timeout_seconds=1800,cwd=str(ROOT)))
  receipt=process.execute(argv,output,1800,cwd=ROOT,mirror_stderr=True);save(output/'terminal.json',receipt)
  for channel in ('stdout','stderr'):graft.need(graft.pin(read(output/('runner.'+channel)))==dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256']),'complete original process streams')
  graft.need(receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF'] and not any(receipt.get(k) for k in ('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')),'complete source phase failed; all original output retained '+label)
  phases.append(dict(stage=label,receipt=receipt));print(json.dumps(dict(phase=label,exit_code=0)),flush=True)
 train=a.output/'training3168';rank=a.output/'rankn3227';join=a.output/'join3271'
 run('original-training3168',a.training_repository/'tools/current_runtime/f64_training_union_v2/compose.py',[value for pair in arguments for value in pair]+['--output',train])
 run('original-rankn3227',a.rankn_repository/'tools/current_runtime/unified_profiles_r126_v1/compose.py',['--parent',a.parent,'--math-profile','avx2_ha','--output',rank])
 graft.need(read(train/'aggregate.hepta')==read(a.training_source) and read(rank/'aggregate.hepta')==read(a.rankn_source),'both complete original producers reproduce every actual parent byte')
 tr=json.loads(read(train/'source-admission.json'));hr=json.loads(read(rank/'source-admission.json'))
 graft.need(tr['status']=='PASS_COMPLETE_SOURCE_INVERSE' and tr['functions']==3168 and tr['all_complete_inputs_unchanged'],'complete original training source admission')
 graft.need(hr['status']=='PASS_COMPLETE_JOINT_SOURCE' and hr['functions']==3227 and hr['all_complete_inputs_unchanged'] and hr['whole_parent_inverse'],'complete original high-rank source admission')
 run('complete-join3271',HERE/'compose.py',['--base',a.base3112,'--training',train/'aggregate.hepta','--rankn',rank/'aggregate.hepta','--output',join])
 source=read(join/'aggregate.hepta');proof=json.loads(read(join/'source-admission.json'))
 graft.need(graft.pin(source)==lock['source'] and proof['status']=='PASS_COMPLETE_TRAINING_RANKN3271_SOURCE_ONLY' and proof['all_complete_inputs_unchanged'],'same independently checked whole3271 candidate')
 graft.need(all(graft.pin(read(path))==v for path,v in before.items()),'all complete local and original producer inputs unchanged')
 (a.output/'aggregate.hepta').write_bytes(source)
 report=dict(schema='heptatorch.training-rankn3271.complete-parents-source.v1',status='PASS_COMPLETE_JOINT_SOURCE',source=graft.pin(source),functions=3271,math_profile='avx2_ha',whole_parent_inverse=proof['graft']['high_parent_complete_inverse'],complete_training_parent_projection=proof['graft']['training_parent_complete_ordered_projection'],both_original_producers_regenerated=True,parent_reports=dict(training=graft.pin(read(train/'source-admission.json')),rankn=graft.pin(read(rank/'source-admission.json'))),complete_graft_report=graft.pin(read(join/'source-admission.json')),all_complete_inputs_unchanged=True,inputs=before,processes=phases,native_executed=False,Torch_executed=False,previous_numerical_qualification_transferred=False,elapsed_seconds=time.monotonic()-started)
 save(a.output/'source-admission.json',report);print(json.dumps({k:report[k] for k in ('status','source','functions','elapsed_seconds')}),flush=True)
if __name__=='__main__':main()
