#!/usr/bin/env python3
"""Replay every original108 Python observation from frozen files.
No Torch, HIA interpreter, tensor executable, child process or network operation is run.
The original numerical/Owner observer body is retained; its process transport is a
read-only cassette. Original success markers are changed explicitly to PURE_REPLAY.
"""
import ast,gzip,hashlib,importlib.util,io,json,lzma,math,os,resource,shutil,stat,struct,sys,textwrap,time,traceback,zipfile
from pathlib import Path,PurePosixPath
ROOT=Path("/tmp/heptatorch-native108-original2954-pure-replay-c10d-v1")
XZ=Path("/tmp/heptatorch-typed-overlap108-native2954-custody-c10d-v2/complete-originals.zip.xz")
MANIFEST=Path("/tmp/heptatorch-typed-overlap108-native2954-custody-c10d-v2/complete-file-manifest.json")
XZ_PIN=dict(bytes=4240036,sha256="21d2704432380f0ef5130a5109dbdce74b09e80e6af9398a0f887cd4fd84f214")
ZIP_PIN=dict(bytes=82348034,sha256="7e8dc7c99266eff8d88625123efe0d6f802372e3c0be70fdf733af4d8205f384")
MANIFEST_PIN=dict(bytes=2023180,sha256="8a84c5adf81ce273d7ab9a9937cead85b82bcac332b2ad87b0608f76188ad027")
FIXTURE_SHA="be6903b9add3b51620a49685ec17088ce237abdbc4427e441f85cfa248025424"
REPORT_SHA="9ef84e1f7bed8642a86d37eb3b5b23b2023b688c0171574ef02e7d557079b860"
NATIVE_PIN=dict(bytes=11182080,sha256="4120fc46c8aa96fc169df094816772f863b03703f1cdf5cbf78c2431c7599531")
def need(value,message):
 if not value:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def hash_file(path):
 digest=hashlib.sha256();size=0
 with path.open("rb")as f:
  for part in iter(lambda:f.read(1048576),b""):digest.update(part);size+=len(part)
 return dict(bytes=size,sha256=digest.hexdigest())
