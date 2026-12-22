"""Restore and verify every frozen Joint3892 file without native, Torch or compiler execution."""
import argparse, base64, hashlib, json, lzma, os, re, stat, sys, tarfile, time
from pathlib import Path, PurePosixPath

FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns","st_uid","st_gid")
MANIFEST_PIN={"bytes":73638406,"sha256":"ba701ca892dffbff2204e03bc88efcb7ebc2597d907ce86badc917d3f355526e"}

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def encoded(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def safe(name):
    path=PurePosixPath(name)
    assert name and str(path)==name and not path.is_absolute() and "\\" not in name
    assert all(part not in (".","..") for part in path.parts)
    return name

def physical(path):
    s=path.lstat()
    assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not path.is_symlink()
    return {key:str(getattr(s,key)) for key in FIELDS}

def read(path, expected=None):
    before=physical(path); raw=path.read_bytes()
    assert physical(path)==before and len(raw)==int(before["st_size"])
    if expected is not None:
        assert pin(raw)=={key:expected[key] for key in ("bytes","sha256")}, str(path)
    return raw,before

def write(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:
        assert stream.write(raw)==len(raw); stream.flush(); os.fsync(stream.fileno())
    assert path.read_bytes()==raw
    return pin(raw)

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--packet",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    started=time.monotonic(); packet=args.packet.resolve(strict=True)
    output=args.output.absolute(); output.mkdir(parents=True,exist_ok=False)
    traw,tphysical=read(packet/"transport.json"); transport=json.loads(traw)
    assert transport["schema"]=="heptatorch.abs-softplus-logsigmoid-joint.self-contained-transport.v1"
    assert transport["manifest"]==MANIFEST_PIN
    assert transport["scientific_files"]==96765 and transport["scientific_bytes"]==2237663503
    assert transport["ancestor_archives_required"] is False
    archive_path=output/"scientific-atoms.tar.xz"; parts=[]; seen=set(); total=0; digest=hashlib.sha256()
    with archive_path.open("xb") as stream:
        for row in transport["parts"]:
            relative=safe(row["path"]); assert relative not in seen; seen.add(relative)
            raw,current=read(packet/relative,row)
            assert raw.endswith(b"\n") and b"\n" not in raw[:-1]
            decoded=base64.b64decode(raw[:-1],validate=True)
            assert pin(decoded)=={"bytes":row["decoded_bytes"],"sha256":row["decoded_sha256"]}
            assert stream.write(decoded)==len(decoded); total+=len(decoded); digest.update(decoded)
            parts.append({"path":str(packet/relative),**pin(raw),"physical":current})
        stream.flush(); os.fsync(stream.fileno())
    assert {"bytes":total,"sha256":digest.hexdigest()}==transport["archive"]
    decoder=lzma.LZMADecompressor(); decoded_total=0
    max_decoded=MANIFEST_PIN["bytes"]+transport["source_observations"]["bytes"]+transport["atom_bytes"]+2048*(transport["unique_atoms"]+2)+1048576
    with archive_path.open("rb") as stream:
        while chunk:=stream.read(65536):
            assert not decoder.eof
            decoded_total+=len(decoder.decompress(chunk,max_length=1048576))
            while not decoder.needs_input and not decoder.eof:
                decoded_total+=len(decoder.decompress(b"",max_length=1048576))
            assert not decoder.unused_data and decoded_total<=max_decoded
    assert decoder.eof and not decoder.unused_data
    atoms_root=output/"atoms"; atoms_root.mkdir()
    members=set(); manifest=None; observations=None; expected_atoms={}
    with tarfile.open(archive_path,"r:xz") as archive:
        for member in archive:
            name=safe(member.name); assert member.isfile() and name not in members; members.add(name)
            source=archive.extractfile(member); assert source is not None
            if name=="manifest.json":
                assert manifest is None and len(members)==1
                raw=source.read(); assert len(raw)==member.size and pin(raw)==MANIFEST_PIN
                write(output/name,raw); manifest=json.loads(raw)
                assert manifest["schema"]=="heptatorch.abs-softplus-logsigmoid-joint.scientific-base.v1"
                assert manifest["private_sdk_included"] is False
                rows=manifest["files"]; assert len(rows)==96765 and sum(row["bytes"] for row in rows)==2237663503
                paths=set(); originals=set()
                for row in rows:
                    relative=safe(row["path"]); original=row["source"]
                    assert Path(original).is_absolute() and relative=="originals/"+original.lstrip("/")
                    assert original not in originals and relative not in paths
                    originals.add(original); paths.add(relative)
                    assert type(row["bytes"]) is int and row["bytes"]>=0
                    assert re.fullmatch("[0-9a-f]{64}",row["sha256"]) and type(row["mode"]) is int and 0<=row["mode"]<=0o777
                    if row["sha256"] in expected_atoms:
                        assert expected_atoms[row["sha256"]]==row["bytes"]
                    expected_atoms[row["sha256"]]=row["bytes"]
                assert len(expected_atoms)==transport["unique_atoms"] and sum(expected_atoms.values())==transport["atom_bytes"]
            elif name=="source-observations.json":
                assert manifest is not None and observations is None and len(members)==2
                raw=source.read(); assert len(raw)==member.size and pin(raw)==transport["source_observations"]
                write(output/name,raw); observations=json.loads(raw)
                assert observations["schema"]=="heptatorch.abs-softplus-logsigmoid-joint.current-export-observations.v1"
                assert observations["historical_manifest"]==MANIFEST_PIN
                assert observations["historical_physical_identity_separate_from_current"] is True
                assert len(observations["files"])==len(manifest["files"])
                for row,observed in zip(manifest["files"],observations["files"],strict=True):
                    assert all(observed[key]==row[key] for key in ("source","path","bytes","sha256"))
                    assert observed["historical_physical"]==row["physical"]
                    assert observed["current_path"]==str(Path(observations["source_restore_root"])/row["path"])
                    current=observed["current_physical"]; assert set(current)==set(FIELDS)
                    assert stat.S_ISREG(int(current["st_mode"])) and int(current["st_nlink"])==1
                    assert stat.S_IMODE(int(current["st_mode"]))==row["mode"] and int(current["st_size"])==row["bytes"]
            else:
                assert manifest is not None and observations is not None
                assert name.startswith("atoms/") and re.fullmatch("[0-9a-f]{64}",name[6:])
                sha=name[6:]; assert sha in expected_atoms and member.size==expected_atoms[sha]
                raw=source.read(); assert pin(raw)=={"bytes":expected_atoms[sha],"sha256":sha}
                write(atoms_root/sha,raw)
    assert manifest is not None and observations is not None
    assert members=={"manifest.json","source-observations.json"}|{"atoms/"+sha for sha in expected_atoms}
    assert {path.name for path in atoms_root.iterdir()}==set(expected_atoms)
    restored=output/"restored"; restored.mkdir(); current_identities=[]
    for index,row in enumerate(manifest["files"]):
        raw,_=read(atoms_root/row["sha256"],row); path=restored/safe(row["path"])
        write(path,raw); os.chmod(path,row["mode"])
        observed,current=read(path,row); assert observed==raw and stat.S_IMODE(int(current["st_mode"]))==row["mode"]
        current_identities.append({"source":row["source"],"path":row["path"],"bytes":row["bytes"],"sha256":row["sha256"],"physical":current})
        if (index+1)%10000==0:
            print(json.dumps({"phase":"restored-scientific-files","files":index+1},sort_keys=True),flush=True)
    for row in current_identities:
        raw,current=read(restored/row["path"],row); assert current==row["physical"]
    identity={"schema":"heptatorch.abs-softplus-logsigmoid-joint.product-restore-identity.v1","restore_root":str(restored),"files":manifest["files"],"historical_identity_distinct_from_current":True}
    identity_pin=write(output/"product-identity-manifest.json",encoded(identity))
    current_pin=write(output/"restoration-current-identities.json",encoded({"files":current_identities,"all_current_bytes_and_nine_physical_fields_unchanged":True}))
    for row in parts:
        raw,current=read(Path(row["path"]),row); assert current==row["physical"]
    assert read(packet/"transport.json")[1]==tphysical and read(packet/"transport.json")[0]==traw
    report={"schema":"heptatorch.abs-softplus-logsigmoid-joint.restore-result.v1","status":"PASS_SELF_CONTAINED_COMPLETE_SCIENTIFIC_RESTORE","files":len(manifest["files"]),"bytes":sum(row["bytes"] for row in manifest["files"]),"unique_atoms":len(expected_atoms),"atom_bytes":sum(expected_atoms.values()),"manifest":MANIFEST_PIN,"product_identity_manifest":identity_pin,"current_identities":current_pin,"all_file_bytes_and_modes_verified":True,"all_current_nine_physical_fields_unchanged":True,"historical_identity_separate_from_current":True,"new_native_Torch_compiler_execution":False,"ancestor_archives_required":False,"seconds":time.monotonic()-started}
    write(output/"report.json",encoded(report)); print(json.dumps(report,sort_keys=True))
if __name__=="__main__":
    main()
