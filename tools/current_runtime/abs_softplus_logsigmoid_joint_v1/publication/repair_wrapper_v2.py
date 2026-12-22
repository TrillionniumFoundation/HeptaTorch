"""Bind handoff metadata outside the frozen scientific manifest without altering scientific checks."""
import ast,hashlib,json,os,re,stat,sys
from pathlib import Path
P=Path("/var/tmp/HeptaTorch-abs-softplus-logsigmoid-joint-publication-v1")
OLD=P/"repository-v1/tools/current_runtime/abs_softplus_logsigmoid_joint_v1"
NEW=P/"repository-v2/tools/current_runtime/abs_softplus_logsigmoid_joint_v1"
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns","st_uid","st_gid")
PRIVATE=re.compile(rb'"(ssh_target|launch_nonce|request_fingerprint|audit_recorded|job_dir)"\s*:')
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(path):
    s=path.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not path.is_symlink()
    return {k:str(getattr(s,k)) for k in FIELDS}
def read(path,want=None):
    before=physical(path);raw=path.read_bytes();assert physical(path)==before
    if want is not None:assert pin(raw)=={k:want[k] for k in("bytes","sha256")},str(path)
    return raw,before
def save(relative,raw):
    path=NEW/relative;path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:assert stream.write(raw)==len(raw);stream.flush();os.fsync(stream.fileno())
    assert path.read_bytes()==raw
    return pin(raw)
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
spec=json.loads((P/"source-v2/repair-spec.json").read_bytes())
old_index_raw,old_index_physical=read(OLD/"EXECUTION_INPUTS.json",{"bytes":187333,"sha256":"b3a8c7257b19f839907b4829b4c88a299fd85d9e9528b18ab26cb13b6ec0f97f"})
old_index=json.loads(old_index_raw);old_rows=old_index["files"];assert len(old_rows)==868
old_source,_=read(OLD/"run.py",spec["before"])
before=spec["replacement"]["before"].encode();after=spec["replacement"]["after"].encode()
assert old_source.count(before)==1
new_source=old_source.replace(before,after);assert new_source.count(after)==1 and new_source.replace(after,before)==old_source
assert pin(new_source)==spec["after"];ast.parse(new_source,filename="run.py")
manifest_raw,_=read(P/"payload-v1/manifest.json",{"bytes":73638406,"sha256":"ba701ca892dffbff2204e03bc88efcb7ebc2597d907ce86badc917d3f355526e"})
manifest=json.loads(manifest_raw);sources={row["source"] for row in manifest["files"]};assert len(sources)==96765
handoff=json.loads((OLD/"evidence/scientific-handoff.json").read_bytes())
NEW.mkdir(parents=True,exist_ok=False);observed={};copied=0
for row in old_rows:
    relative=row["path"];raw,current=read(OLD/relative,row);observed[relative]={**pin(raw),"physical":current}
    if relative in("run.py","README.md"):continue
    save(relative,raw);copied+=1
save("run.py",new_source)
suffix=b"\n## Wrapper metadata correction\n\nThe original frozen scientific manifest remains byte-identical. Some handoff-derived metadata was outside its selection; the public packet now binds those additional metadata files explicitly and verifies their exact separation from the scientific manifest. The first public attempt passed scientific restoration, numerical replay and product checks, then failed while reading an absent auxiliary metadata file. Its source, complete scientific stdout/stderr and three successful child reports are preserved under evidence/public-entry-v1 and publication/entry-v1. No numerical policy or product assertion was removed.\n"
save("README.md",(OLD/"README.md").read_bytes()+suffix)
save("publication/entry-v1/run.py",old_source)
save("publication/entry-v1/EXECUTION_INPUTS.json",old_index_raw)
save("publication/entry-v1/wrapper-derivation.json",encoded({**spec,"whole_file_forward_and_reverse_verified":True,"all_numeric_and_product_assertions_unchanged":True,"frozen_scientific_manifest_unchanged":True}))
save("publication/repair_wrapper_v2.py",Path(__file__).read_bytes())
auxiliary=[];auxiliary_before=[]
for key in spec["handoff_keys"]:
    wanted=handoff[key]
    if wanted["path"] in sources:continue
    source=Path(wanted["path"]);raw,current=read(source,wanted);assert not PRIVATE.search(raw)
    relative="evidence/handoff-auxiliary/"+key+"/"+source.name
    save(relative,raw)
    auxiliary.append({"key":key,"source":str(source),"path":relative,**pin(raw),"outside_frozen_scientific_manifest":True})
    auxiliary_before.append({"source":str(source),**pin(raw),"physical":current})
