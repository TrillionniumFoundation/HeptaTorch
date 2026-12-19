"""Execute the complete original3838 projection and paired builder on current H inputs."""
from pathlib import Path
import hashlib,json,os,stat,subprocess,sys,time,traceback
R=Path('/tmp/HeptaTorch-joint3838-projection-native-H-v1')
S=Path('/tmp/HeptaTorch-joint3838-public-source-H-v1')
A=Path('/tmp/HeptaTorch-joint3837-public-entry-H-v2/actual')
REPO=Path('/tmp/HeptaTorch-joint3837-public-entry-H-v2/repository')
SOURCE=dict(bytes=12576479,sha256='59845fcaf77e9e1577d073106f699ef53fd3014a963938d713d8aed438c40dec')
PROJECTED=dict(bytes=11435500,sha256='d7e537a577afff8a7f5db8cbcfaf6f0a58dd0837db45d9656b14530e625df7ee')
NATIVE=dict(bytes=13365248,sha256='616260077276cc99de3aaeb30ef8aad03a3f6e226805e7b738f7efee127fa7ff')
BAD=('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(name,x):
 b=x if isinstance(x,bytes)else encode(x)
 q=R/name;q.parent.mkdir(parents=True,exist_ok=True)
 with q.open('xb')as f:f.write(b)
 q.chmod(0o644);need(q.read_bytes()==b,'complete saved file')
def read(q,want=None,mode=0o644):
 q=Path(q);a=q.lstat();need(stat.S_ISREG(a.st_mode)and not q.is_symlink()and a.st_nlink==1 and stat.S_IMODE(a.st_mode)==mode,'ordinary exact-mode input '+str(q))
 b=q.read_bytes();z=q.lstat();need(all(getattr(a,k)==getattr(z,k)for k in('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))and len(b)==a.st_size,'entire unchanged file')
 if want is not None:need(pin(b)=={k:want[k]for k in('bytes','sha256')},'whole fixed input '+str(q))
 return b
raw=sys.stdin.buffer.read();need(pin(raw)==dict(bytes=53552,sha256='85cec1a9ecfd2c67bf0dcf906e977ef27a42121b6c740484035e2bba661f7e5d'),'whole frozen projection-native input envelope')
c=json.loads(raw);need(len(c['files'])==8 and c['source_proof']==dict(bytes=59256,sha256='5b52aa2c88a81f4bde6e18a3f137ce9a9d0ba4d54b66e71aa0cd35ca502f828d'),'complete current source binding')
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated interpreter')
os.umask(0o022);R.mkdir(exist_ok=False);save('request-inputs.json',raw)
try:
 seen=set()
 for row in c['files']:
  name=Path(row['path']);need(not name.is_absolute()and '..'not in name.parts and row['path']not in seen,'closed unique staged input');seen.add(row['path'])
  b=row['content'].encode();need(pin(b)=={k:row[k]for k in('bytes','sha256')}and row['mode']==0o644,'whole staged source')
  save(name,b);read(R/name,row)
 original=read(R/'preparation/basis-prepare_projection.py');derived=read(R/'preparation/prepare_projection.py');inverse=json.loads(read(R/'preparation/prepare-projection-inverse.json'))
 need(pin(original)==inverse['original']and pin(derived)==inverse['derived']and len(inverse['changes'])==1,'complete one-line preparer binding')
 current=original
 for e in inverse['changes']:
  before=e['before'].encode();after=e['after'].encode();need(current.count(before)==e['count']==1,'one complete binding line');current=current.replace(before,after)
 need(current==derived,'whole forward preparer equality')
 for e in reversed(inverse['changes']):
  before=e['before'].encode();after=e['after'].encode();need(current.count(after)==1,'one reverse binding line');current=current.replace(after,before)
 need(current==original,'whole reverse preparer equality')
 proof=read(S/'actual/source-report.json',c['source_proof']);save('source-report-original.json',proof)
 runner=S/'repository/tools/current_runtime/joint3837_fill_reshape_v1/portable-source-v1/run_original_phase.py'
 read(runner,dict(bytes=2376,sha256='511d4d2bb5926f80ac50a399d9554ce18ef3e4f2d5cec3aff87fab4868b55a46'))
 supervisor=REPO/'tools/current_runtime/combined_scalar67_ad3836_v1/source-package/basis-process.py'
 read(supervisor,dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'))
 def phase(name,control,cwd,argv):
  command=[sys.executable,'-I','-S','-B',str(runner),'--supervisor',str(supervisor),'--control',str(control),'--cwd',str(cwd),'--',*map(str,argv)]
  save(name+'-outer-request.json',dict(argv=command,timeout_seconds=1260,original_phase_timeout_seconds=1200))
  t=time.monotonic();q=subprocess.run(command,capture_output=True,timeout=1260);elapsed=time.monotonic()-t
  save(name+'-outer.stdout',q.stdout);save(name+'-outer.stderr',q.stderr)
  save(name+'-outer-terminal.json',dict(exit_code=q.returncode,elapsed_seconds=elapsed,timeout_seconds=1260,stdout=pin(q.stdout),stderr=pin(q.stderr),stdout_EOF=True,stderr_EOF=True))
  need(q.returncode==0,'original phase '+name+' failed; original streams retained')
  term=json.loads(read(control/'terminal.json'));need(term['started']and term['exit_code']==0 and term['timeout_seconds']==1200 and term['stdout_EOF']and term['stderr_EOF']and term['stderr_bytes']==0 and not any(term.get(k)for k in BAD),'original successful cleanup '+name)
  return term
 parent=A/'parent';basis=parent/'inputs/build-basis';projection=R/'projection'
 projection_term=phase('projection',R/'projection-control',R,[sys.executable,'-I','-S','-B',R/'preparation/prepare_projection.py','--source-root',S/'actual','--parent-source',parent/'source/aggregate.hepta','--parent-projection',parent/'native/build/reachable/original-project/aggregate.hepta','--adapter',parent/'native-package/projection-package','--joint-package',REPO/'tools/current_runtime/joint3837_fill_reshape_v1/source-stage-package','--incoming-package',S/'repository/tools/current_runtime/f32_saved_fill_incoming3838_v1/source-package','--basis',basis,'--canonical-source',parent/'canonical800.hepta','--old-status-source',R/'preparation/basis-old_admit_readonly.py','--output',projection])
 preflight_raw=read(projection/'actual-preflight/preflight/report.json');preflight=json.loads(preflight_raw)
 need(preflight['status']=='PASS_ORIGINAL800_PROJECTION_AND_ORIGINAL_CAPACITY_SOURCE_ONLY'and preflight['source']==SOURCE and preflight['projected']==PROJECTED and preflight['functions']==3634 and len(preflight['units'])==31 and preflight['all_original800_in_actual_partition'],'complete original projection-capacity gate')
 read(projection/'projection-package/source-lock.json',dict(bytes=2889,sha256='8d13ac2cbea9993c80e0f601d2afb78adc29f7d22e1e6851fddf7c1c3f8c2600'))
 native=R/'native';build=native/'build'
 native_argv=[sys.executable,'-I','-S','-B',native/'package/build.py','--source',S/'actual/joint3838/aggregate.hepta','--base',basis,'--projection-package',projection/'projection-package','--canonical-source',parent/'canonical800.hepta','--compiler',basis/'inputs/toolchain/stack-module-compiler','--linker',basis/'inputs/toolchain/stack-linker-session','--output',build]
 need(len(native_argv)==19,'original direct19-argument native request')
 native_term=phase('native',native/'control',native,native_argv)
 pair_raw=read(build/'paired.json');pair=json.loads(pair_raw)
 need(pair['status']=='PASS_COMPLETE_SOURCE_AND_IDENTICAL_PAIRED_NATIVE_BUILD_ONLY'and pair['source']==SOURCE and pair['projected_source']==PROJECTED and pair['native']==NATIVE and pair['products_count']==len(pair['products'])==66 and pair['all_products_whole_bytes_and_modes_identical']and pair['all_inputs_unchanged']and pair['original_phase_timeout_seconds']==1200 and pair['original_native_image_limit_bytes']==16777216,'complete identical paired result')
 for row in pair['products']:
  need(read(build/'native-first'/row['path'],row,row['mode'])==read(build/'native-second'/row['path'],row,row['mode']),'complete66 paired products')
 need(len(pair['build_reports'])==2,'both complete reports')
 for side,descriptor in zip(('native-first','native-second'),pair['build_reports'],strict=True):
  need(descriptor['path']==side+'/build.json','original report order');receipt=json.loads(read(build/descriptor['path'],descriptor))
  need(receipt['status']=='PASS_NATIVE_BUILD_ONLY'and receipt['link_exit']==0 and receipt['all_inputs_unchanged']and not receipt['objects_reused']and receipt['limits']==c['original_limits']and receipt['units_planned']==len(receipt['units'])==31 and len(receipt['processes'])==32,'complete original14 limits and31 units')
  for process in receipt['processes']:
   need(process['started']and process['exit_code']==0 and process['stdout_EOF']and process['stderr_EOF']and process['stderr_bytes']==0 and not any(process.get(k)for k in BAD),'all64 original compiler/linker terminals')
 for row in c['files']:read(R/row['path'],row)
 read(S/'actual/source-report.json',c['source_proof'])
 report=dict(status='PASS_FRESH3838_ORIGINAL_PROJECTION_AND_DIRECT_PAIRED_NATIVE',source=SOURCE,projected=PROJECTED,native=NATIVE,source_report=c['source_proof'],preflight=pin(preflight_raw),paired_report=pin(pair_raw),source_root=str(S/'actual'),projection_root=str(projection),build_root=str(build),source_phase_original=str(S/'source-control'),projection_phase=projection_term,native_phase=native_term,units=31,paired_products=66,compiler_linker_processes=64,original_limits=c['original_limits'],direct_native_profile=True,native_guard_executed=False,complete_physical_J_pending=True,numerical_qualification_granted=False,full_PyTorch_rewrite_complete=False)
 save('report.json',report);print(json.dumps({k:report[k]for k in('status','source','native','units','paired_products','compiler_linker_processes','build_root')},sort_keys=True),flush=True)
except BaseException:
 save('failure.json',dict(status='FAIL_FRESH3838_PROJECTION_NATIVE',error=traceback.format_exc()));raise
