#!/usr/bin/env python3
"""Archive full completed execution and source-derivation inputs, not external fixtures."""
from pathlib import Path
import hashlib
import io
import json
import stat
import tarfile

BASE = Path("/home/qq/heptatorch-work/20261210-96be4b2d")
EXECUTION = BASE / "resource7-execution-v1"
PREPARED = BASE / "resource7-execution-prepared-v1"
DRIVER = BASE / "HeptaTorch/tools/current_runtime/successor_resource_allocation"
DEST = BASE / "resource7-evidence-v1"
EXPECTED = {
    EXECUTION / "report.json":"74ab7210beffa340356888d66c49707b13b21c9ea82c01a570807d7ceb158cb9",
    EXECUTION / "native/report.json":"c2a4d3217e1dfc549953412d1e65ebb97a3cb4d50286698ac218f607cc72e805",
    EXECUTION / "readback/report.json":"e1ba9b94ee7c8fa58400afd4f8763ef84ceebc0f028f176eaab96ce457cd9372",
    PREPARED / "resource-preparation.json":"3312afaffc5d34c0d7085cc1913332aa49a067c6301be9ada506608764cfe94f",
    PREPARED / "preparation.json":"179210fd13c14c8169516c17983e86bbe54fb6ee5d41cc02fb109d4c521844e4",
    DRIVER / "source-contract.json":"82e00952a4cd469c2d9007b513a03f06a270dac679fd48983d15e14f38f81f79",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(obj):
    return (json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()


def regular(path):
    st = path.lstat()
    if not stat.S_ISREG(st.st_mode):
        raise ValueError("non-regular archive source: "+str(path))
    return st


for path,digest in EXPECTED.items():
    assert sha(path.read_bytes()) == digest, path
assert not DEST.exists(), "new complete evidence export directory required"
DEST.mkdir()
sources = {}


def add(path,prefix,root):
    regular(path)
    name = prefix+"/"+str(path.relative_to(root))
    assert name not in sources or sources[name] == path
    sources[name] = path


for p in sorted(EXECUTION.rglob("*")):
    if p.is_file():
        add(p,"execution",EXECUTION)
execution_count = len(sources)
assert execution_count == 802
assert sum(p.stat().st_size for p in sources.values()) == 20207335
for p in sorted(PREPARED.iterdir()):
    if p.is_file():
        add(p,"preparation",PREPARED)
for p in sorted((PREPARED/"resource-predecessor-inputs").iterdir()):
    add(p,"preparation",PREPARED)
prep = json.loads((PREPARED/"resource-preparation.json").read_bytes())
for section in ("predecessor_inputs","final_inputs"):
    for name in prep[section]:
        p = Path(name)
        if p.is_relative_to(PREPARED) and p.exists():
            add(p,"preparation",PREPARED)
for directory in ("metadata","candidate/tools/current_runtime/successor_admission"):
    for p in sorted((PREPARED/directory).rglob("*")):
        if p.is_file():
            add(p,"preparation",PREPARED)
contract = json.loads((DRIVER/"source-contract.json").read_bytes())
for name,digest in contract["inputs"].items():
    p = DRIVER/name
    assert sha(p.read_bytes()) == digest
    add(p,"sealed-driver",DRIVER)
add(DRIVER/"source-contract.json","sealed-driver",DRIVER)
rows = []
counts = {}
totals = {}
for name,p in sorted(sources.items()):
    st = regular(p)
    raw = p.read_bytes()
    assert len(raw) == st.st_size
    prefix = name.split("/",1)[0]
    counts[prefix] = counts.get(prefix,0)+1
    totals[prefix] = totals.get(prefix,0)+len(raw)
    rows.append(dict(member=name,physical_path=str(p),bytes=len(raw),sha256=sha(raw),
                     mode=stat.S_IMODE(st.st_mode)))
manifest = dict(schema="heptatorch.successor.resource7-complete-export-manifest.v1",
    complete_execution_directory=True,execution_directory=str(EXECUTION),
    original_execution_files=execution_count,source_preparation_directory=str(PREPARED),
    all_external_validation_and_cold_build_dependencies_included=False,
    external_dependencies="Exact external absolute paths and hashes remain in execution/readback/read-files.json and preparation reports.",
    files=len(rows),bytes=sum(r["bytes"] for r in rows),category_files=counts,
    category_bytes=totals,members=rows)
mraw = encoded(manifest)
(DEST/"complete-execution-and-source-manifest.json").write_bytes(mraw)
archive = DEST/"complete-execution-and-source-derivations.tar.xz"
with tarfile.open(archive,"w:xz",preset=6) as tar:
    for row in rows:
        raw = sources[row["member"]].read_bytes()
        assert len(raw) == row["bytes"] and sha(raw) == row["sha256"]
        info = tarfile.TarInfo(row["member"])
        info.size = len(raw)
        info.mode = row["mode"]
        info.mtime = 0
        info.uid = info.gid = 0
        tar.addfile(info,io.BytesIO(raw))
    info = tarfile.TarInfo("complete-execution-and-source-manifest.json")
    info.size = len(mraw)
    info.mode = 0o644
    tar.addfile(info,io.BytesIO(mraw))
with tarfile.open(archive,"r:xz") as tar:
    names = tar.getnames()
    assert names == [r["member"] for r in rows]+["complete-execution-and-source-manifest.json"]
    for row in rows:
        member = tar.getmember(row["member"])
        assert member.isfile() and member.size == row["bytes"] and member.mode == row["mode"]
        raw = tar.extractfile(member).read()
        assert sha(raw) == row["sha256"]
        p = sources[row["member"]]
        st = regular(p)
        assert st.st_size == row["bytes"] and stat.S_IMODE(st.st_mode) == row["mode"]
        assert sha(p.read_bytes()) == row["sha256"]
    assert tar.extractfile(names[-1]).read() == mraw
araw = archive.read_bytes()
receipt = dict(schema="heptatorch.successor.resource7-complete-export.v1",
    status="PASS_COMPLETE_RAW_EXECUTION_AND_SOURCE_DERIVATION_ARCHIVE",
    archive_path=str(archive),archive_bytes=len(araw),archive_sha256=sha(araw),
    manifest_path=str(DEST/"complete-execution-and-source-manifest.json"),
    manifest_bytes=len(mraw),manifest_sha256=sha(mraw),
    original_files=len(rows),original_bytes=manifest["bytes"],category_files=counts,
    category_bytes=totals,all_archive_members_bytes_modes_sha256_verified=True,
    all_original_files_unchanged_after_archiving=True,complete_execution_directory=True,
    all_external_validation_and_cold_build_dependencies_included=False)
(DEST/"complete-execution-and-source-bundle.json").write_bytes(encoded(receipt))
print(json.dumps(receipt,sort_keys=True),flush=True)
