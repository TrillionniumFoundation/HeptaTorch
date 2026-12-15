#!/usr/bin/env python3
"""Real owned-child RLIMIT_AS refusal and recovery around the unchanged whole Add92 gate."""
import argparse,collections,fcntl,hashlib,json,os,re,resource,signal,stat,sys,time,traceback
from pathlib import Path
TARGETS=("Add-first","Add-repeat")
HEADROOM=65536
BASELINE_REPORT_SHA="63c33f2af40c9f6134b21d312f7a7722c61620994b6ea08b449fe367465cea6d"
SOURCE_SHA="150d612de44a8566c9f08519375e1d4412b5d197b903d99618a3d297f6f8b3b4"
NATIVE_SHA="57329d5a9792f9823943f136e8727f89ba7fa26723f5ccf741c324f1e3c0e10a"
def need(ok,label):
 if not ok:raise AssertionError(label)
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(v):return json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def normalized(v):return json.loads(canonical(v))
def dump(p,v):p.open("x").write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def bind(p,expected=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),"ordinary single-link input")
 b=p.read_bytes();z=p.lstat()
 need(all(getattr(a,n)==getattr(z,n)for n in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable whole input")
 need(expected is None or sha(b)==expected,"exact input digest: "+str(p));return b
def owner_fact(s):return dict(pointer=s["pointer"],length=s["length"],live=s["live"],sha256=sha(s["bytes"]))
def limits(raw):
 m=re.search(rb"^Max address space\s+(\S+)\s+(\S+)\s+bytes\s*$",raw,re.M)
 need(m is not None,"actual full Linux address-space limit row")
 return [resource.RLIM_INFINITY if x==b"unlimited"else int(x)for x in m.groups()]
def birth(raw,pid):
 prefix,tail=raw.rsplit(b")",1);need(int(prefix.split(b" ",1)[0])==pid,"actual owned PID in proc stat")
 return int(tail.split()[19])
def vm_size(raw):
 m=re.search(rb"^VmSize:\s+(\d+)\s+kB\s*$",raw,re.M);need(m is not None,"actual native VmSize")
 return int(m[1])*1024
def verify_os(control,root,X,before,pid,request,ordinal):
 need(control["label"]in TARGETS and control["ordinal"]==ordinal and control["pid"]==pid,"exact controlled native command")
 need(control["headroom_bytes"]==HEADROOM and control["before_owner"]==owner_fact(before),"actual whole pre-refusal Owner")
 need(control["request_sha256"]==sha(request)and control["request_bytes"]==len(request)<4096,"same complete bounded backward packet")
 need(before["length"]>2*HEADROOM,"existing Owner clone exceeds entire extra address-space budget")
 captures={}
 for stage in("before","limited","refused","restored"):
  item=control["proc"][stage];need(set(item)=={"stat","status","limits","maps"},"all four complete proc inputs")
  rows={}
  for field,record in item.items():
   name=control["label"]+"-"+stage+"."+field;p=root/name
   need(X.file_record(p)==record,"entire original proc bytes and physical identity")
   rows[field]=bind(p,record["sha256"])
  need(birth(rows["stat"],pid)==control["start_ticks"],"same exact child incarnation at each control stage")
  captures[stage]=rows
 original=limits(captures["before"]["limits"]);temporary=limits(captures["limited"]["limits"])
 need(original==control["original_limit"]and temporary==[control["soft_limit"],original[1]],"actual original and lowered soft/hard OS limits")
 need(control["vm_bytes"]==vm_size(captures["before"]["status"])and control["soft_limit"]==control["vm_bytes"]+HEADROOM,"literal OS VmSize plus declared headroom")
 need(original[0]==resource.RLIM_INFINITY or control["soft_limit"]<original[0],"original soft limit really lowered")
 need(original[1]==resource.RLIM_INFINITY or control["soft_limit"]<original[1],"hard limit never raised or changed")
 need(limits(captures["refused"]["limits"])==temporary and limits(captures["restored"]["limits"])==original,"limit held through refusal and actually restored")
 need(all(x["maps"]==captures["before"]["maps"]for x in captures.values()),"all original native mappings unchanged through refusal/restoration")
 need(control["restored_limit"]==original and control["native_alive_after_refusal"]is True,"live native with exact limits restored")
 need(control["allocation_site"]=="transaction-entry-or-owner-clone"and control["deep_internal_growth_qualified"]is False,"bounded allocation claim")
 return control

def resource_class(f,X,controls_root,*,replay=False,recorded=None):
 class ResourceRun(f.native.CapturedRun):
  def __init__(self,*args,**kwargs):
   super().__init__(*args,**kwargs);self.resource_rows=[];self.resource_pending=[];self.resource_position=0
   self.resource_dir=controls_root/self.path.name
   if not replay:self.resource_dir.mkdir(parents=True,exist_ok=False)
   self.recorded=recorded or []
   self.pidfd=None if replay else os.pidfd_open(self.session.pid)
  def proc(self,label,stage):
   result={}
   for field in("stat","status","limits","maps"):
    b=Path("/proc")/str(self.session.pid)/field
    p=self.resource_dir/(label+"-"+stage+"."+field);p.open("xb").write(b.read_bytes())
    result[field]=X.file_record(p)
   return result
  def call(self,commands,*,label,error=0,readonly=False):
   if label not in TARGETS:return super().call(commands,label=label,error=error,readonly=readonly)
   need(error==0 and not readonly and len(commands)==1 and commands[0][:3]==(2301,1,1),"only unchanged successful retained Add backward command")
   need(self.resource_position<len(TARGETS)and label==TARGETS[self.resource_position],"fixed first/repeat allocation control order")
   request=self.wire.packet(commands);before=self.owner("resource-"+label+"-setup",True)
   need(before["length"]>2*HEADROOM and len(request)<4096,"real bounded entry allocation setup")
   start_frame=self.session.frames
   if replay:
    need(self.resource_position<len(self.recorded),"complete originally captured OS control")
    row=normalized(self.recorded[self.resource_position])
    verify_os(row,self.resource_dir,X,before,self.session.pid,request,self.resource_position)
    need(row["before_frame"]==start_frame,"exact actual controlled exchange position")
   else:
    need(self.session.poll()is None,"native child alive before resource control")
    original=list(resource.prlimit(self.session.pid,resource.RLIMIT_AS))
    captures=dict(before=self.proc(label,"before"))
    status=bind(self.resource_dir/(label+"-before.status"))
    stat_raw=bind(self.resource_dir/(label+"-before.stat"))
    vm=vm_size(status);soft=vm+HEADROOM;start_ticks=birth(stat_raw,self.session.pid)
    need(original[0]==resource.RLIM_INFINITY or soft<original[0],"lower original soft limit")
    need(original[1]==resource.RLIM_INFINITY or soft<original[1],"preserve original hard limit")
    row=dict(label=label,ordinal=self.resource_position,pid=self.session.pid,start_ticks=start_ticks,before_frame=start_frame,
     before_owner=owner_fact(before),request_sha256=sha(request),request_bytes=len(request),original_limit=original,vm_bytes=vm,
     headroom_bytes=HEADROOM,soft_limit=soft,proc=captures,allocation_site="transaction-entry-or-owner-clone",deep_internal_growth_qualified=False)
    self.resource_pending.append(row)
    need(birth(Path("/proc").joinpath(str(self.session.pid),"stat").read_bytes(),self.session.pid)==start_ticks,"owned incarnation before setting its limit")
    resource.prlimit(self.session.pid,resource.RLIMIT_AS,(soft,original[1]))
   try:
    if not replay:
     need(list(resource.prlimit(self.session.pid,resource.RLIMIT_AS))==[soft,original[1]],"actual limited OS tuple")
     row["proc"]["limited"]=self.proc(label,"limited")
    result=super().call(commands,label="resource-"+label+"-refusal",error=3)
    need(not result,"allocator refusal returns no partial results")
    if not replay:
     row["proc"]["refused"]=self.proc(label,"refused")
     row["native_alive_after_refusal"]=self.session.poll()is None
   finally:
    if not replay:
     need(self.session.poll()is None,"original owned child survives refusal")
     need(birth(Path("/proc").joinpath(str(self.session.pid),"stat").read_bytes(),self.session.pid)==start_ticks,"restore limits only on original child")
     resource.prlimit(self.session.pid,resource.RLIMIT_AS,tuple(original))
     row["restored_limit"]=list(resource.prlimit(self.session.pid,resource.RLIMIT_AS));row["proc"]["restored"]=self.proc(label,"restored")
   after=self.owner("resource-"+label+"-restored-owner",True)
   need(after==before,"all Owner pointer length live and every byte unchanged after real allocation refusal")
   observed=dict(refusal_frame=self.session.frames,refusal_status=self.frames[-1]["observed_status"],after_owner=owner_fact(after))
   need(observed["refusal_frame"]==start_frame+1 and observed["refusal_status"]==3,"one actual refused original packet")
   if replay:need(all(row[k]==v for k,v in observed.items()),"entire captured refusal and Owner reconstruction")
   else:row.update(observed);verify_os(row,self.resource_dir,X,before,self.session.pid,request,self.resource_position)
   result=super().call(commands,label=label,error=0,readonly=False)
   recovered=dict(recovery_frame=self.session.frames,recovery_status=self.frames[-1]["observed_status"],same_command_recovered=True)
   need(recovered["recovery_frame"]==start_frame+2 and recovered["recovery_status"]==0,"same complete command succeeds after restoring only resource limit")
   if replay:need(all(row[k]==v for k,v in recovered.items()),"actual identical-command recovery reconstruction")
   else:row.update(recovered);self.resource_pending.remove(row)
   self.resource_rows.append(row);self.resource_position+=1
   return result
  def finish(self):
   super().finish()
   if self.pidfd is not None:os.close(self.pidfd);self.pidfd=None
 return ResourceRun

def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("--mode",choices=("native","replay"),required=True)
 p.add_argument("--scope",choices=("probe1","original92"),required=True)
 for name in("producer","baseline-report","binary","build-report","reference","original-package","output"):p.add_argument("--"+name,type=Path,required=True)
 a=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"Python -I -S -B")
 out=a.output.absolute()
 if a.mode=="native":out.mkdir(parents=True,exist_ok=False)
 need(out.is_dir()and not out.is_symlink(),"distinct real output")
 sys.path.insert(0,str(a.producer.resolve(strict=True)))
 import support,build_binding,reference_binding,gate,model,cases,execution_support as X
 baseline_raw=bind(a.baseline_report,BASELINE_REPORT_SHA);baseline=json.loads(baseline_raw)
 need(baseline["status"]=="PASS_SUPERVISED_TYPED_BACKWARD92_WITH_COMPLETE_RAW_REPLAY","original full92 qualification retained")
 producers=X.producer_inventory();need(producers==baseline["producer_files"],"every original producer unmodified")
 f=gate.framework(a.original_package);original_sources=f.old.original_inventory()
 need(gate.ADMISSION["native_allocation_faults_not_claimed"]is True,"original claims unchanged")
 script=bind(__file__);raw_root=out/"raw";os_root=out/"os-controls"
 current=None;fd=None;locked=False
 result=dict(status="RUNNING",schema="heptatorch.cross-family-add2281.real-entry-allocation.v1",mode=a.mode,scope=a.scope,
  producer=producers,source_sha256=SOURCE_SHA,native_sha256=NATIVE_SHA,script_sha256=sha(script),
  original_gate_modified=False,original92_numerical_controls_and_release_predicates_unchanged=True,
  allocation_domain="transaction-entry-or-owner-clone",deep_internal_growth_qualified=False,
  numerical_expectations_computed_by_host=False,Torch_executed=False,native_executed=False,
  complete_PyTorch_contracts_closed=0,full_pytorch_rewrite_complete=False)
 try:
  lock=Path("/data/heptatorch-1b03-f64-reference-official-numpy-v1/private/strict-oracle.lock")
  fd=os.open(lock,os.O_RDONLY|os.O_NOFOLLOW);li=os.fstat(fd)
  need(stat.S_ISREG(li.st_mode)and li.st_size==0 and li.st_nlink==1,"unchanged existing shared custody lock")
  stamp=lambda s:[s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
  need(stamp(li)==stamp(lock.lstat()),"existing custody lock identity")
  fcntl.flock(fd,fcntl.LOCK_SH);locked=True
  build=build_binding.bind_current(a.build_report,a.binary);reference=reference_binding.bind(a.reference)
  need(build["source_sha256"]==SOURCE_SHA and build["native_sha256"]==NATIVE_SHA and build["functions"]==2281,"exact unchanged native2281 build and entire ancestry")
  observations=bind(a.reference/"reference/observations.jsonl");reference_report=bind(a.reference/"reference/report.json")
  recipes=bind(a.producer/"recipes.jsonl","0c19ef4ae428521eb35126d6cff3814f80e37cf662b7a2a166bfb38823782e5a")
  validation=model.validate(observations,json.loads(reference_report),recipes)
  need(validation==reference["complete_reference_validation"],"complete existing actual92 full17 and independent IEEE reference")
  all_rows=[json.loads(x)for x in observations.splitlines()]
  need([r["spec"]for r in all_rows]==cases.rows()and len(all_rows)==92,"whole unchanged original92 reference denominator")
  selected=all_rows[:1]if a.scope=="probe1"else all_rows
  expected_faults=2*sum(r["spec"]["implementation_domain"]=="supported"for r in selected)
  need(expected_faults==(2 if a.scope=="probe1"else 128),"declared actual resource denominator")
  result.update(build=build,reference=reference,original_sources=original_sources,selected_indices=[r["spec"]["index"]for r in selected],cases=len(selected),expected_real_allocation_refusals=expected_faults)
  if a.mode=="native":
   raw_root.mkdir();os_root.mkdir();files={};children=[];resources={};counts=collections.Counter()
   for name,body in zip(X.REFERENCE_FILES,(observations,reference_report,recipes)):
    (raw_root/name).open("xb").write(body);files[name]=X.file_record(raw_root/name)
   resource_run=resource_class(f,X,os_root)
   for row in selected:
    space=os.statvfs(out);need(space.f_bavail*space.f_frsize>=8<<30,"original 8GiB complete-case capacity floor")
    name="case-"+str(row["spec"]["index"]).zfill(6)
    current=resource_run(f.wire,f.observe,a.binary,raw_root/name);result["native_executed"]=True
    final=gate.execute_case(f,current,row);current.finish()
    required=2 if row["spec"]["implementation_domain"]=="supported"else 0
    need(current.resource_position==len(current.resource_rows)==required and not current.resource_pending,"all declared actual resource controls complete")
    census={str(q.relative_to(raw_root)):X.file_record(q)for q in sorted((raw_root/name).rglob("*"))if q.is_file()};files.update(census)
    child=dict(name=name,path=name,geometry_index=row["spec"]["index"],frames=len(current.frames),owner_observations=len(current.owners),owner_objects=len(current.owner_objects),
     exit_code=current.session.poll(),native_sha256=current.session.binary_sha256,rollback_bytes=current.rollback_bytes,readonly_bytes=current.readonly_bytes,
     files={n:census[name+"/"+n]for n in sorted(f.replay.PRINCIPAL)},final=final)
    children.append(child);resources[name]=current.resource_rows;counts.update(final["actual_counts"])
    print(json.dumps(dict(completed=len(children),case=row["spec"]["name"],real_refusals=required,frames=len(current.frames))),flush=True);current=None
   totals=X.complete_counts(counts,children,all_rows)if a.scope=="original92"else dict(frames=sum(x["frames"]for x in children),owner_observations=sum(x["owner_observations"]for x in children),ordered_events=sum(x["final"]["ordered_events"]for x in children),fields=17*counts["snapshots"])
   need(f.replay.E.file_census(raw_root)==set(files),"entire original principal/reference/CAS raw census")
   for name,fact in files.items():need(X.file_record(raw_root/name)==fact,"every captured raw byte and physical identity unchanged")
   control_files={str(q.relative_to(os_root)):X.file_record(q)for q in sorted(os_root.rglob("*"))if q.is_file()}
   result.update(children=children,files=files,resources=resources,os_control_files=control_files,actual_counts=dict(counts),**totals)
  else:
   recorded_raw=bind(out/"native.json");recorded=json.loads(recorded_raw)
   need(recorded["status"]=="PASS_NATIVE_REAL_ALLOCATION_AND_ORIGINAL_GATE"and recorded["scope"]==a.scope and recorded["script_sha256"]==sha(script),"exact complete native supplement")
   for name,value in (("build",build),("reference",reference),("producer",producers),("original_sources",original_sources)):
    need(normalized(recorded[name])==normalized(value),"complete original binding unchanged: "+name)
   need(recorded["selected_indices"]==result["selected_indices"]and recorded["expected_real_allocation_refusals"]==expected_faults,"fixed native scope")
   files=recorded["files"];control_files=recorded["os_control_files"];children=[];resources={};counts=collections.Counter()
   need(f.replay.E.file_census(raw_root)==set(files),"whole raw census before replay")
   need(f.replay.E.file_census(os_root)==set(control_files),"all real OS control files and no extras")
   for name,fact in files.items():need(X.file_record(raw_root/name)==fact,"all complete native raw files")
   for name,fact in control_files.items():need(X.file_record(os_root/name)==fact,"all complete actual resource files")
   need(len(recorded["children"])==len(selected),"exact entire selected native population")
   for row,child in zip(selected,recorded["children"]):
    name=child["name"];need(name=="case-"+str(row["spec"]["index"]).zfill(6),"fixed original case order")
    replay_session=f.replay.ReplaySession(raw_root,child,files,NATIVE_SHA)
    resource_run=resource_class(f,X,os_root,replay=True,recorded=recorded["resources"][name])
    current=resource_run(f.wire,f.observe,None,raw_root/name,session=replay_session,persist=False)
    final=gate.execute_case(f,current,row);current.finish();actual=replay_session.check_reconstruction(current,final,row["spec"]["index"])
    required=2 if row["spec"]["implementation_domain"]=="supported"else 0
    need(current.resource_position==required and current.resource_rows==recorded["resources"][name],"all actual OS controls independently validated")
    children.append(actual);resources[name]=current.resource_rows;counts.update(final["actual_counts"]);current=None
   totals=X.complete_counts(counts,children,all_rows)if a.scope=="original92"else dict(frames=sum(x["frames"]for x in children),owner_observations=sum(x["owner_observations"]for x in children),ordered_events=sum(x["final"]["ordered_events"]for x in children),fields=17*counts["snapshots"])
   need(children==recorded["children"]and dict(counts)==recorded["actual_counts"]and all(recorded[k]==v for k,v in totals.items()),"every original observation/event/CAS/child/final-audit reconstructed")
   for name,fact in files.items():need(X.file_record(raw_root/name)==fact,"complete raw custody after replay")
   for name,fact in control_files.items():need(X.file_record(os_root/name)==fact,"complete OS resource custody after replay")
   need(bind(out/"native.json")==recorded_raw,"native success record unchanged")
   result.update(actual_counts=dict(counts),**totals,complete_raw_reconstruction=True,actual_control_records_revalidated=True,
    native_report=dict(bytes=len(recorded_raw),sha256=sha(recorded_raw)),raw_files=len(files),os_control_file_count=len(control_files))
  expected_names={"case-"+str(row["spec"]["index"]).zfill(6)for row in selected}
  need(set(resources)==expected_names and {c["name"]for c in children}==expected_names,"exact selected child and resource key populations")
  if a.mode=="replay":need(set(recorded["resources"])==expected_names,"no ignored native resource entries")
  for name,body in zip(X.REFERENCE_FILES,(observations,reference_report,recipes)):
   need(bind(raw_root/name)==body,"complete captured reference file equals independently bound original actual reference")
  expected_proc_files={
   "case-"+str(row["spec"]["index"]).zfill(6)+"/"+label+"-"+stage+"."+field
   for row in selected if row["spec"]["implementation_domain"]=="supported"
   for label in TARGETS for stage in("before","limited","refused","restored")
   for field in("stat","status","limits","maps")}
  need(set(control_files)==expected_proc_files,"exact supported-case target stage and proc-field file population")
  faults=sum(len(x)for x in resources.values());need(faults==expected_faults,"all exact real refusals and identical-command recoveries")
  need(build_binding.bind_current(a.build_report,a.binary)==build,"complete native build and all ancestor inputs unchanged")
  need(reference_binding.bind(a.reference)==reference,"complete original92 reference and private custody unchanged")
  need(X.producer_inventory()==producers and f.old.original_inventory()==original_sources and bind(__file__)==script and bind(a.baseline_report)==baseline_raw,"all original and new sources unchanged")
  need(stamp(li)==stamp(os.fstat(fd))==stamp(lock.lstat()),"existing shared lock unchanged")
  result.update(status="PASS_NATIVE_REAL_ALLOCATION_AND_ORIGINAL_GATE"if a.mode=="native"else"PASS_PURE_FULL_RAW_AND_OS_RESOURCE_REPLAY",
   real_allocation_refusals=faults,identical_command_recoveries=faults,complete_build_and_reference_bound_before_after=True,
   all_original_sources_unchanged=True,original_baseline_false_allocator_flag_preserved=True)
 except BaseException as ex:
  result.update(status="FAIL",error_type=type(ex).__name__,error=str(ex),traceback=traceback.format_exc())
  if current is not None and a.mode=="native":
   result["partial_resources"]=current.resource_rows;result["pending_resources"]=current.resource_pending
   try:
    code=current.failure()
    if code is None and current.pidfd is not None:
     signal.pidfd_send_signal(current.pidfd,signal.SIGKILL);until=time.monotonic()+5
     while current.session.poll()is None and time.monotonic()<until:time.sleep(.01)
    result["failed_child_exit_code"]=current.session.poll()
   except BaseException:result["cleanup_error"]=traceback.format_exc()
  raise
 finally:
  if fd is not None:
   if locked:fcntl.flock(fd,fcntl.LOCK_UN)
   os.close(fd)
  dump(out/(a.mode+".json"),result)
 print(json.dumps({k:result.get(k)for k in("status","scope","cases","frames","owner_observations","fields","real_allocation_refusals","identical_command_recoveries")}),flush=True)
if __name__=="__main__":main()
