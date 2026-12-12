#!/usr/bin/env python3
"""Package completed finite99 source and every recorded frame; no gate or native execution."""
from pathlib import Path
import ast,base64,difflib,gzip,hashlib,io,json,lzma,os,re,stat,sys,tarfile,time,types,zlib
CONFIG=json.loads(r'''{"B":"/home/qq/heptatorch-work/20261210-96be4b2d","C":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs","T":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime","R":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch","output":"/home/qq/heptatorch-work/20261210-96be4b2d/publication-singleton1433-finite99-native-pure-complete-v1","prefix":"evidence/rankn152-singleton1433-finite99-native-pure-20261212","source_directories":[{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton1433_finite_qualification_v1","role":"complete13-finite99-producer-and-pure","expected_files":13,"exclude_prefixes":[]}],"roots":[{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton1433_finite_qualification_v1","role":"complete13-finite99-producer-and-pure","expected_files":13,"exclude_prefixes":[]},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton1433_admission_v1","role":"complete5-prior-current-own-cold-admission","expected_files":5,"exclude_prefixes":[]},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton1433-finite99-source-v1","role":"actual-f1d1-complete-source-control-records","exclude_prefixes":[]},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton1433-finite99-native-v1","role":"actual-f296-all99-plus117-and8-native-records","exclude_prefixes":[]},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton1433-finite99-pure-v1","role":"actual-f36b-whole-independent-physical-replay","exclude_prefixes":[]},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_reference_v1","role":"complete4-independent-fixed3-reference-source","expected_files":4,"exclude_prefixes":[]}],"production_file_maps":{"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton1433_finite_qualification_v1":{"README.md":{"bytes":2070,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton1433_finite_qualification_v1/README.md","sha256":"5c205bfed411643c09d5543446eefc17c2438fba7bbca722b0fce7f811a719d2"},"admit.py":{"bytes":10089,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton1433_finite_qualification_v1/admit.py","sha256":"92ed978e3dc036910ee181ec41183153cd5c749161c5bd088014c102b5195704"},"current_admit.py":{"bytes":2827,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton1433_finite_qualification_v1/current_admit.py","sha256":"842c68b517e09a48b9377b05b05d6408f992b430d0bfafe5c7b2f11b988631ad"},"derivation.json":{"bytes":142170,"mode":384,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton1433_finite_qualification_v1/derivation.json","sha256":"9b11c7fc6763d8f51849fc3e8f010b254cd57dd2947aada9d7e1cfbdb05a920e"},"evidence.py":{"bytes":15210,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton1433_finite_qualification_v1/evidence.py","sha256":"040f681431851d82f3f2a672f9fbefaa7d4ed20d7aaa7d924ba078e5b1bd9574"},"fixtures/actual-v3-controls-authority.json":{"bytes":66034,"mode":384,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton1433_finite_qualification_v1/fixtures/actual-v3-controls-authority.json","sha256":"3ef5343ca95411f7d21b9cce257583160e6a9e4414b71d8c5d0a4a05a25c43da"},"fixtures/actual-v3-controls-report.json":{"bytes":22900,"mode":384,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton1433_finite_qualification_v1/fixtures/actual-v3-controls-report.json","sha256":"c059dc58c351933ff085c98651fa478a14eb58e9fb48fad9f8b67cc4b2da384a"},"qualify.py":{"bytes":8358,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton1433_finite_qualification_v1/qualify.py","sha256":"34b1a0f9b861662823cc0cfa7097b2940a5a9b68867757be3b099bf1802f9160"},"read_record.py":{"bytes":14806,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton1433_finite_qualification_v1/read_record.py","sha256":"e533518e84a4d37f4aff9df33f84043efa88e22f258acc10a4349a53c3de0355"},"replay.py":{"bytes":10105,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton1433_finite_qualification_v1/replay.py","sha256":"c505636e26328c1adcfe24b5932560101ab82b7fe00a7cf5bd295ce8f8fbe1b2"},"selection.py":{"bytes":10188,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton1433_finite_qualification_v1/selection.py","sha256":"5b0e9d4d628144c5b5d43a78e79d088afc7618d858ee5c276d930a7996b5ed7b"},"source-contract.json":{"bytes":11843,"mode":384,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton1433_finite_qualification_v1/source-contract.json","sha256":"e70e9b13b6846cb01d66d903967d089585b2d9e6ace8591a19608c85ac9d61b5"},"source_controls.py":{"bytes":21752,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton1433_finite_qualification_v1/source_controls.py","sha256":"5528e1fe5a03067dfe60c9e3d0d4328c4c3222a8ad40e2797d3f937a88ea5e2f"}}},"original_component_commit":"b34818bbc2092f16d4d79da36ceb97927035b544","native_job":"1a26a94e64a-10ced-f296","native_report_sha256":"9c564e0662012217ec44e42814e762348660f1d31693f60209b3354bd404593f","pure_job":"1a26aa043c9-10ced-f36b","pure_report_sha256":"487412d112db69e3fb7021bbf916ada29d88c31dba7be1e743c8338e6d11619c","native_authority":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-finite99-native-v1-actual-authority.json","bytes":14844,"sha256":"ba00bd8d3562a07ba93506906e3dff670c90f9206fd3ba53649a49e116841d01"},"pure_authority":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-finite99-pure-v1-actual-authority.json","bytes":14561,"sha256":"8691cc5af271423ae4e0e60ff4c47311c80205d321e31d495906057a0b76fc32"},"native_intent":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-finite99-native-intent-v2.json","bytes":9918,"sha256":"9c6c3245cee32925f59d9a55ebe6f846af98686f2322a368ceb6f436f4f2a5db"},"pure_intent":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-finite99-pure-intent-v1.json","bytes":15074,"sha256":"91e048d23705d3d65e45aa0219c575453b93a15c878955c69f9cdc4cfd88ddb2"},"restorer":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/restore-singleton1433-finite99-selected-complete-evidence-v1.py","bytes":3195,"sha256":"df888fb1259ed668e66a870623023b14ce9b352f7f11cb4d35057fcf942df456"},"restorer_derivation":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/restore-singleton1433-finite99-selected-complete-evidence-v1-derivation.json","bytes":7603,"sha256":"9718ffee8b32cd4c94e6475c7c65004e7358fd66af7cb935bc3f49e6efc8ffaf"},"published_original_restorer":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/restore-singleton1433-role7-selected-complete-evidence-v1.py","bytes":3192,"sha256":"bda26bcf7743c2eb383faf5be5993284c6a468e35f3425344f1ace8c465a9ee1"},"old_packager":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-singleton1433-role7-native-pure-complete-publication-v1.py","bytes":55245,"sha256":"ffab6947ffe947027a866cc32550bf54a41388b30cd054c786202ba908179acb"},"extra":[{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-rankn152-singleton1433-finite99-source-v1.py","bytes":11581,"sha256":"05b40f22ac3e9c4985d9fd2306573321611d4e5973eb6aa5532ae4327e54dc58"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-finite99-source-payload-v1.json","bytes":122210,"sha256":"658ad2463e94957609f5bcb6a6f59b79998ef970ab8cc6875c2af34d0401aa6c"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-finite99-native-intent-v1.json","bytes":9989,"sha256":"567e919ae6e1c8dd9cc2ff68bbeca2cdb63545d28e821647ce7dce6c77952f3f"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-finite99-native-intent-v2.json","bytes":9918,"sha256":"9c6c3245cee32925f59d9a55ebe6f846af98686f2322a368ceb6f436f4f2a5db"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-finite99-native-intent-v2-derivation.json","bytes":22827,"sha256":"add181354eeee6561da2e359bbacd1a93e12eb9ec6ba71bd3556cc4bfc0a45f8"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-finite99-native-v1-actual-launch.json","bytes":3161,"sha256":"5d3cefd688fbd24a0db23b19d89d317afb7820b4b7efa30427c51bf4667d9fe7"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-finite99-native-v1-actual-authority.json","bytes":14844,"sha256":"ba00bd8d3562a07ba93506906e3dff670c90f9206fd3ba53649a49e116841d01"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-finite99-pure-intent-v1.json","bytes":15074,"sha256":"91e048d23705d3d65e45aa0219c575453b93a15c878955c69f9cdc4cfd88ddb2"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-finite99-pure-v1-actual-launch.json","bytes":4380,"sha256":"9628f2e47ffbc173de65c9e130879dd59c8693fba20d9a3dd6a2da96f280074d"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-finite99-pure-v1-actual-authority.json","bytes":14561,"sha256":"8691cc5af271423ae4e0e60ff4c47311c80205d321e31d495906057a0b76fc32"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/root-reviewed-singleton1433-finite99-native-v1.json","bytes":6003,"sha256":"ad85d527c06368f5adac5b6e0f92fc8bbc582f5a8e8b8c0905c2419b7a92387c"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/root-withdrawn-singleton1433-finite99-native-review-v1.json","bytes":1082,"sha256":"c80a50a8cefe0f53826d21af187353a30e3b3483d5aca0ec7f26a5f90b464381"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/root-reviewed-singleton1433-finite99-native-v2.json","bytes":6767,"sha256":"6c72d137e1599e444f23a6107d27bdfda6e52f890ea71c8022d2cc089d151fe9"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/root-reviewed-singleton1433-finite99-pure-v1.json","bytes":5384,"sha256":"22f24db00e871306e9bbb0b72e107ed2701c55787b2b18a53842f5174e71b4bb"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-three-fixed-reference-v1/report.json","bytes":1846,"sha256":"17397a1900ddf282adb995da77640a529a014978825c7c01042f378bfce4f807"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-three-fixed-reference-v1/observations.jsonl","bytes":5678,"sha256":"5423c4f58078177c9e29083945add45df4ed57b4fe637768938ce33289ab3abd"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-three-fixed-reference-v1/actual-authority-raw-v1.json","bytes":13187,"sha256":"e8ae87ae69b91f85f3031f448669f34865064e03e98f7a721a6a3b8cf90dbfeb"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/restore-singleton1433-finite99-selected-complete-evidence-v1-derivation.json","bytes":7603,"sha256":"9718ffee8b32cd4c94e6475c7c65004e7358fd66af7cb935bc3f49e6efc8ffaf"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/restore-singleton1433-role7-selected-complete-evidence-v1.py","bytes":3192,"sha256":"bda26bcf7743c2eb383faf5be5993284c6a468e35f3425344f1ace8c465a9ee1"}],"source_record":{"directory":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton1433-finite99-source-v1","job":"1a26a855a5b-10ced-f1d1","authority_sha256":"4fa1a01ba7d216d7cbdfd3978129948d1539e5b6993f0bbb2cc7ec96fc053085","report_sha256":"2f591378fc50543b568a17a354382d7213f961882a33572f70c493d55089c580"},"packager_derivation":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-singleton1433-finite99-native-pure-complete-publication-v1-derivation.json"}''')
P=Path(CONFIG["output"]);R=Path(CONFIG["R"]);C=Path(CONFIG["C"])
PREFIX=CONFIG["prefix"];CAS=P/"cas";PAYLOAD=P/"payload"
WATCH={};INCLUDED={};EXTERNAL={};ROOTS=[];PAYLOAD_MAP={}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def gitsha(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def metadata(st):return(st.st_dev,st.st_ino,st.st_size,st.st_mode,st.st_mtime_ns,st.st_ctime_ns,st.st_nlink)
def whole(path,pin=None):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and not path.is_symlink()and a.st_nlink==1,"single-link regular original "+str(path))
 sh=hashlib.sha256();count=0
 with path.open("rb")as stream:
  for chunk in iter(lambda:stream.read(1048576),b""):count+=len(chunk);sh.update(chunk)
 b=path.lstat();need(metadata(a)==metadata(b)and count==a.st_size and(pin is None or sh.hexdigest()==pin),"whole stable original "+str(path))
 row=dict(original_path=str(path),bytes=count,sha256=sh.hexdigest(),mode=stat.S_IMODE(a.st_mode))
 need(str(path)not in WATCH or WATCH[str(path)]==row,"stable repeated original");WATCH[str(path)]=row;return row
