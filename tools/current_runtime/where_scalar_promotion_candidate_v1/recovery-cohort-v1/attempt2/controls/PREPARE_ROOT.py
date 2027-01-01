#!/usr/bin/env python3
"""Prepare a distinct physical execution root with unchanged pinned model/controller/reference bytes."""
import hashlib,json,os,stat
from pathlib import Path
OLD=Path("/tmp/heptatorch-where-scalar-promotion-recovery-v1")
NEW=Path("/tmp/heptatorch-where-scalar-promotion-recovery-attempt2-v1")
PINS={
"controls/CHECK_PUBLIC_CASE.recovery-v1.py":(13590,"a21bf0c21a8b51b02e1f0e3b24b1f2c24691e39faea1e9e69a11165a7447f11b"),
"controls/ORIGINAL_SOURCE_VM.py":(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),
"controls/RUN_ONE.py":(2388,"135f3c3a6a26f1eec10111b009c5269ace8cf5db696be1b633750d632d7e6032"),
"controls/SEAL_CASE.v2.py":(6002,"275324a7c036025a870b02c71a65311c7351f6ddf7be2285ad8ba06979ba30c3"),
"controls/FIXED_CASES.json":(27581,"960ec5894a91e994d8d965623122a749e49132d9c9f81fec18bc72571339a090"),
"actual/oracle/REPORT.json":(142371,"2f2d5fb62e8716153bd68a83b905bafcd74516f4ae4302f778859f0b5cdee1ca"),
"before/u1524_rankn_where_promoted_dtype.hepta":(3834,"e0e4145ea0216855565f1d215f8df2325cbb16c350739c5e5c9da104fc4216b3"),
"after/u1524_rankn_where_promoted_dtype.hepta":(3968,"46ceb057549c572e20d7ba4381ad9eb1e19a14d29d5ee4a4ef0286756e92253e"),
"full64-source/runtime.hepta":(15675098,"0151913fa733f93d2b6c40aaa20d94d6e96d6b8fb4e784ca71875151b04665c0")}
def enc(o):return(json.dumps(o,sort_keys=True,indent=2)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def ident(p):
 s=p.stat();return{"device":s.st_dev,"inode":s.st_ino,"bytes":s.st_size,"mtime_ns":s.st_mtime_ns,"ctime_ns":s.st_ctime_ns}
mem=dict(line.split(":",1) for line in Path("/proc/meminfo").read_text().splitlines());available=int(mem["MemAvailable"].split()[0])*1024;fs=os.statvfs("/tmp");free=fs.f_bavail*fs.f_frsize
assert available>=1073741824 and free>=268435456,(available,free)
NEW.mkdir(mode=0o700);rows=[]
for name,(n,h) in PINS.items():
 source=OLD/name;assert source.is_file() and not source.is_symlink();before=ident(source);body=source.read_bytes();assert ident(source)==before and pin(body)=={"bytes":n,"sha256":h}
 target=NEW/name;target.parent.mkdir(parents=True,exist_ok=True)
 with target.open("xb") as f:f.write(body)
 after=ident(target);assert target.read_bytes()==body and (before["device"],before["inode"])!=(after["device"],after["inode"])
 rows.append({"role":name,"pin":pin(body),"old_identity":before,"new_identity":after,"whole_bytes_equal":True,"distinct_entity":True})
report={"schema":"heptatorch.where-recovery-distinct-attempt-root.v1","status":"PASS_NINE_WHOLE_PINNED_INPUTS_WITH_NEW_IDENTITIES","original_root":str(OLD),"new_root":str(NEW),"files":rows,"unchanged_model_VM_runner_and_sealer":True,"changed_algorithms_or_original_budgets":False,"preserved_success_indices":[0,1,2],"preserved_failed_case03_first_attempt":True,"remaining_order":list(range(3,22)),"MemAvailable_before_bytes":available,"tmp_available_before_bytes":free,"prelaunch_snapshot_is_not_hard_resource_enforcement":True,"model_executed":False,"program":pin(Path(__file__).read_bytes())}
raw=enc(report);(NEW/"PREPARATION_REPORT.json").write_bytes(raw);print(json.dumps({"status":report["status"],"report":pin(raw),"MemAvailable_before_bytes":available,"tmp_available_before_bytes":free}),flush=True)
