"""Run both frozen complex-scalar matrices against the live Python package."""
import argparse,hashlib,importlib.util,json,os,stat,subprocess,sys,time
from pathlib import Path

def encode(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def fingerprint(path):
    s=path.lstat()
    assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not path.is_symlink(),str(path)
    raw=path.read_bytes()
    fields=lambda q:[q.st_dev,q.st_ino,q.st_mode,q.st_nlink,q.st_size,q.st_mtime_ns,q.st_ctime_ns]
    assert fields(s)==fields(path.lstat())
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),physical=fields(s))

def save(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:
        stream.write(data);stream.flush();os.fsync(stream.fileno())

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--image",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    package=Path(__file__).resolve().parent
    bindings=package.parents[1]/"bindings/python"
    expected=json.loads((package/"expected.json").read_bytes())
    image=args.image.resolve(strict=True)
    image_pin=fingerprint(image)
    assert {k:image_pin[k]for k in("bytes","sha256")}==expected["image"],"Select the reviewed complex-scalar runtime image"
    paths=sorted(p for p in package.rglob("*")if p.is_file())
    paths+=[bindings/"heptatorch"/name for name in expected["bindings"]]+[image,Path(sys.executable).resolve()]
    assert len(paths)==len(set(paths))
    before={str(p):fingerprint(p)for p in paths}
    for name,wanted in expected["bindings"].items():
        actual=before[str(bindings/"heptatorch"/name)]
        assert {k:actual[k]for k in("bytes","sha256")}==wanted
    output=args.output.absolute();output.mkdir(parents=True,exist_ok=False)
    save(output/"inputs-before.json",encode(before));terminals=[]
    for direction in("forward","reverse"):
        worker=package/"frozen"/direction/"run_native_v1.py"
        fixture=worker.parent/"cases-v1.json"
        reference=package/"torch-reference"/direction/"cases-result.json"
        for path,label in((worker,"runner"),(fixture,"fixture"),(reference,"reference")):
            actual=fingerprint(path)
            assert {k:actual[k]for k in("bytes","sha256")}==expected[direction][label]
        argv=[sys.executable,"-I","-S","-B",str(worker),"--bindings",str(bindings),
              "--image",str(image),"--expected-image-sha256",expected["image"]["sha256"],
              "--reference",str(reference),"--output",str(output/direction)]
        control=output/("control-"+direction);control.mkdir()
        save(control/"request.json",encode(dict(argv=argv,cwd="/",timeout_seconds=120,automatic_retry=False)))
        started=time.monotonic();code=None;timed_out=False
        with(control/"stdout.bin").open("xb")as stdout,(control/"stderr.bin").open("xb")as stderr:
            try:
                result=subprocess.run(argv,cwd="/",stdout=stdout,stderr=stderr,timeout=120)
                code=result.returncode
            except subprocess.TimeoutExpired:
                timed_out=True
        terminal=dict(direction=direction,exit_code=code,timed_out=timed_out,elapsed_seconds=time.monotonic()-started,
                      stdout=fingerprint(control/"stdout.bin"),stderr=fingerprint(control/"stderr.bin"),
                      stdout_eof=True,stderr_eof=True)
        save(control/"terminal.json",encode(terminal));terminals.append(terminal)
        assert code==0 and not timed_out and terminal["stderr"]["bytes"]==0
    spec=importlib.util.spec_from_file_location("heptatorch_complex_record_verifier",package/"verify.py")
    verifier=importlib.util.module_from_spec(spec);sys.modules[spec.name]=verifier;spec.loader.exec_module(verifier)
    verified=verifier.verify(package,output,bindings,output/"verification")
    after={str(p):fingerprint(p)for p in paths};save(output/"inputs-after.json",encode(after));assert after==before
    report=dict(status="PASS_PUBLIC_COMPLEX_SCALAR_ENTRY",cases=64,sessions=64,frames=3120,
                image=expected["image"],source_sha256=expected["source_sha256"],terminals=terminals,
                verification=verified,all_public_inputs_physically_unchanged=True,native_executed=True,
                torch_executed=False,source33_qualified=False,original35_qualified=False,
                default_promoted=False,full_rewrite_complete=False)
    save(output/"report.json",encode(report))
    print(json.dumps({k:v for k,v in report.items()if k not in("terminals","verification")},sort_keys=True))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