def physical(path):
 s=path.lstat();need(stat.S_ISREG(s.st_mode)and not path.is_symlink()and s.st_nlink==1,"regular input with one link")
 return {k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")}
def save(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def frame_records(raw,magic):
 result=[];at=0
 while at<len(raw):
  need(at+16<=len(raw),"complete recorded frame header")
  marker,size=struct.unpack_from("<8sQ",raw,at);need(marker==magic and 32<=size<=1048576,"whole recorded frame envelope")
  end=at+16+size;need(end<=len(raw),"whole recorded frame body")
  result.append(raw[at:end]);at=end
 need(at==len(raw),"complete recorded wire EOF")
 return result
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original Python isolation and assertions")
 need(not ROOT.exists(),"one new complete pure replay directory")
 ROOT.mkdir();(ROOT/"executed.py").write_bytes(SOURCE_BYTES)
 summary=dict(schema="heptatorch.overlap108.original2954.complete-pure-replay.v1",status="RUNNING",Torch_executed=False,HIA_interpreted=False,native_executed=False,original_processes_restarted=False)
 save(ROOT/"progress.json",summary)
 started=time.monotonic()
 try:
  need(shutil.disk_usage(ROOT).free>=20*(1<<30),"original preservation free-space floor")
  xz_before=physical(XZ);manifest_before=physical(MANIFEST)
  need(hash_file(XZ)==XZ_PIN and hash_file(MANIFEST)==MANIFEST_PIN,"whole exact original input archive and manifest")
  manifest_raw=MANIFEST.read_bytes();manifest=json.loads(manifest_raw)
  need(len(manifest)==4586 and sum(v["bytes"]for v in manifest.values())==81201310,"all original archived files")
  (ROOT/"complete-file-manifest.json.gz").write_bytes(gzip.compress(manifest_raw,compresslevel=6,mtime=0))
  restored=ROOT/"complete-originals.zip"
  with lzma.open(XZ,"rb")as src,restored.open("xb")as dst:
   for part in iter(lambda:src.read(1048576),b""):dst.write(part)
  need(hash_file(restored)==ZIP_PIN,"whole XZ CRC/EOF and exact complete inner ZIP")
  with zipfile.ZipFile(restored)as archive:
   infos=archive.infolist();need(len(infos)==len(manifest)and len({i.filename for i in infos})==len(infos),"entire unique ZIP member population")
   need({i.filename for i in infos}==set(manifest),"no unrecorded or missing member")
   verified=[]
   with (ROOT/"verified-original-members.jsonl").open("x")as ledger:
    for info in infos:
     name=info.filename;expected=manifest[name]
     need(not info.is_dir() and not PurePosixPath(name).is_absolute() and ".."not in PurePosixPath(name).parts,"safe complete regular member")
     mode=stat.S_IMODE(info.external_attr>>16)
     need(stat.S_ISREG(info.external_attr>>16)and mode==expected["mode"]and info.file_size==expected["bytes"],"entire original member mode/extent "+name)
     digest=hashlib.sha256();count=0
     with archive.open(info)as stream:
      for part in iter(lambda:stream.read(1048576),b""):digest.update(part);count+=len(part)
     need(dict(bytes=count,sha256=digest.hexdigest())=={k:expected[k]for k in("bytes","sha256")},"whole original SHA/ZIP CRC/EOF "+name)
     row=dict(path=name,mode=mode,bytes=count,sha256=digest.hexdigest());ledger.write(json.dumps(row,sort_keys=True)+"\n");verified.append(row)
   def original(name):
    data=archive.read(name);need(pin(data)=={k:manifest[name][k]for k in("bytes","sha256")},"whole reread "+name);return data
   fixture=original("source/fixture/overlap108.py")
   need(pin(fixture)==dict(bytes=26355,sha256=FIXTURE_SHA),"complete fixed original observer")
   special=original("source/fixture/special4_original.py")
   need(pin(special)==dict(bytes=25949,sha256="b4fade1b61e3ac8b90686880fcaf28d05978ee1a4259a1fc3b02e34c9d999562"),"complete original special4 basis")
   fixed_helpers={"source/owner_client.py":(9780,"dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"),"source/owner_memory.py":(6156,"59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547"),"source/protocol.py":(4215,"7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9")}
   fixture_root=ROOT/"fixture";fixture_root.mkdir()
   for rel in ["special4_original.py","references/overlap108.json.gz",*fixed_helpers]:
    source_name="source/fixture/"+rel;data=original(source_name);p=fixture_root/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data);os.chmod(p,manifest[source_name]["mode"])
    if rel in fixed_helpers:need(pin(data)==dict(bytes=fixed_helpers[rel][0],sha256=fixed_helpers[rel][1]),"exact complete unmodified helper")
   derived=fixture.decode();edits=[]
   for old,new in [
    ("status='PASS_OVERLAP108_EXACT_REFERENCE_NATIVE_AND_LIFECYCLE'","status='PASS_OVERLAP108_EXACT_REFERENCE_PURE_REPLAY_AND_LIFECYCLE'"),
    ("actual_native_executed=True)","actual_native_executed=False)"),
    ("actual_native_executed=True,Torch_executed=False","actual_native_executed=False,Torch_executed=False"),
    ("'_EXACT_REFERENCE_NATIVE_AND_COMPLETE_OWNER_LIFECYCLE'","'_EXACT_REFERENCE_PURE_REPLAY_AND_COMPLETE_OWNER_LIFECYCLE'"),
    ("schema='heptatorch.typed-overlap108.fixed-reference-native.v1'","schema='heptatorch.typed-overlap108.fixed-reference-pure-replay.v1'")]:
    need(derived.count(old)==1 and new not in derived,"one exact scope-only source change")
    at=derived.index(old);derived=derived.replace(old,new,1);edits.append(dict(old=old,new=new,offset_at_edit=at))
   inverse=derived
   for e in reversed(edits):
    need(inverse.count(e["new"])==1,"one exact source inverse");inverse=inverse.replace(e["new"],e["old"],1)
   need(inverse.encode()==fixture,"entire original observer source inverse")
   def nested(text,name):
    parent=next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)and n.name=="native")
    nodes=[n for n in ast.walk(parent)if isinstance(n,ast.FunctionDef)and n.name==name];need(len(nodes)==1,"one nested original helper")
    return ast.dump(nodes[0],include_attributes=False)
   for name in("tensor","owner","call","create"):
    need(nested(derived,name)==nested(fixture.decode(),name)==nested(special.decode(),name),"whole original Owner helper unchanged "+name)
   begin="   # BEGIN ORIGINAL COMPLETE CLEANUP\n";end="   # END ORIGINAL COMPLETE CLEANUP"
   old_cleanup=fixture.decode().split(begin)[1].split(end)[0];new_cleanup=derived.split(begin)[1].split(end)[0]
   need(new_cleanup==old_cleanup,"entire original eight-table cleanup unchanged")
   derived_path=fixture_root/"overlap108_pure.py";derived_path.write_text(derived)
   save(ROOT/"source-inverse.json",dict(status="PASS_ENTIRE_ORIGINAL_OBSERVER_INVERSE",original=pin(fixture),derived=pin(derived.encode()),edits=edits,whole_owner_functions=["tensor","owner","call","create"],complete_cleanup_equal=True,no_numeric_predicate_changed=True))
   report_raw=original("full108/actual/report.json");need(pin(report_raw)==dict(bytes=26744721,sha256=REPORT_SHA),"entire original main108 report")
   recorded=json.loads(report_raw);del report_raw
   need(recorded["cases"]==recorded["planned_cases"]==108 and recorded["planned_backward_calls"]==324 and not recorded["failures"]and recorded["frames"]==4536 and recorded["owner_snapshots"]==14472,"whole original recorded result population")
   request=json.loads(original("full108/request.json"));binary=Path(request["binary"])
   binary_before=physical(binary);need(hash_file(binary)==NATIVE_PIN and recorded["native"]==NATIVE_PIN,"exact existing original native artifact read only")
   bound_before=original("full108/binding-before.json");bound_after=original("full108/binding-after.json")
   need(bound_before==bound_after,"complete original archived before/after binder bytes")
   binding_pin=pin(bound_before);del bound_before,bound_after
   snap_raw=original("full108/actual/owner-snapshots.json");snapshots=json.loads(snap_raw);del snap_raw
   need(len(snapshots)==14472 and sum(s["bytes"]for s in snapshots)==recorded["owner_logical_bytes"],"complete original Owner snapshot population")
   owner_identity={}
   for row in snapshots:
    key=row["sha256"];need(len(key)==64 and key==key.lower(),"full Owner key")
    if key in owner_identity:need(owner_identity[key]==row["bytes"],"identical repeated Owner extent")
    else:owner_identity[key]=row["bytes"]
   owner_members={n for n in manifest if n.startswith("full108/actual/owners/")}
   need(len(owner_identity)==recorded["complete_owner_files"]==4015 and owner_members=={"full108/actual/owners/"+key+".bin.gz"for key in owner_identity},"exact entire Owner CAS population")
   owner_unique_bytes=0
   for key,size in owner_identity.items():
    data=gzip.decompress(original("full108/actual/owners/"+key+".bin.gz"))
    need(pin(data)==dict(bytes=size,sha256=key),"complete original Owner gzip CRC/EOF and bytes")
    owner_unique_bytes+=size
   del data
   blocked=[]
   def audit(event,args):
    if event in("os.fork","os.forkpty","os.posix_spawn","os.exec","subprocess.Popen")or event.startswith("os.exec"):
     blocked.append(event);raise RuntimeError("OS process execution forbidden during pure replay")
   sys.addaudithook(audit)
   module_name="complete_original108_pure_replay";spec=importlib.util.spec_from_file_location(module_name,derived_path);module=importlib.util.module_from_spec(spec);sys.modules[module_name]=module;spec.loader.exec_module(module)
   original_load=module.load;session_records=[];consumed_snapshots=[]
   def offline_type(protocol):
    class OfflineSession(protocol.Session):
     def __init__(self,executable,*,directory=None,**kwargs):
      need(not kwargs and directory is not None,"only original recorded session arguments")
      need(Path(executable)==binary,"one original artifact identity, read only")
      self.directory=Path(directory);self.directory.mkdir(parents=True,exist_ok=False);self.case_index=int(self.directory.parent.name.split("-")[1])
      self.prefix="full108/actual/case-%04d/"%self.case_index
      self.event_bytes=original(self.prefix+"events.json");self.events=json.loads(self.event_bytes)
      self.owner_rows=[e["owner"]for e in self.events if "owner"in e]
      need(all(r["case"]==self.case_index for r in self.owner_rows),"all original case Owner indices")
      self.original_request_bytes=original(self.prefix+"transport/requests.frames.bin")
      self.original_response_bytes=original(self.prefix+"transport/responses.frames.bin")
      self.requests=frame_records(self.original_request_bytes,b"HTOWNR01");self.responses=frame_records(self.original_response_bytes,b"HTOWNS01")
      self.transport=json.loads(original(self.prefix+"transport/transport.json"))
      need(self.transport["exit_code"]==0 and self.transport["responses_before_stdin_eof"]and self.transport["frames"]==len(self.requests)==len(self.responses)==recorded["results"][self.case_index]["frames"],"original successful finite native transport")
      need(self.transport["executable_sha256"]==NATIVE_PIN["sha256"]and len(self.transport["rows"])==len(self.responses),"complete original native transport identity")
      for index,(response,row)in enumerate(zip(self.responses,self.transport["rows"]),1):
       need(row==dict(frame=index,pid=self.transport["pid"],response_bytes=len(response)-16,stdin_open=True),"entire original frame metadata")
      self.frames=0;self.owner_at=0;self.pending=False;self.last_key=None;self.last_owner=None;self.read_owner_bytes=0
     def send(self,raw):
      need(not self.pending and self.frames<len(self.requests)and raw==self.requests[self.frames],"every complete generated original request frame byte")
      self.pending=True
     def receive(self):
      need(self.pending and self.frames<len(self.responses),"one captured response for each actual original request")
      raw=self.responses[self.frames];self.frames+=1;self.pending=False;return raw[16:]
     def owner(self,read_bytes=True):
      need(read_bytes and self.owner_at<len(self.owner_rows),"every complete captured Owner read in source order")
      row=self.owner_rows[self.owner_at];self.owner_at+=1;key=row["sha256"]
      if key!=self.last_key:
       self.last_owner=gzip.decompress(original("full108/actual/owners/"+key+".bin.gz"));self.last_key=key
       need(pin(self.last_owner)==dict(bytes=row["bytes"],sha256=key),"complete observed Owner payload")
      data=self.last_owner;self.read_owner_bytes+=len(data);consumed_snapshots.append(row)
      need((row["pointer"]==0)==(len(data)==0),"captured actual pointer and complete extent")
      # The external control-header live==1 was asserted by every original
      # successful OwnerSession.owner call. It is a recorded-source premise;
      # this offline consumer does not reread the terminated process memory.
      return dict(pointer=row["pointer"],length=len(data),bytes=data,live=1)
     def finish(self,expected=0,**kwargs):
      need(expected==0 and not kwargs and not self.pending and self.frames==len(self.requests)and self.owner_at==len(self.owner_rows),"whole original session and Owner EOF")
      need((self.directory.parent/"events.json").read_bytes()==self.event_bytes,"every complete regenerated event and Owner label/pointer/hash equal")
      record=dict(case=self.case_index,frames=self.frames,owner_observations=self.owner_at,owner_logical_bytes=self.read_owner_bytes,all_request_bytes_equal=True,all_response_bytes_consumed=True,all_event_bytes_equal=True,original_transport=self.transport,actual_native_executed_here=False,external_live_flag_scope="original successful source assertion; no independent access to dead process control header")
      save(self.directory/"pure-transport.json",record);session_records.append(record);self.last_owner=None
    return OfflineSession
   def offline_load(path,name):
    loaded=original_load(path,name)
    if Path(path).name=="protocol.py":loaded.Session=offline_type(loaded)
    return loaded
   module.load=offline_load
   output=ROOT/"pure";output.mkdir()
   module.source_predicates()
   module.native(binary,output,"full108")
   replay=json.loads((output/"report.json").read_text())
   need(replay["cases"]==108 and not replay["failures"]and replay["actual_native_executed"]is False,"all108 pure replay completed")
   need(consumed_snapshots==snapshots and len(session_records)==108 and sum(r["frames"]for r in session_records)==4536 and sum(r["owner_logical_bytes"]for r in session_records)==recorded["owner_logical_bytes"],"all original snapshot fields/order and wire joins exact")
   allowed_report={"schema","status","actual_native_executed","source","inputs"}
   need(set(replay)==set(recorded),"complete report field set")
   need(all(replay[k]==recorded[k]for k in recorded if k not in allowed_report|{"results"}),"all unchanged whole report fields equal")
   for index,(actual,wanted)in enumerate(zip(replay["results"],recorded["results"])):
    need(set(actual)==set(wanted)and actual["actual_native_executed"]is False,"complete per-case scope")
    need(all(actual[k]==wanted[k]for k in wanted if k not in("status","actual_native_executed")),"all actual original per-case gradients/physical bytes/Versions/held identities/cleanup fields equal")
    old_result=json.loads(original("full108/actual/case-%04d/result.json"%index));need(old_result==wanted,"entire individual original case report equals aggregate")
   need(not blocked and "torch"not in sys.modules,"no OS process execution or Torch import")
   need(physical(binary)==binary_before and hash_file(binary)==NATIVE_PIN,"entire existing native artifact unchanged by readonly hashing")
   need(physical(XZ)==xz_before and hash_file(XZ)==XZ_PIN and physical(MANIFEST)==manifest_before and hash_file(MANIFEST)==MANIFEST_PIN,"complete original archive/manifest physically unchanged")
   summary.update(status="PASS_ALL108_COMPLETE_ORIGINAL_PYTHON_OBSERVER_OWNER_AND_WIRE_PURE_REPLAY",archive=XZ_PIN,inner_zip=ZIP_PIN,original_manifest=MANIFEST_PIN,source=pin(SOURCE_BYTES),original_observer=pin(fixture),derived_observer=pin(derived.encode()),original_report=dict(bytes=26744721,sha256=REPORT_SHA),original_binding= binding_pin,native_artifact_read_only=NATIVE_PIN,all_archived_files=len(verified),all_archived_bytes=sum(v["bytes"]for v in verified),cases=108,backwards=324,frames=4536,unique_owner_files=4015,unique_owner_payload_bytes=owner_unique_bytes,Owner_observations=14472,Owner_logical_bytes=recorded["owner_logical_bytes"],all_original_nested_owner_functions_unchanged=True,all_original_cleanup_unchanged=True,all_original_numerical_predicates_unchanged=True,entire_recorded_result_fields_equal=True,all_source_inputs_physically_unchanged=True,all_input_artifacts_physically_unchanged=True,process_launch_audit_events=blocked,external_control_header_live_flag_independently_reobserved=False,cold_binder_reexecuted=False,original_native_qualification_not_transferred=True,elapsed_seconds=time.monotonic()-started,max_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
   save(ROOT/"sessions.json",session_records);save(ROOT/"report.json",summary);save(ROOT/"progress.json",summary)
   print(json.dumps({k:summary[k]for k in("status","cases","backwards","frames","unique_owner_files","Owner_observations","Owner_logical_bytes","elapsed_seconds","max_rss_kib")},sort_keys=True),flush=True)
 except BaseException as e:
  summary.update(status="FAIL_COMPLETE_ORIGINAL108_PURE_REPLAY",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc(),elapsed_seconds=time.monotonic()-started)
  save(ROOT/"failure.json",summary);save(ROOT/"progress.json",summary);print(json.dumps(summary,sort_keys=True),flush=True);raise
SOURCE_BYTES=sys.stdin.buffer.read()
need(SOURCE_BYTES.startswith(b"#!/usr/bin/env python3\n"),"complete executed source supplied")
main()
