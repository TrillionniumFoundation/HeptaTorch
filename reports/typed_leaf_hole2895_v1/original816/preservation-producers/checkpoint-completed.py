#!/usr/bin/env python3
"""Freeze a completed original population without touching the still-running joined run."""
import argparse,hashlib,json,os,shutil,stat,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path('/dev/shm/heptatorch-hole2895-original816-v2')
CHECKPOINT=Path('/dev/shm/heptatorch-hole2895-original816-checkpoints-v2')
ARCHIVES=Path('/tmp/heptatorch-hole2895-original816-checkpoints-v2')
PACKAGER=Path('/dev/shm/heptatorch-holeleaf2895-c10d-v1/repo/tools/ci/package_evidence_v1.py')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(p):
 p=Path(p)
 with p.open('rb')as h:return dict(bytes=p.stat().st_size,sha256=hashlib.file_digest(h,'sha256').hexdigest())
def census(p):
 return {str(x.relative_to(p)):dict(**pin(x),mode=stat.S_IMODE(x.stat().st_mode))for x in sorted(p.rglob('*'))if x.is_file()}
def save(p,x):
 with p.open('x')as h:json.dump(x,h,indent=2,sort_keys=True);h.write('\n')
def copytree(src,dst):
 before=census(src);shutil.copytree(src,dst);need(census(dst)==before and census(src)==before,'complete immutable independent directory copy')
 return before
def main():
 q=argparse.ArgumentParser();q.add_argument('population');a=q.parse_args()
 manifest=json.loads((ROOT/'current2895-inputs/population-manifest.json').read_bytes())
 expected=next(x for x in manifest['populations']if x['name']==a.population)
 group=ROOT/'actual-original816-v1/groups'/a.population
 terminal=json.loads((group/'process/terminal.json').read_bytes())
 need(terminal['started']and terminal['exit_code']==0 and terminal['stdout_EOF']and terminal['stderr_EOF']and terminal['stderr_bytes']==0 and not terminal['forced_cleanup']and not terminal['cleanup_errors']and not terminal['running_descendants_after_cleanup'],'complete original population terminal')
 owner=json.loads((group/'complete-owner-readback.json').read_bytes())
 need(owner['population']==a.population and owner['all_paths_lengths_SHA256_GZIP_CRC_and_EOF_verified'],'complete original Owner readback')
 source=CHECKPOINT/a.population;source.mkdir(parents=True,exist_ok=False)
 actual=census(group);copytree(group,source/'actual')
 inputs=copytree(ROOT/'current2895-inputs'/a.population,source/'original-population-inputs')
 copytree(ROOT/'current2895-inputs/reader-repository',source/'original-reader-repository')
 copytree(ROOT/'source',source/'coordinator')
 for name in ('binding.py','current_runtime_process.py','run-all.py','run-population-once.py','population-manifest.json'):
  shutil.copy2(ROOT/'current2895-inputs'/name,source/name);need(pin(source/name)==pin(ROOT/'current2895-inputs'/name),'entire common original or explicitly adapted coordinator')
 for name in ('complete-build-binding-before.json','complete-source-admission-before.json','producer-inputs-before.json','cpu-limit.json'):
  shutil.copy2(ROOT/'actual-original816-v1'/name,source/name)
 shutil.copy2(ROOT/'source-admission.json',source/'source-admission.json')
 save(source/'checkpoint-admission.json',dict(status='PASS_COMPLETE_ORIGINAL_POPULATION_CHECKPOINT_INPUTS',population=a.population,expected_population=expected,
  actual=actual,original_population_inputs=inputs,terminal=terminal,complete_owner_readback=owner,
  source_sha256='c4a4c4b8b57539508907ed06f6470fdb062c9f736bca6765bc9a621947bfc556',native_sha256='c61f6d7e965588d22e46f5ed20941fccdfda6f651daee64b482bf69ee55eecdc',
  cold_library_file_id='libfile_fde3_f-2879e398d62c8191bcc89fb14465be28_8da960a3c0b48191a74898256d846263',
  original816_basis_library_file_id='libfile_fde3_f-f90e719e481c8191b6191d752592610b_8da960a3c0b48191a74898256d846263',
  complete_joined816_qualification_added=False,old2894_unknown816_restarted=False))
 ARCHIVES.mkdir(parents=True,exist_ok=True);name='HeptaTorch_Actual2895_Original816_'+a.population+'_CompleteOriginals_v1'
 tar=ARCHIVES/(name+'.tar.gz');command=[sys.executable,'-I','-S','-B',str(PACKAGER),'--root',str(source),'--output',str(tar)]
 run=subprocess.run(command,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 (ARCHIVES/(name+'.pack.stdout')).write_bytes(run.stdout);(ARCHIVES/(name+'.pack.stderr')).write_bytes(run.stderr)
 save(ARCHIVES/(name+'.pack.terminal.json'),dict(argv=command,exit_code=run.returncode,stdout_EOF=True,stderr_EOF=True,stdout=pin(ARCHIVES/(name+'.pack.stdout')),stderr=pin(ARCHIVES/(name+'.pack.stderr'))))
 need(run.returncode==0 and not run.stderr,'complete original packager process')
 verification=Path(str(tar)+'.verification.json');side=Path(str(tar)+'.manifest.jsonl.gz')
 proof=json.loads(verification.read_bytes());need(proof['status']=='PASS_COMPLETE_EVIDENCE_TAR_READBACK','entire original package readback')
 zpath=ARCHIVES/(name+'.zip')
 with zipfile.ZipFile(zpath,'x',compression=zipfile.ZIP_STORED)as z:
  for p in (tar,side,verification):z.write(p,p.name)
 with zipfile.ZipFile(zpath)as z:
  need(z.testzip()is None and len(z.infolist())==3,'every ZIP member full CRC')
  for p in (tar,side,verification):
   with z.open(p.name)as h:need(hashlib.file_digest(h,'sha256').hexdigest()==pin(p)['sha256'],'every ZIP member SHA')
 need(census(group)==actual and census(ROOT/'current2895-inputs'/a.population)==inputs,'complete original successful data unchanged')
 result=dict(status='PASS_COMPLETE_POPULATION_ORIGINALS_ZIP_READBACK',population=a.population,path=str(zpath),**pin(zpath),verification=proof,completed_population_cases=expected['cases'],whole816_not_yet_claimed=True)
 save(ARCHIVES/(name+'.readback.json'),result);print(json.dumps(result),flush=True)
if __name__=='__main__':main()
