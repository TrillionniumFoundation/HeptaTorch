#!/usr/bin/env python3
"""Exact aggregate4GiB/1500-child/1800-outer independent complete runtime readback."""
import argparse,ast,hashlib,io,json,os,resource,signal,subprocess,sys,time,traceback,types,zipfile
from pathlib import Path,PurePosixPath
MEMORY=4294967296;INNER=1500;OUTER=1800;RUN=52999943024;HEAD='4778fa6cf7824f590f6e408d95bbc434dc0d2be6'
OLD='heptatorch-current110-(?:toolchain|native|source|machine|api112|copy112|fixed208|sgd-lifecycle|original3043-matching|original3043-canonical)-[0-9]+-[0-9]+'
NEW=OLD.replace('original3043-canonical)','original3043-canonical|scalar-runtime-readback)')
ORIGINAL_RESOURCE={'bytes':66111,'sha256':'cbfc04d73c0c611b51283d0667b6819f3de5a8813cff4cd00dceed35a727b29f'}
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def read(p,want=None):
 a=p.lstat();need(p.is_file()and not p.is_symlink()and a.st_nlink==1,'ordinary full readback input');b=p.read_bytes();z=p.lstat();fields=('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns');need(tuple(getattr(a,k)for k in fields)==tuple(getattr(z,k)for k in fields)and len(b)==a.st_size,'complete stable input EOF')
 if want is not None:need(pin(b)==want,'whole fixed readback input '+str(p))
 return b,{'path':str(p),**pin(b),'current_physical':[getattr(a,k)for k in fields]}
def save(p,v):
 b=(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)[0]==b,'whole create-only report inverse');return pin(b)
def load(p,name):
 b,_=read(p);m=types.ModuleType(name);m.__file__=str(p);exec(compile(b,str(p),'exec'),m.__dict__);return m
def package_inputs(package):
 b,manifest=read(package/'FIXED_READBACK_INPUTS.json');j=json.loads(b);need(j['schema']=='heptatorch.scalar-result.complete-runtime-readback-source-package.v1','explicit complete readback package');rows={}
 for name,want in j['files'].items():
  p=PurePosixPath(name);need(not p.is_absolute()and '..'not in p.parts and str(p)==name,'contained full source role');_,rows[name]=read(package/name,want)
 need('READBACK_PIPELINE.py'in rows and pin(read(Path(__file__))[0])==j['files']['READBACK_PIPELINE.py'],'actual complete stage/worker controller belongs to fixed source package');return manifest,rows
def resource_module(package,out):
 before,_=read(package/'basis/ORIGINAL_CI_CONTROLLER.py',ORIGINAL_RESOURCE);text=before.decode();need(text.count(OLD)==1,'one entire original stage selector');after=text.replace(OLD,NEW);need(after.count(NEW)==1 and after.replace(NEW,OLD)==text,'one full resource-controller selector inverse')
 old=ast.parse(before).body;new=ast.parse(after).body;need(len(old)==len(new)and [getattr(a,'name',None)for a,b in zip(old,new)if ast.dump(a,include_attributes=False)!=ast.dump(b,include_attributes=False)]==['observe_limits'],'every resource function retained; only explicit service-name selector changed')
 path=out/'resource.py';path.write_bytes(after.encode());save(out/'WHOLE_RESOURCE_INVERSE.json',{'before':{'pin':pin(before),'whole_utf8':text},'after':{'pin':pin(after.encode()),'whole_utf8':after},'edits':[{'before':OLD,'after':NEW}],'whole_inverse_equal':True,'all_resource_constants_algorithms_and_child_EOF_checks_unchanged':True})
 R=load(path,'_whole_original_resource_control_for_readback');need(R.MEMORY_MAX==MEMORY and R.WALL_SECONDS==600 and R.duration_seconds('25min')==INNER and R.duration_seconds('30min')==OUTER,'complete original duration parser and constants');return R
def group(name):
 p=PurePosixPath(name);need(p.is_absolute()and'..'not in p.parts and str(p)==name,'canonical actual readback cgroup');return Path('/sys/fs/cgroup').joinpath(*p.parts[1:])
def fixed_reader(source,pins_path,destination):
 raw,_=read(pins_path);pins=json.loads(raw);need(pins['schema']=='heptatorch.scalar-result.whole-live-reader-source-package.v1'and pins['complete_files']==len(pins['files'])==21,'entire explicit21 reader source package');destination.mkdir();rows={}
 for name,want in pins['files'].items():
  logical=PurePosixPath(name);need(str(logical)==name and not logical.is_absolute()and'..'not in logical.parts,'contained exact reader role');b,row=read(source/name,want);target=destination/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b);need(read(target,want)[0]==b,'whole actual reader copy inverse');rows[name]=row
 return rows
