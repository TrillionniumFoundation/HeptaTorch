#!/usr/bin/env python3
"""Run the complete current profile as a process- and Torch-free reader."""
import argparse,hashlib,json,stat,sys,types
from pathlib import Path
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in("repository","package","output"):p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--expected-manifest-sha256",required=True)
    a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated assertion execution")
    need(sys.implementation.name=="cpython"and sys.version_info[:2]==(3,12),"unchanged frozen CPython3.12 contract")
    raw=(a.package/"publication-manifest.json").read_bytes()
    need(pin(raw)["sha256"]==a.expected_manifest_sha256,"entire explicit source publication")
    manifest=json.loads(raw);files=manifest["files"]
    need(len(files)==42 and {q.relative_to(a.package).as_posix()for q in a.package.rglob("*")if q.is_file()}==
         {r["path"]for r in files}|{"publication-manifest.json"},"all43 complete frozen profile source files")
    for r in files:
        q=a.package/r["path"];b=q.read_bytes()
        need(pin(b)=={k:r[k]for k in("bytes","sha256")} and not q.is_symlink()and q.stat().st_nlink==1
             and stat.S_IMODE(q.stat().st_mode)==r["mode"]==0o644,"whole source bytes and modes")
        if r["path"].startswith("repository/"):
            destination=a.repository/r["path"].removeprefix("repository/")
            need(destination.read_bytes()==b and stat.S_IMODE(destination.stat().st_mode)==0o644,"whole executing derived source")
    audit=dict(process_attempts=0,Torch_import_attempts=0)
    def hook(event,args):
        if event.startswith("subprocess")or event in("os.system","os.posix_spawn","os.fork","os.forkpty"):
            audit["process_attempts"]+=1;raise RuntimeError("pure current profile cannot spawn processes")
        if event=="import"and args and(str(args[0])=="torch"or str(args[0]).startswith("torch.")):
            audit["Torch_import_attempts"]+=1;raise RuntimeError("pure current profile cannot import Torch")
    sys.addaudithook(hook)
    path=a.repository/"tools/current_runtime/successor_admission/profile.py";m=types.ModuleType("retained800_full_original_profile")
    m.__file__=str(path);sys.modules[m.__name__]=m
    exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
    policy=json.loads((a.repository/"tools/current_runtime/original35_retain800_profile_v1/policy.json").read_bytes())
    root=Path(policy["paired"]);callback=Path("/tmp/HeptaTorch-original35-retain800-source-inverse-H-v2/source-package/source_inverse.py")
    sys.argv=[str(path),"--first",str(root/"native-first"),"--second",str(root/"native-second"),
        "--source-inverse",str(callback),"--expected-first-build-sha256",policy["builds"][0]["sha256"],
        "--expected-second-build-sha256",policy["builds"][1]["sha256"],
        "--expected-source-inverse-sha256","9875e43b6914dd3786cf4ab178d9f99ae142c77e2c481b93bb09a58a0007a007","--output",str(a.output)]
    m.main()
    need(audit==dict(process_attempts=0,Torch_import_attempts=0),"pure complete actual profile audit")
    report=dict(status="PASS_ACTUAL_COMPLETE_RETAINED800_PROFILE_READER_ONLY",audit=audit,
        complete_admission=pin((a.output/"admission.json").read_bytes()),
        complete_profile=pin((a.output/"profile.json").read_bytes()),source_publication=pin(raw),
        original35_qualified=False,same_image_F64_qualified=False)
    with (a.output.parent/"profile-audit.json").open("x")as f:f.write(json.dumps(report,sort_keys=True,indent=2)+"\n")
    (a.output.parent/"profile-audit.json").chmod(0o644)
    print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
