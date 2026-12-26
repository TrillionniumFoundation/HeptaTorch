#!/usr/bin/env python3
"""Restore a fixed storage-dtype increment over the published SOURCE12 assembly."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import subprocess
import sys
import types
import zlib

ROOT=Path(__file__).resolve().parent

def require(ok,message):
    if not ok:
        raise ValueError(message)

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def git_blob(raw):
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()

def encoded(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def unique(pairs):
    result={}
    for key,value in pairs:
        require(key not in result,"duplicate JSON key: "+key)
        result[key]=value
    return result

def decode(raw):
    return json.loads(raw,object_pairs_hook=unique)

def relative(root,rel):
    p=PurePosixPath(rel)
    require(isinstance(rel,str) and rel and str(p)==rel and not p.is_absolute()
            and ".." not in p.parts and "\\" not in rel,"invalid relative member")
    path=root
    for part in p.parts:
        path=path/part
        require(not path.is_symlink(),"symlinked member: "+str(path))
    return path

def read(path,expected=None):
    path=Path(path)
    require(not any(p.is_symlink() for p in (path,*path.parents)),"symlinked input")
    with path.open("rb") as stream:
        before=os.fstat(stream.fileno())
        require(stat.S_ISREG(before.st_mode),"regular file required")
        raw=stream.read()
        after=os.fstat(stream.fileno())
    fields=("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")
    require(all(getattr(before,k)==getattr(after,k) for k in fields),"input changed during read")
    if expected is not None:
        require(pin(raw)=={k:expected[k] for k in ("bytes","sha256")},"input identity: "+str(path))
        if "git_blob_sha1" in expected:
            require(git_blob(raw)==expected["git_blob_sha1"],"Git identity: "+str(path))
    return raw

def members(root):
    result=set()
    for parent,dirs,files in os.walk(root,followlinks=False):
        for name in dirs+files:
            p=Path(parent)/name
            require(not p.is_symlink(),"symlink in member tree")
        for name in files:
            result.add((Path(parent)/name).relative_to(root).as_posix())
    return result

def write(root,rel,raw):
    path=relative(root,rel)
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    require(read(path)==raw,"output readback")
    return pin(raw)

def package():
    lock_raw=read(ROOT/"LOCK.json")
    lock=decode(lock_raw)
    mf_raw=read(ROOT/"PACKAGE_MANIFEST.json",lock["manifest"])
    mf=decode(mf_raw)
    require(set(mf)=={"schema","files"},"manifest schema")
    require(members(ROOT)==set(mf["files"])|{"PACKAGE_MANIFEST.json","LOCK.json"},
            "complete physical package membership")
    files={}
    for rel,p in mf["files"].items():
        files[rel]=read(relative(ROOT,rel),p)
    require(pin(files["apply.py"])==lock["entry"] and read(Path(__file__).resolve())==files["apply.py"],
            "running entry mismatch")
    require(pin(files["delta.py"])==lock["delta"],"delta module mismatch")
    require(pin(files["ARTIFACTS.json"])==lock["artifacts"],"logical artifact index mismatch")
    artifacts=decode(files["ARTIFACTS.json"])
    require(artifacts["schema"]=="heptatorch.storage-dtypes.logical-payload.v1","logical schema")
    def logical(name):
        row=artifacts["files"][name]
        parts=[]
        for part in row["parts"]:
            b=files[part["path"]]
            require(pin(b)==pin_record(part),"encoded part identity")
            parts.append(b)
        packed=b"".join(parts)
        require(pin(packed)==row["base64_identity"],"base64 stream identity")
        data=base64.b64decode(packed,validate=True)
        require(pin(data)==row["zlib_identity"],"zlib stream identity")
        dec=zlib.decompressobj()
        raw=dec.decompress(data,row["bytes"]+1)
        require(len(raw)==row["bytes"] and dec.eof and not dec.unused_data
                and not dec.unconsumed_tail,"incomplete or oversized logical payload")
        require(pin(raw)==pin_record(row),"logical content identity: "+name)
        return raw
    return lock,files,artifacts,logical,lock_raw,mf_raw

def pin_record(row):
    return {k:row[k] for k in ("bytes","sha256")}

def module(raw,name,path):
    result=types.ModuleType(name)
    result.__file__=str(path)
    exec(compile(raw,str(path),"exec"),result.__dict__)
    return result

def tree_read(root,expected):
    require(members(root)==set(expected),"complete source/client membership: "+str(root))
    return {r:read(relative(root,r),p) for r,p in expected.items()}

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-assembly",required=True,type=Path)
    parser.add_argument("--output",required=True,type=Path)
    parser.add_argument("--compiler",type=Path)
    parser.add_argument("--linker",type=Path)
    args=parser.parse_args(argv)
    require(not sys.flags.optimize,"assertions must remain enabled")
    require(bool(args.compiler)==bool(args.linker),"compiler and linker must be supplied together")
    lock,files,artifacts,logical,lock_raw,mf_raw=package()
    D=module(files["delta.py"],"storage_dtypes_exact_delta",ROOT/"delta.py")
    spec=decode(files["APPLICATION.json"])
    base=args.base_assembly.resolve(strict=True)
    out=args.output.resolve()
    require(not out.exists() and not out.is_symlink(),"output must be new")
    base_source=tree_read(base/"source82",spec["base"]["source82"])
    base_client=tree_read(base/"client14",spec["base"]["client14"])
    recorded=decode(read(base/"ASSEMBLED_FILES.json"))
    require(D.identities(recorded["source82"])==spec["base"]["source82"]
            and D.identities(recorded["client14"])==spec["base"]["client14"],
            "base assembly record differs from fixed SOURCE12 endpoint")
    canonical={r:logical(name) for r,name in spec["base_canonical_payload"].items()}
    require(D.pins(canonical)==spec["base"]["canonical_client14"],"fixed canonical14 base")
    M=D.builder(base_source[D.BUILDER],base/"source82"/D.BUILDER)
    out.mkdir(parents=True,exist_ok=False)
    restored={}
    for name in sorted(artifacts["files"]):
        restored[name]=write(out,"records/"+name,logical(name))
    source=dict(base_source)
    clients={"matching":dict(base_client),"canonical":canonical}
    stages=[]
    source_deltas=[]
    client_deltas=[]
    original_replays=[]
    for index,row in enumerate(spec["stages"]):
        sd=decode(logical(row["source_delta"]))
        cd=decode(logical(row["client_delta"]))
        after=D.apply_source(source,sd)
        proof=D.verify_source_delta(M,source,after,sd)
        newer=D.apply_clients(clients,cd)
        if index==0:
            O=module(files["replay_originals.py"],"original_source_transform_replay",ROOT/"replay_originals.py")
            op=O.replay(logical,M,source,clients,after,newer)
            require(encoded(op)==logical("verification/ORIGINAL_SOURCE_TRANSFORMS_REPLAY.json"),"original T/V replay bytes")
            original_replays.append(op)
        require(D.apply_source(after,sd,reverse=True)==source,"stage source inverse")
        require(D.apply_clients(newer,cd,reverse=True)==clients,"stage two-client inverse")
        proof["label"]=row["label"]
        proof["source_delta"]=pin(logical(row["source_delta"]))
        proof["client_delta"]=pin(logical(row["client_delta"]))
        proof["client_changes"]={k:sorted(cd["clients"][k]["files"]) for k in newer}
        stages.append(proof)
        source_deltas.append(sd)
        client_deltas.append(cd)
        source,clients=after,newer
    require(D.pins(source)==spec["final"]["source82"],"complete final82 mismatch")
    require(D.pins(clients["matching"])==spec["final"]["client14"]
            and D.pins(clients["canonical"])==spec["final"]["canonical_client14"],
            "complete final two14 mismatch")
    reverse_source=source
    reverse_clients=clients
    for sd,cd in zip(reversed(source_deltas),reversed(client_deltas)):
        reverse_source=D.apply_source(reverse_source,sd,reverse=True)
        reverse_clients=D.apply_clients(reverse_clients,cd,reverse=True)
    require(reverse_source==base_source and reverse_clients==
            {"matching":base_client,"canonical":canonical},"complete ordered inverse to both original bases")
    end_delta=decode(logical(spec["end_to_end_source_delta"]))
    end_clients=decode(logical(spec["end_to_end_client_delta"]))
    require(D.apply_source(base_source,end_delta)==source
            and D.apply_source(source,end_delta,reverse=True)==base_source,"direct source82 inverse")
    direct=D.verify_source_delta(M,base_source,source,end_delta)
    require(D.apply_clients({"matching":base_client,"canonical":canonical},end_clients)==clients
            and D.apply_clients(clients,end_clients,reverse=True)=={"matching":base_client,"canonical":canonical},
            "direct full client28 inverse")
    all_files={"source82":{},"client14":{},"canonical_client14":{}}
    for r,b in sorted(source.items()):
        all_files["source82"][r]=write(out,"source82/"+r,b)
    for role,folder,index in (("matching","client14","client14"),
                              ("canonical","canonical-client14","canonical_client14")):
        for r,b in sorted(clients[role].items()):
            all_files[index][r]=write(out,folder+"/"+r,b)
    write(out,"ASSEMBLED_FILES.json",encoded(all_files))
    write(out,"COMPLETE_STATIC_DELTA_VERIFICATION.json",encoded({"stages":stages,"direct":direct}))
    cold=None
    if args.compiler:
        expected=spec["expected_native"]
        require(expected is not None,"no accepted native endpoint for optional cold")
        compiler=args.compiler.resolve(strict=True)
        linker=args.linker.resolve(strict=True)
        read(compiler,{"bytes":729088,"sha256":M.COMPILER})
        read(linker,{"bytes":450560,"sha256":M.LINKER})
        command=[sys.executable,"-I","-S","-B",str(out/"source82"/D.BUILDER),
                 "--manifest",str(out/"source82"/D.MANIFEST),
                 "--source-root",str(out/"source82/tools/current_runtime/source"),
                 "--compiler",str(compiler),"--linker",str(linker),
                 "--output",str(out/"cold")]
        process=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                               cwd=out,env={"PATH":""},timeout=600)
        write(out,"cold.stdout",process.stdout)
        write(out,"cold.stderr",process.stderr)
        require(process.returncode==0 and not process.stderr,"original cold builder failed")
        cold=decode(read(out/"cold"/"build.json"))
        require(cold["status"]=="PASS_NATIVE_BUILD_ONLY" and cold["limits"]==D.LIMITS
                and len(cold["units"])==64 and len(cold["processes"])==65,
                "original complete64+1 cold contract")
        require(all(p["exit_code"]==0 and p["stderr_bytes"]==0 and p["stdout_EOF"]
                    and p["stderr_EOF"] for p in cold["processes"]),"original cold child results")
        require(cold["native_sha256"]==expected["sha256"] and
                cold["native_bytes"]==expected["bytes"],"cold image differs from recorded endpoint")
        read(out/"cold"/"heptatorch",expected)
    require(tree_read(base/"source82",spec["base"]["source82"])==base_source
            and tree_read(base/"client14",spec["base"]["client14"])==base_client,
            "base inputs changed during reconstruction")
    require(tree_read(out/"source82",spec["final"]["source82"])==source
            and tree_read(out/"client14",spec["final"]["client14"])==clients["matching"]
            and tree_read(out/"canonical-client14",spec["final"]["canonical_client14"])==clients["canonical"],
            "final output readback mismatch")
    for rel,raw in files.items():
        require(read(relative(ROOT,rel))==raw,"package changed during reconstruction")
    require(read(ROOT/"LOCK.json")==lock_raw and read(ROOT/"PACKAGE_MANIFEST.json")==mf_raw,
            "package controls changed")
    report={"schema":"heptatorch.current96.storage-dtypes.assembly-result.v1",
            "status":"PASS_CURRENT96_STORAGE_DTYPE_ASSEMBLY","endpoint":spec["endpoint"],
            "source_files":82,"matching_client_files":14,"canonical_client_files":14,
            "unit_count":64,"counts":direct["counts"],"original14_limits":D.LIMITS,
            "typed64_owners_ABI_DAG_checked":True,"all110_expected_bytes_equal":True,
            "whole_source_and_both_client_trees_forward_inverse":True,
            "changed_functions":direct["changed_functions"],"changed_owners":direct["changed_owners"],
            "source_changes":end_delta["changed_files"],
            "client_changes":{k:sorted(v["files"]) for k,v in end_clients["clients"].items()},
            "physical_package_files":len(files)+2,"logical_records":len(restored),
            "original_T_and_small_sum_V_reexecuted":True,
            "original_fill_V_preserved_not_reexecuted":True,
            "all_original_logical_bytes_restored":True,
            "base_SOURCE12":spec["base_SOURCE12"],"new_SOURCE_admission":None,
            "recorded_native":spec["expected_native"],"recorded_behavior":spec["recorded_behavior"],
            "cold_executed":cold is not None,"compiler_executed":cold is not None,
            "linker_executed":cold is not None,"native_executed":False,"torch_executed":False,
            "full_PyTorch_qualification":False,"all_inputs_and_outputs_unchanged":True,
            "cold_status":None if cold is None else cold["status"]}
    write(out,"REPORT.json",encoded(report))
    print(json.dumps({"status":report["status"],"endpoint":spec["endpoint"],
                      "source_files":82,"client_files":28,"functions":direct["counts"]["functions"],
                      "all110_expected_bytes_equal":True,"cold_executed":cold is not None,
                      "new_SOURCE_admission":None},sort_keys=True))
    return 0

if __name__=="__main__":
    try:
        raise SystemExit(main())
    except Exception:
        import traceback
        traceback.print_exc()
        raise SystemExit(1)
