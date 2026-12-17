#!/usr/bin/env python3
"""Join eight immutable complete original-population checkpoints and the final supervisor."""
import gzip,hashlib,json,os,shutil,stat,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path('/dev/shm/heptatorch-hole2895-original816-v2')
ACTUAL=ROOT/'actual-original816-v1'
ARCHIVES=Path('/tmp/heptatorch-hole2895-original816-checkpoints-v2')
OUT=Path('/dev/shm/heptatorch-hole2895-original816-final-checkpoint-v2')
PACKAGER=Path('/dev/shm/heptatorch-holeleaf2895-c10d-v1/repo/tools/ci/package_evidence_v1.py')
NAME='HeptaTorch_Actual2895_Original816_CompleteJoinAndCoverage_v2'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(p):
 with Path(p).open('rb')as h:return {'bytes':Path(p).stat().st_size,'sha256':hashlib.file_digest(h,'sha256').hexdigest()}
def row(p,rel):
 s=p.lstat();r={'path':rel,'mode':stat.S_IMODE(s.st_mode)}
 if stat.S_ISREG(s.st_mode):r.update(type='file',**pin(p))
 elif stat.S_ISDIR(s.st_mode):r['type']='directory'
 elif stat.S_ISLNK(s.st_mode):r.update(type='symlink',target=os.readlink(p))
 else:raise AssertionError('unsupported actual inode '+str(p))
 return r
def inventory(p):
 return {'.':row(p,'.'),**{str(x.relative_to(p)):row(x,str(x.relative_to(p)))for x in sorted(p.rglob('*'))}}
def load(p):return json.loads(Path(p).read_bytes())
def save(p,x):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x')as h:json.dump(x,h,indent=2,sort_keys=True);h.write('\n')
def copyfile(a,b):
 b.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(a,b)
 need(pin(a)==pin(b)and stat.S_IMODE(a.stat().st_mode)==stat.S_IMODE(b.stat().st_mode),'whole file copy '+str(a))
def copytree(a,b):
 before=inventory(a);shutil.copytree(a,b,symlinks=True)
 need(inventory(a)==before==inventory(b),'whole unchanged subtree '+str(a))
 return before
def jsonlgz(p,rows):
 with gzip.GzipFile(filename=str(p),mode='xb',mtime=0)as z:
  for r in rows:z.write((json.dumps(r,sort_keys=True,separators=(',',':'))+'\n').encode())
