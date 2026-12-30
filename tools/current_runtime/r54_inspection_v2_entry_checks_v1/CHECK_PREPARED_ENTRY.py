#!/usr/bin/env python3
"""Compare the real portable entry output with all110 frozen H-source members."""
import hashlib,json,os,pathlib,shutil,subprocess,sys
P=pathlib.Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def census(root):
 rows={}
 for p in root.rglob("*"):
  assert not p.is_symlink()
  if p.is_file():rows[p.relative_to(root).as_posix()]=pin(p.read_bytes())
  else:assert p.is_dir()
 return rows
base=P/"baseline/candidate";out=P/"candidate-v2";repo=P/"repository"
entry=repo/"tools/current_runtime/r54_inspection_v2.py"
before=census(base);actual=census(out/"candidate")
frozen=json.loads((P/"EXPECTED_H_SOURCE_INDEX.json").read_bytes())
expected={}
for group,folder,count in (("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14)):
 assert len(frozen[group])==count
 for name,row in frozen[group].items():expected[folder+"/"+name]={k:row[k] for k in ("bytes","sha256")}
assert actual==expected and len(actual)==110
changed=[name for name in actual if actual[name]!=before[name]]
assert changed==["client14/heptatorch/_tensor.py"]
prepared=json.loads((out/"PREPARED_SOURCE_INDEX.json").read_bytes())
report=json.loads((out/"REPORT.json").read_bytes())
assert prepared["files"]==actual
assert report["status"]=="PREPARED_ONLY_UNQUALIFIED" and report["native_processes"]==0
assert all(prepared[k] is None and report[k] is None for k in ("full_SOURCE_admission","cold_native","original32","original3043"))
assert len(census(out))==113
command=[sys.executable,"-I","-S","-B",str(entry),"--base",str(base),"--output",str(out)]
snapshot=census(out);existing=subprocess.run(command,capture_output=True,text=True,timeout=20)
assert existing.returncode==1 and existing.stdout=="" and "must be fresh" in existing.stderr
assert census(out)==snapshot and not out.with_name(out.name+".staging").exists()
bad=P/"bad-base";shutil.copytree(base,bad)
target=bad/"client14/heptatorch/_tensor.py";original=target.read_bytes();target.unlink();target.write_bytes(original+b"\n")
badout=P/"refused-bad-base";broken=subprocess.run([sys.executable,"-I","-S","-B",str(entry),"--base",str(bad),"--output",str(badout)],capture_output=True,text=True,timeout=20)
assert broken.returncode==1 and broken.stdout=="" and "original source member differs" in broken.stderr
assert not badout.exists() and not badout.with_name(badout.name+".staging").exists()
assert target.read_bytes()==original+b"\n" and census(base)==before
result=dict(status="PASS_REAL_PORTABLE_ENTRY_AND_TWO_DESTRUCTIVE_ERROR_REFUSALS",
 entry=pin(entry.read_bytes()),full_H_materialized_source_index=pin((P/"EXPECTED_H_SOURCE_INDEX.json").read_bytes()),
 exact_H_source_members=110,unchanged_members=109,changed_members=changed,portable_source_bytes=sum(r["bytes"]for r in actual.values()),
 native_processes=0,qualification_inherited=False,actual_report=pin((out/"REPORT.json").read_bytes()),
 checks=[dict(name="all110 outputs equal independently frozen H input tree",passed=True),
         dict(name="existing113-file output remains byte-identical",exit_code=existing.returncode,stdout=existing.stdout,stderr=existing.stderr,passed=True),
         dict(name="corrupted original client refused before output creation",exit_code=broken.returncode,stdout=broken.stdout,stderr=broken.stderr,passed=True)])
(P/"ACTUAL_ENTRY_CHECKS.json").write_bytes(enc(result));print(json.dumps(result,sort_keys=True))
