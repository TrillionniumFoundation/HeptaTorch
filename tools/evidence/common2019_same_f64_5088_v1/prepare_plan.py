"""Select complete original5088 records, frozen sources, and all exact build ancestry inputs."""
import hashlib,json,os,stat
from pathlib import Path
HOME=Path("/home/qian-qi")
RUN=HOME/"heptatorch-1b03-samef64-current2019-run-v1"
SOURCE=HOME/"heptatorch-1b03-samef64-current2019-src-v4"
OUT=HOME/"heptatorch-1b03-samef64-complete-publication-v1"
BUILD=HOME/"heptatorch-1b03-typed-vjp-src/common216-v2-b"
MANIFEST=Path("/data/heptatorch-1b03-original35/private-copy-manifest-v2.json")
EXPECTED_SOURCE="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
EXPECTED_ELF="babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
BUILD_ROOTS=[
 BUILD,HOME/"heptatorch-1b03-typed-vjp-src/common1988-a",
 HOME/"heptatorch-1b03-typed-vjp-src/common1994-a",
 HOME/"heptatorch-1b03-vjp214-src/common1993-a",
 HOME/"heptatorch-1b03-vjp215-v2-src/common1999-a",
 HOME/"heptatorch-1b03-run/common1972-a",
 HOME/"heptatorch-1b03-run/build1952",
 HOME/"heptatorch-1b03-run/build1923",
 HOME/"heptatorch-1b03-run/parents/flip1901",
 HOME/"heptatorch-1b03-run/parents/integrated1907"]
def need(ok,label):
 if not ok:raise ValueError(label)
