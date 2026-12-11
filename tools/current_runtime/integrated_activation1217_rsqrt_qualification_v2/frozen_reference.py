#!/usr/bin/env python3
"""Read every original fixed-reference file and full observation without changing its interpretation."""
from pathlib import Path,PurePosixPath
import hashlib,json,stat
HERE=Path(__file__).resolve().parent
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def read(bind,directory,cases,inputs):
 directory=Path(directory).resolve(strict=True)
 catalog=json.loads(bind(HERE/"fixed-reference-files.json"))
 actual=[]
 for p in sorted(directory.rglob("*")):
  assert not p.is_symlink() and (p.is_dir() or p.is_file())
  if p.is_file():actual.append(p.relative_to(directory).as_posix())
 assert actual==catalog["paths"],"entire unchanged original fixed-reference census"
 values={}
 for name,row in catalog["files"].items():
  rel=PurePosixPath(name);assert not rel.is_absolute() and ".." not in rel.parts
  p=directory/rel;raw=bind(p,row["sha256"]);st=p.lstat()
  assert len(raw)==row["bytes"] and stat.S_IMODE(st.st_mode)==row["mode"] and st.st_nlink==1
  if name in ("report.json","matrix-reference.jsonl","lifecycle-reference.json"):values[name]=raw
 report=json.loads(values["report.json"])
 assert sha(values["report.json"])=="f34bde357ff358c7804c7a7284b2e2c3abad42ed722e979526a577d3abe54bdc"
 assert report["status"]=="PASS_FIXED_REFERENCE_ONLY" and report["native_executed"] is report["native_qualification_claimed"] is False
 assert report["cases"]==inputs["matrix"] and report["cases_sha256"]==inputs["cases_sha256"]
 assert report["input_contract_sha256"]=="0a378043641bd59ab475ccba4a2ca9d11be201512690af15e1bbd4b94e9b45c4"
 for name,row in report["observations"].items():
  assert len(values[name])==row["bytes"] and sha(values[name])==row["sha256"]
 matrix=[json.loads(line) for line in values["matrix-reference.jsonl"].splitlines()]
 lifecycle=json.loads(values["lifecycle-reference.json"])
 rows=cases.cases()
 assert len(matrix)==len(rows)==13276 and [r["spec"] for r in matrix]==rows
 assert len(lifecycle)==42 and [r["spec"] for r in lifecycle]==cases.lifecycle_cases()
 assert cases.digest(rows)==inputs["cases_sha256"] and cases.digest(cases.lifecycle_cases())==inputs["lifecycle_sha256"]
 for row in matrix:
  assert row["inputs"]==row["inputs_after"]
  assert ("direct" in row)==row["spec"]["requires_grad"]
 custody=report["original_eleven_checks_and_whole_wheel_before_after"]
 assert custody["installed_before_members"]==custody["installed_after_members"]==12567
 assert len(custody["original_eleven_checks"])==11 and all(x is True for x in custody["original_eleven_checks"].values())
 return dict(directory=str(directory),matrix=matrix,lifecycle=lifecycle,report=report,complete_original_files=len(actual))
