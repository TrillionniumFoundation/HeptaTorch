#!/usr/bin/env python3
"""Build exactly two fresh inspection images under all original resource and source predicates."""
import hashlib,importlib.util,json,os,pathlib,stat,sys,traceback
CFG=json.loads("{\"root\":\"/tmp/HeptaTorch-public-tensor-inspection-v1-native-H-v1\",\"preflight_root\":\"/tmp/HeptaTorch-public-tensor-inspection-v1-native-preflight-H-v5\",\"preflight_report\":{\"bytes\":8792,\"sha256\":\"d4ff54785ed2696380a81974a5de98d55836ae9e2f365efacb81844833e24b7a\"},\"files\":{\"source-package/graft.py\":{\"bytes\":8148,\"sha256\":\"b62d7fdbbf59ba45ed3e49d67eaaa62e15e7f6b68465d482d8ee5a6ce7c8e18d\"},\"source-package/compose.py\":{\"bytes\":14093,\"sha256\":\"aea08f737262bf2cdb4d063405c5685d7fb0d5d9dd712832e1b996dc53e1eee7\"},\"source-package/check_source.py\":{\"bytes\":8397,\"sha256\":\"1b5037466bca747d6791b3616fb833139f777e3f040a1954d711a9a850daeeaf\"},\"source-package/original-functions.json\":{\"bytes\":55642,\"sha256\":\"b9c3b8bb120ae0583fe83ed145bf09f686be06b1a761be57d6f0ffb05410856f\"},\"source-package/changed-functions.json\":{\"bytes\":1789,\"sha256\":\"06e466a5c52053bc654c354dbb8f22c59e210ee991c7288e2f5262968b1c0e9f\"},\"source-package/added-functions.json\":{\"bytes\":63275,\"sha256\":\"1174fa2e9788c9cf40911c877212ccdccb950e07f38cfa0a53d2c2f641546f7f\"},\"source-package/whole-function-inverses.json\":{\"bytes\":10048,\"sha256\":\"892f8691c96f9dbd861b4e7a0410fdb69d554fe5cafe0b8f9e0370669a62aa23\"},\"source-package/entry-contract.json\":{\"bytes\":4267,\"sha256\":\"c714a69d8cc3685f91e831e8ea3ecfbe5de6aa9d7e17217afb7475d6188e5b54\"},\"source-package/README.md\":{\"bytes\":1857,\"sha256\":\"e2882c754258a0575f5b98282f6ed295be1df45654ee791e6967692494e250c6\"},\"source-package/source-lock.json\":{\"bytes\":1477,\"sha256\":\"1f47afcf57611e28f163a3e42382c190355371aadeaf0e30b5484e44ef33a9f7\"},\"build.py\":{\"bytes\":16369,\"sha256\":\"55448dfda4a3fbf9c82f86944eced1d04a8de0477ea936e1bed4c5b3d8c5e4e4\"},\"resource_build.py\":{\"bytes\":9307,\"sha256\":\"a78321977ed1a3c81aa0f0b1bf0b9f715ed34e34683154557a560354ef6c87c8\"},\"source_admission.py\":{\"bytes\":16518,\"sha256\":\"7740d7652b1a64a012bc53491c481104f909f199aa3d145b296abb81637e973f\"},\"verify_build.py\":{\"bytes\":13500,\"sha256\":\"0a06d34a6837f7ea4fa091ec5ed812a06f7d00985f7e24ff06c5abba2e8bf319\"},\"native-builder-lock.json\":{\"bytes\":2236,\"sha256\":\"d1a84e6420dcc20395375d4b2be83de0c4c1f6c4a836b7a6dcda5459d00f09e7\"},\"native-basis-process.py\":{\"bytes\":9586,\"sha256\":\"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523\"},\"native-basis-resource.py\":{\"bytes\":7709,\"sha256\":\"20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3\"},\"inspection-build-derivation.json\":{\"bytes\":4823,\"sha256\":\"aaf6f1ad2a6a978c288020f4ac787f0bd019205ad92cdaa68d7da761e3e40169\"},\"inspection-resource-derivation.json\":{\"bytes\":3280,\"sha256\":\"3efb3888607e795a93c402532ca49b2765e6715f15b8520c390b94befcd6396e\"},\"native-source-manifest.json\":{\"bytes\":3635,\"sha256\":\"225c5bc7e56e324168f20d3c53a54f760edde92d0625479678d2744e3aa6f25e\"}},\"parent_output\":\"/tmp/HeptaTorch-combined-core3700-adam-order-native-H-v1/native-sampled-v1/build/source\",\"parent_native\":\"/tmp/HeptaTorch-combined-core3700-adam-order-native-H-v1/package\",\"builder\":\"/tmp/HeptaTorch-combined-core3692-v6-native-H-v1/package/source-package/basis-core3692/basis-core3675/basis-core3670/frozen-builder\",\"compiler\":\"/data/heptatorch-root-shared-profiles-r126-v1/r126-avx2_ha3227-paired-v1/native-first/toolchain/stack-module-compiler\",\"linker\":\"/data/heptatorch-root-shared-profiles-r126-v1/r126-avx2_ha3227-paired-v1/native-first/toolchain/stack-linker-session\",\"repository\":\"/tmp/HeptaTorch-joint-training3471-H-v1/repository\"}")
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
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated stage")
    os.umask(0o022)
    root=pathlib.Path(CFG["root"]);root.mkdir(parents=True,exist_ok=False)
    package=root/"package";package.mkdir()
    preflight=pathlib.Path(CFG["preflight_root"])
    pre=json.loads(read(preflight/"report.json",CFG["preflight_report"]))
    need(pre["status"]=="PASS_COMPLETE_NATIVE_PREFLIGHT_SOURCE_ONLY" and pre["functions"]==3710 and pre["build_inverses"]==18 and pre["source_proof_controls"]==15 and pre["directory_mode_controls"]==2 and pre["old_HTORCH03_preserved"],"complete actual preflight")
    vraw=read(preflight/"verifier.json",pre["verifier"]);v=json.loads(vraw)
    physical_raw=read(preflight/"physical-source-admission.json",pre["physical"])
    need(json.loads(physical_raw)==v["complete_physical_source_admission"],"entire actual physical source report")
    need(v["status"]=="PASS_COMPLETE_VERSIONED_INSPECTION3710_BUILD_SOURCE_ONLY" and v["all_inputs_unchanged"] and v["all_source_modes_preserved"] and v["total_build_inverses"]==18,"complete actual verifier")
    paths=list((preflight/"package").rglob("*"))
    need(all(not p.is_symlink() for p in paths) and {p.relative_to(preflight/"package").as_posix() for p in paths if p.is_file()}==set(CFG["files"]) and len(CFG["files"])==20,"closed actual source package")
    for name,want in CFG["files"].items():
        source=preflight/"package"/name;raw=read(source,want)
        need(stat.S_IMODE(source.stat().st_mode)==0o644,"original preflight source mode")
        write(package/name,raw)
    need({p.relative_to(package).as_posix() for p in package.rglob("*") if p.is_file()}==set(CFG["files"]),"closed copied production package")
    for name,want in CFG["files"].items():
        raw=read(package/name,want)
        if name.endswith(".py"):compile(raw,str(package/name),"exec")
    S=module(package/"source_admission.py","inspection_cold_complete_source_binding")
    actual,parent_request=S.check_arguments(pathlib.Path(CFG["parent_output"]),pathlib.Path(CFG["parent_native"]),read)
    mapped={"--parent":actual["--parent"],"--builder":CFG["builder"],"--compiler":CFG["compiler"],"--linker":CFG["linker"],
        "--supervisor":package/"native-basis-process.py","--basis-native":actual["--basis-package"],"--actual-parent":actual["--actual-parent"],
        "--adam-package":actual["--adam-package"],"--mse-package":actual["--mse-package"],"--common-native":actual["--common-package"],
        "--patch-package":actual["--patch-package"],"--actual-common":actual["--actual-common"],
        "--parent-output":CFG["parent_output"],"--parent-native":CFG["parent_native"],
        "--repository":CFG["repository"],"--output":root/"native-sampled-v1"}
    command=[sys.executable,"-I","-S","-B",str(package/"resource_build.py")]
    for flag,path in mapped.items():command.extend([flag,str(path)])
    save(root/"stage.json",{"schema":"heptatorch.inspection3710.resource-build-stage.v1","status":"PASS_STAGE_ONLY",
        "actual_preflight":CFG["preflight_report"],"whole_verifier":pre["verifier"],"whole_physical":pre["physical"],
        "source_package":CFG["files"],"complete_original_parent_request":pin(parent_request),"argv":command,
        "outer_timeout_seconds":3600,"resource_timeout_seconds":3600,"phase_timeout_seconds":1200,
        "original_resource_limits_unchanged":True,"numerical_qualification":False})
    for name,want in CFG["files"].items():read(package/name,want)
    os.execv(sys.executable,command)
if __name__=="__main__":raise SystemExit(main())
