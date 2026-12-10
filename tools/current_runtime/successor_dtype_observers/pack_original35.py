#!/usr/bin/env python3
"""Archive complete unified original35/F64 execution and source preparation bytes.

The installed member payload and fixed wheel archive are explicit external immutable inputs; their
complete custody records and physical-copy inventories are included. Every
producer request, response, Owner archive, reader record and log under the
completed execution directory is included without filtering.
"""
import argparse
import hashlib
import io
import json
import lzma
from pathlib import Path
import stat
import tarfile

def need(value,message):
    if not value:raise ValueError(message)

def sha(raw):return hashlib.sha256(raw).hexdigest()
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(st):return (st.st_dev,st.st_ino,st.st_mode,st.st_nlink,st.st_size,st.st_mtime_ns,st.st_ctime_ns)

def stable(path):
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(),"ordinary archive member: "+str(path))
    raw=path.read_bytes()
    need(physical(before)==physical(path.lstat()),"unchanged full member read: "+str(path))
    return raw,before

def files(root):
    found={}
    for path in root.rglob("*"):
        need(not path.is_symlink(),"no symlink in complete evidence census: "+str(path))
        if path.is_file():found[path.relative_to(root).as_posix()]=path
        else:need(path.is_dir(),"no special evidence node")
    return found

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("execution","prepared","oracle-pool","output"):
        p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--expected-report-sha256",required=True)
    a=p.parse_args()
    execution=a.execution.resolve(strict=True);prepared=a.prepared.resolve(strict=True)
    root=Path(__file__).resolve().parents[3]
    own=Path(__file__).resolve().parent
    output=a.output.absolute()
    need(not output.exists() and not output.is_relative_to(execution)
         and not output.is_relative_to(prepared),"fresh independent artifact directory")
    report_raw,_=stable(execution/"report.json")
    need(sha(report_raw)==a.expected_report_sha256,"exact terminal unified execution report")
    report=json.loads(report_raw)
    need(report["status"]=="PASS_ACTUAL_UNIFIED_ORIGINAL35_AND_F64"
         and report["groups"]==35 and report["cases"]==16365
         and report["mandatory_f64_cases"]==1124 and report["mandatory_f64_sessions"]==1175
         and report["all_inputs_unchanged"] is True
         and report["source_sha256"]=="5bdff662d4e4b77d360f67c8e634d1c09430b42748c1a18924e31a21bb3acec7"
         and report["native_sha256"]=="5e8d7b44f4d7599c2c25ef60edde94ea4aec1042580a392be5e0c2ba132added",
         "complete actual fixed1009 full35 plus mandatory F64 qualification")
    snapshots={};sources={};excluded={}
    def include(label,tree,subset=None):
        current=files(tree);snapshots[str(tree)]=set(current)
        for name,path in sorted(current.items()):
            if subset is not None and not subset(name,path):continue
            key=label+"/"+name
            need(key not in sources,"one archive name per complete source")
            sources[key]=path
    include("complete-execution",execution)
    unique=json.loads((prepared/"unique-reference-preparation.json").read_bytes())
    external={Path(row["destination_path"]):row for row in unique["physical_copies"]}
    installed=prepared/"candidate/build/pytorch-reference-installed"
    wheel_archive=prepared/"candidate/build/pytorch-reference-wheel.whl"
    def preparation_member(name,path):
        if path.is_relative_to(installed) or path==wheel_archive:
            row=external.get(path)
            need(row is not None,"every excluded installed member has a complete physical-copy identity")
            excluded[name]=dict(bytes=row["bytes"],sha256=row["sha256"],
                mode=row["mode"],reason="external fixed installed member payload" if path.is_relative_to(installed) else "external fixed wheel archive")
            return False
        return True
    include("source-preparation",prepared,preparation_member)
    installed_count=sum(row["reason"]=="external fixed installed member payload" for row in excluded.values())
    need(installed_count==12567 and len(excluded)==12568,"every installed member and the one fixed wheel archive explicitly external")
    source_names=set()
    for contract_name in ("original35-source-contract.json","f64-source-contract.json"):
        contract=json.loads((own/contract_name).read_bytes())
        source_names.add(contract_name);source_names.update(contract["inputs"])
    source_names.update(("run_original35.py","prepare_original35.py","patch_original35.py",
        "prepare_unique_reference.py","run_half_v2.py","ORIGINAL35_UNIFIED.md",Path(__file__).name))
    for name in sorted(source_names):
        path=own/name;need(path.is_file(),"complete executed preparation/driver source")
        sources["preparation-drivers/"+name]=path
    resource=root/"tools/current_runtime/successor_resource_allocation"
    for path in sorted(resource.iterdir()):
        if path.is_file() and path.suffix in (".py",".json",".md"):
            sources["resource-derivation/"+path.name]=path
    pool=a.oracle_pool.resolve(strict=True)
    for name in ("report.json","preparation/physical-inventory.json.gz",
                 "preparation/installed-members.json"):
        sources["independent-oracle/"+name]=pool/name
    manifest={}
    for name,path in sources.items():
        raw,st=stable(path)
        manifest[name]=dict(path=str(path),bytes=len(raw),sha256=sha(raw),
            mode=stat.S_IMODE(st.st_mode),physical_before=list(physical(st)))
    output.mkdir(parents=True)
    content=dict(schema="heptatorch.unified-original35.complete-archive.v1",
        source_sha256=report["source_sha256"],native_sha256=report["native_sha256"],
        unified_report_sha256=a.expected_report_sha256,files=manifest,
        files_count=len(manifest),payload_bytes=sum(r["bytes"] for r in manifest.values()),
        complete_execution_files=len(snapshots[str(execution)]),
        entire_execution_directory_included=True,full_source_preparation_except_named_wheel_payload=True,
        excluded_installed_payload=excluded,external_installed_wheel_members=installed_count,external_reference_files=len(excluded),
        native_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    manifest_raw=encoded(content);(output/"complete-files.json").write_bytes(manifest_raw)
    print(json.dumps(dict(stage="complete-input-census",files=len(manifest),payload_bytes=content["payload_bytes"],execution_files=content["complete_execution_files"],external_reference_files=len(excluded))),flush=True)
    archive=output/"complete-original35-and-f64-execution-dict256.tar.xz"
    with lzma.LZMAFile(archive,"wb",format=lzma.FORMAT_XZ,
            filters=[{"id":lzma.FILTER_LZMA2,"preset":9,"dict_size":256<<20}]) as compressed:
        with tarfile.open(fileobj=compressed,mode="w|",format=tarfile.PAX_FORMAT) as tar:
            for number,(name,path) in enumerate(sorted(sources.items()),1):
                raw,st=stable(path);row=manifest[name]
                need(len(raw)==row["bytes"] and sha(raw)==row["sha256"]
                     and list(physical(st))==row["physical_before"],"source survived before archival: "+name)
                info=tarfile.TarInfo(name);info.size=len(raw);info.mode=row["mode"];info.mtime=0
                info.uid=info.gid=0;info.uname=info.gname=""
                tar.addfile(info,io.BytesIO(raw))
                if number%5000==0:print(json.dumps(dict(stage="compress-complete-members",files=number,total=len(sources))),flush=True)
            info=tarfile.TarInfo("MANIFEST.json");info.size=len(manifest_raw);info.mode=0o444
            info.mtime=0;info.uid=info.gid=0;info.uname=info.gname=""
            tar.addfile(info,io.BytesIO(manifest_raw))
    print(json.dumps(dict(stage="decompress-and-verify-all-members",archive_bytes=archive.stat().st_size)),flush=True)
    observed=set()
    with tarfile.open(archive,"r:xz") as tar:
        for member in tar:
            need(member.isfile() and member.name not in observed,"one ordinary full archive member")
            observed.add(member.name);raw=tar.extractfile(member).read()
            if member.name=="MANIFEST.json":need(raw==manifest_raw,"complete embedded manifest")
            else:
                row=manifest[member.name]
                need(member.mode==row["mode"] and len(raw)==row["bytes"]
                     and sha(raw)==row["sha256"],"every decompressed member byte and mode")
    need(observed==set(manifest)|{"MANIFEST.json"},"all and only declared full member bytes")
    for name,path in sources.items():
        raw,st=stable(path);row=manifest[name]
        need(sha(raw)==row["sha256"] and list(physical(st))==row["physical_before"],
             "complete original member survived all compression and readback: "+name)
    for spelling,before in snapshots.items():
        need(set(files(Path(spelling)))==before,"entire original evidence census unchanged")
    need(stable(execution/"report.json")[0]==report_raw,"terminal report remains unchanged")
    digest=hashlib.sha256()
    with archive.open("rb") as stream:
        for chunk in iter(lambda:stream.read(1<<20),b""):digest.update(chunk)
    receipt=dict(schema="heptatorch.unified-original35.archive-receipt.v1",
        status="PASS_COMPLETE_MEMBER_BYTE_MODE_AND_CENSUS_READBACK",
        archive=str(archive),archive_bytes=archive.stat().st_size,archive_sha256=digest.hexdigest(),
        files=len(manifest),payload_bytes=content["payload_bytes"],
        complete_execution_files=content["complete_execution_files"],
        manifest_sha256=sha(manifest_raw),all_original_sources_unchanged=True,
        all_archive_members_reread=True,all_execution_bytes_retained=True,
        external_installed_wheel_members=len(excluded),full_pytorch_rewrite_complete=False)
    (output/"receipt.json").write_bytes(encoded(receipt))
    print(json.dumps(receipt,sort_keys=True),flush=True)

if __name__=="__main__":main()