assert auxiliary
save("evidence/handoff-auxiliary-index.json",encoded({"schema":"heptatorch.abs-softplus-logsigmoid-joint.handoff-auxiliary-inputs.v1","files":auxiliary,"original_frozen_scientific_files":96765,"original_frozen_scientific_bytes":2237663503,"new_scientific_capture":False}))
job=spec["entry_v1"]["job_id"];job_dir=Path("/home/qq/.local/state/hepta-runtime-mac-worker/jobs")/job
for stream in("stdout","stderr"):
    raw,_=read(job_dir/(stream+".log"),spec["entry_v1"][stream]);assert not PRIVATE.search(raw)
    save("evidence/public-entry-v1/outer-"+stream+".txt",raw)
prior=P/"public-entry-v1";child_reports={}
for name in("restore","saved-records","products"):
    terminal_raw,_=read(prior/"controls"/name/"terminal.json");terminal=json.loads(terminal_raw)
    assert terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"] and not terminal["timed_out"] and terminal["stderr"]["bytes"]==0
    report_raw,_=read(prior/name/"report.json");assert not PRIVATE.search(report_raw) and not PRIVATE.search(terminal_raw)
    child_reports[name]={"report":save("evidence/public-entry-v1/"+name+"-report.json",report_raw),"terminal":save("evidence/public-entry-v1/"+name+"-terminal.json",terminal_raw)}
save("evidence/public-entry-v1/failure-summary.json",encoded({**spec["entry_v1"],"status":"OUTER_WRAPPER_FAILED_AFTER_THREE_SUCCESSFUL_SCIENTIFIC_CHILDREN","reason":spec["reason"],"children":child_reports,"original_attempt_preserved":True,"no_new_numerical_coverage_counted":True}))
save("publication/V2_SOURCE_INPUTS.json",encoded({"schema":"heptatorch.abs-softplus-logsigmoid-joint.public-v2-source-bindings.v1","entry":spec["after"],"original_entry":spec["before"],"repair_builder":pin(Path(__file__).read_bytes()),"auxiliary_inputs":auxiliary,"original_source_inputs_retained_as_v1_provenance":True}))
for relative,row in observed.items():
    raw,current=read(OLD/relative,row);assert current==row["physical"]
assert read(OLD/"EXECUTION_INPUTS.json")== (old_index_raw,old_index_physical)
for row in auxiliary_before:
    raw,current=read(Path(row["source"]),row);assert current==row["physical"]
files=[]
for path in sorted(NEW.rglob("*")):
    assert not path.is_symlink()
    if not path.is_file():continue
    raw,_=read(path);raw.decode("utf-8","strict")
    if path.suffix in(".json",".jsonl"):assert not PRIVATE.search(raw),str(path)
    files.append({"path":path.relative_to(NEW).as_posix(),**pin(raw),"git_oid":hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()})
index={"schema":"heptatorch.abs-softplus-logsigmoid-joint.public-execution-inputs.v1","files":files,"files_excluding_this_index":len(files),"bytes_excluding_this_index":sum(row["bytes"] for row in files)}
index_pin=save("EXECUTION_INPUTS.json",encoded(index))
report={"status":"PASS_V2_HANDOFF_AUXILIARY_BINDINGS_AND_EXACT_WRAPPER_INVERSE","packet":str(NEW),"files":len(files)+1,"bytes":sum(p.stat().st_size for p in NEW.rglob("*") if p.is_file()),"copied_original_files":copied,"extra_handoff_metadata":auxiliary,"execution_index":index_pin,"entry":spec["after"],"scientific_files_unchanged":96765,"scientific_bytes_unchanged":2237663503,"all_original_packet_bytes_and_current_physical9_unchanged":True,"all_scientific_numeric_and_product_assertions_preserved":True,"original_v1_failed_attempt_retained":True,"operator_SDK_included":False}
target=P/"packet-assembly-v2/report.json";target.parent.mkdir(parents=True,exist_ok=False);raw=encoded(report)
with target.open("xb") as stream:assert stream.write(raw)==len(raw);stream.flush();os.fsync(stream.fileno())
assert target.read_bytes()==raw
print(json.dumps(report,sort_keys=True))
