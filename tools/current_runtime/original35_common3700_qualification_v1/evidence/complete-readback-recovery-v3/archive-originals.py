import base64,gzip,hashlib,json,os,stat,sys
from pathlib import Path
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def identity(s):return dict(device=s.st_dev,inode=s.st_ino,mode=stat.S_IMODE(s.st_mode),links=s.st_nlink,bytes=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def read(path):
 need(path.is_absolute() and path.resolve(strict=True)==path,"canonical complete original path")
 a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"regular single-link original")
 raw=path.read_bytes();b=path.lstat();need(identity(a)==identity(b) and len(raw)==a.st_size,"complete stable original")
 return raw,identity(b)
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated complete readback")
base=Path("/tmp/HeptaTorch-original35-common3700-qualification-H-v1")
out=Path("/tmp/HeptaTorch-original35-qualification-complete-readback-H-v3")
need(out.parent.resolve(strict=True)==out.parent and not out.exists(),"new independent archive output")
outer_raw,_=read(base/"report.json");outer=json.loads(outer_raw)
need(pin(outer_raw)==dict(bytes=7295,sha256="cba871069cde28104f840e6db0e0f999073c35e5906c4dd8b0cefb815e26c637") and
 outer["status"]=="PASS_COMPLETE_CURRENT3700_ORIGINAL_QUALIFICATION_FILES_ONLY" and
 outer["all_18_source_members_unchanged"] is True,"whole actual file-admission outer receipt")
need(len(outer["processes"])==3 and all(p["exit_code"]==0 and not p["timed_out"] and
 p["stdout_EOF"] and p["stderr_EOF"] for p in outer["processes"]),"all original child processes actually completed")
need(all(outer[k] is False for k in ("native_executed","Torch_executed","process_memory_accessed",
 "original_fourteen_field_qualification","original35_numerically_qualified")),"unchanged source/file-only scope")
payload_raw,_=read(base/"exact-payload.json");payload=json.loads(payload_raw)
need(len(payload["source"])==18 and set(outer["source_members"])==set(payload["source"]),"full18 source capsule")
qual_raw,_=read(base/"qualification-admission/report.json");qual=json.loads(qual_raw)
need(pin(qual_raw)==outer["qualification"]==dict(bytes=372766,sha256="4bc9771eb229d759dfec995f3e13a7d7809a5db8094358a623516a4cfb14b67a"),"whole actual qualification report")
need(qual["status"]=="PASS_ORIGINAL_QUALIFICATION_READER_CURRENT3700_FILES_ONLY" and
 qual["per_build_original_physical_roles"]==[146,146] and qual["total_distinct_physical_roles"]==250 and
 qual["all_original_build_receipts_returned_unchanged"] is True and
 qual["all_complete_inputs_reread_unchanged"] is True and
 qual["complete_profile_replay_bytes_equal"] is True and
 qual["original_build_json_created"] is False,"complete original qualification predicates")
need(len(qual["complete_original_reader_results"])==2 and len(qual["complete_physical_inputs"])==250
 and all(len(r["actual_physical_paths"])==146 and len(r["complete_inputs"])==146
 and len(r["complete_physical_identities"])==146 and r["compiler_link_processes"]==33
 for r in qual["complete_original_reader_results"]),"both complete original146 physical role populations")
replay,_=read(base/"qualification-admission/profile-replay/admission.json")
need(pin(replay)==outer["complete_profile_replay"]==qual["complete_profile_replay"]==
 dict(bytes=954135,sha256="755e3b17ccab2f2e554b21414a34696d536d576289f63f0ac73716636b88c96f"),"whole original profile replay")
names={"report.json","exact-payload.json","source-only-preflight/report.json",
 "original-profile-source/report.json","original-profile-source/original-v2/report.json",
 "original-profile-source/original-v2/original-v1/report.json","complete-callback-source/report.json",
 "qualification-admission/report.json","qualification-admission/profile-replay/profile.json",
 "qualification-admission/profile-replay/admission.json","qualification-admission/complete-profile-replay.stdout",
 "qualification-admission/first-original-build.readback.json","qualification-admission/second-original-build.readback.json"}
names.update("repository/"+n for n in payload["source"])
names.update(p["name"]+"-process/"+n for p in outer["processes"] for n in ("request.json","terminal.json","runner.stdout","runner.stderr"))
names.update("qualification-admission/candidate-repository/"+n for n in qual["candidate_sources"])
need(len(names)==48 and {p.relative_to(base).as_posix() for p in base.rglob("*") if p.is_file()}==names,"all48 original files without additions or omissions")
records=[];originals={}
for name in sorted(names):
 path=base/name;raw,physical=read(path);originals[path]=(raw,physical)
 records.append(dict(path=str(path),relative_scope=name,**pin(raw),mode=physical["mode"],
                     physical_identity=physical,content_base64=base64.b64encode(raw).decode()))
for path,(raw,physical) in originals.items():
 current,current_identity=read(path);need(current==raw and current_identity==physical,"all complete originals reread unchanged")
data=enc(dict(schema="heptatorch.original35.qualification-complete-originals.v1",records=records,
 original_scope="Original qualification source/file admission only; original14/full35/F64 remain OPEN",
 original_18_sources_retained=True,no_original_file_changed=True))
packed=gzip.compress(data,compresslevel=9,mtime=0)
need(gzip.decompress(packed)==data,"complete original archive roundtrip")
os.umask(0o022);out.mkdir()
def write(name,raw):
 path=out/name
 with path.open("xb") as stream:stream.write(raw)
 path.chmod(0o644);need(read(path)[0]==raw,"all complete archive output bytes")
write("complete-qualification-originals.json.gz",packed)
index=enc(dict(schema="heptatorch.original35.qualification-complete-index.v1",
 files={r["relative_scope"]:{k:v for k,v in r.items() if k!="content_base64"} for r in records}))
write("index.json",index)
result=dict(status="PASS_ALL48_ORIGINAL_QUALIFICATION_FILES_ARCHIVED",records=48,
 raw=pin(data),gzip=pin(packed),index=pin(index),qualification=pin(qual_raw),complete_profile_replay=pin(replay),
 all_original_bytes_and_modes_retained=True,all_original_integer_physical_identity_records_retained=True,
 native_executed=False,Torch_executed=False,process_memory_accessed=False,
 original_fourteen_field_qualification=False,original35_numerically_qualified=False)
write("report.json",enc(result));print(json.dumps(result,sort_keys=True))