def read(path,pin=None):
 row=whole(path,pin);data=Path(path).read_bytes();need(len(data)==row["bytes"]and sha(data)==row["sha256"],"complete bound input");return data
def write(path,raw,mode=0o644):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as stream:stream.write(raw)
 path.chmod(mode)
def encoded(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def dump(path,value):write(path,encoded(value))
def add(path,pin=None,included=True,reason=None):
 row=whole(path,pin)
 if included:
  key=row["sha256"];target=CAS/key
  if not target.exists():
   with Path(path).open("rb")as src,target.open("xb")as dst:
    for chunk in iter(lambda:src.read(1048576),b""):dst.write(chunk)
   need(target.stat().st_size==row["bytes"]and sha(target.read_bytes())==key,"whole CAS copy")
  INCLUDED[str(path)]=row
 else:
  EXTERNAL[str(path)]={**row,"reason":reason}
 return row
def tool(result):
 need(result["isError"]is False,"original successful H tool")
 values=[x["text"]for x in result["content"]if x["type"]=="text"];need(len(values)==1,"complete raw H text")
 return json.loads(values[0])
def actual(authority,job,report_pin):
 original=read(authority["path"],authority["sha256"]);a=json.loads(original)
 need(a["schema"]=="heptatorch.original-H-authority.v1"and a["job_id"]==job,"exact original external raw H schema")
 st=tool(a["terminal_raw"]);launch=tool(a["launch_raw"]);pages=a["output_pages_raw"]
 intent_pin=CONFIG["native_intent"]if job==CONFIG["native_job"]else CONFIG["pure_intent"]
 intent=json.loads(read(intent_pin["path"],intent_pin["sha256"]))
 need(a["request"]==intent["request"]and a["request"]["env"]=={}and a["request"]["timeout_seconds"]==1800
  and a["request"]["cpu_quota_percent"]==200 and a["request"]["memory_max_bytes"]==4294967296,"exact approved request and unchanged budgets")
 need(launch["job"]["id"]==st["job_id"]==job and launch["job"]["args"]==a["request"]["args"]
  and launch["job"]["executable"]==a["request"]["executable"]and launch["job"]["cwd"]==a["request"]["cwd"]
  and launch["job"]["idempotency_key"]==a["request"]["idempotency_key"]and launch["job"]["env_keys"]==[]
  and launch["job"]["launch_state"]=="launched"and launch["reused"]is False,"actual unique requested launch")
 need(st["state"]=="succeeded"and st["exit_code"]==0 and st["terminal_publication_confirmed"]is True
  and st["output_complete"]is True and st["output_durable"]is True and st["cancelled"]is False
  and st["timed_out"]is False and type(pages)is list and len(pages)>0,"actual full terminal")
 streams={"stdout":bytearray(),"stderr":bytearray()}
 for page in pages:
  out=tool(page);need(out["job_id"]==job,"same original job every page")
  for name in streams:
   row=out[name];raw=bytes.fromhex(row["bytes_hex"]);total=st["log_bytes"][name]["stored"]
   need(row["offset"]==len(streams[name])and row["next_offset"]==len(streams[name])+len(raw)
    and row["size"]==total and row["next_offset"]<=total and raw.decode()==row["text"]
    and row["eof"]is(row["next_offset"]==total),"complete contiguous raw H stream and full-stream size")
   streams[name].extend(raw)
 for name,raw in streams.items():
  need(st["log_bytes"][name]["seen"]==st["log_bytes"][name]["stored"]==len(raw)
   and st["log_synced"][name]is True and st["log_truncated"][name]is False
   and st["log_errors"][name]is None,"entire durable original stream")
 need(not streams["stderr"]and streams["stdout"].endswith(b"\n"),"complete clean stream")
 emitted=json.loads(streams["stdout"].splitlines()[-1])
 record_root=Path(CONFIG["B"])/("rankn152-singleton1433-finite99-native-v1"if job==CONFIG["native_job"]else"rankn152-singleton1433-finite99-pure-v1")
 report=json.loads(read(record_root/"report.json",report_pin));need(emitted==report,"actual emitted whole report, no summary substitution")
 return a,emitted
def emit(rel,raw,origin=None):
 need(rel not in PAYLOAD_MAP and not rel.startswith("/")and".."not in Path(rel).parts,"unique safe publication path")
 dest=PAYLOAD/rel;write(dest,raw)
 row=dict(path=rel,mode="100644",type="blob",bytes=len(raw),sha256=sha(raw),git_sha1=gitsha(raw),source=str(dest),original=origin)
 try:raw.decode("utf8");row["encoding"]="utf8"
 except UnicodeDecodeError:row["encoding"]="binary"
 PAYLOAD_MAP[rel]=row;return row
def original_payload(path,rel):
 row=INCLUDED[str(path)];return emit(rel,read(path,row["sha256"]),dict(path=str(path),mode=row["mode"],sha256=row["sha256"]))
def deny(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.posix_spawn","resource.prlimit","resource.setrlimit"):raise RuntimeError("publication cannot execute product")
 if event=="import"and args and(args[0]=="torch"or args[0].startswith("torch.")):raise RuntimeError("no Torch")

def verify_publication_derivation():
 old=read(CONFIG["old_packager"]["path"],CONFIG["old_packager"]["sha256"])
 d=json.loads(read(Path(CONFIG["packager_derivation"])));current=read(Path(__file__))
 need(d["before"]["text"].encode()==old and d["after"]["text"].encode()==current
  and d["before"]["sha256"]==sha(old)and d["after"]["sha256"]==sha(current),"complete packager originals")
 forward=old
 for e in d["edits"]:
  a,b=e["before"].encode(),e["after"].encode();need(forward.count(a)==e["count"],"full packager forward boundary")
  forward=forward.replace(a,b,e["count"])
 need(forward==current,"complete packager forward")
 for e in reversed(d["edits"]):
  a,b=e["before"].encode(),e["after"].encode();need(forward.count(b)==e["count"],"full packager inverse boundary")
  forward=forward.replace(b,a,e["count"])
 need(forward==old,"complete original packager inverse")
 rd=json.loads(read(CONFIG["restorer_derivation"]["path"],CONFIG["restorer_derivation"]["sha256"]))
 before=read(rd["before"]["path"],rd["before"]["sha256"]);after=read(rd["after"]["path"],rd["after"]["sha256"])
 need(rd["before"]["text"].encode()==before and rd["after"]["text"].encode()==after and len(rd["edits"])==1,"whole restorer schema inverse")
 change=rd["edits"][0];a,b=change["before"].encode(),change["after"].encode()
 need(before.count(a)==after.count(b)==1 and before.replace(a,b)==after and after.replace(b,a)==before,"only restorer catalog schema")
 return dict(status="PASS_COMPLETE_PARENT_PACKAGER_AND_RESTORER_DERIVATIONS",
  original_packager_sha256=sha(old),new_packager_sha256=sha(current),edits=len(d["edits"]),
  original_restorer_sha256=sha(before),new_restorer_sha256=sha(after),restorer_schema_edits=1,native_Torch_or_gate_executed=False)

def verify_actual_source(path,authority_pin,job,report_path,report_pin):
 a=json.loads(read(path,authority_pin));st=tool(a["terminal"]);out=tool(a["output"]);launch=tool(a["launch"])
 need(st["job_id"]==out["job_id"]==launch["job"]["id"]==job and st["state"]=="succeeded"and st["exit_code"]==0
  and st["terminal_publication_confirmed"]is True and st["output_complete"]is True and st["output_durable"]is True
  and st["cancelled"]is st["timed_out"]is False,"actual source terminal")
 for name in("stdout","stderr"):
  row=out[name];raw=bytes.fromhex(row["bytes_hex"])
  need(row["offset"]==0 and row["next_offset"]==row["size"]==len(raw)and row["eof"]is True and raw.decode()==row["text"],"complete source raw H")
  need(st["log_bytes"][name]["seen"]==st["log_bytes"][name]["stored"]==len(raw)
   and st["log_synced"][name]is True and st["log_truncated"][name]is False and st["log_errors"][name]is None,"complete durable source H")
 report=json.loads(read(report_path,report_pin))
 need(out["stderr"]["size"]==0 and json.loads(out["stdout"]["text"].splitlines()[-1])==report,"entire source emitted report")
 return dict(job=job,report_sha256=report_pin,authority_sha256=authority_pin,status=report["status"],native_executed=False)

def verify_current_source_inverses():
 current=Path(CONFIG["source_directories"][0]["path"])
 for spelling,expected in CONFIG["production_file_maps"].items():
  root=Path(spelling);actual={str(p.relative_to(root))for p in root.rglob("*")if p.is_file()}
  need(actual==set(expected),"complete13 frozen production census")
  for name,pin in expected.items():
   row=INCLUDED[str(root/name)];need(row["sha256"]==pin["sha256"]and row["bytes"]==pin["bytes"]and row["mode"]==pin["mode"],"all13 production bytes/modes")
 d=json.loads(read(current/"derivation.json"))
 need(d["schema"]=="heptatorch.singleton1433.finite99-whole-module-inverse.v1"
  and set(d["changed_modules"])=={"admit.py","evidence.py","qualify.py","read_record.py"},"exact4 whole-module derivations")
 def body(text,name,nested=False):
  tree=ast.parse(text);nodes=ast.walk(tree)if nested else tree.body
  values=[ast.get_source_segment(text,n)for n in nodes if isinstance(n,ast.FunctionDef)and n.name==name]
  need(len(values)==1,"one whole function boundary "+name);return values[0]
 for name,m in d["changed_modules"].items():
  before=read(m["before_path"],m["before_sha256"]);after=read(current/name,m["after_sha256"])
  need(len(before)==m["before_bytes"]and len(after)==m["after_bytes"],"complete4 byte lengths")
  need("".join(difflib.restore(m["ndiff"],1)).encode()==before
   and"".join(difflib.restore(m["ndiff"],2)).encode()==after,"whole4 exact forward and reverse")
  add(m["before_path"],m["before_sha256"])
 need(set(d["byteidentical_files"])=={"current_admit.py","replay.py"},"both unchanged modules")
 for name,m in d["byteidentical_files"].items():
  before=read(m["before_path"],m["sha256"]);need(len(before)==m["bytes"]and before==read(current/name,m["sha256"]),"complete unchanged module")
  add(m["before_path"],m["sha256"])
 need(len(d["preserved_functions"])==28,"all28 preserved complete functions")
 for m in d["preserved_functions"]:
  before=read(m["before_path"],m["before_sha256"]);after=read(current/m["after_name"],m["after_sha256"])
  need(body(before.decode(),m["function"])==body(after.decode(),m["function"]),"complete original function "+m["function"])
  add(m["before_path"],m["before_sha256"])
 gate=d["original_gate"];native=d["original_native"];model=d["selection_model"]
 for row in(gate,native,model):need(add(row["path"],row["sha256"])["bytes"]==row["bytes"],"complete original gate/capture/selection")
 original=read(model["path"],model["sha256"]).decode();selection=read(current/"selection.py",d["selection_module_sha256"]).decode()
 for name in("need","sha","meta","read","select_rows"):
  need(body(original,name)==body(selection,name),"all5 original selection functions")
 need(original.count(d["supplement_block"])==selection.count(d["supplement_block"])==1,"complete actual fixed3 binding block")
 original_producer=read(d["changed_modules"]["qualify.py"]["before_path"]).decode()
 current_producer=read(current/"qualify.py").decode()
 need(body(original_producer,"finish_run",True)==body(current_producer,"finish_run",True)
  and sha(body(current_producer,"finish_run",True).encode())==d["original_capture_finish_function_sha256"],"complete original nested capture/exit/census")
 work=original_producer
 for e in d["producer_declared_edits"]:
  need(work.count(e["before"])>0,"declared producer forward boundary")
  work=work.replace(e["before"],e["after"])
 need(work==current_producer,"declared whole producer forward")
 for e in reversed(d["producer_declared_edits"]):
  need(work.count(e["after"])>0,"declared producer reverse boundary")
  work=work.replace(e["after"],e["before"])
 need(work==original_producer,"declared whole producer inverse")
 return dict(status="PASS13_COMPLETE_SOURCES_FOUR_MODULE_INVERSES_28_FUNCTIONS_AND_ORIGINAL_SELECTION",
  production_files=13,whole_module_inverses=4,preserved_functions=28,byteidentical_modules=2,
  whole_original_selection_functions=5,whole_original_capture_finish=True,native_Torch_or_gate_executed=False)
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"fixed isolated publication interpreter")
 sys.addaudithook(deny);P.mkdir(parents=True,exist_ok=False);CAS.mkdir();PAYLOAD.mkdir();started=time.monotonic()
 correction=verify_publication_derivation();dump(P/"publication-derivation-proof.json",correction)
 native_root=Path(CONFIG["B"])/"rankn152-singleton1433-finite99-native-v1"
 pure_root=Path(CONFIG["B"])/"rankn152-singleton1433-finite99-pure-v1"
 nr=json.loads(read(native_root/"report.json",CONFIG["native_report_sha256"]))
 pr=json.loads(read(pure_root/"report.json",CONFIG["pure_report_sha256"]))
 na,ne=actual(CONFIG["native_authority"],CONFIG["native_job"],CONFIG["native_report_sha256"])
 pa,pe=actual(CONFIG["pure_authority"],CONFIG["pure_job"],CONFIG["pure_report_sha256"])
 need(nr==ne and pr==pe and nr["status"]=="PASS_ORIGINAL96_PLUS_FIXED3_AND_ORIGINAL117_PROTOCOL_8_LATE_TRANSACTIONS"
  and pr["status"]=="PASS_COMPLETE_ORIGINAL96_PLUS_FIXED3_AND117_8_PHYSICAL_REPLAY","actual complete native and pure")
 need(nr["source_sha256"]==pr["source_sha256"]=="87bff1d98bd790374bebaff036945ed9f5d7b0a817dfbe80ec7eff157e12e685"
  and nr["native_sha256"]==pr["native_sha256"]=="d0d3186aa178d03c45b9f89425ae5dcb4cf7e2bbb9e010f5d10e1700773c2817"
  and nr["source_contract_sha256"]==pr["source_contract_sha256"]=="e70e9b13b6846cb01d66d903967d089585b2d9e6ace8591a19608c85ac9d61b5"
  and nr["counts"]==pr["counts"]and nr["counts"]["cases"]==nr["counts"]["success"]==99
  and nr["counts"]["protocol_refusals"]==117 and nr["counts"]["late_failure_transactions"]==8,"same1433 exact99/117/8")
 for field,value in(("frames",534),("native_processes",100),("owner_objects",515),("owner_observations",1762),
   ("record_files",1124),("selected_original_cases",96),("selected_supplemental_cases",3),("functions",1433)):
  need(nr[field]==pr[field]==value,"complete exact execution denominator "+field)
 need(pr["actual_native_job_id"]==CONFIG["native_job"]and pr["actual_native_report_sha256"]==CONFIG["native_report_sha256"]
  and pr["actual_authority_sha256"]==CONFIG["native_authority"]["sha256"]
  and pr["all_complete_requests_responses_owners_consumed"]is True
  and pr["all_source_and_record_bytes_modes_unchanged"]is True
  and pr["fixed_reference_order_and_whole_report_reconstructed"]is True,"actual full independent replay")
 need(nr["original_session_timeout_seconds"]==120 and nr["full135318_native_qualified"]is False
  and pr["full135318_native_qualified"]is False and nr["OOM_qualified"]is False and pr["OOM_qualified"]is False
  and nr["other_candidate_qualification_transferred"]is False and pr["other_candidate_qualification_transferred"]is False
  and pr["native_executed_here"]is False and pr["Torch_executed_here"]is False and pr["subprocess_executed_here"]is False,"original limits and scope")
 for spec in CONFIG["roots"]:
  root=Path(spec["path"]);census=[]
  for path in sorted(root.rglob("*")):
   st=path.lstat()
   if stat.S_ISDIR(st.st_mode):continue
   need(stat.S_ISREG(st.st_mode)and not path.is_symlink(),"only complete regular selected tree")
   rel=str(path.relative_to(root));census.append(rel)
   reason=next((prefix for prefix in spec["exclude_prefixes"]if rel.startswith(prefix)),None)
   add(path,included=reason is None,reason=("External complete source/reference snapshot under "+reason)if reason else None)
  if"expected_files"in spec:need(len(census)==spec["expected_files"],"complete frozen source census")
  ROOTS.append(dict(root=str(root),role=spec["role"],complete_regular_file_census=census,excluded_prefixes=spec["exclude_prefixes"]))
 for row in CONFIG["extra"]:need(add(row["path"],row["sha256"])["bytes"]==row["bytes"],"whole exact control/authority original")
 add(CONFIG["restorer"]["path"],CONFIG["restorer"]["sha256"]);add(Path(__file__))
 add(CONFIG["packager_derivation"]);add(P/"publication-derivation-proof.json")
 add(CONFIG["old_packager"]["path"],CONFIG["old_packager"]["sha256"])
 inverse=verify_current_source_inverses();dump(P/"source-inverse-proof.json",inverse);add(P/"source-inverse-proof.json")
 sr=CONFIG["source_record"];source_root=Path(sr["directory"])
 actual_source=verify_actual_source(source_root/"actual-authority-raw-v1.json",sr["authority_sha256"],
  sr["job"],source_root/"report.json",sr["report_sha256"])
 dump(P/"actual-source-admission-proof.json",actual_source);add(P/"actual-source-admission-proof.json")
 records=json.loads(read(native_root/"records.json",nr["records_sha256"]))
 need(records["schema"]=="heptatorch.singleton1433.finite99.complete-record-census.v1"
  and set(records)=={"schema","files"}and len(records["files"])==1124,"entire original pre-report record census")
 complete_native={str(path.relative_to(native_root))for path in native_root.rglob("*")if path.is_file()}
 need(complete_native==set(records["files"])|{"records.json","report.json"},"no omitted or extra native file")
 for name,row in records["files"].items():
  need(name==Path(name).as_posix()and not name.startswith("/")and".."not in Path(name).parts,"safe original record path")
  got=INCLUDED[str(native_root/name)]
  need(got["bytes"]==row["bytes"]and got["sha256"]==row["sha256"]and got["mode"]==row["mode"],"every1124 recorded original byte/mode")
 before=json.loads(read(native_root/"inputs-before.json"));after=json.loads(read(native_root/"inputs-after.json"))
 fresh=json.loads(read(pure_root/"fresh-input-census.json"))
 need(before==after==fresh,"complete original source/reference ledger freshly preserved by pure")
 for path,row in before.items():
  got=add(path,row["sha256"],included=str(path)in INCLUDED,
   reason="Complete ancestral source/reference input bound by actual native and pure; external to this selected archive")
  need(got["bytes"]==row["bytes"]and got["mode"]==row["mode"],"complete current ancestral input length/mode")
 owners=[];owner_manifest=json.loads(read(native_root/"owner-manifest.json"))
 need(set(owner_manifest)=={"schema","objects"}and owner_manifest["schema"]=="heptatorch.singleton1433.finite99.complete-owner-manifest.v1","whole Owner manifest")
 need(len(owner_manifest["objects"])==515 and len({x["path"]for x in owner_manifest["objects"]})==515,"all515 unique physical Owner records")
 for row in owner_manifest["objects"]:
  name=row["path"];need(not name.startswith("/")and".."not in Path(name).parts and name.endswith(".bin.gz"),"safe exact original Owner path")
  path=native_root/name;physical=INCLUDED[str(path)]
  need(physical["sha256"]==row["compressed_sha256"]and physical["bytes"]==row["compressed_bytes"],"entire actual compressed Owner")
  digest=hashlib.sha256();length=0
  with gzip.open(path,"rb")as stream:
   for chunk in iter(lambda:stream.read(1048576),b""):
    length+=len(chunk);digest.update(chunk);need(length<=row["bytes"],"declared exact complete raw Owner bound")
  need(length==row["bytes"]and digest.hexdigest()==row["sha256"],"whole raw Owner identity")
  owners.append(dict(path=str(path),compressed_bytes=physical["bytes"],compressed_sha256=physical["sha256"],
   raw_bytes=length,raw_sha256=digest.hexdigest()))
 need({str(path)for path in native_root.rglob("*.bin.gz")}=={x["path"]for x in owners},"no unindexed Owner data")
 processes=json.loads(read(native_root/"native-processes.json"))
 need(len(processes["processes"])==100 and sum(x["frames"]for x in processes["processes"])==534
  and sum(x["owner_observations"]for x in processes["processes"])==1762,"whole actual process and frame population")
 catalog=dict(schema="heptatorch.singleton1433-finite99-selected-complete-catalog.v1",
  included=[INCLUDED[k]for k in sorted(INCLUDED)],external=[EXTERNAL[k]for k in sorted(EXTERNAL)],
  complete_roots=ROOTS,complete_original_Owner_records=owners,
  source_snapshot_boundary="All13 production files, whole original modules and all1126 native files including534 frames and515 compressed Owners are included. Remaining ancestral inputs are external with complete SHA256/length/mode; no full offline ancestry is claimed.",
  native_job=CONFIG["native_job"],pure_job=CONFIG["pure_job"],
  native_intent_v1_executed=False,native_intent_v1_review_withdrawn=True,exact_native_intent_v2_used=True)
 catalog_raw=encoded(catalog);write(P/"catalog.json",catalog_raw)
 archive=P/"complete-selected-evidence.cas.tar.xz"
 with tarfile.open(archive,"w:xz",preset=6,format=tarfile.PAX_FORMAT)as tf:
  for source in sorted(CAS.iterdir()):
   info=tarfile.TarInfo("cas/"+source.name);info.size=source.stat().st_size;info.mode=0o444;info.mtime=0
   info.uid=info.gid=0;info.uname=info.gname=""
   with source.open("rb")as stream:tf.addfile(info,stream)
 restore_raw=read(CONFIG["restorer"]["path"],CONFIG["restorer"]["sha256"])
 module=types.ModuleType("finite99_complete_restorer");module.__file__=CONFIG["restorer"]["path"]
 exec(compile(restore_raw,module.__file__,"exec",dont_inherit=True,optimize=0),module.__dict__)
 restored=module.restore(archive,P/"catalog.json",P/"roundtrip",sha(catalog_raw))
 for row in catalog["included"]:
  target=P/"roundtrip"/module.safe_original(row["original_path"])
  need(target.read_bytes()==read(row["original_path"],row["sha256"])and stat.S_IMODE(target.stat().st_mode)==row["mode"],"each restored whole original equals live bytes/mode")
 for row in catalog["external"]:
  need(whole(row["original_path"],row["sha256"])=={k:v for k,v in row.items()if k!="reason"},"all external original bytes/modes still bound")
 for root in ROOTS:
  need(sorted(str(p.relative_to(root["root"]))for p in Path(root["root"]).rglob("*")if p.is_file())
   ==sorted(root["complete_regular_file_census"]),"complete source/execution tree census unchanged")
 for source in CONFIG["source_directories"]:
  root=Path(source["path"])
  for path in sorted(root.rglob("*")):
   if path.is_file():original_payload(path,str(path.relative_to(R)))
 for row in CONFIG["extra"]:original_payload(Path(row["path"]),PREFIX+"/control/"+Path(row["path"]).name)
 for root in ROOTS[1:]:
  base=Path(root["root"])
  for rel in root["complete_regular_file_census"]:
   path=base/rel
   if str(path)in INCLUDED and len(Path(rel).parts)==1 and Path(rel).suffix in(".json",".jsonl")and INCLUDED[str(path)]["bytes"]<=65536:
    original_payload(path,PREFIX+"/results/"+base.name+"/"+rel)
 emit(PREFIX+"/restore_selected.py",restore_raw,dict(path=CONFIG["restorer"]["path"],sha256=CONFIG["restorer"]["sha256"]))
 original_payload(Path(CONFIG["packager_derivation"]),PREFIX+"/publication-derivation.json")
 original_payload(P/"publication-derivation-proof.json",PREFIX+"/publication-derivation-proof.json")
 original_payload(P/"source-inverse-proof.json",PREFIX+"/source-inverse-proof.json")
 original_payload(P/"actual-source-admission-proof.json",PREFIX+"/actual-source-admission-proof.json")
 emit(PREFIX+"/catalog.json",catalog_raw)
 dump(P/"restore-report.json",restored);emit(PREFIX+"/restore-report.json",encoded(restored))
 archive_raw=archive.read_bytes();archive_parts=[]
 for ordinal,offset in enumerate(range(0,len(archive_raw),9000000)):
  rel=PREFIX+"/archive/complete-selected-evidence.cas.tar.xz.part-%04d"%ordinal
  row=emit(rel,archive_raw[offset:offset+9000000]);archive_parts.append({k:row[k]for k in("path","bytes","sha256","git_sha1")})
 result_scope=dict(source_sha256=nr["source_sha256"],native_sha256=nr["native_sha256"],source_functions=1433,
  native_job=CONFIG["native_job"],pure_job=CONFIG["pure_job"],native_report_sha256=CONFIG["native_report_sha256"],
  pure_report_sha256=CONFIG["pure_report_sha256"],original_reference_cases=135318,selected_original_cases=96,
  selected_supplemental_cases=3,counts=nr["counts"],native_processes=100,frames=534,Owner_files=515,
  Owner_observations=1762,Owner_raw_bytes=sum(x["raw_bytes"]for x in owners),
  complete_raw_frames_and_all_Owners_archived=True,all13_production_sources_direct=True,
  four_whole_original_module_inverses=True,all28_preserved_functions=True,
  native_intent_v1_never_executed=True,withdrawn_v1_review_preserved=True,exact_env_empty_v2_request_used=True,
  all1124_pre_report_native_members_included=True,full135318_qualified=False,OOM_qualified=False,
  other_candidate_qualification_transferred=False,external_ancestral_files=len(EXTERNAL),
  external_ancestral_bytes=sum(x["bytes"]for x in EXTERNAL.values()))
 emit(PREFIX+"/scope.json",encoded(result_scope))
 readme=("# Own1433 singleton I64 reduction: original96 plus independent3\n\n"
  "This package records source "+nr["source_sha256"]+" and its own compiled image "+nr["native_sha256"]+". Actual native f296 and independent physical replay f36b both passed the selected99 cases,all117 original protocol refusals,and eight original late transaction failures. The complete original17-field numerical/geometry/metadata comparator and original120-second child deadline are unchanged; each top-level native and pure attempt retained1800 seconds,CPU200 and4GiB.\n\n"
  "The selection preserves exactly96 original records and their original indices from the fixed135318-case reference. Three independent fixed-Torch zero-stride singleton cases are a separate denominator. All expected values come from those frozen observations. Native100 children produced534 raw request/response frames,515 compressed complete Owner records and1762 Owner observations; all were independently consumed by pure. This package contains and restores every one of the1124 pre-report native files plus records.json and report.json.\n\n"
  "All13 current producer/reader/control sources are direct Git files. Four complete before/after module inverses,28 unchanged functions,two unchanged modules,the original five selection functions,and the complete original gate/capture are preserved. SOURCE f1d1 and both complete original H authorities are included. The first native intent's two Python environment variables conflicted with the frozen verifier; it was never launched,its initial review was withdrawn,and the explicitv2 request restored env={} without changing source,expectations,key,output or budgets. The full correction and review history is retained.\n\n"
  "All selected source/control/execution records and compressed Owners are included in the CAS archive. Other ancestral inputs,including the full355121195-byte reference stream and own source/build ancestry,remain explicitly external with completeSHA256,byte length and mode. The full selected99 expected observations and reference binding are included. This is not an offline archive of every ancestral dependency. The original1433 source/cold and ea55 unknown/ec3d failure history are fixed by component commit "+CONFIG["original_component_commit"]+".\n\n"
  "This package does not claim native qualification of all135318 reduction cases,OOM/resource roles,or another candidate. The independent1433 role7 resource result is a separate publication and is not added to the99-case denominator.\n\n"
  "Concatenate archive parts in manifest order and run restore_selected.py with --archive,--catalog,--output and --expected-catalog-sha256. The restorer verifies every CAS byte,file mode and complete selected census and creates only new files.\n")
 emit(PREFIX+"/README.md",readme.encode())
 original_payload(Path(__file__),PREFIX+"/prepare_publication.py")
 for path,row in list(WATCH.items()):need(whole(path,row["sha256"])==row,"all original bytes and modes unchanged at close")
 tree=[];inline=[];binary=[];payload=[]
 for rel,row in sorted(PAYLOAD_MAP.items()):
  raw=(PAYLOAD/rel).read_bytes();need(len(raw)==row["bytes"]and sha(raw)==row["sha256"]and gitsha(raw)==row["git_sha1"],"all complete payload bytes")
  payload.append(row)
  if row["encoding"]=="utf8":
   entry=dict(path=rel,mode=row["mode"],type="blob",content=raw.decode("utf8"));inline.append(entry)
  else:
   entry=dict(path=rel,mode=row["mode"],type="blob",sha=row["git_sha1"])
   binary.append(dict(ordinal=len(binary),path=rel,source=str(PAYLOAD/rel),bytes=len(raw),sha256=row["sha256"],git_sha1=row["git_sha1"]))
  tree.append(entry)
 manifest=dict(schema="heptatorch.singleton1433-finite99-source-and-actual-publication.v1",
  status="PASS_INCLUDED_RESTORE_AND_COMPLETE_SOURCE_PAYLOAD",prefix=PREFIX,scope=result_scope,
  source_files=13,payload_files=len(payload),payload_bytes=sum(x["bytes"]for x in payload),payload=payload,
  archive=dict(format="tar.xz-cas",sha256=sha(archive_raw),bytes=len(archive_raw),parts=archive_parts),
  catalog=dict(path=PREFIX+"/catalog.json",bytes=len(catalog_raw),sha256=sha(catalog_raw)),
  included_originals=len(INCLUDED),included_original_bytes=sum(x["bytes"]for x in INCLUDED.values()),
  external_originals=len(EXTERNAL),external_original_bytes=sum(x["bytes"]for x in EXTERNAL.values()),
  restore=restored,all_production_source_direct=True,all515_complete_Owners_included=True,
  all_ancestral_inputs_included=False,original_component_commit=CONFIG["original_component_commit"])
 dump(P/"publication-manifest.json",manifest);dump(P/"tree-entries.json",tree)
 dump(P/"inline-entries.json",inline);dump(P/"binary-entries.json",binary)
 for obj in binary:
  raw=Path(obj["source"]).read_bytes();root=P/"binary-transport"/("object-%04d"%obj["ordinal"]);root.mkdir(parents=True)
  chunks=[]
  for i,offset in enumerate(range(0,len(raw),45000)):
   part=raw[offset:offset+45000];data=base64.b64encode(part);path=root/("chunk-%04d.b64"%i);write(path,data)
   chunks.append(dict(index=i,path=str(path),offset=offset,decoded_bytes=len(part),decoded_sha256=sha(part),bytes=len(data),sha256=sha(data)))
  dump(root/"index.json",dict(schema="heptatorch.immutable-binary-transport.v1",object=obj,chunks=chunks,chunk_decoded_bytes=45000))
 bundle=dict(manifest=manifest,tree_entries=tree,inline_entries=inline,binary_entries=binary)
 bundle_raw=(json.dumps(bundle,sort_keys=True,separators=(",",":"),ensure_ascii=True)+"\n").encode()
 compressed=zlib.compress(bundle_raw,9)
 need(zlib.decompress(compressed)==bundle_raw and json.loads(zlib.decompress(compressed))==bundle,"whole metadata transport roundtrip")
 write(P/"metadata-bundle.json",bundle_raw);write(P/"metadata-bundle.json.zlib",compressed)
 transport=P/"metadata-transport";transport.mkdir();chunks=[]
 for i,offset in enumerate(range(0,len(compressed),45000)):
  part=compressed[offset:offset+45000];data=base64.b64encode(part);path=transport/("chunk-%04d.b64"%i);write(path,data)
  chunks.append(dict(index=i,path=str(path),offset=offset,decoded_bytes=len(part),decoded_sha256=sha(part),bytes=len(data),sha256=sha(data)))
 index=dict(schema="heptatorch.zlib-text-transport.v1",raw_path=str(P/"metadata-bundle.json"),
  raw_bytes=len(bundle_raw),raw_sha256=sha(bundle_raw),compressed_path=str(P/"metadata-bundle.json.zlib"),
  compressed_bytes=len(compressed),compressed_sha256=sha(compressed),algorithm="zlib9",chunk_decoded_bytes=45000,chunks=chunks)
 dump(transport/"index.json",index)
 report=dict(status="PASS_FINITE99_ALL13_PRODUCTION_NATIVE_PURE_AND_COMPLETE_SELECTED_RECORDS_PACKAGE",
  source_sha256=nr["source_sha256"],native_sha256=nr["native_sha256"],native_job=CONFIG["native_job"],
  pure_job=CONFIG["pure_job"],production_files=13,payload_files=len(payload),inline_files=len(inline),
  binary_files=len(binary),payload_bytes=sum(x["bytes"]for x in payload),included_originals=len(INCLUDED),
  included_original_bytes=sum(x["bytes"]for x in INCLUDED.values()),external_ancestral_files=len(EXTERNAL),
  external_ancestral_bytes=sum(x["bytes"]for x in EXTERNAL.values()),all534_frames_and515_Owners_included=True,
  Owner_raw_bytes=sum(x["raw_bytes"]for x in owners),complete_restore=True,archive_bytes=len(archive_raw),
  archive_sha256=sha(archive_raw),manifest_sha256=sha((P/"publication-manifest.json").read_bytes()),
  tree_entries_sha256=sha((P/"tree-entries.json").read_bytes()),metadata_index=str(transport/"index.json"),
  metadata_index_sha256=sha((transport/"index.json").read_bytes()),metadata_chunks=len(chunks),
  original_intent_correction_and_review_withdrawal_preserved=True,
  complete_packager_restorer_and_source_inverses_verified=True,native_Torch_or_gate_executed=False,
  seconds=time.monotonic()-started)
 dump(P/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  import traceback
  if P.exists()and not(P/"failure.json").exists():dump(P/"failure.json",dict(status="FAIL_PACKAGING_ONLY",traceback=traceback.format_exc(),native_Torch_or_gate_executed=False))
  raise
