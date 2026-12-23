#!/usr/bin/env python3
"""Package the fixed V31 v3 Mul ABI runs, source and cold products without changing inputs."""
import argparse,gzip,hashlib,io,json,os,stat,tarfile
from pathlib import Path,PurePosixPath
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b,mode=0o600):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
    p.chmod(mode);need(p.read_bytes()==b,"full output bytes")
def stable(p):
    need(p.is_absolute()and p.resolve(strict=True)==p,"physical absolute input")
    a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single regular input")
    b=p.read_bytes();z=p.lstat();nine=[getattr(z,k)for k in FIELDS]
    need(nine==[getattr(a,k)for k in FIELDS],"stable read")
    return b,{**pin(b),"mode":stat.S_IMODE(z.st_mode),"physical9":nine}
def main():
    ap=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    ap.add_argument("--repository",required=True,type=Path);ap.add_argument("--output",required=True,type=Path);a=ap.parse_args()
    R=a.repository.resolve(strict=True);D=a.output.absolute();need(not D.exists(),"fresh publication")
    D.mkdir(parents=True);S=D/"HeptaTorch";S.mkdir()
    P=R/"tools/current_runtime/public_grad_fn_r43_v1/mul5"
    r1=R/"build/public-gradfn-mul5-abi-controls-v31-v3-r1"
    r2=R/"build/public-gradfn-mul5-abi-controls-v31-v3-r2"
    refs=[
      (r1/"report.json",{"bytes":15203,"sha256":"6873377f46c0c0a48006c3b7d1120bbca8b54edfd7a009a1bfcf73df960d8d65"}),
      (r2/"report.json",{"bytes":6800,"sha256":"33b8fce208482ba673168fe247e9880a3658e588720bc2b4c831d6e808b4e2eb"}),
      (R/"build/native-v31-mixed-grad-query-v3/heptatorch",{"bytes":15089664,"sha256":"f851e01d1508bf37bb8e8de5ee52bc491103c9e39a85a6b14f75af9e1d088c61"}),
      (R/"build/native-v31-mixed-grad-query-v3/runtime.hepta",{"bytes":13168672,"sha256":"f232c0f82d900eb6ef0ecdb0c21f5d9ca2303950cd03313bdb4b63272cc396cf"}),
      (R/"build/native-v31-mixed-grad-query-v3/manifest.json",{"bytes":8174,"sha256":"00c514742f7616799b4d21ee4558eacfe82288437618a4f454858ae4e18f6524"}),
      (R/"build/v31-mixed-query-source-static-v3/report.json",{"bytes":21568,"sha256":"3a6ac823492c2d612661347e66008c88ca340f87ff454c56c4c2c12bef561ed7"}),
      (R/"build/v31-mixed-grad-query-v3-cold-products.json",{"bytes":76623,"sha256":"9e8b74649b53ab057935f7fd14b920c989a71be33a474ef7926d2733c48b9d50"}),
    ]
    for path,expected in refs:need(pin(stable(path)[0])==expected,"fixed qualified record "+str(path))
    reports=[json.loads(p.read_bytes())for p in(r1/"report.json",r2/"report.json")]
    need((reports[0]["cases"],reports[0]["passed"],reports[0]["failed"])==(16,12,4),"original failure retained")
    need((reports[1]["cases"],reports[1]["passed"],reports[1]["failed"])==(16,16,0),"separate complete ABI population")
    need(reports[1]["local_decoder_mutations"]==152 and reports[1]["frames_replayed"]==880,"separate decoder and wire counts")
    accepted={}
    for run in(r1,r2):
        before=json.loads((run/"inputs-before.json").read_bytes());after=json.loads((run/"inputs-after.json").read_bytes())
        need(before==after,"actual run's complete input equality")
        for path,expected in after.items():
            b,q=stable(Path(path));need(all(q[k]==expected[k]for k in("bytes","sha256","physical9")),"original accepted input still unchanged")
            need(path not in accepted or accepted[path]==q,"shared accepted input identity")
            accepted[path]=q
        for case in json.loads((run/"plan.json").read_bytes()):
            C=run/"cases"/case["id"];row=json.loads((C/"result.json").read_bytes())
            need(row["lifetime"]["status"]=="PASS"and row["wire_replay"]is True,"complete original lifetime and replay")
            for file in("requests.frames.bin","responses.frames.bin"):
                need((C/"native"/file).read_bytes()==(C/"replay"/file).read_bytes(),"entire original and replay streams equal")
    roots={
      "runs/original-abi16":r1,"runs/scoped-abi16":r2,
      "new-client":R/"build/public-gradfn-mul5-client-r43-v1","old-client":R/"build/public-gradfn-client-r43-v1",
      "native":R/"build/native-v31-mixed-grad-query-v3","basis":R/"build/source-v30-pair-semantics-v1",
      "source":R/"build/source-v31-mixed-grad-query-v3",
      "repository/tools/current_runtime/public_grad_fn_r43_v1/mul5":P,
      "repository/tools/current_runtime/rankn_mul_mixed_grad_r43_v3":R/"tools/current_runtime/rankn_mul_mixed_grad_r43_v3",
      "proofs/source-static":R/"build/v31-mixed-query-source-static-v3",
      "proofs/source-publication":R/"build/v31-query-v3-release-source-evidence-r2",
      "proofs/client-source-application":R/"build/public-gradfn-mul5-source-application-v1",
    }
    singles={
      "repository/tools/current_runtime/rankn_f64_regression_r41_v1/run.py":R/"tools/current_runtime/rankn_f64_regression_r41_v1/run.py",
      "proofs/cold-products.json":R/"build/v31-mixed-grad-query-v3-cold-products.json",
      "proofs/cold-audit.py":R/"build/v31-mixed-grad-query-v3-cold-audit.py",
      "toolchain/stack-module-compiler":R/"build/pinned-tools/stack-module-compiler",
      "toolchain/stack-linker-session":R/"build/pinned-tools/stack-linker-session",
    }
    pins={"toolchain/stack-module-compiler":"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",
          "toolchain/stack-linker-session":"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"}
    roots.update({
      "other-runs/mixed16":R/"build/mixed-grad16-v31-query-v3",
      "other-runs/mixed16-supervision":R/"build/mixed-grad16-v31-query-v3-supervision",
      "other-runs/value-edge32":R/"build/mixed-value-edge32-v31-query-v3",
      "other-runs/value-edge32-supervision":R/"build/mixed-value-edge32-v31-query-v3-supervision",
      "other-runs/node20":R/"build/public-node20-v31-query-v3",
      "other-runs/node20-supervision":R/"build/public-node20-v31-query-v3-supervision",
      "other-runs/owning4":R/"build/public-owning-rebase4-v31-query-v3",
      "other-runs/owning4-supervision":R/"build/public-owning-rebase4-v31-query-v3-supervision",
      "other-resources/mixed16-public14-binding":R/"build/mixed-grad16-public14-binding-v1",
    })
    # Capture the frozen original resource files; later independent experiments
    # in child directories keep their own packages and are not absorbed here.
    for relative in(
      "tools/current_runtime/rankn_mul_mixed_grad_r43_v1/mixed16",
      "tools/current_runtime/rankn_mul_mixed_grad_r43_v1/untracked-version-controls",
      "tools/current_runtime/public_grad_fn_r43_v1/node20",
      "tools/current_runtime/public_grad_fn_r43_v1/owning-rebase4-r2"):
        root=R/relative
        need(root.is_dir(),"frozen resource root")
        for path in sorted(root.iterdir()):
            if path.is_file()and not path.is_symlink():singles["repository/"+relative+"/"+path.name]=path
    source={}
    for prefix,root in roots.items():
        need(root.is_dir()and root.resolve(strict=True)==root,"physical archive root")
        for path in sorted(root.rglob("*")):
            need(not path.is_symlink(),"no linked archive input")
            if path.is_dir():continue
            target=prefix+"/"+path.relative_to(root).as_posix();need(target not in source,"unique payload path");source[target]=path
    for target,path in singles.items():need(target not in source,"unique single");source[target]=path
    files={}
    for target,path in sorted(source.items()):
        b,q=stable(path)
        if target in pins:need(q["sha256"]==pins[target],"fixed build tool")
        files[target]={"source":str(path),**q}
    manifest={"schema":"heptatorch.mul5.complete-archive-manifest.v1","files":files,"actual_accepted_inputs":accepted,
              "original_result_preserved":True,"default_promotion_qualified":False,"full_pytorch_rewrite_complete":False}
    raw_manifest=enc(manifest);raw_bytes=sum(q["bytes"]for q in files.values())
    archive=D/"complete.tar.xz"
    with tarfile.open(archive,"w:xz",preset=6)as tar:
        for target,q in sorted(files.items()):
            b,now=stable(source[target]);need(now=={k:q[k]for k in("bytes","sha256","mode","physical9")},"input stable before archive write")
            info=tarfile.TarInfo(target);info.size=len(b);info.mode=q["mode"];info.uid=info.gid=0;info.mtime=0
            tar.addfile(info,io.BytesIO(b))
        info=tarfile.TarInfo("MANIFEST.json");info.size=len(raw_manifest);info.mode=0o600;info.uid=info.gid=0;info.mtime=0
        tar.addfile(info,io.BytesIO(raw_manifest))
    with tarfile.open(archive,"r:xz")as tar:
        members=tar.getmembers();need(len(members)==len(files)+1,"full archive population")
        need({x.name for x in members}==set(files)|{"MANIFEST.json"},"all archive paths")
        for target,q in sorted(files.items()):
            info=tar.getmember(target);need(info.isfile()and info.mode==q["mode"],"ordinary file and mode")
            b=tar.extractfile(info).read();need(pin(b)=={k:q[k]for k in("bytes","sha256")},"full member readback")
        need(tar.extractfile("MANIFEST.json").read()==raw_manifest,"manifest readback")
    for target,path in source.items():
        _,now=stable(path);q=files[target]
        need(now=={k:q[k]for k in("bytes","sha256","mode","physical9")},"all originals unchanged")
    A=S/"artifacts/current_runtime/public_grad_fn_r43_v1/mul5-abi16";A.mkdir(parents=True)
    data=archive.read_bytes();parts=[]
    for ordinal,start in enumerate(range(0,len(data),6*1024*1024)):
        b=data[start:start+6*1024*1024];file="complete.tar.xz.part-"+str(ordinal).zfill(3)
        put(A/file,b,0o644);parts.append({"file":file,**pin(b)})
    index={"schema":"heptatorch.mul5.abi16.archive-index.v1","archive":pin(data),"parts":parts,
           "manifest":pin(raw_manifest),"files":len(files),"payload_bytes":raw_bytes,
           "actual_accepted_inputs":len(accepted),"all_original_bytes_and_nine_fields_unchanged":True}
    put(A/"INDEX.json",enc(index),0o644);put(A/"MANIFEST.json.gz",gzip.compress(raw_manifest,mtime=0),0o644)
    for prefix in("tools/current_runtime/public_grad_fn_r43_v1/mul5","tools/current_runtime/rankn_mul_mixed_grad_r43_v3"):
        root=R/prefix
        for p in sorted(root.rglob("*")):
            if p.is_file():put(S/p.relative_to(R),stable(p)[0],0o644)
    for file,source_path in(
        ("original-abi16-report.json",r1/"report.json"),("scoped-abi16-report.json",r2/"report.json"),
        ("client-source-application.json",R/"build/public-gradfn-mul5-source-application-v1/report.json"),
        ("source47-roundtrip.json",R/"build/v31-mixed-query-source-static-v3/report.json")):
        put(A/file,source_path.read_bytes(),0o644)
    put(S/"bindings/python/heptatorch/_tensor.py",(R/"build/public-gradfn-mul5-client-r43-v1/heptatorch/_tensor.py").read_bytes(),0o644)
    receipt={"schema":"heptatorch.mul5.abi16.archive-readback.v1","status":"PASS_COMPLETE_ARCHIVE_READBACK",
             "archive":pin(data),"manifest":pin(raw_manifest),"files":len(files),"payload_bytes":raw_bytes,
             "all_originals_unchanged":True,"original_abi16_result_preserved":{"passed":12,"failed":4},
             "scoped_abi16_result":{"passed":16,"failed":0,"lifetime":16,"wire":16,"frames":880},
             "local_decoder_controls":152,"cold_products_included":137,"source_producer_files":43,
             "new_native_execution_during_archiving":False,"full_pytorch_rewrite_complete":False}
    put(A/"ARCHIVE.json",enc(receipt),0o644)
    plan=[]
    for p in sorted(S.rglob("*")):
        if p.is_file():
            b=p.read_bytes()
            plan.append({"path":p.relative_to(S).as_posix(),"local":str(p),"size":len(b),"sha256":hashlib.sha256(b).hexdigest(),
                         "sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest(),"mode":"100644","type":"blob"})
    put(D/"transfer-manifest-initial.json",enc(plan))
    print(json.dumps({"status":receipt["status"],"stage":str(S),"archive":index["archive"],"parts":len(parts),
                      "files":len(files),"payload_bytes":raw_bytes,"publication_files":len(plan)}),flush=True)
if __name__=="__main__":main()
