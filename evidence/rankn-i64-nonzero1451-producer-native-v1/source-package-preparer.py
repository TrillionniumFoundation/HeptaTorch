#!/usr/bin/env python3
"""Read and restore the exact162 frozen nonzero159 qualifier files; no product execution."""
import argparse,base64,gzip,hashlib,io,json,os,stat,sys,tarfile,zlib
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
Q=B/"HeptaTorch/tools/current_runtime/rankn_i64_nonzero_qualification_v1"
P=B/"nonzero159-complete162-source-handoff-v1"
CONTRACT="132f3ba491b868b7d1f5730dc299bd007127992eca98d52c15bd367ddc9e5929"
PREFIX="tools/current_runtime/rankn_i64_nonzero_qualification_v1/"
WATCH={}
def need(ok,message):
    if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def git(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def encoded(obj):return (json.dumps(obj,sort_keys=True,indent=2,ensure_ascii=True,allow_nan=False)+"\n").encode()
def ident(s):return (s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
def read(path,pin=None,size=None,mode=None):
    p=Path(path);s=p.lstat()
    need(p.is_absolute()and p.resolve(strict=True)==p and stat.S_ISREG(s.st_mode)and s.st_nlink==1,"ordinary complete input")
    raw=p.read_bytes();after=p.lstat()
    need(ident(s)==ident(after)and len(raw)==s.st_size,"stable complete input")
    need(pin is None or sha(raw)==pin,"full SHA "+str(p))
    need(size is None or len(raw)==size,"full size "+str(p))
    actual_mode=stat.S_IMODE(s.st_mode)
    need(mode is None or actual_mode==mode,"source mode "+str(p))
    row=dict(bytes=len(raw),sha256=sha(raw),mode=actual_mode,physical_identity=list(ident(after)))
    need(str(p)not in WATCH or WATCH[str(p)]==row,"input changed across reads")
    WATCH[str(p)]=row
    return raw,actual_mode
def census():
    names=[]
    for p in Q.rglob("*"):
        s=p.lstat();need(not stat.S_ISLNK(s.st_mode),"no source symlink")
        if stat.S_ISREG(s.st_mode):names.append(p.relative_to(Q).as_posix())
        else:need(stat.S_ISDIR(s.st_mode),"no special source entry")
    return sorted(names)
def write(path,raw,mode=0o644):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb")as f:
        f.write(raw);f.flush();os.fsync(f.fileno())
    os.chmod(path,mode)
    need(path.read_bytes()==raw and stat.S_IMODE(path.stat().st_mode)==mode,"complete written bytes/mode")
def transport(role,raw):
    folder=P/"transport"/role;folder.mkdir(parents=True,exist_ok=False)
    packed=zlib.compress(raw,9)
    need(zlib.decompress(packed)==raw,"full compression roundtrip")
    chunks=[]
    for i,start in enumerate(range(0,len(packed),45000)):
        part=packed[start:start+45000];text=base64.b64encode(part);name="part-%04d.b64"%i
        write(folder/name,text)
        chunks.append(dict(name=name,path=str(folder/name),bytes=len(part),sha256=sha(part),base64_bytes=len(text),base64_sha256=sha(text)))
    index=dict(schema="heptatorch.complete-utf8-zlib-transport.v1",source_bytes=len(raw),source_sha256=sha(raw),source_git_blob_sha1=git(raw),
               compressed_bytes=len(packed),compressed_sha256=sha(packed),codec="zlib9",chunk_directory=str(folder),chunks=chunks)
    data=encoded(index);write(folder/"index.json",data)
    return dict(path=str(folder/"index.json"),bytes=len(data),sha256=sha(data),chunks=len(chunks),source_bytes=len(raw),source_sha256=sha(raw),compressed_bytes=len(packed))
def main(a):
    own,_=read(Path(__file__),a.expected_controller_sha256)
    inverse_raw,_=read(Path(__file__).with_name("prepare-runtime-nonzero159-complete162-source-handoff-v1-derivation.json"),a.expected_derivation_sha256)
    inverse=json.loads(inverse_raw)
    original,_=read(B/"continuation-inputs/prepare-scope-count158-complete148-source-handoff-v1.py","bd033f4dc56c8307d8f7f6285f891aeaee1f147cdb4e1a17efa76cd9754cd13c",8524)
    need(sha(own)==inverse["derived_sha256"]and sha(original)==inverse["original_sha256"],"whole packager source identities")
    restored=own.decode()
    for edit in reversed(inverse["edits"]):
        need(restored.count(edit["after"])==edit["count"],"whole packager inverse occurrence")
        restored=restored.replace(edit["after"],edit["before"])
    need(restored.encode()==original,"whole original count158 packager restored")
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"fixed isolated source-only interpreter")
    need(not P.exists(),"new output only")
    contract_raw,contract_mode=read(Q/"source-contract.json",CONTRACT,54318)
    contract=json.loads(contract_raw);pins=contract["local_inputs"]
    need(len(pins)==161 and census()==sorted(list(pins)+["source-contract.json"]),"complete162 source census")
    need(set(contract["local_modes"])==set(pins),"complete separate physical mode census")
    originals={}
    for name,row in sorted(pins.items()):
        need(name and not name.startswith("/")and ".."not in Path(name).parts,"bounded source path")
        originals[name]=read(Q/name,row["sha256"],row["bytes"],contract["local_modes"][name])
    originals["source-contract.json"]=(contract_raw,contract_mode)
    need(sum(len(raw)for raw,_ in originals.values())==11184624,"fixed whole source byte total")
    files=[]
    for name,(raw,mode)in sorted(originals.items()):
        text=raw.decode("utf-8");need(text.encode("utf-8")==raw,"complete source UTF8")
        files.append(dict(path=PREFIX+name,source_path=str(Q/name),source_relative_path=name,mode="100644",source_mode=mode,
                          bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),text=text))
    bundle=dict(schema="heptatorch.nonzero159.complete162-qualifier-source-handoff.v1",source_root=str(Q),source_contract_sha256=CONTRACT,
                source_files=162,source_bytes=11184624,original_preparation_job="1a26c1e3b7d-10ced-fd36",
                files=files,source_controls_not_executed_by_packager=True,product_native_executed=False,Torch_executed=False,
                original_external_product_reference_and_cold_inputs_not_expanded=True,numerical_qualification_transferred=False)
    raw_bundle=encoded(bundle)
    need(len(raw_bundle)<16<<20,"original bounded inline source bundle below16MiB")
    mem=io.BytesIO()
    with tarfile.open(fileobj=mem,mode="w",format=tarfile.USTAR_FORMAT)as tf:
        for name,(raw,mode)in sorted(originals.items()):
            info=tarfile.TarInfo(name);info.size=len(raw);info.mode=mode;info.mtime=0;info.uid=info.gid=0
            info.uname=info.gname="";tf.addfile(info,io.BytesIO(raw))
    archive=gzip.compress(mem.getvalue(),compresslevel=9,mtime=0)
    P.mkdir(parents=True,exist_ok=False)
    write(P/"complete-source-bundle.json",raw_bundle)
    write(P/"complete162-original-source-modes.tar.gz",archive)
    manifest={**{k:v for k,v in bundle.items()if k!="files"},"files":[{k:v for k,v in f.items()if k!="text"}for f in files]}
    manifest_raw=encoded(manifest);write(P/"manifest.json",manifest_raw)
    entries=[dict(path=f["path"],mode="100644",type="blob",content=f["text"])for f in files]
    tree_raw=encoded(entries);need(len(tree_raw)<16<<20,"bounded inline tree below16MiB");write(P/"tree-entries.json",tree_raw)
    for f in files:write(P/"payload"/f["path"],f["text"].encode())
    restored=P/"restored-sources";restored.mkdir()
    with tarfile.open(fileobj=io.BytesIO(gzip.decompress(archive)),mode="r:")as tf:
        members=tf.getmembers()
        need([m.name for m in members]==sorted(originals)and len(members)==162,"archive exact unique population")
        for m in members:
            expected,mode=originals[m.name]
            need(m.isfile()and m.mode==mode and m.uid==m.gid==m.mtime==0 and not m.pax_headers,"archive exact regular member")
            raw=tf.extractfile(m).read();need(raw==expected,"archive member full original bytes")
            write(restored/m.name,raw,mode)
    need(sorted(p.relative_to(restored).as_posix()for p in restored.rglob("*")if p.is_file())==sorted(originals),"restored full census")
    for name,(raw,mode)in originals.items():
        p=restored/name;need(p.read_bytes()==raw and stat.S_IMODE(p.stat().st_mode)==mode,"every restored original byte and mode")
    need(json.loads(raw_bundle)["files"]==files,"full JSON roundtrip")
    for path,row in list(WATCH.items()):read(path,row["sha256"],row["bytes"],row["mode"])
    need(census()==sorted(originals),"source census unchanged")
    inventory=encoded(dict(schema="heptatorch.complete-source-read-custody.v1",files=WATCH));write(P/"source-inputs.json",inventory)
    transports={role:transport(role,raw)for role,raw in(("bundle",raw_bundle),("tree",tree_raw),("manifest",manifest_raw))}
    generated=("arena-framework-derivation.json","descriptor-highwater-census.json",
               "nonzero-source-scope-analysis.json","nonzero-successor-derivation.json")
    generated_transports={name:transport("generated-%04d"%i,originals[name][0])for i,name in enumerate(generated)}
    write(P/"generated-json-transports.json",encoded(generated_transports))
    write(P/"transport-report.json",encoded(transports))
    report=dict(schema="heptatorch.nonzero159.complete162-source-handoff-report.v1",status="PASS_COMPLETE162_BYTES_MODES_RESTORED_SOURCE_ONLY",
                package_root=str(P),files=162,source_bytes=11184624,source_contract_sha256=CONTRACT,
                bundle=dict(bytes=len(raw_bundle),sha256=sha(raw_bundle),git_blob_sha1=git(raw_bundle)),
                manifest=dict(bytes=len(manifest_raw),sha256=sha(manifest_raw)),
                tree=dict(bytes=len(tree_raw),sha256=sha(tree_raw)),
                archive=dict(bytes=len(archive),sha256=sha(archive),git_blob_sha1=git(archive)),
                restored_files=162,restored_bytes=11184624,all_original_bytes_and_modes_unchanged=True,
                transports=transports,generated_json_transports=generated_transports,source_controls_executed=False,native_executed=False,Torch_executed=False)
    write(P/"report.json",encoded(report));print(encoded(report).decode(),end="",flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--expected-controller-sha256",required=True)
    p.add_argument("--expected-derivation-sha256",required=True);main(p.parse_args())
