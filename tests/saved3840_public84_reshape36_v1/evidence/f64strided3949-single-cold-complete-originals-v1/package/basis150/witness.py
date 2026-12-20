"""Read the completed first cold build without granting paired/public qualification."""
from pathlib import Path
import hashlib,json,stat
SCOPE='SINGLE_COLD_FUNCTIONAL_ONLY_PAIRED_AND_PUBLIC_ENTRY_UNQUALIFIED'
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def check(binding):
 inputs={}
 def read(p,w=None):
  p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)in(0o644,0o500),'whole regular source or executable');b=p.read_bytes();need(ident(p.lstat())==ident(s)and len(b)==s.st_size,'stable complete input')
  if w is not None:
   need(pin(b)=={k:w[k]for k in('bytes','sha256')},'whole expected bytes '+str(p))
   if 'mode'in w:need(stat.S_IMODE(s.st_mode)==w['mode'],'original mode')
   if 'physical'in w:need(ident(s)==w['physical'],'same current-run physical identity')
  row=dict(**pin(b),mode=stat.S_IMODE(s.st_mode),physical=ident(s));key=str(p.resolve());need(key not in inputs or inputs[key]==row,'unchanged complete physical input');inputs[key]=row;return b
 need(binding['scope']==SCOPE and not binding['paired_qualification_granted']and not binding['public_entry_qualification_granted'],'explicit single cold scope')
 root=Path(binding['actual_root']);proofs=[]
 for row in binding['source_reports']:
  raw=read(root/row['path'],row);p=json.loads(raw);need(p['status']==row['status'],'completed original source stage');proofs.append(p)
  for path,w in p['inputs'].items():read(path,w)
 current=proofs[0];need(current['source']==binding['source']and current['projected']==binding['projected']and current['unit_count']==31 and current['external_calls']==31898,'complete actual v4 source binding')
 for i in(0,1,2):
  need(proofs[i]['parent_source_gate']=={k:binding['source_reports'][i+1][k]for k in('bytes','sha256')},'full actual parent report join')
 build=json.loads(read(root/'paired-native/native-first/build.json',binding['first_build']));need(build['status']=='PASS_NATIVE_BUILD_ONLY'and not build['objects_reused']and len(build['units'])==31 and len(build['processes'])==32 and build['all_inputs_unchanged'],'one completed cold build only')
 need(build['source_sha256']==binding['projected']['sha256']and dict(bytes=build['native_bytes'],sha256=build['native_sha256'])==binding['image']and build['manifest_sha256']==current['candidate_manifest']['sha256'],'whole current source manifest and image')
 for path,row in build['inputs'].items():read(path,row)
 first=root/'paired-native/native-first'
 for row in build['processes']:
  need(row['started']and row['exit_code']==0 and row['stdout_EOF']and row['stderr_EOF']and row['stderr_bytes']==0,'every complete original compiler/linker terminal')
  n=row['name'];read(first/('heptatorch'if n=='link'else n+'.o'),dict(bytes=row['stdout_bytes'],sha256=row['stdout_sha256']));read(first/(n+'.stderr'),dict(bytes=row['stderr_bytes'],sha256=row['stderr_sha256']))
  if n!='link':read(first/(n+'.hepta'),dict(bytes=row['input_bytes'],sha256=row['input_sha256']))
 for name in binding['successful_controls']:
  control=root/name;raw=read(control/'runner.json');r=json.loads(raw)
  if name in binding['nested_receipts']:
   row=binding['nested_receipts'][name];phases=json.loads(read(root/row['path'],row));selected=[p['receipt']for p in phases if p['name']==row['phase_name']];need(selected==[r],'complete original paired phase-list receipt join')
  else:need(read(control/'terminal.json')==raw,'complete original public phase terminal join')
  need(r['timeout_seconds']==1200 and r['exit_code']==0 and r['stdout_EOF']and r['stderr_EOF']and not r['forced_cleanup']and not r['cleanup_errors']and not r['running_descendants_after_cleanup'],'successful original1200 phase')
  for stream in('stdout','stderr'):read(control/('runner.'+stream),dict(bytes=r[stream+'_bytes'],sha256=r[stream+'_sha256']))
 t=json.loads(read(Path(binding['outer_terminal']['path']),binding['outer_terminal']));need(t['timed_out']and t['timeout_seconds']==1200 and t['exit_code']==-9,'failed overall entry is preserved')
 image=first/'heptatorch';read(image,binding['image']);need(inputs[str(image)]['mode']==0o500,'actual executable500')
 for path,row in list(inputs.items()):read(path,row)
 return dict(status='PASS_SINGLE_COLD_CURRENT_BYTES_AND_COMPLETED_SOURCE_WITNESS',scope=SCOPE,source=binding['source'],image=binding['image'],first_build=binding['first_build'],source_reports=binding['source_reports'],inputs=inputs,paired_qualification_granted=False,public_entry_qualification_granted=False,original35_qualified=False)
