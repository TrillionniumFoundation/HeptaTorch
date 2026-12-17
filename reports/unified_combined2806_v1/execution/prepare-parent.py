#!/usr/bin/env python3
import ast,hashlib,json,pathlib,shutil,stat,os
ROOT=pathlib.Path("/tmp/heptatorch-combined2806-profile-r52-v1/repository")
OLD=pathlib.Path("/workspace/scratch/26f138161a0c/HeptaTorch-r48-integration")
EXPECTED=json.loads("{\"tools/current_runtime/combined2806_profile_v1/compose.py\":{\"bytes\":12750,\"sha256\":\"2868fa99dffd42676d4d9c6d368fccbe1c8d40036effc171be31df0993870085\",\"blob\":\"ac2321c282ac65f12a66b83c5d116a4da9225c58\"},\"tools/current_runtime/combined2806_profile_v1/profile.json\":{\"bytes\":11348,\"sha256\":\"b4df02e71cd9045ac7b710bb28fd1dc6786c9ff56f518f5432c42f7f984b4cf4\",\"blob\":\"da8ad692961de35f1433a81763e16accada90f19\"},\"reports/unified_combined2806_v1/register-combined2806-profile.py\":{\"bytes\":16809,\"sha256\":\"2a1f79ea62d8e2d74e8e276f655ffcce6a930191ac574953d682466d1bfa3902\",\"blob\":\"1b5ae6408d2e133fb1bbccbbb5f2d91101e13239\"},\"reports/unified_combined2806_v1/basis-rankn-build.py\":{\"bytes\":46161,\"sha256\":\"fb24f9d4c80d4f04014b846bf754236ce0bf26cb0e1cbb21f46ef8657f3fae43\",\"blob\":\"157776a3c2e65a957d741de254638f3bd2d6d9c8\"},\"reports/unified_combined2806_v1/proposed-rankn-build.py\":{\"bytes\":58323,\"sha256\":\"a292607314b31f4ad85a4b70c2d0c0ce42abbe8594459436d5ad67d2bb972df8\",\"blob\":\"d6cf3e89841e80af23135c7f40e12ca782c028ae\"}}")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
transport=[]
for relative,want in EXPECTED.items():
 p=ROOT/relative;b=p.read_bytes()
 if pin(b)!={k:want[k] for k in ("bytes","sha256")}:
  assert b.endswith(b"\n") and pin(b[:-1])=={k:want[k] for k in ("bytes","sha256")}
  transport.append({"path":str(p),"received":pin(b),"fixed":pin(b[:-1]),"reason":"apply_patch text transport appended exactly one terminal LF; no process had executed this file"})
  p.write_bytes(b[:-1]);b=p.read_bytes()
 assert pin(b)=={k:want[k] for k in ("bytes","sha256")}
 if p.suffix==".py":compile(b,str(p),"exec");ast.parse(b)
parent=OLD/"tools/current_runtime/clone_view2774_v1"
raw=(parent/"profile.json").read_bytes()
assert hashlib.sha256(raw).hexdigest()=="7cd07188e10b6436d6c6e6a67966ba45123b779fbff5f2d1407358fd3a2c8f32"
profile=json.loads(raw);index=json.loads((parent/"source-index.json").read_bytes())
names=set(profile["source_pins"])
names.update(["tools/current_runtime/rankn_current/build.py","tests/rankn_current/check_profiles.py","Makefile",
 "tools/current_runtime/clone_view2774_v1/profile.json","tools/current_runtime/clone_view2774_v1/compose.py",
 "tools/current_runtime/clone_view2774_v1/README.md"])
names.update("tools/current_runtime/clone_view2774_v1/"+row["path"] for row in index["parts"])
copies=[]
for relative in sorted(names):
 source=OLD/relative;target=ROOT/relative
 b=source.read_bytes();s=source.stat()
 assert source.is_file() and not source.is_symlink()
 if relative in profile["source_pins"]:assert hashlib.sha256(b).hexdigest()==profile["source_pins"][relative]
 if relative=="tools/current_runtime/rankn_current/build.py":assert hashlib.sha256(b).hexdigest()=="fb24f9d4c80d4f04014b846bf754236ce0bf26cb0e1cbb21f46ef8657f3fae43"
 if relative=="tests/rankn_current/check_profiles.py":assert hashlib.sha256(b).hexdigest()=="ba45b396145835817f8cc73ef0605a5ecfa275d946f118f92adde36d7b96fa6a"
 target.parent.mkdir(parents=True,exist_ok=True)
 with target.open("xb") as f:f.write(b)
 target.chmod(stat.S_IMODE(s.st_mode))
 assert target.read_bytes()==b and stat.S_IMODE(target.stat().st_mode)==stat.S_IMODE(s.st_mode)
 assert (target.stat().st_dev,target.stat().st_ino)!=(s.st_dev,s.st_ino)
 copies.append({"path":relative,"original":str(source),**pin(b),"mode":stat.S_IMODE(s.st_mode),"ordinary_copy_new_inode":True})
report={"status":"PASS_DRAFT_SYNTAX_AND_FROZEN_PARENT_ORDINARY_COPIES","files":len(copies),"copies":copies,"transport_corrections":transport,"runtime_executed":False,"shared_original_files_modified":False}
p=ROOT.parent/"parent-copy-preflight.json";p.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps({"status":report["status"],"files":report["files"],"transport_corrections":len(transport),"report":str(p)}))
