"""Verify the entire original51 gate inverse before any native/readback use."""
from pathlib import Path
import base64,gzip,hashlib,json
HERE=Path(__file__).resolve().parent
BASIS_SHA="e1138a4a1b6521a83dd8211300cbc23e23b7e8d798ec88533d45017401963765"
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def verify():
    inputs={}
    def read(name):
        p=HERE/name;assert p.is_file() and not p.is_symlink()
        a=p.stat();raw=p.read_bytes();b=p.stat()
        assert (a.st_dev,a.st_ino,a.st_mode,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_mode,b.st_size,b.st_mtime_ns,b.st_ctime_ns)
        pin=identity(raw);assert inputs.setdefault(name,pin)==pin
        return raw
    encoded=read("successor-basis-source.json.gz.base64")
    assert encoded.endswith(b"\n") and encoded.count(b"\n")==1
    archive=base64.b64decode(encoded[:-1],validate=True)
    assert hashlib.sha256(archive).hexdigest()==BASIS_SHA
    basis=json.loads(gzip.decompress(archive));plan=json.loads(read("successor-inverse.json"))
    assert len(basis)==plan["original_complete_files"]==16 and identity(archive)==plan["original_archive"]
    original={name:base64.b64decode(row["base64"],validate=True) for name,row in basis.items()}
    assert {name:identity(raw) for name,raw in original.items()}==plan["original_files"]
    expected=dict(original)
    for edit in plan["edits"]:
        a,b=edit["before"].encode(),edit["after"].encode();name=edit["file"]
        assert expected[name].count(a)==edit["count"] and a!=b
        expected[name]=expected[name].replace(a,b)
    assert {name:identity(raw) for name,raw in expected.items()}==plan["derived_files"]
    inverse=dict(expected)
    for edit in reversed(plan["edits"]):
        a,b=edit["before"].encode(),edit["after"].encode();name=edit["file"]
        assert inverse[name].count(b)==edit["count"]
        inverse[name]=inverse[name].replace(b,a)
    assert inverse==original
    for name,raw in expected.items():assert read(name)==raw
    unchanged=[name for name in original if original[name]==expected[name]]
    assert unchanged==plan["unchanged_files"]
    assert all(name in unchanged for name in ("native.py","read.py","engine.py","compare.py","population.py","reference.py","reference_suite.py","original-f64-oracle.py","fixed-inputs.json","basis-build-reader.py"))
    read("derivation.py")
    for name,pin in list(inputs.items()):assert identity(read(name))==pin
    return dict(status="PASS_COMPLETE_ORIGINAL_SQRT51_GATE_SOURCE_INVERSE",complete_original_inverse=True,
                original_files=16,changed_files=sorted({x["file"] for x in plan["edits"]}),
                unchanged_files=unchanged,inputs=inputs,source_sha256=plan["source_sha256"],
                native_sha256=plan["native_sha256"],comparison_contract=plan["comparison_contract"])
