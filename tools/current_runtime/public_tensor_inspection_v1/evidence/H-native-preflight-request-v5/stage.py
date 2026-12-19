#!/usr/bin/env python3
"""Frozen20 whole-source preflight; no compiler, linker, Tensor program or Torch."""
import gzip,hashlib,importlib.util,json,os,pathlib,stat,sys,traceback,urllib.request
CFG=json.loads("{\"ref\":\"5eb459b1b983127d68831b80159c623ccf352a46\",\"repo\":\"TrillionniumFoundation/HeptaTorch\",\"namespace\":\"tools/current_runtime/public_tensor_inspection_v1/native-package-v2\",\"root\":\"/tmp/HeptaTorch-public-tensor-inspection-v1-native-preflight-H-v5\",\"parent_output\":\"/tmp/HeptaTorch-combined-core3700-adam-order-native-H-v1/native-sampled-v1/build/source\",\"parent_native\":\"/tmp/HeptaTorch-combined-core3700-adam-order-native-H-v1/package\",\"adam_native\":\"/tmp/HeptaTorch-adam-default-step3695-native-H-v1/package\",\"source_output\":\"/tmp/HeptaTorch-public-tensor-inspection-v1-source-H-v1/source\",\"files\":{\"source-package/graft.py\":{\"bytes\":8148,\"sha256\":\"b62d7fdbbf59ba45ed3e49d67eaaa62e15e7f6b68465d482d8ee5a6ce7c8e18d\"},\"source-package/compose.py\":{\"bytes\":14093,\"sha256\":\"aea08f737262bf2cdb4d063405c5685d7fb0d5d9dd712832e1b996dc53e1eee7\"},\"source-package/check_source.py\":{\"bytes\":8397,\"sha256\":\"1b5037466bca747d6791b3616fb833139f777e3f040a1954d711a9a850daeeaf\"},\"source-package/original-functions.json\":{\"bytes\":55642,\"sha256\":\"b9c3b8bb120ae0583fe83ed145bf09f686be06b1a761be57d6f0ffb05410856f\"},\"source-package/changed-functions.json\":{\"bytes\":1789,\"sha256\":\"06e466a5c52053bc654c354dbb8f22c59e210ee991c7288e2f5262968b1c0e9f\"},\"source-package/added-functions.json\":{\"bytes\":63275,\"sha256\":\"1174fa2e9788c9cf40911c877212ccdccb950e07f38cfa0a53d2c2f641546f7f\"},\"source-package/whole-function-inverses.json\":{\"bytes\":10048,\"sha256\":\"892f8691c96f9dbd861b4e7a0410fdb69d554fe5cafe0b8f9e0370669a62aa23\"},\"source-package/entry-contract.json\":{\"bytes\":4267,\"sha256\":\"c714a69d8cc3685f91e831e8ea3ecfbe5de6aa9d7e17217afb7475d6188e5b54\"},\"source-package/README.md\":{\"bytes\":1857,\"sha256\":\"e2882c754258a0575f5b98282f6ed295be1df45654ee791e6967692494e250c6\"},\"source-package/source-lock.json\":{\"bytes\":1477,\"sha256\":\"1f47afcf57611e28f163a3e42382c190355371aadeaf0e30b5484e44ef33a9f7\"},\"build.py\":{\"bytes\":16369,\"sha256\":\"55448dfda4a3fbf9c82f86944eced1d04a8de0477ea936e1bed4c5b3d8c5e4e4\"},\"resource_build.py\":{\"bytes\":9307,\"sha256\":\"a78321977ed1a3c81aa0f0b1bf0b9f715ed34e34683154557a560354ef6c87c8\"},\"source_admission.py\":{\"bytes\":16518,\"sha256\":\"7740d7652b1a64a012bc53491c481104f909f199aa3d145b296abb81637e973f\"},\"verify_build.py\":{\"bytes\":13500,\"sha256\":\"0a06d34a6837f7ea4fa091ec5ed812a06f7d00985f7e24ff06c5abba2e8bf319\"},\"native-builder-lock.json\":{\"bytes\":2236,\"sha256\":\"d1a84e6420dcc20395375d4b2be83de0c4c1f6c4a836b7a6dcda5459d00f09e7\"},\"native-basis-process.py\":{\"bytes\":9586,\"sha256\":\"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523\"},\"native-basis-resource.py\":{\"bytes\":7709,\"sha256\":\"20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3\"},\"inspection-build-derivation.json\":{\"bytes\":4823,\"sha256\":\"aaf6f1ad2a6a978c288020f4ac787f0bd019205ad92cdaa68d7da761e3e40169\"},\"inspection-resource-derivation.json\":{\"bytes\":3280,\"sha256\":\"3efb3888607e795a93c402532ca49b2765e6715f15b8520c390b94befcd6396e\"},\"native-source-manifest.json\":{\"bytes\":3635,\"sha256\":\"225c5bc7e56e324168f20d3c53a54f760edde92d0625479678d2744e3aa6f25e\"}}}")
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def read(path,wanted=None):
    path=pathlib.Path(path);a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),"ordinary whole input")
    raw=path.read_bytes();b=path.lstat()
    need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in
        ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"whole input identity")
    if wanted is not None:need(pin(raw)==wanted,"whole pinned input")
    return raw
