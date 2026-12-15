"""Version the obsolete invalid-opcode inputs without changing any numerical or Owner assertion."""
import ast,copy,hashlib,json,stat,sys
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink()
 b=p.read_bytes();z=p.lstat();assert all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"))
 return b
def pin(p):b=read(p);return dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(p.stat().st_mode))
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def defs(raw):
 lines=raw.splitlines(keepends=True)
 return {n.name:b"".join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def predicates(raw):
 return[ast.dump(n,include_attributes=False)for n in ast.walk(ast.parse(raw))if isinstance(n,ast.Call)and
  ((isinstance(n.func,ast.Attribute)and n.func.attr=="check")or(isinstance(n.func,ast.Name)and n.func.id in("require","need")))]
observed=Path("/home/qian-qi/heptatorch-1b03-invalid-suffix-protocol-observation-v1/complete-observation-readback.json")
obs_raw=read(observed);assert sha(obs_raw)=="2f05fe4dfbe50a279e676102c6b663993c1a30f7dd121e48ed0f1fc6fca8f30b"
obs=json.loads(obs_raw);assert obs["status"]=="PASS_COMPLETE_BOUNDED_OPCODE_OBSERVATION_REPLAY"
assert obs["actual_statuses"]=={"125":1,"127":10,"65534":4,"65535":4}and obs["frames"]==20 and obs["owner_observations"]==13
assert obs["complete_failed_packet_owner_rollback"]and obs["original_probe_remains_failed"]
for task,count,wanted in(
 ("signbit97",504,"34b2ad3807e92a82cc605b2556208ba39ddd6d1c4541cfed9248df2af7e17974"),
 ("index866",502,"78b31e436af3484961e15515811c8b78e9a2a735606e1db93bcb77bed72d72fa")):
 old=Path("/home/qian-qi/heptatorch-1b03-"+task+"-current2019-src-v2")
 new=Path("/home/qian-qi/heptatorch-1b03-"+task+"-current2019-src-v3");new.mkdir(exist_ok=False)
 repo=new/"repository";repo.mkdir()
 stage_raw=read(old/"derivation.json");assert sha(stage_raw)==wanted;stage=json.loads(stage_raw);assert stage["source_files"]==count
 for name,row in stage["files"].items():
  p=old/"repository"/name;assert pin(p)==row
  q=repo/name;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(read(p));q.chmod(row["mode"]);assert pin(q)==row
 for name in("original-run.py","source-proof.json","prepare.py","prepare-inputs.json","repair.py","repair-inputs.json"):
  q=new/name;q.write_bytes(read(old/name));q.chmod(stat.S_IMODE((old/name).stat().st_mode))
 (new/"prerequisite-derivation.json").write_bytes(stage_raw);(new/"protocol-observation.json").write_bytes(obs_raw)
 if task=="signbit97":
  path=repo/"tests/signbit/native.py";before=read(path)
  (new/"original-native.py").write_bytes(before)
  changes=[
   ("unassigned opcode inputs","for opcode in (125, 127):","for opcode in (65534, 65535):"),
   ("explicit diagnostic result names","original_unknown125_rejected=True, unknown127_rejected=True","unknown65534_rejected=True, unknown65535_rejected=True")]
 else:
  path=repo/"tests/typed_index_select/run.py";before=read(path)
  (new/"original-admitted-run.py").write_bytes(before)
  changes=[
   ("FE invalid suffix","if invalid:body+=struct.pack('<8Q',125,n.wire.reference(1),0,0,0,0,0,0)","if invalid:body+=struct.pack('<8Q',65535,n.wire.reference(1),0,0,0,0,0,0)"),
   ("index selection invalid suffix","n.wire.packet([command,(125,source)])","n.wire.packet([command,(65535,source)])"),
   ("original Bool successful-prefix invalid suffix","w.packet(commands+[(125,b)])","w.packet(commands+[(65535,b)])")]
 after=before
 for label,a,b in changes:
  assert after.count(a.encode())==1,(task,label);after=after.replace(a.encode(),b.encode(),1)
 inverse=after
 for label,a,b in reversed(changes):
  assert inverse.count(b.encode())==1;inverse=inverse.replace(b.encode(),a.encode(),1)
 assert inverse==before and predicates(before)==predicates(after)
 olddefs,newdefs=defs(before),defs(after);assert set(olddefs)==set(newdefs)
 changed=[name for name in olddefs if olddefs[name]!=newdefs[name]]
 assert changed==["packet_controls"]if task=="signbit97"else len(changed)==3 and not set(changed)&{"profile","main","qualify","reference","Observer"}
 path.write_bytes(after)
 stage["files"][str(path.relative_to(repo))]=pin(path)
 edits=[dict(purpose=label,before=a,after=b)for label,a,b in changes]
 original_file=new/("original-native.py"if task=="signbit97"else"original-admitted-run.py")
 stage["protocol_control_adaptation"]=dict(previous_derivation=pin(new/"prerequisite-derivation.json"),
  original_file=pin(original_file),original_filename=original_file.name,adapted_path=str(path.relative_to(repo)),adapted_file=pin(path),
  edits=edits,changed_definitions=changed,whole_previous_source_inverse_exact=True,
  every_original_check_and_require_call_AST_unchanged=True,numerical_expectations_modified=False,
  original_reference_and_numerical_cases_modified=False,original_main_and_qualify_bodies_modified=False,
  actual_bounded_protocol_observation=pin(new/"protocol-observation.json"),
  original_probe_failure_retained=True,bounded_observation_is_not_complete_regression_qualification=True,
  numerical_case_count=97 if task=="signbit97"else 866,
  protocol_control_assertion_count=13 if task=="signbit97"else 78,
  unknown_error_code_unchanged=4,complete_owner_rollback_assertions_unchanged=True)
 if task=="signbit97":
  stage["original97_cases_and13_controls_unchanged"]=False
  stage["original97_numerical_cases_unchanged"]=True
  stage["all13_control_assertions_and_full_rollback_predicates_unchanged"]=True
 else:
  stage["original866_cases_and78_controls_unchanged"]=False
  stage["original866_numerical_cases_unchanged"]=True
  stage["all78_control_assertions_and_full_rollback_predicates_unchanged"]=True
  stage["runner_adaptation"]["edits"].extend(edits)
  stage["runner_adaptation"].pop("changed_definition",None)
  full_old=read(new/"original-run.py");full_new=after
  for edit in reversed(stage["runner_adaptation"]["edits"]):
   a,b=edit["before"].encode(),edit["after"].encode();assert full_new.count(b)==1;full_new=full_new.replace(b,a,1)
  assert full_new==full_old
  stage["runner_adaptation"]["changed_definitions"]=[n for n,v in defs(full_old).items()if v!=defs(after)[n]]
  stage["runner_adaptation"]["after"]=pin(path)
 stage["source_files"]=len(stage["files"]);assert stage["source_files"]==count
 stage["installed_snapshot_pending"]=True
 for name,row in stage["files"].items():assert pin(repo/name)==row
 previous=json.loads(stage_raw)
 for name,row in previous["files"].items():assert pin(old/"repository"/name)==row
 assert read(old/"derivation.json")==stage_raw
 dump(new/"derivation.json",stage);(new/"protocol-prepare.py").write_text(sys.argv[1])
 print(json.dumps(dict(task=task,status="PREPARED_EXPLICIT_UNKNOWN_OPCODE_SUCCESSOR_NOT_RUNTIME",
  source_files=count,changed_definitions=changed,derivation=pin(new/"derivation.json"),
  adapted_source=pin(path),all_original_check_calls_unchanged=True,previous_stage_unchanged=True),sort_keys=True),flush=True)
