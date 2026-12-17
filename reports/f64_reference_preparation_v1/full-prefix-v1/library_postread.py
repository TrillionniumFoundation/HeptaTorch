#!/usr/bin/env python3
"""Read every retained prefix-admission member after Library materialization."""
from pathlib import Path
import hashlib, json, os, stat, struct, zipfile
BASE=Path(__file__).resolve().parent
PATH=BASE.parent/"library-readback-v1/HeptaTorch_F64_FullPrefix_PhysicalAdmission_v1.zip"
def need(v,m):
    if not v: raise ValueError(m)
def sha(raw): return hashlib.sha256(raw).hexdigest()
raw=PATH.read_bytes()
need(len(raw)==23723902 and sha(raw)=="042f47ffe0c31383f23c97056d7663bd0530faf18b4346014a4a43383a7559b3","whole Library archive identity")
need(raw[-22:-18]==b"PK\x05\x06" and raw[-2:]==b"\0\0","exact uncommented final ZIP boundary")
rows={}
with zipfile.ZipFile(PATH) as z:
    entries=z.infolist()
    need(len(entries)==len({x.filename for x in entries})==9575,"whole unique namespace")
    manifest_raw=z.read("MANIFEST.json")
    need(len(manifest_raw)==2240520 and sha(manifest_raw)=="317b8b6faa4608bc8f06d7cd64853eed89a3e47f633f3192dfd89a47ad450274","whole original manifest")
    manifest=json.loads(manifest_raw)
    need(set(manifest["files"])|{"MANIFEST.json"}==set(z.namelist()),"exact archive domain")
    for name in z.namelist():
        member=z.getinfo(name)
        data=z.read(member)
        mode=(member.external_attr>>16)&0o7777
        if name!="MANIFEST.json":
            expected=manifest["files"][name]
            need(len(data)==expected["bytes"] and sha(data)==expected["sha256"] and mode==expected["mode"],"complete member SHA256 mode CRC EOF")
        rows[name]=dict(bytes=len(data),sha256=sha(data),mode=mode)
    complete=json.loads(z.read("proofs/full-prefix-files.json"))
    old=json.loads(z.read("proofs/existing-before.json"))
    added=json.loads(z.read("proofs/added-headers.json"))
    need(len(complete)==17467 and len(old)==7907 and len(added)==9560,"complete current and historical domain")
    need(set(complete)==set(old)|set(added) and not set(old)&set(added),"exact domain partition")
    need(all(complete[n]==r for n,r in old.items()),"all original selected physical identities preserved")
    need(sum(r["bytes"] for r in complete.values())==1143467578,"whole prefix byte denominator")
report=dict(schema="heptatorch.f64-full-prefix.library-postread.v1",
 status="PASS_COMPLETE_LIBRARY_ADMISSION_READBACK",archive_bytes=len(raw),archive_sha256=sha(raw),
 library_file_id="libfile_fde3_f-c737bde16f2081918ac9a6c2a022c948_8da960a3c0b48191a74898256d846263",
 files=9575,whole_original_prefix_files=17467,existing_selected_files=7907,added_headers=9560,
 every_original_member_read_completely=True,zip_crc_and_eof_verified=True,
 standalone_reference_runtime=False,numerical_qualification_transferred=False,
 full_pytorch_rewrite_complete=False,members=rows)
(BASE/"library-postread.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps({k:v for k,v in report.items() if k!="members"},sort_keys=True))