def write(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as f:f.write(raw)
    path.chmod(0o644);need(read(path)==raw,"whole create/readback")
def save(path,value):write(path,(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def module(path,label):
    spec=importlib.util.spec_from_file_location(label,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated Python")
    os.umask(0o022)
    root=pathlib.Path(CFG["root"]);root.mkdir(parents=True,exist_ok=False)
    package=root/"package";package.mkdir()
    report={"schema":"heptatorch.public-tensor-inspection.native-preflight-stage.v1","status":"FAIL_RETAINED",
        "compiler_executed":False,"linker_executed":False,"native_executed":False,"Torch_executed":False,
        "Owner_capture_executed":False,"phases":[]}
    try:
        for name,wanted in CFG["files"].items():
            rel=pathlib.Path(name)
            need(not rel.is_absolute() and ".." not in rel.parts and rel.as_posix()==name,"canonical frozen member")
            url="https://raw.githubusercontent.com/"+CFG["repo"]+"/"+CFG["ref"]+"/"+CFG["namespace"]+"/"+name
            with urllib.request.urlopen(url,timeout=60) as response:raw=response.read(wanted["bytes"]+1)
            need(pin(raw)==wanted,"complete frozen production source");write(package/rel,raw)
        paths=list(package.rglob("*"))
        need(len(CFG["files"])==20 and all(not p.is_symlink() for p in paths) and
            {p.relative_to(package).as_posix() for p in paths if p.is_file()}==set(CFG["files"]),"closed20 production files")
        syntax=[]
        for name,wanted in CFG["files"].items():
            if name.endswith(".py"):
                p=package/name;compile(read(p,wanted),str(p),"exec");syntax.append({"path":str(p),**wanted})
        parent_output=pathlib.Path(CFG["parent_output"]);parent_native=pathlib.Path(CFG["parent_native"])
        S=module(package/"source_admission.py","inspection_source_preflight")
        args,parent_request=S.check_arguments(parent_output,parent_native,read)
        mapped={"--basis-native":args["--basis-package"],"--adam-native":pathlib.Path(CFG["adam_native"]),
            "--common-native":args["--common-package"],"--adam-package":args["--adam-package"],
            "--mse-package":args["--mse-package"],"--patch-package":args["--patch-package"],"--parent":args["--parent"],
            "--actual-parent":args["--actual-parent"],"--actual-common":args["--actual-common"],
            "--parent-output":parent_output,"--parent-native":parent_native,"--source-output":pathlib.Path(CFG["source_output"])}
        argv=[sys.executable,"-I","-S","-B",str(package/"verify_build.py")]
        for flag,path in mapped.items():argv.extend([flag,str(path)])
        supervisor=package/"native-basis-process.py";read(supervisor,CFG["files"]["native-basis-process.py"])
        P=module(supervisor,"inspection_original_process")
        directory=root/"processes"/"verify";directory.mkdir(parents=True,exist_ok=False)
        request={"argv":argv,"cwd":str(root),"timeout_seconds":1200};save(directory/"request.json",request)
        terminal=P.execute(argv,directory,1200,cwd=root,mirror_stderr=True);save(directory/"terminal.json",terminal)
        streams={}
        for name in ("stdout","stderr"):
            raw=read(directory/("runner."+name))
            need(pin(raw)=={"bytes":terminal[name+"_bytes"],"sha256":terminal[name+"_sha256"]},"whole phase stream");streams[name]=raw
        report["phases"].append({"name":"verify","request":request,"terminal":terminal})
        need(terminal["started"] and terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"]
            and terminal["stderr_bytes"]==0 and not any(terminal.get(k) for k in
            ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),
            "whole original1200s verifier")
        raw=streams["stdout"];d=json.loads(raw)
        need(d["status"]=="PASS_COMPLETE_VERSIONED_INSPECTION3710_BUILD_SOURCE_ONLY" and d["source_files"]==20 and
            d["source_component_files"]==10 and d["total_build_inverses"]==18 and len(d["source_proof_corruption_controls"])==15 and
            len(d["closed_directory_and_mode_controls"])==2 and d["all_inputs_unchanged"] and d["all_source_modes_preserved"],
            "complete actual verifier result")
        write(root/"verifier.json",raw);compressed=gzip.compress(raw,compresslevel=9,mtime=0);write(root/"verifier.json.gz",compressed)
        physical=d["complete_physical_source_admission"];save(root/"physical-source-admission.json",physical)
        for name,wanted in CFG["files"].items():
            p=package/name;read(p,wanted);need(stat.S_IMODE(p.stat().st_mode)==0o644,"complete final source mode")
        report.update(status="PASS_COMPLETE_NATIVE_PREFLIGHT_SOURCE_ONLY",syntax=syntax,
            native_package=pin(read(package/"native-source-manifest.json")),complete_original_parent_source_request=pin(parent_request),
            complete_original_source_arguments={k:str(v) for k,v in args.items()},verifier=pin(raw),verifier_gzip=pin(compressed),
            physical=pin(read(root/"physical-source-admission.json")),source=physical["source"],source_proof=physical["source_proof"],
            functions=3710,build_inverses=18,source_proof_controls=15,directory_mode_controls=2,old_HTORCH03_preserved=True,
            storage_hex_status="OPEN_NOT_RETURNED",full35_status="OPEN")
    except BaseException:report["error"]=traceback.format_exc()
    save(root/"report.json",report)
    print(json.dumps({k:report.get(k) for k in ("status","source","source_proof","verifier","verifier_gzip","physical","functions","build_inverses","error")},sort_keys=True),flush=True)
    return int(report["status"]!="PASS_COMPLETE_NATIVE_PREFLIGHT_SOURCE_ONLY")
if __name__=="__main__":raise SystemExit(main())
