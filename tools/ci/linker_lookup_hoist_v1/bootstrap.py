"""Admit the fixed compiler and bridge as explicit retained bootstrap inputs."""
import io
import json
import lzma
from pathlib import PurePosixPath
import stat
import tarfile

CAPSULE=(292156,"9a8b8c92b1745ac5e27272cb711ff08f79595f79d37873e99c79764fd5014641")
MANIFEST=(3198,"d64bf5ab00cb5205e01d2e56caf42dd9d4c399a8da20ed198af30e3c7d2a3e62")
COMPILER=(729088,"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f")
BRIDGE=(421888,"caf46f20eff1ae036a9a459151954bc1948da1f71e392d6649e00d8d751e7286")
ORIGINAL=(22513791,"b9a7f0263e77f39b1a1e38128e8207489abfcfe7d07d30c3c28f74c42ccb5642")


def admit(raw):
    import hashlib
    def need(ok,why):
        if not ok:raise ValueError("fixed bootstrap: "+why)
    def ident(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
    need((len(raw),ident(raw)["sha256"])==CAPSULE,"complete fixed capsule")
    reader=lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
    unpacked=reader.decompress(raw,max_length=8<<20)
    need(reader.eof and not reader.unused_data,"one complete XZ stream without trailing bytes")
    files={}
    with tarfile.open(fileobj=io.BytesIO(unpacked),mode="r:") as archive:
        members=archive.getmembers()
        need(len(members)==12,"complete bootstrap member population")
        for member in members:
            name=PurePosixPath(member.name)
            need(str(name)==member.name and not name.is_absolute() and ".." not in name.parts
                 and "\\" not in member.name and member.isfile() and member.name not in files
                 and member.mode==0o400,"unique regular bootstrap member with exact mode")
            value=archive.extractfile(member).read()
            need(len(value)==member.size,"complete original bootstrap member")
            files[member.name]=value
    manifest_raw=files["manifest.json"]
    need((len(manifest_raw),ident(manifest_raw)["sha256"])==MANIFEST,"complete fixed manifest")
    manifest=json.loads(manifest_raw)
    need(manifest["schema"]=="heptatorch.linker-lookup-hoist.fixed-bootstrap-capsule.v1"
         and manifest["file_count"]==11 and set(manifest["files"])|{"manifest.json"}==set(files),
         "all declared retained bootstrap files")
    for name,row in manifest["files"].items():
        need(ident(files[name])=={k:row[k] for k in ("bytes","sha256")} and row["mode"]==0o400,
             "every complete bootstrap file SHA and mode")
    for name,pin in (("compiler",COMPILER),("bridge",BRIDGE)):
        need((len(files[name]),ident(files[name])["sha256"])==pin,"complete original executable "+name)
    proof=json.loads(files["provenance/archive-readback.json"])
    need(proof["status"]=="PASS_ALL_582_ORIGINAL_MEMBERS"
         and proof["archive"]==dict(bytes=ORIGINAL[0],sha256=ORIGINAL[1])
         and proof["every_member_SHA_mode_CRC_EOF"] is True and len(proof["inventory"])==582,
         "fixed complete source-archive observation")
    need(manifest["compiler_rebuilt"] is False and manifest["bridge_rebuilt"] is False
         and manifest["old_physical_execution_not_relabelled"] is True,
         "bootstrap source and execution scope remain explicit")
    return files,manifest


def tools(audit,path):
    raw=audit.bind(path)
    files,manifest=admit(raw)
    audit.retain("inputs/original-bootstrap-capsule.tar.xz",raw,0o400)
    for name,value in files.items():
        audit.retain("inputs/bootstrap-originals/"+name,value,0o400)
    return (audit.retain("inputs/stack-module-compiler",files["compiler"],0o700),
            audit.retain("inputs/bootstrap-bridge",files["bridge"],0o700))

