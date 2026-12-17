from pathlib import Path
import hashlib,json,stat,zipfile
root=Path("/tmp/heptatorch-constructor2831-c10d-v2")
out=Path("/tmp/heptatorch-constructor2831-artifacts-c10d-v1");out.mkdir()
externals={"actual2831.hepta":Path("/tmp/heptatorch-fe99-source-c10d-v2/actual.hepta"),"canonical800.hepta":Path("/tmp/heptatorch-fe99-source-c10d-v2/canonical.hepta"),"fe_partition.py":Path("/tmp/heptatorch-fe99-source-c10d-v2/fe_partition.py"),"bounded_guard.py":Path("/tmp/heptatorch-fe99-source-c10d-v2/bounded_guard.py")}
paths={"work/"+str(p.relative_to(root)):p for p in sorted(root.rglob("*")) if p.is_file()}
paths.update({"originals/"+n:p for n,p in externals.items()})
def item(p):
 b=p.read_bytes();s=p.stat();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),mode=stat.S_IMODE(s.st_mode),original_path=str(p))
rows={n:item(p) for n,p in paths.items()}
assert rows["originals/actual2831.hepta"]["sha256"]=="b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
assert rows["originals/canonical800.hepta"]["sha256"]=="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
manifest=(json.dumps(dict(schema="heptatorch.constructor27.complete-originals.v1",files=rows,source_only=True),indent=2,sort_keys=True)+"\n").encode()
archive=out/"HeptaTorch_Actual2831_Constructor27_CompleteSourceAndControls_Originals_v1.zip"
with zipfile.ZipFile(archive,"x",zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for n,p in paths.items():z.write(p,n)
 z.writestr("manifest.json",manifest)
assert {n:item(p) for n,p in paths.items()}==rows
with zipfile.ZipFile(archive) as z:
 assert z.namelist()==[*paths,"manifest.json"] and z.read("manifest.json")==manifest
 for n,r in rows.items():
  b=z.read(n);assert len(b)==r["bytes"] and hashlib.sha256(b).hexdigest()==r["sha256"]
  assert (z.getinfo(n).external_attr>>16)&0o7777==r["mode"]
 assert z.testzip() is None
report=dict(status="PASS_COMPLETE_CONSTRUCTOR27_SOURCE_ORIGINALS_ZIP_READBACK",archive=dict(path=str(archive),**item(archive)),files=len(rows),original_bytes=sum(x["bytes"] for x in rows.values()),all_members_bytes_SHA256_modes_CRC_EOF=True,source_inputs_unchanged=True,source_only=True,native_execution_performed=False)
(out/"verification.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
print(json.dumps(report,sort_keys=True))
