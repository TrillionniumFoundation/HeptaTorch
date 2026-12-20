"""Execute the frozen selection matrix against the published live bindings."""
import argparse,hashlib,importlib.util,json,stat,subprocess,sys,time
from pathlib import Path

def encode(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def fingerprint(path):
    info=path.lstat()
    assert stat.S_ISREG(info.st_mode) and info.st_nlink==1 and not path.is_symlink(),str(path)
    data=path.read_bytes()
    after=path.lstat()
    identity=lambda s:[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
    assert identity(info)==identity(after)
    return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),physical=identity(info))

def save(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as handle:
        handle.write(data)
    path.chmod(0o644)

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--image",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    package=Path(__file__).resolve().parent
    repository=package.parents[1]
    bindings=repository/"bindings/python/heptatorch"
    expected=json.loads((package/"expected.json").read_bytes())
    image=args.image.absolute()
    image_pin=fingerprint(image)
    assert {key:image_pin[key] for key in ("bytes","sha256")}==expected["image"],"This matrix is pinned to the reviewed daf02 native candidate"
    source_files=sorted(p for p in package.rglob("*") if p.is_file())
    source_files+=[bindings/name for name in expected["bindings"]]
    source_files+=[image,Path(sys.executable).resolve()]
    assert len(source_files)==len(set(source_files))
    before={str(path):fingerprint(path) for path in source_files}
    for name,pin in expected["bindings"].items():
        actual=before[str(bindings/name)]
        assert {key:actual[key] for key in ("bytes","sha256")}==pin,("changed binding",name)
    out=args.output.absolute()
    out.mkdir(parents=True,exist_ok=False)
    save(out/"inputs-before.json",encode(before))
    work=out/"input"
    for name in ("run_selection.py","cases-v1.json"):
        data=(package/"frozen"/name).read_bytes()
        key="runner" if name.endswith(".py") else "fixture"
        assert dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())==expected[key]
        save(work/name,data)
    for name in expected["bindings"]:
        save(work/"bindings/python/heptatorch"/name,(bindings/name).read_bytes())
    fixture=json.loads((work/"cases-v1.json").read_bytes())
    profile=dict(schema="heptatorch.selection.image-profile.v1",path=str(image),
                 image=expected["image"],source_sha256=expected["source_sha256"],
                 baseline_image=fixture["image"],frozen_fixture=expected["fixture"])
    save(work/"image-profile.json",encode(profile))
    command=[sys.executable,"-I","-S","-B",str(work/"run_selection.py"),
             "--backend","native","--output",str(out/"native"),
             "--image-profile",str(work/"image-profile.json")]
    save(out/"request.json",encode(dict(argv=command,cwd="/",automatic_retry=False)))
    at=time.monotonic();exit_code=None;timed_out=False
    with (out/"stdout.bin").open("xb") as stdout,(out/"stderr.bin").open("xb") as stderr:
        try:
            process=subprocess.run(command,cwd="/",stdout=stdout,stderr=stderr,timeout=120)
            exit_code=process.returncode
        except subprocess.TimeoutExpired:
            timed_out=True
    after={str(path):fingerprint(path) for path in source_files}
    save(out/"inputs-after.json",encode(after))
    terminal=dict(exit_code=exit_code,timed_out=timed_out,elapsed_seconds=time.monotonic()-at,
                  stdout=fingerprint(out/"stdout.bin"),stderr=fingerprint(out/"stderr.bin"),
                  stdout_eof=True,stderr_eof=True,all_inputs_physically_unchanged=before==after,
                  default_promoted=False,source33_qualified=False,original35_qualified=False)
    save(out/"terminal.json",encode(terminal))
    assert not timed_out and exit_code==0 and terminal["stderr"]["bytes"]==0
    assert before==after
    spec=importlib.util.spec_from_file_location("functional_selection_result_verifier",package/"verify_results.py")
    verifier=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=verifier
    spec.loader.exec_module(verifier)
    checked=verifier.verify(package,out/"native",bindings,out/"verification")
    assert {str(path):fingerprint(path) for path in source_files}==before
    result=dict(status="PASS_PUBLIC_LIVE_SELECTION_ENTRY",native=terminal,verification=checked,
                cases=114,controls=29,native_sessions=143,raw_frames=3875,
                source_sha256=expected["source_sha256"],native_image=expected["image"],
                all_public_inputs_physically_unchanged=True,torch_executed=False,
                full_rewrite_complete=False,default_promoted=False,source33_qualified=False,original35_qualified=False)
    save(out/"report.json",encode(result))
    print(json.dumps({key:value for key,value in result.items() if key not in ("native","verification")},sort_keys=True))
    return 0

if __name__=="__main__":
    raise SystemExit(main())

