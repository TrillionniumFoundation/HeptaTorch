"""Verify actual fresh environment using unchanged original source/provenance functions."""
import ast
import hashlib
import importlib.metadata
import importlib.util
import json
import os
from pathlib import Path
import sys
import zipfile
import urllib.parse

HERE=Path(__file__).resolve().parent
SOURCE=HERE/"source"
OUT=HERE/"verification"
WHEEL=Path("/tmp/HeptaTorch-common2764-hosted-rolling-v3/selected/cas/0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3-0644")
OUT.mkdir(exist_ok=False)

def need(ok,message):
    if not ok:raise ValueError(message)
def write(name,value):
    with (OUT/name).open("x") as stream:
        json.dump(value,stream,sort_keys=True,indent=2,allow_nan=False);stream.write("\n")
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    result=importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True),result.__dict__)
    return result
def no_native(event,args):
    if event in ("subprocess.Popen","os.system","os.exec","os.posix_spawn"):
        raise RuntimeError("reference installation verification never starts native/child execution")
sys.addaudithook(no_native)
need(Path.cwd().resolve()==SOURCE,"actual original oracle cwd")
need(sys.version_info[:2]==(3,12) and sys.implementation.name=="cpython","fixed CPython3.12")
need(os.environ.get("ATEN_CPU_CAPABILITY")=="avx2","capability configured before import")
identity=module("fixed_reference_identity",SOURCE/"tests/rankn_float_unary_v1/reference_identity.py")
custody=module("fixed_reference_custody",SOURCE/"tests/pinned_reference_custody.py")
restoration=json.loads((HERE/"source-restoration.json").read_text())
for row in restoration["files"]:
    actual=identity.file_identity(SOURCE/row["path"])
    need(actual["bytes"]==row["bytes"] and actual["sha256"]==row["sha256"],"fixed original source remains exact: "+row["path"])
anchor_raw=(SOURCE/"compatibility/pytorch-official-wheel-members.json").read_bytes()
need(hashlib.sha256(anchor_raw).hexdigest()==custody.WHEEL_MEMBERS,"complete independent official anchor")
anchor=json.loads(anchor_raw);members=custody.immutable_members(anchor)
need(anchor["member_count"]==len(anchor["members"])==13337 and anchor["file_count"]==12568
     and anchor["directory_count"]==769,"full official member census")
wheel_before=identity.file_identity(WHEEL)
need((wheel_before["bytes"],wheel_before["sha256"])==(identity.WHEEL_BYTES,identity.WHEEL_SHA),"whole wheel exact")
with zipfile.ZipFile(WHEEL) as archive:
    infos=archive.infolist()
    need(len(infos)==len(anchor["members"]) and len({i.filename for i in infos})==len(infos),"complete unique ZIP census")
    for info in infos:
        expected=anchor["members"][info.filename]
        kind="directory" if info.is_dir() else "file"
        need(expected["kind"]==kind,"official ZIP member kind")
        if kind=="file":
            with archive.open(info) as stream:actual=identity.stream_identity(stream)
            need(actual["bytes"]==expected["bytes"] and actual["sha256"]==expected["sha256"],"full original ZIP bytes/CRC: "+info.filename)
        need((info.external_attr>>16)&0o777==expected["mode"],"original ZIP member mode")
need(identity.file_identity(WHEEL)==wheel_before,"whole wheel unchanged after full all-member CRC reading")
distribution=importlib.metadata.distribution("torch")
root=Path(distribution.locate_file("")).resolve(strict=True)
need(Path(distribution._path).resolve()==root/anchor["dist_info"],"actual fixed distribution root")
def installed():
    result={}
    for name,expected in members.items():
        row=identity.file_identity(root/name)
        need(row["bytes"]==expected["bytes"] and row["sha256"]==expected["sha256"]
             and row["mode"]==custody.installed_mode(expected),"full immutable original member: "+name)
        result[name]=row
    return result
before=installed();write("installed-before.json",before)
original_argv=list(sys.argv)
sys.argv=[str(HERE/"verify.py"),str(HERE/"unused-native"),str(OUT/"unused-numerical-report.json"),str(SOURCE/"compatibility/pytorch-oracle-lock.json")]
try:
    oracle=module("unchanged_original_pytorch_oracle_provenance",SOURCE/"tests/pytorch_oracle.py")
finally:
    sys.argv=original_argv
need(oracle.PROVENANCE["status"]=="PASS" and len(oracle.PROVENANCE["checks"])==11
     and all(oracle.PROVENANCE["checks"].values()),"all unchanged original eleven provenance predicates")