def pure_process(script,arguments,package,directory,cgroup,parent_pid,deadline):
 directory.mkdir();body,source=read(script);bootstrap,bootstrap_row=read(package/'NO_NATIVE_PROCESS_BOOTSTRAP.py');argv=[sys.executable,'-I','-S','-B',str(package/'NO_NATIVE_PROCESS_BOOTSTRAP.py'),'--script',str(script),'--bytes',str(len(body)),'--sha256',pin(body)['sha256'],'--',*map(str,arguments)];env={'PATH':'/usr/bin:/bin','LC_ALL':'C','PYTHONDONTWRITEBYTECODE':'1'};remaining=deadline-time.monotonic();need(remaining>0,'one combined actual1500 readback deadline');save(directory/'REQUEST.json',{'argv':argv,'environment':env,'cwd':str(directory),'script':source,'bootstrap':bootstrap_row,'absolute_worker_deadline_monotonic':deadline,'worker_seconds_remaining_at_launch':remaining,'parent_pid':os.getpid(),'aggregate_cgroup':str(cgroup)})
 started=time.monotonic();process=None;code=None;error=None;actions=[]
 with(directory/'stdout.bin').open('xb')as stdout,(directory/'stderr.bin').open('xb')as stderr:
  try:
   process=subprocess.Popen(argv,cwd=directory,env=env,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,start_new_session=True);code=process.wait(timeout=max(0.001,deadline-time.monotonic()))
  except BaseException:
   error=traceback.format_exc()
   if process is not None and process.poll()is None:actions.append({'pid':process.pid,'signal':'SIGKILL','target':'owned pure-reader process group'});os.killpg(process.pid,signal.SIGKILL);code=process.wait(timeout=5)
  finally:stdout.flush();stderr.flush();os.fsync(stdout.fileno());os.fsync(stderr.fileno())
 members=(cgroup/'cgroup.procs').read_text();children=sorted(str(p)for p in cgroup.iterdir()if p.is_dir());gone={int(x)for x in members.split()}=={parent_pid,os.getpid()}and not children;out,out_row=read(directory/'stdout.bin');err,err_row=read(directory/'stderr.bin');record={'pid':process.pid if process else None,'returncode':code,'reaped':process is not None and process.poll()is not None,'stdout_EOF':gone,'stderr_EOF':gone,'complete_stdout':out_row,'complete_stderr':err_row,'cgroup_members_after':members,'child_cgroups':children,'failure':error,'termination_actions':actions,'elapsed_seconds':time.monotonic()-started,'absolute_worker_deadline_monotonic':deadline,'native_executed':False,'Torch_executed':False};save(directory/'TERMINAL.json',record);need(gone,'actual pure-reader child has no descendants before full stream EOF');need(code==0 and error is None and not err,'actual complete pure-reader zero exit and full empty stderr');need(read(script)[0]==body and read(package/'NO_NATIVE_PROCESS_BOOTSTRAP.py')[0]==bootstrap,'entire executed reader and execution-denial bootstrap unchanged');return record
def reference_roles(artifact,reader,output):
 output.mkdir();reference=output/'reference';upstream=output/'upstream';reference.mkdir();upstream.mkdir();path=artifact/'runtime-inputs/reference.zip';raw,_=read(path,{'bytes':298778,'sha256':'e285474943c16cc5b2bbceb9f6cc56e9910276b4396237299cb858bdaf1a5182'});want={'EXPLICIT_CPP_CASES.json':{'bytes':2530473,'sha256':'161cb5635cbe3bd4678b8ea49e63edbbca40b58d07205853f47b4f061eb87eea'},'CPP_OBSERVATIONS.json':{'bytes':2163109,'sha256':'3716a101299f752ebe07323f0f60f0873143acc51e87a3443d360b5c88c250bb'}};found={};census=[]
 with zipfile.ZipFile(io.BytesIO(raw))as z:
  need(len(z.infolist())==97,'all97 original fixed reference members')
  for info in z.infolist():
   body=z.read(info);need(len(body)==info.file_size,'whole original reference CRC/EOF');census.append({'path':info.filename,**pin(body),'CRC32':info.CRC})
   for role,expected in want.items():
    if pin(body)==expected:need(role not in found,'one exact original reference role');found[role]=info.filename;(reference/role).write_bytes(body)
 need(set(found)==set(want),'both whole exact original case/oracle roles')
 for name,relative in(('ScalarType.cpp','c10/core/ScalarType.cpp'),('ScalarTypeEnum.h','torch/headeronly/core/ScalarType.h')):
  target=upstream/relative;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(read(reader/'basis'/name)[0])
 save(output/'WHOLE_REFERENCE_CENSUS.json',{'archive':pin(raw),'members':census,'roles':found,'all97_members_full_read':True,'Torch_executed':False});return reference,upstream
