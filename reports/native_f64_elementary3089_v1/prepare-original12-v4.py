#!/usr/bin/env python3
"""Materialize the unchanged original12 normal diagnostic for exact new3089."""
import hashlib,json,stat
from pathlib import Path
OLD=Path("/tmp/heptatorch-native3070-original12-adapter-v1")
ROOT=Path("/dev/shm/heptatorch-native3089-original12-v4")
SOURCE="f097a9f46a8d76fbe769d9a6db09259f0805d3f8ba237a01fc40ac4298681832"
NATIVE="f25f57b2ac6e6c12a547eb20fa2cb45a3b944fe5591ef9f92aaeccf6f48bbf87"
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def edit(raw,changes):
 text=raw.decode();rows=[]
 for old,new in changes:
  count=text.count(old);need(count>0 and new not in text and old!=new,"exact bound-source edit "+old[:70])
  text=text.replace(old,new);rows.append({"before":old,"after":new,"count":count})
 back=text
 for e in reversed(rows):
  need(back.count(e["after"])==e["count"],"whole inverse count")
  back=back.replace(e["after"],e["before"])
 need(back.encode()==raw,"entire original producer byte inverse")
 return text.encode(),rows
def write(name,raw,mode=0o644):
 p=ROOT/name;p.parent.mkdir(parents=True,exist_ok=True);need(not p.exists(),"new physical source")
 p.write_bytes(raw);p.chmod(mode);need(p.read_bytes()==raw,"whole actual source")
ROOT.mkdir(exist_ok=False)
copied={}
for top in ("tests","tools","reference"):
 for p in sorted((OLD/top).rglob("*")):
  need(not p.is_symlink(),"original source or reference not redirected")
  if p.is_file():
   relative=p.relative_to(OLD);raw=p.read_bytes();mode=stat.S_IMODE(p.stat().st_mode)
   write(relative,raw,mode);copied[str(relative)]=dict(**pin(raw),mode=mode)
basis=(OLD/"basis-original12.py").read_bytes()
need(pin(basis)=={"bytes":19953,"sha256":"c6bccc2e5450d9d69d31ed258c620cc2e8b14980ad89dcb7a2f7329685dd63bd"},"entire original12 fixture")
previous=json.loads((OLD/"probe-inverse.json").read_bytes())
changes=[]
for e in previous["edits"]:
 after=e["after"].replace("f885d6362c2b5c04b160a857ce161b132f91d32d71b479e28daefeeb1dbd6007",SOURCE).replace("current3070","current3089")
 changes.append((e["before"],after))
probe,edits=edit(basis,changes)
proof=dict(previous,schema="heptatorch.current3089.original12.probe-whole-inverse.v1",
 derived=pin(probe),edits=edits,complete_original_inverse=True,previous3070_diagnostic_failure_retained=True)
write("basis-original12.py",basis);write("probe.py",probe);write("probe-inverse.json",(json.dumps(proof,sort_keys=True,indent=2)+"\n").encode())
old_launch=(OLD/"launch.py").read_bytes()
need(pin(old_launch)=={"bytes":5340,"sha256":"5ae139dbf69755a93c866f8ca44d0b52f5f40cffa62cddc63596b07724e5b2d0"},"whole previous diagnostic launcher")
launch,ledits=edit(old_launch,[
 ("/tmp/heptatorch-native3070-cold-recovery-v2","/tmp/heptatorch-native-f64-scalar-square3070-v1"),
 ("paired3070-v1","paired3089-v1"),("cold3070-authority-v1","cold3089-authority-v1"),
 ("current3070","current3089"),("CURRENT3070","CURRENT3089"),
 ("new3070","new3089"),
 ('dict(bytes=10069571,sha256="f885d6362c2b5c04b160a857ce161b132f91d32d71b479e28daefeeb1dbd6007")',
  'dict(bytes=10131777,sha256="'+SOURCE+'")'),
 ("074693dc764b6b26f9cfffedd2ff5f6f76bffb3901d9af9b0dbb35a5bc9560fd",NATIVE),
 ('print(json.dumps(result,sort_keys=True),flush=True)',
  'print(json.dumps({k:v for k,v in result.items() if k not in ("receipt","results")},sort_keys=True),flush=True)')])
capture_basis=(OLD/"capture12.py").read_bytes()
capture,cedits=edit(capture_basis,[
 (str(OLD),str(ROOT)),("HeptaTorch_3070_original12_complete_v1","HeptaTorch_3089_original12_complete_v4"),
 ("current3070","current3089"),("diagnostic_gaps=114","diagnostic_gaps=summary[\"observed_gaps\"]"),
 ("outer_unified_exec_console_truncated=True","outer_unified_exec_console_truncated=False"),
 ("file_00000000766c8212a676270e9b5f7394","file_00000000ebd88212a303db3c3d57cc04"),
 ("libfile_fde3_f-661ef9bc411c81919fb01d73e94be3f8_8da960a3c0b48191a74898256d846263","libfile_fde3_f-e725432af088819189b2f36dd5d58ee5_8da960a3c0b48191a74898256d846263"),
 ("86344715d8440f1a8c311b925ca7abcdd9693d172424c4d505f6f183314e2ed9","820fe0e6450a53e5d2981e3b26d83151a9453c8e57807aee0d78f9fa2800ad20"),
 ("PASS_COMPLETE_PHYSICAL_ARCHIVE_READBACK_WITH_114_DIAGNOSTIC_GAPS","PASS_CURRENT3089_ORIGINAL12_PHYSICAL_ARCHIVE_READBACK")])
append='\n# Immediately preserve the new completed diagnostic, including every actual gap.\nimport runpy\nrunpy.run_path(str(root/"capture12.py"),run_name="__main__")\n'
need(not launch.endswith(append.encode()),"new explicit capture invocation")
whole_launch=launch+append.encode()
write("launch.py",whole_launch);write("capture12.py",capture)
write("basis-previous3070-launch.py",old_launch);write("basis-previous3070-capture12.py",capture_basis)
transport={"schema":"heptatorch.current3089.original12-supervision-whole-inverse.v1",
 "launch":{"basis":pin(old_launch),"derived_before_capture_append":pin(launch),"derived":pin(whole_launch),"edits":ledits,"exact_appended_bytes":append,"complete_original_inverse":True},
 "capture":{"basis":pin(capture_basis),"derived":pin(capture),"edits":cedits,"complete_original_inverse":True},
 "copied_whole_original_inputs":copied,"source":SOURCE,"native":NATIVE,
 "all_original12_numeric_Version_lifecycle_Owner_and_rollback_assertions_unchanged":True,
 "original_resource_limits_unchanged":True,"full48_gate":False,
 "complete_AD_owner_semantic_model":False,"runtime_qualified":False}
write("transport-whole-inverse.json",(json.dumps(transport,sort_keys=True,indent=2)+"\n").encode())
write("source-manifest.json",(json.dumps({"schema":"heptatorch.current3089-original12-source-manifest.v1",
 "files":{str(p.relative_to(ROOT)):dict(**pin(p.read_bytes()),mode=stat.S_IMODE(p.stat().st_mode))
          for p in sorted(ROOT.rglob("*")) if p.is_file()}},sort_keys=True,indent=2)+"\n").encode())
print(json.dumps({"status":"PASS_FULL_ORIGINAL12_SOURCE_INVERSE","root":str(ROOT),"probe":pin(probe),"launch":pin(whole_launch),"capture":pin(capture),"copied_inputs":len(copied)},sort_keys=True))
