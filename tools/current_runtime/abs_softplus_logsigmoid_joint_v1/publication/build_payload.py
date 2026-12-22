"""Package the frozen Joint3892 scientific bytes in a self-contained atom archive."""
import argparse, base64, gzip, hashlib, io, json, lzma, os, re, stat, sys, tarfile, time
from pathlib import Path, PurePosixPath

FIELDS = ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns","st_uid","st_gid")
MANIFEST_PIN = {"bytes":73638406,"sha256":"ba701ca892dffbff2204e03bc88efcb7ebc2597d907ce86badc917d3f355526e"}
SOURCE_PINS = {"bytes":2957,"sha256":"32360ba2ee74d80f179919edf17892c3cc7db6f3676691c8e9642668825f6187"}
PRIVATE_MARKERS = re.compile(rb'"(ssh_target|launch_nonce|request_fingerprint|audit_recorded)"\s*:')
SCAN_CACHE = {}

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def encoded(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def safe(name):
    p=PurePosixPath(name)
    assert name and str(p)==name and not p.is_absolute() and "\\" not in name
    assert all(part not in (".","..") for part in p.parts)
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

def write(path, raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:
        assert stream.write(raw)==len(raw); stream.flush(); os.fsync(stream.fileno())
    assert path.read_bytes()==raw
    return pin(raw)

def scan(name, raw, depth=0):
    assert depth<=6
    if name.endswith((".json",".jsonl")):
        assert not PRIVATE_MARKERS.search(raw), ("operator SDK marker",name)
    elif name.endswith(".json.gz"):
        scan(name[:-3],gzip.decompress(raw),depth+1)
    elif name.endswith((".tar.xz",".tar.gz",".tgz",".tar")):
        key=pin(raw)["sha256"]
        if key in SCAN_CACHE:
            return
        members=set()
        with tarfile.open(fileobj=io.BytesIO(raw),mode="r:*") as archive:
            for member in archive:
                assert member.isfile() and safe(member.name)==member.name and member.name not in members
                members.add(member.name)
                if member.name.endswith((".json",".jsonl",".json.gz",".tar.xz",".tar.gz",".tgz",".tar")):
                    payload=archive.extractfile(member).read(); assert len(payload)==member.size
                    scan(member.name,payload,depth+1)
        SCAN_CACHE[key]=True

def add_member(archive,name,raw):
    entry=tarfile.TarInfo(safe(name)); entry.size=len(raw); entry.mode=0o644
    entry.uid=entry.gid=entry.mtime=0; entry.uname=entry.gname=""
    archive.addfile(entry,io.BytesIO(raw))

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--manifest",type=Path,required=True)
    parser.add_argument("--restored-root",type=Path,required=True)
    parser.add_argument("--readers-root",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--packet",type=Path,required=True)
    args=parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    started=time.monotonic()
    output=args.output.absolute(); output.mkdir(parents=True,exist_ok=False)
    packet=args.packet.absolute(); packet.mkdir(parents=True,exist_ok=False)
    atoms_root=output/"atoms"; atoms_root.mkdir()
    restored=args.restored_root.resolve(strict=True)
    assert restored.is_dir() and restored==args.restored_root.absolute()
    mraw,mphysical=read(args.manifest,MANIFEST_PIN); manifest=json.loads(mraw)
    assert manifest["schema"]=="heptatorch.abs-softplus-logsigmoid-joint.scientific-base.v1"
    assert manifest["private_sdk_included"] is False
    rows=manifest["files"]; assert len(rows)==96765 and sum(row["bytes"] for row in rows)==2237663503
    paths=set(); sources=set(); atoms={}; observations=[]
    for index,row in enumerate(rows):
        relative=safe(row["path"]); source=row["source"]
        assert Path(source).is_absolute() and relative=="originals/"+source.lstrip("/")
        assert source not in sources and relative not in paths
        sources.add(source); paths.add(relative)
        path=restored/relative
        assert path.resolve(strict=True)==path
        raw,current=read(path,row); assert stat.S_IMODE(int(current["st_mode"]))==row["mode"]
        sha=row["sha256"]
        if sha in atoms:
            assert atoms[sha]["bytes"]==len(raw) and (atoms_root/sha).read_bytes()==raw
        else:
            scan(relative,raw); write(atoms_root/sha,raw); atoms[sha]={"bytes":len(raw)}
        observations.append({"source":source,"path":relative,"bytes":len(raw),"sha256":sha,"current_path":str(path),"current_physical":current,"historical_physical":row["physical"]})
        if (index+1)%10000==0:
            print(json.dumps({"phase":"verified-scientific-files","files":index+1,"unique_atoms":len(atoms)},sort_keys=True),flush=True)
    assert len(paths)==len(sources)==len(rows)
    reader_root=args.readers_root.resolve(strict=True)
    pins_raw,pins_physical=read(reader_root/"public-source-pins.json",SOURCE_PINS)
    source_pins=json.loads(pins_raw); assert len(source_pins)==20
    reader_inputs=[]
    for relative,want in sorted(source_pins.items()):
        safe(relative); path=reader_root/relative; raw,current=read(path,want)
        write(packet/"replay"/relative,raw)
        reader_inputs.append({"path":str(path),**pin(raw),"physical":current})
    write(packet/"replay/public-source-pins.json",pins_raw)
    for item in observations:
        raw,current=read(Path(item["current_path"]),item)
        assert current==item["current_physical"], item["source"]
    for item in reader_inputs:
        raw,current=read(Path(item["path"]),item); assert current==item["physical"]
    assert read(args.manifest,MANIFEST_PIN)[1]==mphysical
    assert read(reader_root/"public-source-pins.json",SOURCE_PINS)[1]==pins_physical
    evidence={"schema":"heptatorch.abs-softplus-logsigmoid-joint.current-export-observations.v1","historical_manifest":MANIFEST_PIN,"source_restore_root":str(restored),"files":observations,"reader_inputs":reader_inputs,"all_current_bytes_and_nine_physical_fields_unchanged":True,"historical_physical_identity_separate_from_current":True,"new_native_Torch_compiler_execution":False}
    eraw=encoded(evidence); write(output/"source-observations.json",eraw)
    write(output/"manifest.json",mraw)
    archive_path=output/"scientific-atoms.tar.xz"
    with archive_path.open("xb") as stream:
        with lzma.LZMAFile(stream,"wb",filters=[{"id":lzma.FILTER_LZMA2,"preset":6,"dict_size":64<<20}]) as compressed:
            with tarfile.open(fileobj=compressed,mode="w|",format=tarfile.PAX_FORMAT) as archive:
                add_member(archive,"manifest.json",mraw)
                add_member(archive,"source-observations.json",eraw)
                for sha in sorted(atoms):
                    raw,current=read(atoms_root/sha,{"bytes":atoms[sha]["bytes"],"sha256":sha})
                    add_member(archive,"atoms/"+sha,raw)
        stream.flush(); os.fsync(stream.fileno())
    seen=set(); atom_bytes=0
    with tarfile.open(archive_path,"r:xz") as archive:
        for member in archive:
            assert member.isfile() and safe(member.name)==member.name and member.name not in seen
            seen.add(member.name); raw=archive.extractfile(member).read(); assert len(raw)==member.size
            if member.name=="manifest.json":
                assert raw==mraw
            elif member.name=="source-observations.json":
                assert raw==eraw
            else:
                assert member.name.startswith("atoms/")
                sha=member.name[6:]
                assert sha in atoms and pin(raw)=={"bytes":atoms[sha]["bytes"],"sha256":sha}
                atom_bytes+=len(raw)
    assert seen=={"manifest.json","source-observations.json"}|{"atoms/"+sha for sha in atoms}
    assert atom_bytes==sum(row["bytes"] for row in atoms.values())
    digest=hashlib.sha256(); total=0; parts=[]
    with archive_path.open("rb") as stream:
        while chunk:=stream.read(45000):
            relative="parts/%05d.xz.b64"%len(parts); raw=base64.b64encode(chunk)+b"\n"
            parts.append({"path":relative,**write(packet/relative,raw),"decoded_bytes":len(chunk),"decoded_sha256":hashlib.sha256(chunk).hexdigest()})
            digest.update(chunk); total+=len(chunk)
    transport={"schema":"heptatorch.abs-softplus-logsigmoid-joint.self-contained-transport.v1","archive":{"bytes":total,"sha256":digest.hexdigest()},"manifest":MANIFEST_PIN,"source_observations":pin(eraw),"scientific_files":len(rows),"scientific_bytes":sum(row["bytes"] for row in rows),"unique_atoms":len(atoms),"atom_bytes":atom_bytes,"parts":parts,"ancestor_archives_required":False,"historical_identity_separate_from_current":True,"all_archive_members_fully_read_back":True,"new_native_Torch_compiler_execution":False}
    write(packet/"transport.json",encoded(transport))
    for index,item in enumerate(observations):
        raw,current=read(Path(item["current_path"]),item)
        assert current==item["current_physical"], item["source"]
        if (index+1)%20000==0:
            print(json.dumps({"phase":"final-scientific-source-check","files":index+1},sort_keys=True),flush=True)
    for item in reader_inputs:
        raw,current=read(Path(item["path"]),item); assert current==item["physical"]
    assert read(args.manifest,MANIFEST_PIN)[1]==mphysical
    assert read(reader_root/"public-source-pins.json",SOURCE_PINS)[1]==pins_physical
    report={"schema":"heptatorch.abs-softplus-logsigmoid-joint.payload-assembly.v1","status":"PASS_SELF_CONTAINED_SCIENTIFIC_PAYLOAD","scientific_files":len(rows),"scientific_bytes":sum(row["bytes"] for row in rows),"unique_atoms":len(atoms),"atom_bytes":atom_bytes,"archive":transport["archive"],"manifest":MANIFEST_PIN,"source_observations":pin(eraw),"parts":len(parts),"frozen_public_reader_files":len(source_pins),"all_current_bytes_and_nine_physical_fields_unchanged":True,"historical_identity_separate_from_current":True,"all_archive_members_fully_read_back":True,"new_native_Torch_compiler_execution":False,"seconds":time.monotonic()-started}
    write(output/"report.json",encoded(report)); print(json.dumps(report,sort_keys=True))
if __name__=="__main__":
    main()