def worker(a):
 need(not a.output.exists(),'fresh complete pure-read worker output');a.output.mkdir();start=time.monotonic();deadline=start+INNER;error=None;results={};processes=[];read(a.package/'FIXED_READBACK_INPUTS.json',{'bytes':a.manifest_bytes,'sha256':a.manifest_sha256});package_manifest,source_before=package_inputs(a.package);cg=group(a.cgroup)
 try:
  need(os.getppid()==a.parent_pid and os.getpriority(os.PRIO_PROCESS,0)==19,'actual aggregate worker parent and nice19');need(Path('/proc/self/cgroup').read_text()=='0::'+a.cgroup+'\n'and(cg/'memory.max').read_text().strip()==str(MEMORY),'worker actually shares exact4GiB service');need({int(x)for x in(cg/'cgroup.procs').read_text().split()}=={a.parent_pid,os.getpid()}and not[p for p in cg.iterdir()if p.is_dir()],'whole aggregate contains only stage and pure worker before children');need(resource.getrlimit(resource.RLIMIT_CPU)==(resource.RLIM_INFINITY,resource.RLIM_INFINITY)and(cg/'cpu.max').read_text().split()[0]=='max','original no additional CPU quota');save(a.output/'REQUEST.json',{'pid':os.getpid(),'actual_parent_pid':os.getppid(),'cgroup':a.cgroup,'inner_seconds':INNER,'outer_seconds':OUTER,'aggregate_memory_max_bytes':MEMORY,'nice':19,'package_manifest':package_manifest,'source_inputs':source_before,'absolute_combined_deadline_monotonic':deadline})
  def run(label,script,arguments,report):
   process=pure_process(script,arguments,a.package,a.output/(label+'-process'),cg,a.parent_pid,deadline);processes.append({'label':label,**process});raw,row=read(report);value=json.loads(raw);need(value.get('error')is None and str(value.get('status','')).startswith('PASS'),'whole actual independent stage report passes '+label);results[label]={'report':row,'result':value};return value
  derived=a.output/'derived';process=pure_process(a.package/'DERIVE_COMPLETE_FORMAL_READER.py',['--basis',a.package/'basis','--output',derived],a.package,a.output/'derive-original-formal-process',cg,a.parent_pid,deadline);processes.append({'label':'derive-original-formal',**process});relation_raw,relation_row=read(derived/'COMPLETE_FORMAL_READER_INVERSE.json');relation=json.loads(relation_raw);need(relation['whole_original_inverse_equal']is True and relation['all_nonmain_function_ASTs_equal']is True and relation['entire_source110_toolchain4_native65_machine64_algorithm_region_byte_equal']is True and len(relation['edits'])==8,'actual complete original formal reader8-edit derivation');results['derive-original-formal']={'whole_inverse':relation_row,'actual_derivation_completed':True}
  read(derived/'COMPLETE_FORMAL_READER.py',{'bytes':19634,'sha256':'fefa8ddf0f0d4bfb5e20c58137767d1d7c6b43cce7b21a8e352313860764240a'})
  artifact=a.custody/'artifact';binding=a.custody/'ACTUAL_RUN_BINDING.json';audit=a.output/'original-runtime-audit';run('original-runtime-audit',a.package/'AUDIT_ORIGINAL_RUNTIME.py',['--artifact',artifact,'--binding',binding,'--pipeline',a.package/'basis/ORIGINAL_RUNTIME_PIPELINE.py','--output',audit],audit/'REPORT.json')
  formal=a.output/'original65-machine64';run('original65-machine64',derived/'COMPLETE_FORMAL_READER.py',['--binding',binding,'--archive',a.custody/'COMPLETE_SOURCE_RUN.zip','--census',a.custody/'CENSUS.json','--output',formal],formal/'REPORT.json')
  reference,upstream=reference_roles(artifact,a.reader,a.output/'complete-original-reference');neutral=a.output/'neutral';run('neutral',a.package/'basis/ORIGINAL_NEUTRAL_READER.py',['--native-root',artifact/'scalar-runtime/worker/neutral','--reference-root',reference,'--upstream-root',upstream,'--protocol-admission',a.reader/'basis/ORIGINAL_PROTOCOL_ADMISSION.py','--protocol-model',a.reader/'basis/ORIGINAL_COMPLETE_HIA_MODEL.py','--protocol-closure',a.reader/'basis/COMPLETE_VALUE_CLOSURE.hepta','--output',neutral],neutral/'REPORT.json')
  capsule=artifact/'scalar-runtime/worker/LIVE_FAMILIES_COMPLETE.zip';live=a.output/'complete-live';run('complete-live',a.reader/'review.py',['--capsule',capsule,'--output',live,'--mode','complete'],live/'REPORT.json')
  mutants=a.output/'semantic-mutants';run('semantic-mutants',a.package/'CHECK_READER_MUTATIONS.py',['--reader-package',a.reader,'--reader-pins',a.package/'LIVE_READER_PINS.json','--capsule',capsule,'--positive-report',live/'REPORT.json','--output',mutants],mutants/'REPORT.json')
  need(results['complete-live']['result']['result']['complete_live_family_gate']is True and results['semantic-mutants']['result']['status']=='PASS_ALL6_FULL_READER_SEMANTIC_REFUSALS','entire same-real-capsule complete positive and all6 intended refusals');need(package_inputs(a.package)==(package_manifest,source_before),'whole unchanged worker source before and after every pure child');need(time.monotonic()<deadline,'all full readback stages within one original1500 budget')
 except BaseException:error=traceback.format_exc()
 report={'schema':'heptatorch.scalar-result.complete-runtime-readback-worker.v1','status':'FAIL_COMPLETE_RUNTIME_INDEPENDENT_READBACK'if error else'PASS_COMPLETE_RUNTIME_INDEPENDENT_READBACK_ONLY','error':error,'elapsed_seconds':time.monotonic()-start,'inner_seconds':INNER,'outer_seconds':OUTER,'aggregate_memory_max_bytes':MEMORY,'nice':os.getpriority(os.PRIO_PROCESS,0),'processes':processes,'results':results,'source_run':RUN,'source_head':HEAD,'native_executed':False,'Torch_executed':False,'runtime_qualified':False,'whole_frontend_qualified':False,'production_registry_changed':False};save(a.output/'REPORT.json',report);print(json.dumps({'status':report['status'],'error':error,'runtime_qualified':False},sort_keys=True),flush=True);return int(error is not None)
