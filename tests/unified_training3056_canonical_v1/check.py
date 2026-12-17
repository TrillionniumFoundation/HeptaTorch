#!/usr/bin/env python3
"""Check complete original canonical test bodies before any numerical execution."""
import argparse,hashlib,json,os,stat,subprocess,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and not path.is_symlink() and a.st_nlink==1,"regular complete source")
    raw=path.read_bytes();b=path.lstat()
    need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"stable full source")
    return raw
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--repository",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args();root=args.repository.resolve(strict=True)
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"isolated source check")
    need(not args.output.exists(),"fresh source proof")
    lock_raw=read(HERE/"source-lock.json");lock=json.loads(lock_raw)
    all_pins={**lock["original_inputs"],**lock["derived_files"]}
    before={name:pin(read(root/name)) for name in all_pins}
    need(before==all_pins,"all exact original and derived source pins")
    inverse=[]
    for row in lock["derivations"]:
        original=read(root/row["original_path"]);derived=read(root/row["path"])
        effective=original
        for edit in row["changes"]:
            a,b=edit["before"].encode(),edit["after"].encode()
            need(effective.count(a)==edit["occurrences"] and b not in effective,"whole original forward")
            effective=effective.replace(a,b)
        need(effective==derived,"every derived byte")
        for edit in reversed(row["changes"]):
            a,b=edit["before"].encode(),edit["after"].encode()
            need(effective.count(b)==edit["occurrences"],"whole original inverse count")
            effective=effective.replace(b,a)
        need(effective==original,"complete original runner recovered")
        compile(derived,str(root/row["path"]),"exec",dont_inherit=True,optimize=0)
        inverse.append(dict(path=row["path"],original=pin(original),derived=pin(derived),whole_original_inverse=True))
    for name in all_pins:
        if name.endswith(".py"):compile(read(root/name),str(root/name),"exec",dont_inherit=True,optimize=0)
    cases=json.loads(read(root/"tests/f64_unary_input_matmul_v1/cases.json"))["cases"]
    errors=json.loads(read(root/"tests/f64_partial_matmul_v1/error-cases.json"))["cases"]
    need(len(cases)==44 and len(errors)==20,"all complete fixed populations")
    need(read(HERE/"error-cases.json")==read(root/"tests/f64_partial_matmul_v1/error-cases.json"),"complete error population unchanged")
    helps=[]
    for name in ("native.py","errors.py","atomic.py","controls.py"):
        argv=[sys.executable,"-I","-S","-B",str(HERE/name),"--help"]
        start=time.monotonic();r=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30,check=False)
        need(r.returncode==0 and r.stderr==b"","actual complete runner help")
        helps.append(dict(argv=argv,exit_code=r.returncode,elapsed_seconds=time.monotonic()-start,
            stdout=r.stdout.decode(),stderr=r.stderr.decode(),stdout_pin=pin(r.stdout),stderr_pin=pin(r.stderr),
            stdout_EOF=True,stderr_EOF=True))
    after={name:pin(read(root/name)) for name in all_pins}
    need(after==before and read(HERE/"source-lock.json")==lock_raw,"all full inputs unchanged")
    need("torch" not in sys.modules,"source check never imports Torch")
    report=dict(schema="heptatorch.unified3056.canonical114.source-check.v1",
        status="PASS_COMPLETE_ORIGINAL_TEST_INVERSES_AND_FOUR_ACTUAL_HELP",
        candidate=lock["candidate"],original_case_counts=lock["original_case_counts"],
        inputs_before=before,inputs_after=after,all_inputs_unchanged=True,whole_file_inverses=inverse,
        actual_help=helps,native_executed=False,Torch_executed=False,runtime_qualified=False,
        full_pytorch_rewrite_complete=False)
    args.output.mkdir(parents=True,exist_ok=False)
    with (args.output/"report.json").open("x") as f:json.dump(report,f,sort_keys=True,indent=2);f.write("\n")
    print(json.dumps(dict(status=report["status"],inputs=len(before),whole_file_inverses=len(inverse),actual_help=len(helps))))
    return 0
if __name__=="__main__":raise SystemExit(main())
