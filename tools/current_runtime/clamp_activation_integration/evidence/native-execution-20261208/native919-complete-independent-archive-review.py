#!/usr/bin/env python3
"""Independent native919 evidence byte/source audit; does not execute native, Torch or archived code."""
import hashlib,json,lzma,stat,tarfile
from pathlib import Path,PurePosixPath
ROOT=Path("/home/qq/heptatorch-cbbf7222-20261208")
DIR=ROOT/"native919-evidence-v1";RAW=ROOT/"native919-all30-v1"
ASHA="3fbe066e9d1c001f2c8d3b6c1dd10ad95b2042238e45d3b9a2d77022c392cb86"
MSHA="abbf355a6996259e726619e35ae9ab067b68dd0031d500480548a198d4bc8561"
SOURCE="04fbb49dc6502aa1ff217c8e91d48fdefb293b7b5330e1975045f1ca1058a9bb"
ELF="d7ef73c6150ede03d70831d449b1cc63a38f87bd7ce437166d891c8ec376fd9b"
def digest(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  while b:=f.read(1048576):h.update(b)
 return h.hexdigest()
class SingleXZ:
 def __init__(self,path):
  self.f=path.open("rb");self.d=lzma.LZMADecompressor();self.total=0;self.tail=b"";self.finished=False
 def read(self,n):
  assert n>=0;result=bytearray()
  while len(result)<n:
   if self.d.eof:
    if not self.finished:
     assert not self.d.unused_data and not self.f.read(1),"trailing or concatenated XZ"
     self.finished=True
    break
   b=self.f.read(65536) if self.d.needs_input else b""
   assert b or not self.d.needs_input,"truncated XZ"
   result.extend(self.d.decompress(b,max_length=n-len(result)))
  raw=bytes(result);self.total+=len(raw);self.tail=(self.tail+raw)[-65536:]
  return raw
 def close(self):self.f.close()

archive=DIR/"native919-complete.tar.xz";assert digest(archive)==ASHA
reader=SingleXZ(archive);selected={};seen=set();total=0;end=0
keep={"BINDINGS.json","WATCH_INPUTS.json","raw/run.json","raw/inherited29.json","raw/inherited27.json","raw/inherited19.json","raw/first/native/build.json","raw/second/native/build.json","raw/observers/clamp-activations-f32/report.json"}
with tarfile.open(fileobj=reader,mode="r|") as t:
 first=t.next();assert first.name=="MANIFEST.json" and first.isfile()
 manifest_raw=t.extractfile(first).read();assert hashlib.sha256(manifest_raw).hexdigest()==MSHA
 manifest=json.loads(manifest_raw);assert manifest["schema"]=="heptatorch.execution-evidence.archive.v1"
 expected={r["path"]:r for r in manifest["entries"]};assert len(expected)==len(manifest["entries"])
 for m in t:
  if m.offset==first.offset and m.name==first.name:continue
  name=m.name;p=PurePosixPath(name)
  assert str(p)==name and not p.is_absolute() and ".." not in p.parts and "\\" not in name
  assert name in expected and name not in seen and m.isfile()
  e=expected[name];assert m.size==e["bytes"] and m.mode==e["mode"]
  h=hashlib.sha256();n=0;capture=bytearray() if name in keep else None
  with t.extractfile(m) as f:
   while b:=f.read(1048576):
    h.update(b);n+=len(b)
    if capture is not None:capture.extend(b)
  assert n==e["bytes"] and h.hexdigest()==e["sha256"]
  if capture is not None:selected[name]=json.loads(capture)
  seen.add(name);total+=n;end=m.offset_data+((m.size+511)//512)*512
  t.members.clear()
assert seen==set(expected)
while reader.read(1048576):pass
padding=reader.total-end
assert reader.finished and 1024<=padding<=65536 and not any(reader.tail[-padding:])
reader.close()
raw_expected={name[4:]:r for name,r in expected.items() if name.startswith("raw/")}
actual_raw={}
for p in RAW.rglob("*"):
 assert not p.is_symlink()
 if p.is_file():
  name=p.relative_to(RAW).as_posix();assert name in raw_expected
  e=raw_expected[name]
  assert p.stat().st_size==e["bytes"] and stat.S_IMODE(p.stat().st_mode)==e["mode"] and digest(p)==e["sha256"],name
  actual_raw[name]=e
assert actual_raw.keys()==raw_expected.keys() and len(actual_raw)==manifest["raw_file_count"]==11173
assert sum(r["bytes"] for r in actual_raw.values())==manifest["raw_bytes"]==805423650
bindings=selected["BINDINGS.json"];watches=selected["WATCH_INPUTS.json"]["inputs"]
assert bindings["native_qualified"] is True and bindings["integrity_issues"]==[]
terminal=bindings["terminal_process_status"]
assert terminal["state"]=="succeeded" and terminal["exit_code"]==0 and terminal["output_complete"] and not terminal["timed_out"]
watchmap={}
for row in watches:
 member=row["archive_member"];observed=row["observed_sha256"]
 assert expected[member]["sha256"]==observed and row["expected_sha256s"]==[observed]
 for v in row.values():
  if isinstance(v,str) and v.startswith("/"):watchmap[v]=observed
run=selected["raw/run.json"]
assert run["status"]=="SCOPED_PASS" and run["functions"]==919 and run["inputs_unchanged"] and run["all_suites_same_image"] and run["full_candidate_qualified"]
assert run["source_sha256"]==SOURCE and run["native_sha256"]==ELF and len(run["suites"])==30
assert len({x["suite"] for x in run["suites"]})==30
json_by_sha={r["sha256"]:name for name,r in expected.items() if name.startswith("raw/") and name.endswith(".json")}
for row in run["suites"]:
 assert row["source_sha256"]==SOURCE and row["native_sha256"]==ELF and row["status"] in ("PASS","SCOPED_PASS")
 assert row["report_sha256"] in json_by_sha
for path,value in run["source_inputs"].items():assert watchmap[path]==value,(path,"snapshot binding")
assert len(run["source_inputs"])==291 and len(watches)==298
r29=selected["raw/inherited29.json"];r27=selected["raw/inherited27.json"];r19=selected["raw/inherited19.json"]
assert run["inherited29_report_sha256"]==expected["raw/inherited29.json"]["sha256"]
assert r29["inherited27_report_sha256"]==expected["raw/inherited27.json"]["sha256"]
assert r27["inherited19_report_sha256"]==expected["raw/inherited19.json"]["sha256"]
assert run["suites"][:29]==r29["suites"] and r29["suites"][:27]==r27["suites"]
assert {x["suite"] for x in r27["suites"][:19]}=={x["suite"] for x in r19["suites"]}
for label in ("first","second"):
 b=selected["raw/"+label+"/native/build.json"]
 assert b["source_sha256"]==SOURCE and b["native_sha256"]==ELF and b["functions"]==919 and len(b["units"])==17
 assert expected["raw/"+label+"/native/runtime.hepta"]["sha256"]==SOURCE
 assert expected["raw/"+label+"/native/heptatorch"]["sha256"]==ELF
 for u in b["units"]:
  assert expected["raw/"+label+"/native/"+u["name"]+".o"]["sha256"]==u["object_sha256"]
  assert expected["raw/"+label+"/native/"+u["name"]+".hepta"]["sha256"]==u["source_sha256"]
assert selected["raw/first/native/build.json"]["units"]==selected["raw/second/native/build.json"]["units"]
q=selected["raw/observers/clamp-activations-f32/report.json"]
assert q["status"]=="PASS" and expected["raw/observers/clamp-activations-f32/report.json"]["sha256"]==run["suites"][-1]["report_sha256"]
report={"status":"PASS_INDEPENDENT_NATIVE919_COMPLETE_ARCHIVE","archive_sha256":ASHA,"manifest_sha256":MSHA,"member_count":len(seen)+1,"payload_bytes":total,"raw_file_count":len(actual_raw),"raw_bytes":manifest["raw_bytes"],"all_original_raw_bytes_unchanged":True,"single_xz_eof":True,"tar_zero_padding_bytes":padding,"decoded_bytes":reader.total,"snapshot_input_count":len(watches),"qualified_run_source_inputs_bound":len(run["source_inputs"]),"suite_count":30,"inherited_chain":[29,27,19],"double_cold_object_count":17,"source_sha256":SOURCE,"native_sha256":ELF,"run_sha256":expected["raw/run.json"]["sha256"],"native_execution_performed":False,"Torch_execution_performed":False,"new_native_cases_credited":0,"canonical_credit":False,"full_pytorch_rewrite_complete":False}
p=ROOT/"audit/native919-complete-independent-archive-review.json";p.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
print(json.dumps(report,sort_keys=True),flush=True)