def main():
 OUT.mkdir(parents=True,exist_ok=False)
 q=load(ACTUAL/'qualification.json')
 need(q['status']=='PASS_ACTUAL2895_ALL816_COMPLETE_ORIGINAL_NATIVE_GATES'and q['cases']==816 and q['populations']==8,'exact complete final qualification')
 need(q['frames']==33372 and q['owner_snapshots']==121224 and q['owner_logical_bytes']==84168081792,'exact original population totals')
 need(q['terminal']['exit_code']==0 and q['terminal']['stdout_EOF']and q['terminal']['stderr_EOF']and q['terminal']['stderr_bytes']==0,'complete original joined process')
 for stem in ('complete-build-binding','complete-source-admission','producer-inputs'):
  need(load(ACTUAL/(stem+'-before.json'))==load(ACTUAL/(stem+'-after.json')),'full before/after equal '+stem)
 populations=[r['name']for r in load(ROOT/'current2895-inputs/population-manifest.json')['populations']]
 need(len(populations)==len(set(populations))==8,'eight unique original populations')
 original=inventory(ACTUAL);inputs=inventory(ROOT/'current2895-inputs')
 group_manifests={};packages=[];coverage={}
 for name in populations:
  receipt=load(ARCHIVES/(name+'-library-receipt.json'))
  post=load(ARCHIVES/(name+'-library-readback.json'))
  before=load(ARCHIVES/(Path(receipt['file_name']).stem+'.readback.json'))
  need(receipt['status']=='succeeded' and post['status']=='PASS_LIBRARY_CREATE_AND_WHOLE_ORIGINAL_ZIP_READBACK','persisted checkpoint '+name)
  need(post['library_receipt']==receipt and post['sha256']==before['sha256'] and post['bytes']==before['bytes']==receipt['file_size_bytes'],'exact Library receipt and SHA '+name)
  zpath=ARCHIVES/receipt['file_name'];need(pin(zpath)=={'bytes':post['bytes'],'sha256':post['sha256']},'full saved ZIP unchanged '+name)
  need(os.getxattr(zpath,'user.library-file-id').decode()==receipt['library_file_id']and os.getxattr(zpath,'user.library-file-version').decode()=='0','Library custody xattrs '+name)
  side=Path(before['verification']['manifest']['path'])
  need(pin(side)=={k:before['verification']['manifest'][k]for k in ('bytes','sha256')},'original manifest bytes '+name)
  with gzip.open(side,'rt')as h:manifest=[json.loads(s)for s in h]
  mapping={r['path']:r for r in manifest};need(len(mapping)==len(manifest),'unique checkpoint archive paths')
  group_manifests[name]=mapping
  selected={p:r for p,r in original.items()if p=='groups/'+name or p.startswith('groups/'+name+'/')}
  need(len(selected)>1,'nonempty complete group')
  matched=set()
  for rel,r in selected.items():
   tail=rel[len('groups/'+name):];member='actual'+tail
   need(mapping.get(member)==dict(r,path=member),'every original actual path exact in checkpoint '+rel)
   matched.add(member);coverage[rel]=dict(r,library_file_id=receipt['library_file_id'],library_filename=receipt['file_name'],tar_member=member)
  need(matched=={p for p in mapping if p=='actual'or p.startswith('actual/')},'no absent or extra actual group members')
  d=OUT/'population-library'/name;d.mkdir(parents=True)
  for suffix in ('-library-receipt.json','-library-readback.json'):copyfile(ARCHIVES/(name+suffix),d/(name+suffix))
  for suffix in ('.readback.json','.pack.stdout','.pack.stderr','.pack.terminal.json','.tar.gz.verification.json'):
   p=ARCHIVES/(Path(receipt['file_name']).stem+suffix)
   copyfile(p,d/p.name)
  copyfile(ACTUAL/'groups'/name/'complete-owner-readback.json',d/'complete-owner-readback.json')
  copyfile(ACTUAL/'groups'/name/'process/terminal.json',d/'original-process-terminal.json')
  packages.append(dict(population=name,library_receipt=receipt,zip={'bytes':post['bytes'],'sha256':post['sha256']},actual_entries=len(selected),actual_files=sum(r['type']=='file'for r in selected.values()),original_complete_tar=before['verification']))
 for rel,r in original.items():
  if rel in coverage:continue
  dst=OUT/'actual-joined'/rel
  if r['type']=='directory':dst.mkdir(parents=True,exist_ok=True);os.chmod(dst,r['mode'])
  elif r['type']=='file':copyfile(ACTUAL/rel,dst)
  else:dst.parent.mkdir(parents=True,exist_ok=True);os.symlink(r['target'],dst)
  need(row(dst,rel)==r,'complete final supervisor path copy '+rel)
  coverage[rel]=dict(r,library_file_id='THIS_JOIN_CHECKPOINT',tar_member=str(dst.relative_to(OUT)))
 need(set(coverage)==set(original),'every actual original path covered exactly once')
 input_coverage=[]
 for rel,r in inputs.items():
  if r['type']!='file':continue
  first,*tail=rel.split('/')
  if first in populations:
   name=first;member='original-population-inputs/'+('/'.join(tail))
  elif first=='reader-repository':
   name=populations[0];member='original-reader-repository/'+('/'.join(tail))
  else:
   name=populations[0];member=rel
  if member not in group_manifests[name] and first not in populations and first!='reader-repository':
   dst=OUT/'additional-complete-original-inputs'/rel;copyfile(ROOT/'current2895-inputs'/rel,dst)
   input_coverage.append(dict(r,library_file_id='THIS_JOIN_CHECKPOINT',tar_member=str(dst.relative_to(OUT))))
  else:
   need(group_manifests[name].get(member)==dict(r,path=member),'every current input file exact in saved population '+rel)
   receipt=next(p['library_receipt']for p in packages if p['population']==name)
   input_coverage.append(dict(r,library_file_id=receipt['library_file_id'],library_filename=receipt['file_name'],tar_member=member))
 need(len(input_coverage)==158,'complete 158 current inputs')
 copytree(ROOT/'source',OUT/'coordinator')
 copytree(ROOT/'outer-process',OUT/'outer-process')
 for n in ('source-admission.json','HeptaTorch_Overlap2848_Original816_CompleteInputs_v2.tar.gz.manifest.jsonl.gz'):
  copyfile(ROOT/n,OUT/n)
 for n in ('checkpoint-completed.py','library-postread.py'):
  copyfile(ROOT/n,OUT/'preservation-producers'/n)
 copyfile(Path(__file__),OUT/'preservation-producers'/Path(__file__).name)
 copyfile(ROOT/'join-checkpoint.py',OUT/'preservation-failed-first/join-checkpoint.py')
 copyfile(ROOT/'join-checkpoint-v1-failure-observation.json',OUT/'preservation-failed-first/execution-observation.json')
 recovery=Path('/dev/shm/heptatorch-hole2895-new-epoch-v2')
 for n in ('restore.py','cold-restoration.json','original816-restoration.json','external-path-restoration.json','restored-complete-build-binding.json'):
  copyfile(recovery/n,OUT/'restoration'/n)
 (OUT/'coverage').mkdir()
 jsonlgz(OUT/'coverage/actual-original816-union.jsonl.gz',[coverage[k]for k in sorted(coverage)])
 jsonlgz(OUT/'coverage/current158-inputs.jsonl.gz',input_coverage)
 need(inventory(ACTUAL)==original and inventory(ROOT/'current2895-inputs')==inputs,'all complete actual and current input files unchanged')
 result=dict(schema='heptatorch.actual2895.original816.complete-library-union.v1',status='PASS_COMPLETE_816_ORIGINALS_LIBRARY_UNION_AND_FINAL_JOIN',
  source_sha256=q['source_sha256'],native_sha256=q['native_sha256'],cases=816,populations=8,frames=33372,owner_snapshots=121224,owner_logical_bytes=84168081792,
  all_original_actual_paths_covered_exactly_once=True,actual_entries=len(original),actual_files=sum(r['type']=='file'for r in original.values()),
  actual_file_bytes=sum(r.get('bytes',0)for r in original.values()),all_current158_inputs_covered_in_complete_library_union=True,
  all_sources_results_and_modes_unchanged=True,all_eight_library_ZIP_bytes_SHA_and_xattrs_reread=True,
  original_source_basis='Exact immutable 2848 158-file original816 input archive; four explicit complete profile inverses to actual2895',
  original_input_library_file_id='libfile_fde3_f-f90e719e481c8191b6191d752592610b_8da960a3c0b48191a74898256d846263',
  complete_cold_library_file_id='libfile_fde3_f-2879e398d62c8191bcc89fb14465be28_8da960a3c0b48191a74898256d846263',
  checkpoint_layout='Eight complete population raw archives plus this complete final-supervisor join archive; coverage maps bind the union of every original path.',
  old2894_unknown816_session83086_restarted=False,original56_lost_fullraw_relabelled_persistent=False,prior_native_PASS_transferred=False,
  numerical_qualification_added_by_packaging=False,full_PyTorch_rewrite_claimed=False,population_archives=packages)
 save(OUT/'complete-library-union.json',result)
 tar=ARCHIVES/(NAME+'.tar.gz')
 command=[sys.executable,'-I','-S','-B',str(PACKAGER),'--root',str(OUT),'--output',str(tar)]
 run=subprocess.run(command,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 for suffix,data in (('.pack.stdout',run.stdout),('.pack.stderr',run.stderr)):(ARCHIVES/(NAME+suffix)).write_bytes(data)
 save(ARCHIVES/(NAME+'.pack.terminal.json'),dict(argv=command,exit_code=run.returncode,stdout_EOF=True,stderr_EOF=True,stdout_bytes=len(run.stdout),stderr_bytes=len(run.stderr)))
 need(run.returncode==0 and not run.stderr,'complete joined original packager')
 side=Path(str(tar)+'.manifest.jsonl.gz');verification=Path(str(tar)+'.verification.json')
 proof=load(verification);need(proof['status']=='PASS_COMPLETE_EVIDENCE_TAR_READBACK','complete joined archive readback')
 zpath=ARCHIVES/(NAME+'.zip')
 with zipfile.ZipFile(zpath,'x',compression=zipfile.ZIP_STORED)as z:
  for p in(tar,side,verification):z.write(p,p.name)
 with zipfile.ZipFile(zpath)as z:
  need(z.testzip()is None and len(z.infolist())==3,'complete joint ZIP CRC')
  for p in(tar,side,verification):
   with z.open(p.name)as h:need(hashlib.file_digest(h,'sha256').hexdigest()==pin(p)['sha256'],'whole joint ZIP member SHA')
 need(inventory(ACTUAL)==original and inventory(ROOT/'current2895-inputs')==inputs,'frozen actual and inputs unchanged after complete package')
 report=dict(status='PASS_COMPLETE_ORIGINAL816_JOIN_ZIP_AND_UNION_READBACK',path=str(zpath),**pin(zpath),verification=proof,
  complete_library_union=pin(OUT/'complete-library-union.json'),cases=816,populations=8,actual_entries=len(original),actual_files=result['actual_files'],actual_file_bytes=result['actual_file_bytes'])
 save(ARCHIVES/(NAME+'.readback.json'),report);print(json.dumps(report),flush=True)
if __name__=='__main__':main()
