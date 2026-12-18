from pathlib import Path
import hashlib,json,stat,struct,zipfile
ROOT=Path(__file__).parent
p=ROOT/"complete-originals.zip"
raw=p.read_bytes()
assert len(raw)==311289 and hashlib.sha256(raw).hexdigest()=="2e55545ad3bce3e95a00d75e8056883b8e90f190df6da7a29a362de6e3e2f207"
e=raw.rfind(b"PK\x05\x06")
assert e>=0 and e+22+struct.unpack_from("<H",raw,e+20)[0]==len(raw)
with zipfile.ZipFile(p) as z:
    names=z.namelist();assert len(names)==len(set(names))
    manifest=json.loads(z.read("complete-manifest.json"))
    assert names==list(manifest)+["complete-manifest.json"] and len(manifest)==21
    for name,row in manifest.items():
        b=z.read(name)
        assert len(b)==row["bytes"] and hashlib.sha256(b).hexdigest()==row["sha256"]
        assert stat.S_IMODE(z.getinfo(name).external_attr>>16)==row["mode"]
    assert z.testzip() is None
    original=z.read("original-unit.hepta")
    assert hashlib.sha256(original).hexdigest()=="b09d1b6d37ae9e9fec04390d2f4226f382ed3defa38c29b25103f4bdeaf167a9"
    report=json.loads(z.read("report.json"))
    outcomes=[]
    for row in report["rows"]:
        label=row["label"];derived=z.read(label+"/unit.hepta");inverse=derived
        proof=json.loads(z.read(label+"/source-inverse.json"))
        assert proof["original_sha256"]==hashlib.sha256(original).hexdigest()
        assert proof["derived_sha256"]==hashlib.sha256(derived).hexdigest()
        assert proof["edits"]==row["edits"]
        for edit in reversed(proof["edits"]):
            o=edit["offset"];a=edit["after"].encode();b=edit["before"].encode()
            assert inverse[o:o+len(a)]==a
            inverse=inverse[:o]+b+inverse[o+len(a):]
        assert inverse==original
        assert row==json.loads(z.read(label+"/terminal.json"))
        stdout=z.read(label+"/stdout");stderr=z.read(label+"/stderr")
        assert len(stdout)==row["stdout"]["bytes"] and hashlib.sha256(stdout).hexdigest()==row["stdout"]["sha256"]
        assert len(stderr)==row["stderr"]["bytes"] and hashlib.sha256(stderr).hexdigest()==row["stderr"]["sha256"]
        assert row["stdout_EOF"] is True and row["stderr_EOF"] is True and row["timed_out"] is False
        if label=="both":
            assert row["exit_code"]==0 and stdout[:6]==b"\x7fELF\x02\x01" and struct.unpack_from("<H",stdout,16)[0]==1 and struct.unpack_from("<H",stdout,18)[0]==62
        else:assert row["exit_code"]==2 and stdout==b""
        assert stderr==b""
        outcomes.append(dict(label=label,exit_code=row["exit_code"],stdout_bytes=len(stdout),whole_unit_inverse=True))
    assert len(outcomes)==3 and report["compiler_processes"]==3 and report["native_runtime_processes"]==report["Torch_processes"]==0
result=dict(schema="heptatorch.finite-compiler-diagnostic.offhost-complete-readback.v1",status="PASS_COMPLETE_ORIGINAL_BYTES_AND_THREE_SOURCE_INVERSES",archive_sha256=hashlib.sha256(raw).hexdigest(),archive_bytes=len(raw),members=len(names),original_files=len(manifest),original_bytes=sum(x["bytes"] for x in manifest.values()),outcomes=outcomes,all_members_full_SHA_mode_CRC_EOF=True,original_native_or_compiler_reexecuted=False,new_cold_or_numeric_qualification=False)
with (ROOT/"offhost-whole-readback.json").open("x") as f:json.dump(result,f,sort_keys=True,indent=2);f.write("\n")
print(json.dumps(result,sort_keys=True))