def stage(a):
 need(not a.output.exists(),'fresh exact formal readback stage');a.output.mkdir();started=time.monotonic();error=None;limits=None;terminal=None;complete=None;before={};inputs={}
 try:
  source_manifest,source_rows=package_inputs(a.package);before={'package_manifest':source_manifest,'package_files':source_rows};copied=a.output/'source';copied.mkdir()
  for name in['FIXED_READBACK_INPUTS.json',*source_rows]:
   body,_=read(a.package/name);target=copied/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(body);need(read(target)[0]==body,'every complete actual readback controller snapshot inverse')
  reader=a.output/'fixed-live-reader';reader_rows=fixed_reader(a.reader_source,a.package/'LIVE_READER_PINS.json',reader);before['reader_source_files']=reader_rows;R=resource_module(copied,a.output);limits=R.observe_limits(a.unit,19,memory_max=MEMORY,wall_seconds=OUTER);need(all(row['quota']=='max'for row in limits['ancestor_CPU_limits']),'all actual ancestor CPU limits contain no extra quota');save(a.output/'OBSERVED_LIMITS.json',limits)
  binding_raw,binding_row=read(a.custody/'ACTUAL_RUN_BINDING.json');binding=json.loads(binding_raw);need((binding['schema'],binding['run_id'],binding['job_id'],binding['run_attempt'],binding['head'],binding['artifact_id'])==('heptatorch.scalar-result.actual-runtime-artifact-binding.v1',RUN,164103345183,1,HEAD,18348091979),'exact already-completed original source runtime and artifact');need(binding['archive']=={'bytes':45947465,'sha256':'ccda71f01115d67b6651c8bf1076759a1b7284a82dfca644d54f2e12642e26a1'},'fixed actual whole formal runtime ZIP')
  for name,want in [('COMPLETE_SOURCE_RUN.zip',binding['archive']),('CENSUS.json',binding['census']),('COMPLETE_SOURCE_JOB.log',binding['complete_job_log'])]:_,inputs[name]=read(a.custody/name,want)
  inputs['ACTUAL_RUN_BINDING.json']=binding_row;capture_raw,inputs['REPORT.json']=read(a.custody/'REPORT.json');capture=json.loads(capture_raw);need(capture['status']=='PASS_COMPLETE_OFFICIAL_FIXED_RUNTIME_CUSTODY'and capture['error']is None,'actual full official source run and job capture completed');save(a.output/'BEFORE_INPUTS.json',{'source':before,'custody':inputs})
  argv=[sys.executable,'-I','-S','-B',str(copied/'READBACK_PIPELINE.py'),'worker','--package',str(copied),'--reader',str(reader),'--custody',str(a.custody),'--output',str(a.output/'worker'),'--parent-pid',str(os.getpid()),'--cgroup',limits['cgroup'],'--manifest-bytes',str(source_manifest['bytes']),'--manifest-sha256',source_manifest['sha256']];code,stdout,stderr,terminal=R.child(argv,a.repo,a.output,limits['cgroup']);need(code==0 and not stderr,'complete aggregate pure-read worker zero exit and full empty stderr');complete=json.loads(read(a.output/'worker/REPORT.json')[0]);need(complete['status']=='PASS_COMPLETE_RUNTIME_INDEPENDENT_READBACK_ONLY'and complete['error']is None,'all exact-source readback stages and six semantic refusals completed')
  after_manifest,after_rows=package_inputs(a.package);need((after_manifest,after_rows)==(source_manifest,source_rows),'entire original readback package physically unchanged');need(package_inputs(copied)[1].keys()==source_rows.keys(),'entire executed copied source closure retained')
  for name in['FIXED_READBACK_INPUTS.json',*source_rows]:need(read(copied/name)[0]==read(a.package/name)[0],'every executed whole copied source still equals exact declared original')
  for name,row in reader_rows.items():need(read(a.reader_source/name)[1]==row,'entire declared source-owned live reader physically unchanged');need(read(reader/name)[0]==read(a.reader_source/name)[0],'whole executed reader copy unchanged')
  for name,row in inputs.items():need(read(a.custody/name)[1]==row,'entire actual official custody input physically unchanged')
  memory_after=(group(limits['cgroup'])/'memory.events').read_text();events=lambda raw:{r.split()[0]:int(r.split()[1])for r in raw.splitlines()};old_events=events(limits['memory_events_before']);new_events=events(memory_after);need(all(old_events[k]==new_events[k]for k in('oom','oom_kill','oom_group_kill')),'no actual aggregate OOM or descendant kills');save(a.output/'FINAL_INPUTS.json',{'source':before,'custody':inputs,'all_full_inputs_unchanged':True})
 except BaseException:error=traceback.format_exc()
 memory_after=(group(limits['cgroup'])/'memory.events').read_text()if limits else None;report={'schema':'heptatorch.scalar-result.formal-independent-runtime-readback.v1','status':'FAIL_FORMAL_COMPLETE_INDEPENDENT_READBACK'if error else'PASS_FORMAL_COMPLETE_INDEPENDENT_READBACK_ONLY','error':error,'elapsed_seconds':time.monotonic()-started,'source_run':RUN,'source_head':HEAD,'observed_limits':limits,'memory_events_after':memory_after,'worker_process':terminal,'complete_worker':complete,'all_complete_inputs_unchanged':error is None,'native_executed':False,'Torch_executed':False,'runtime_qualified':False,'whole_frontend_qualified':False,'production_registry_changed':False};save(a.output/'REPORT.json',report);print(json.dumps({'status':report['status'],'error':error,'runtime_qualified':False},sort_keys=True),flush=True);return int(error is not None)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);sub=p.add_subparsers(dest='action',required=True);s=sub.add_parser('stage',allow_abbrev=False);w=sub.add_parser('worker',allow_abbrev=False)
 for parser in(s,w):
  for key in('package','custody','output'):parser.add_argument('--'+key,type=Path,required=True)
 for key in('repo','reader-source'):s.add_argument('--'+key,type=Path,required=True)
 s.add_argument('--unit',required=True);w.add_argument('--reader',type=Path,required=True);w.add_argument('--parent-pid',type=int,required=True);w.add_argument('--cgroup',required=True);w.add_argument('--manifest-bytes',type=int,required=True);w.add_argument('--manifest-sha256',required=True);a=p.parse_args();need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'isolated full assertion-enabled control');return stage(a)if a.action=='stage'else worker(a)
if __name__=='__main__':raise SystemExit(main())
