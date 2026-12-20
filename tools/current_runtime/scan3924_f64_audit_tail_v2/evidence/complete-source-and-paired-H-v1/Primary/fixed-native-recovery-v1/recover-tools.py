"""Recover fixed build tools from every verified original archive member."""
from pathlib import Path, PurePosixPath
import base64,gzip,hashlib,json,stat
HERE=Path(__file__).resolve().parent
DEST=HERE.parent/"parent-recovery-v1"
BASE=Path("/tmp/HeptaTorch-joint3838-public-entry-H-v2/actual/previous3837/parent/inputs/build-basis")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
archive_raw=(HERE/"archive.raw").read_bytes()
assert pin(archive_raw)==dict(bytes=149808210,sha256="8ab26040362f21d875aeab63e94fe40b64c13eb39db1ef8b895429dce46ad2e7")
index=json.loads((HERE/"archive-index.json").read_bytes())
archive=json.loads(archive_raw)
assert archive["schema"]=="heptatorch.complete-original-deduplicated-files.v1"
assert archive["files"]==index["files"] and len(archive["files"])==1225
blobs={digest:base64.b64decode(text,validate=True) for digest,text in archive["blobs"].items()}
assert len(blobs)==465 and set(blobs)=={r["sha256"] for r in archive["files"]}
for digest,raw in blobs.items():assert pin(raw)["sha256"]==digest,"whole archived blob"
paths=set();total=0
for row in archive["files"]:
    p=PurePosixPath(row["path"])
    assert not p.is_absolute() and ".." not in p.parts and p.as_posix()==row["path"] and row["path"] not in paths
    paths.add(row["path"]);assert pin(blobs[row["sha256"]])=={k:row[k] for k in ("bytes","sha256")}
    assert isinstance(row["mode"],int) and 0<=row["mode"]<=0o777 and row["nlink"]==1
    total+=row["bytes"]
assert total==319770636==index["materialized_bytes"]
fixed=[
("basis/toolchain/stack-module-compiler","inputs/toolchain/stack-module-compiler",729088,"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",0o500),
("basis/toolchain/stack-linker-session","inputs/toolchain/stack-linker-session",450560,"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68",0o500),
("basis/package/capacity/frozen-builder/tools/stack_budget/inspect_stack.py","package/capacity/frozen-builder/tools/stack_budget/inspect_stack.py",4962,"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92",0o644)]
lookup={r["path"]:r for r in archive["files"]};rows=[]
for name,destination,size,digest,mode in fixed:
    original=lookup[name];raw=blobs[digest]
    assert {k:original[k] for k in ("bytes","sha256","mode")}==dict(bytes=size,sha256=digest,mode=mode)
    assert pin(raw)==dict(bytes=size,sha256=digest)
    rows.append(dict(destination=str(BASE/destination),bytes=size,sha256=digest,mode=mode,
                     original_archive_path=name,data_base64=base64.b64encode(raw).decode()))
transport=enc(dict(schema="heptatorch.fixed-native-complete-archive-recovery.v1",files=rows))
with (DEST/"native-inputs.json").open("xb") as stream:stream.write(transport)
packed=gzip.compress(transport,mtime=0)
with (HERE/"native-inputs.json.gz").open("xb") as stream:stream.write(packed)
proof=dict(status="PASS_COMPLETE_ORIGINAL1225_RECORDS_465_BLOBS_AND_FIXED_TOOLS",
           original_records=len(archive["files"]),whole_verified_blobs=len(blobs),materialized_bytes=total,
           archive=index["archive"],uncompressed=index["uncompressed"],
           recovered=[{k:v for k,v in r.items() if k!="data_base64"} for r in rows],
           native_transport=pin(transport),compressed_transport=pin(packed),
           historical_physical_identities_transferred=False,compiler_executed=False,native_executed=False)
with (HERE/"recovery-proof.json").open("xb") as stream:stream.write(enc(proof))
print(json.dumps(proof,sort_keys=True),flush=True)
