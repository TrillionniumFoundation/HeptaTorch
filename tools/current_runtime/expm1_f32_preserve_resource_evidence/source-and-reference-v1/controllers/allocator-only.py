#!/usr/bin/env python3
from pathlib import Path
import hashlib,importlib.util,json,stat,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
T=B/"HeptaTorch/tools/current_runtime/expm1_f32_preserve_resource_v1"
C=B/"expm1-preserve1104-cold-v1";O=B/"expm1-preserve-resource-allocator-binding-v1"
SOURCE="649ecc98f4077218d774096e7860e5e7669db6ade4c4a55d2478d9b01177ffdb"
NATIVE="4c79b883cd0b5ac52540c14dc6f5e9154718de296a51c39969affde81ee1a831"
BUILDS=("59d1ea836c18a69323022fa5a50fa4cfb6b0751d9a095b162b52778881803048","07d712954c651566afe8349e4232cc324fe4b8b9efe310e27e1207837df336f6")
sha=lambda b:hashlib.sha256(b).hexdigest()
seen={}
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def read(path,pin=None):
 p=Path(path);s=p.lstat()
 need(p.resolve(strict=True)==p and stat.S_ISREG(s.st_mode) and s.st_nlink==1,"complete regular input")
 raw=p.read_bytes();t=p.lstat()
 key=lambda v:(v.st_dev,v.st_ino,v.st_size,v.st_mode,v.st_mtime_ns,v.st_ctime_ns)
 need(key(s)==key(t) and len(raw)==s.st_size and (pin is None or sha(raw)==pin),"whole source and actual executable bytes")
 row=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(s.st_mode))
 need(str(p) not in seen or seen[str(p)]==row,"single unchanged input");seen[str(p)]=row;return raw
def dump(path,value):
 with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
need(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"fixed pure interpreter")
O.mkdir(exist_ok=False)
authority=json.loads(read(C/"authoritative-terminal.json","b670213bed7229814672e8b7ea8be2e742cccb432efb5c335fd03b97dede3553"))
need(authority["job_id"]=="1a263850030-10ced-7146" and authority["state"]=="succeeded" and authority["exit_code"]==0
 and authority["output_complete"] and authority["output_durable"] and authority["terminal_publication_confirmed"],"actual unique successful cold")
cold=json.loads(read(C/"report.json","9f2902b49b6dbbaaeb344c4adee61d9209ef5bf2630d9c3c683f27437b6ebe22"))
need(cold["source_sha256"]==SOURCE and cold["native_sha256"]==NATIVE and cold["build_sha256"]==list(BUILDS)
 and cold["status"]=="PASS_TWO_COLD_BUILDS_ONLY" and cold["functions"]==1104 and cold["units"]==23,"exact actual pair identity")
raw=read(T/"capacity.py","061e1e9759ba3bb32dab34e5eec23c38a93e33e802abf44cc4727879166208b1")
spec=importlib.util.spec_from_file_location("actual_expm_allocator_binding",T/"capacity.py")
m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;exec(compile(raw,str(T/"capacity.py"),"exec",dont_inherit=True,optimize=0),m.__dict__)
profile=dict(source_sha256=SOURCE,native_sha256=NATIVE,functions=1104,build_directory=str(C/"native-1"),
 second_build_directory=str(C/"native-2"),build_sha256=BUILDS[0],second_build_sha256=BUILDS[1])
result=m.authority(profile,NATIVE,read)
need(m.NATIVE==NATIVE and len(result["cold_builds"])==2 and result["source_sha256"]==SOURCE,
 "actual full allocator and complete8 source functions in both exact new ELF files")
for p,row in list(seen.items()):read(Path(p),row["sha256"])
dump(O/"read-files.json",seen);dump(O/"allocator-authority.json",result)
report=dict(status="PASS_BOTH_ACTUAL_NEW_ELF_ALLOCATOR_BODY_BINDINGS_ONLY",source_sha256=SOURCE,native_sha256=NATIVE,
 functions=1104,build_sha256=list(BUILDS),actual_cold_job="1a263850030-10ced-7146",
 actual_unique_allocator_bytes=149,actual_unique_free_bytes=47,actual_unique_adjacent_body_bytes=196,
 actual_allocator_offset=m.ALLOCATOR_OFFSET,actual_free_offset=m.FREE_OFFSET,
 source_body_names=sorted(result["cold_builds"][0]["source_function_sha256"]),files=len(seen),
 allocator_authority_sha256=sha((O/"allocator-authority.json").read_bytes()),
 read_files_sha256=sha((O/"read-files.json").read_bytes()),
 upstream_profile_admit_pair_still_required_by_producer_and_pure=True,
 new_profile_admit_pair_executed_in_this_check=False,native_executed=False,Torch_executed=False,
 resource_limits_changed=False,OOM_qualification_claimed=False)
dump(O/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