def read(path):
 p=Path(path);a=p.lstat()
 need(stat.S_ISREG(a.st_mode)and not p.is_symlink(),"ordinary full input "+str(p))
 data=p.read_bytes();b=p.lstat()
 need(all(getattr(a,k)==getattr(b,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"stable entire input")
 return data
def pin(path):
 data=read(path);return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def json_read(path):return json.loads(read(path))
def dump(path,value):
 with Path(path).open("x")as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
bound={}
def bind(path,row=None):
 p=Path(path);need(p.is_absolute()and p.resolve(strict=True)==p,"exact original absolute input "+str(p))
 actual=pin(p)
 if row is not None:
  need(actual=={k:row[k]for k in("bytes","sha256")},"full original bound input "+str(p))
  if "mode"in row:need(stat.S_IMODE(p.stat().st_mode)==row["mode"],"original input mode")
 name=str(p)
 if name in bound:need(bound[name]==actual,"identical repeated input")
 bound[name]=actual
 return actual
authority=json_read(OUT/"authority/execution-authority.json")
state=authority["status"];streams=authority["streams"]
need(state["job_id"]=="1a27a853c25-10ced-1dedb"and state["state"]=="succeeded"and state["exit_code"]==0
 and state["output_complete"]and state["output_durable"]and not state["cancelled"]and not state["timed_out"],
 "actual full original5088 terminal authority")
need(streams["stdout"]["offset"]==streams["stderr"]["offset"]==0 and streams["stdout"]["eof"]and streams["stderr"]["eof"]
 and streams["stdout"]["size"]==state["log_bytes"]["stdout"]["stored"]==1896 and streams["stderr"]["size"]==0,
 "entire original stdout and stderr to EOF")
driver=json_read(RUN/"driver-report.json")
need(driver["status"]=="PASS_COMPLETE_ORIGINAL_SAME_F645088_COMMON2019"and driver["failures"]==[],"actual complete original5088")
need(driver["source_sha256"]==EXPECTED_SOURCE and driver["native_sha256"]==EXPECTED_ELF and driver["functions"]==2019
 and driver["units"]==37 and driver["source_files"]==508,"exact2019 subject")
need(driver["source_before"]==driver["source_after"]and driver["all17482_private_file_bytes_modes_physical_identities_unchanged"]
 and driver["all117_build_artifacts_and_all_source_ancestry_unchanged"],"complete before/after source, private, and build gates")
gate=driver["gate"]
for name,value in dict(cases=5088,native_sessions=5088,frames=155576,assertions=601692,bitwise_elements=769644,
 owner_snapshots=46048,protocol_controls=88,actual_allocation_refusals=4,identical_request_recoveries=4,mapping_reads=8).items():
 need(gate[name]==value,"original exact complete denominator "+name)
independent=json_read(RUN/"independent-physical-qualification.json")
need(independent["status"]=="PASS_ALL_ORIGINAL5088_PHYSICAL_PREDICATES"and independent["qualification"]==gate,
 "independent complete original physical readback")
native=json_read(RUN/"same-f64-native/report.json")
need(native["status"]=="PASS"and native["cases"]==5088 and len(native["results"])==5088 and not native["failures"],"all original native sessions")
need(json_read(RUN/"same-f64-native/physical-qualification.json")==gate,"original full physical reader")
before=read(RUN/"build-before.json");need(before==read(RUN/"build-after.json"),"entire complete ancestry report unchanged")
binding=json.loads(before)
need(binding["source_sha256"]==EXPECTED_SOURCE and binding["native_sha256"]==EXPECTED_ELF
 and binding["complete_build_custody_rechecked"]and binding["all_external_build_inputs_rechecked"]
 and binding["complete_parent_and_original_source_inverses_rechecked"]and binding["complete_child_source_inverses_rechecked"],
 "original actual full combined binder")
absolute_strings=set();artifact_sets={}
def visit(value):
 if isinstance(value,dict):
  if "artifacts"in value:
   need("native_sha256"in value and isinstance(value["artifacts"],dict),"whole relative artifact set")
   key=value["native_sha256"]
   if key in artifact_sets:need(artifact_sets[key]==value,"same repeated complete artifact set")
   artifact_sets[key]=value
  for name,row in value.items():
   if name.startswith("/"):
    need(isinstance(row,dict)and "bytes"in row and "sha256"in row,"exact absolute file identity")
    bind(name,row)
   visit(row)
 elif isinstance(value,list):
  for row in value:visit(row)
 elif isinstance(value,str)and value.startswith("/"):absolute_strings.add(value)
visit(binding)
need(len(artifact_sets)==5,"complete current,1988,213,214,215 artifact sets")
matched={}
for base in BUILD_ROOTS[:5]:
 directory=base/"native";actual=bind(directory/"heptatorch")
 need(actual["sha256"]in artifact_sets and actual["sha256"]not in matched,"exact one native directory per bound image")
 collection=artifact_sets[actual["sha256"]]
 for name,row in collection["artifacts"].items():
  p=Path(name);need(not p.is_absolute()and ".."not in p.parts,"ordinary relative artifact")
  bind(directory/p,row)
 bind(directory/"build.json",collection["build_report"])
 matched[actual["sha256"]]=dict(directory=str(directory),artifacts=len(collection["artifacts"]))
need(set(matched)==set(artifact_sets)and matched[EXPECTED_ELF]["artifacts"]==117,"all bound complete artifact collections covered")
for path,row in native["inputs"].items():bind(path,row)
stage=json_read(SOURCE/"derivation.json")
need(stage["status"]=="PREPARED_ORIGINAL5088_COMMON2019_NOT_RUN"and stage["source_files"]==len(stage["files"])==508,"frozen current source stage")
need({str(p.relative_to(SOURCE/"repository"))for p in(SOURCE/"repository").rglob("*")if p.is_file()}==set(stage["files"]),"whole508-file source census")
for name,row in stage["files"].items():bind(SOURCE/"repository"/name,row)
bind(MANIFEST,dict(bytes=MANIFEST.stat().st_size,sha256="95cb5aed9fb317d633097da6bd03a4a25e2a4c0f53451879f8c08d0acf39a6d3"))
need(read(RUN/"private-inventory-before.json")==read(RUN/"private-inventory-after.json"),"entire17482-file private custody reports unchanged")
need(len(json_read(RUN/"private-inventory-before.json"))==17482,"complete original private installation census retained")
subjects=[RUN,SOURCE,OUT/"source",OUT/"authority",*BUILD_ROOTS,
 HOME/"heptatorch-1b03-samef64-current2019-src-v2",HOME/"heptatorch-1b03-samef64-current2019-src-v3",MANIFEST]
for name in sorted(absolute_strings):
 p=Path(name);need(p.exists()and p.resolve(strict=True)==p,"actual original bound path exists")
 subjects.append(p)
for name in bound:subjects.append(Path(name))
all_selected=set(subjects)
selected={p for p in all_selected if not any(q in all_selected for q in p.parents)}
for p in subjects:need(p in selected or any(q in selected for q in p.parents),"every original selected input retained")
for p in selected:need(p.exists()and p.resolve(strict=True)==p,"complete original archive path")
files={}
for p in sorted(selected,key=str):
 entries=[p]if p.is_file()else[p,*p.rglob("*")]
 for q in entries:
  if q.is_file():files[str(q)]=q.stat().st_size
total=sum(files.values());free=os.statvfs(OUT).f_bavail*os.statvfs(OUT).f_frsize
need(free>=max(20*(1<<30),2*total+12*(1<<30)),"complete archive budget with retained reserve")
required=[]
for path,status in [(RUN/"driver-report.json",driver["status"]),(RUN/"independent-physical-qualification.json",independent["status"]),
 (RUN/"same-f64-native/report.json","PASS")]:
 required.append(dict(path=str(path),status=status,sha256=pin(path)["sha256"]))
plan=dict(roots=dict(machine="/"),includes=["machine/"+str(p)[1:]for p in sorted(selected,key=str)],required_reports=required)
dump(OUT/"plan.json",plan)
proof=dict(schema="heptatorch.same-f645088.complete-archive-inputs.v1",status="PASS_COMPLETE_ORIGINAL5088_ARCHIVE_INPUTS",
 bound_inputs=bound,selected_paths=[str(p)for p in sorted(selected,key=str)],bound_artifact_collections=matched,
 before_after_full_build_binding=pin(RUN/"build-before.json"),selected_files=len(files),selected_file_bytes=total,
 available_bytes=free,all_native_original_inputs_included=True,all508_original_source_files_included=True,
 all_actual117_artifacts_and_complete_ancestor_build_roots_included=True,all_fresh_reference_observations_and_raw_owner_included=True,
 full17482_private_custody_records_included=True,private_installation_tree_duplicated=False,
 pinned_official_wheel_remains_an_external_reconstruction_input=True,
 source_v2_failed_and_v3_superseded_attempts_preserved=True,source_v1_launch_unknown_not_relabelled=True,
 historical_numeric_failures_relabelled=False,native_or_Torch_executed=False)
dump(OUT/"authority/archive-input-proof.json",proof)
print(json.dumps(dict(status=proof["status"],bound_inputs=len(bound),selections=len(selected),selected_files=len(files),
 selected_file_bytes=total,available_bytes=free,plan=pin(OUT/"plan.json"),
 input_proof=pin(OUT/"authority/archive-input-proof.json")),sort_keys=True),flush=True)