need(not oracle.ROWS,"original numeric/native main not executed")
torch=oracle.torch
import numpy
need(numpy.__version__=="2.3.5","fixed NumPy2.3.5")
requirements=(SOURCE/"compatibility/pytorch-reference-requirements.txt").read_bytes()
need(hashlib.sha256(requirements).hexdigest()==custody.REQUIREMENTS,"exact original NumPy requirements")
req_url=next(line for line in requirements.decode().splitlines() if line and not line.startswith("#"))
url,fragment=req_url.split("#",1)
sha=urllib.parse.parse_qs(fragment)["sha256"][0]
support=json.loads((SOURCE/"build/pytorch-reference-support-install.json").read_text())
rows=[r for r in support["install"] if r.get("metadata",{}).get("name","").lower()=="numpy"]
need(len(rows)==1,"one actual requested NumPy wheel")
row=rows[0]
need(row["metadata"]["version"]=="2.3.5" and row["requested"] is True and row["download_info"]["url"]==url
     and row["download_info"]["archive_info"]["hashes"]["sha256"]==sha,"actual NumPy pip original URL/hash/version/requested")
numpy_url=json.loads(importlib.metadata.distribution("numpy").read_text("direct_url.json"))
need(numpy_url["url"]==url and numpy_url["archive_info"]["hashes"]["sha256"]==sha,"actual NumPy PEP610 URL/hash")
wheel=identity.wheel_members(WHEEL)
loaded_before=identity.loaded_members(torch,wheel)
maps_before=Path("/proc/self/maps").read_bytes();(OUT/"loaded-before.maps").write_bytes(maps_before)
need(loaded_before["torch/lib/libtorch_cpu.so"]["path"].encode() in maps_before,"actual mapped TorchCPU library")
after=installed();write("installed-after.json",after)
loaded_after=identity.loaded_members(torch,wheel)
maps_after=Path("/proc/self/maps").read_bytes();(OUT/"loaded-after.maps").write_bytes(maps_after)
need(before==after,"all 12567 complete physical installed identities unchanged")
need(loaded_before==loaded_after,"all three loaded complete physical identities unchanged")
need(loaded_after["torch/lib/libtorch_cpu.so"]["path"].encode() in maps_after,"actual mapped TorchCPU after")
need(identity.file_identity(WHEEL)==wheel_before,"whole official wheel unchanged after verification")
metadata={}
for name in ("METADATA","RECORD","WHEEL","INSTALLER","direct_url.json"):
    path=Path(distribution._path)/name
    raw=path.read_bytes();(OUT/("torch-"+name)).write_bytes(raw)
    metadata[name]=identity.file_identity(path)
report=dict(schema="heptatorch.reference2778.complete-fixed-installation.v1",
    status="PASS_COMPLETE_FIXED_ORACLE_INSTALLATION",actual_process=dict(pid=os.getpid(),ppid=os.getppid(),
       argv=list(sys.orig_argv),cwd=str(Path.cwd()),interpreter=identity.file_identity(sys.executable),
       python=sys.version,environment={k:os.environ.get(k) for k in ("ATEN_CPU_CAPABILITY","OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS")}),
    oracle_provenance=oracle.PROVENANCE,whole_wheel=wheel_before,
    full_wheel_member_count=len(anchor["members"]),full_wheel_crc_verified=True,
    immutable_installed_members=len(before),immutable_installed_bytes=sum(r["bytes"] for r in before.values()),
    complete_installed_before=identity.file_identity(OUT/"installed-before.json"),
    complete_installed_after=identity.file_identity(OUT/"installed-after.json"),
    loaded_members_before=loaded_before,loaded_members_after=loaded_after,
    maps_before=identity.file_identity(OUT/"loaded-before.maps"),maps_after=identity.file_identity(OUT/"loaded-after.maps"),
    original_installed_metadata=metadata,numpy_report=row,numpy_direct_url=numpy_url,
    cpu_capability=torch.backends.cpu.get_cpu_capability(),fresh_install=True,
    copied_old_environment=False,source_scope="Whole original Oracle imported; its numerical main not invoked",
    native_executed=False,requested_numeric_cases=0,new_numeric_qualification_granted=False)
write("report.json",report)
print(json.dumps(dict(status=report["status"],original_provenance_checks=11,immutable_members=len(before),
  wheel_members=len(anchor["members"]),torch=str(torch.__version__),numpy=numpy.__version__,
  cpu_capability=report["cpu_capability"],native_executed=False)),flush=True)
