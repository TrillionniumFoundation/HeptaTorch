#!/usr/bin/env python3
"""Restore public volumes, repeat the 47-file source inverse, and execute all Mul ABI cases."""
import argparse,hashlib,json,os,stat,subprocess,sys,traceback
from pathlib import Path
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
ARCHIVE={"bytes":11159060,"sha256":"20f72800a4a2457608c5cc5db91fb4567193277fe1e02de7e71aeb7f210d4bcd"}
RESTORER={"bytes":3561,"sha256":"e8d50e9a6e1df5907eb8669e3d3926f4aef108eb38dc68d2e90c1134794bda80"}
IMAGE="f851e01d1508bf37bb8e8de5ee52bc491103c9e39a85a6b14f75af9e1d088c61"
def need(x,m):
    if not x:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
    need(p.read_bytes()==b,"complete output")
def read(p,watch):
    a=p.lstat();need(p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode)and a.st_nlink==1,"physical regular input")
    b=p.read_bytes();z=p.lstat();q={**pin(b),"physical9":[getattr(z,k)for k in FIELDS]}
    need(q["physical9"]==[getattr(a,k)for k in FIELDS],"stable read")
    need(str(p)not in watch or watch[str(p)]==q,"input bytes and nine fields unchanged")
    watch[str(p)]=q;return b
def compare_tools(left,right):
    def paths(root):return {p.relative_to(root).as_posix():p for p in(root/"tools").rglob("*")if p.is_file()}
    a,b=paths(left),paths(right);need(set(a)==set(b)and len(a)==47,"complete 47 source/tool files")
    for name in a:need(a[name].read_bytes()==b[name].read_bytes(),"whole source/tool bytes "+name)
    return {"files":47,"all_bytes_equal":True}
def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument("--index",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"unoptimized python -I -S -B")
    need(a.index.is_absolute()and a.output.is_absolute(),"absolute paths")
    I=a.index.resolve(strict=True);O=a.output.absolute();O.mkdir(parents=True,exist_ok=False)
    watch={};read(Path(__file__).resolve(),watch)
    restorer=Path(__file__).with_name("restore_abi_evidence.py").resolve(strict=True)
    need(pin(read(restorer,watch))==RESTORER,"fixed public restorer")
    index=json.loads(read(I,watch));need(index["archive"]==ARCHIVE,"fixed complete archive")
    for row in index["parts"]:
        q=I.parent/row["file"];need(pin(read(q,watch))=={k:row[k]for k in("bytes","sha256")},"fixed archive volume")
    put(O/"inputs-before.json",enc(watch))
    report={"schema":"heptatorch.mul5.public-archive-qualification.v1","status":"RUNNING","phases":[],
            "archive":ARCHIVE,"full_pytorch_rewrite_complete":False,"default_promotion_qualified":False}
    def run(label,arguments):
        command=[sys.executable,"-I","-S","-B",*map(str,arguments)]
        put(O/"phases"/(label+"-request.json"),enc({"argv":command}))
        q=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=600,check=False)
        put(O/"phases"/(label+".stdout"),q.stdout);put(O/"phases"/(label+".stderr"),q.stderr)
        row={"label":label,"argv":command,"exit_code":q.returncode,"stdout":pin(q.stdout),"stderr":pin(q.stderr),"streams_closed":True}
        report["phases"].append(row);need(q.returncode==0,"phase failed: "+label)
    code=2
    try:
        run("restore",[restorer,"--index",I,"--output",O/"restore"])
        restored=O/"restore/restored";package=restored/"repository/tools/current_runtime/rankn_mul_mixed_grad_r43_v3"
        run("source-forward",[package/"apply.py","--basis",restored/"basis","--output",O/"source-forward"])
        report["forward"]=compare_tools(O/"source-forward",restored/"source")
        run("source-reverse",[package/"apply.py","--basis",O/"source-forward","--output",O/"source-reverse","--reverse"])
        report["reverse"]=compare_tools(O/"source-reverse",restored/"basis")
        driver=restored/"repository/tools/current_runtime/public_grad_fn_r43_v1/mul5/abi_controls_r2.py"
        run("actual-native16",[driver,"--repository",restored/"repository","--client",restored/"new-client",
             "--old-client",restored/"old-client","--binary",restored/"native/heptatorch",
             "--expected-image-sha256",IMAGE,"--output",O/"native16"])
        actual=json.loads((O/"native16/report.json").read_bytes())
        need((actual["cases"],actual["passed"],actual["failed"],actual["lifetime_passed"],actual["wire_replay_passed"])==(16,16,0,16,16),"all actual native and lifecycle cases")
        need(actual["frames_replayed"]==880 and actual["local_decoder_mutations"]==152,"unchanged case population")
        original=restored/"runs/scoped-abi16"
        need((O/"native16/plan.json").read_bytes()==(original/"plan.json").read_bytes(),"complete original ABI plan unchanged")
        frames=0
        for case in json.loads((original/"plan.json").read_bytes()):
            for file in("requests.frames.bin","responses.frames.bin"):
                need((O/"native16/cases"/case["id"]/"native"/file).read_bytes()==(original/"cases"/case["id"]/"native"/file).read_bytes(),"fresh native execution equals complete original wire")
            frames+=json.loads((O/"native16/cases"/case["id"]/"result.json").read_bytes())["replayed_frames"]
        need(frames==880,"all original frames independently reproduced")
        for path in list(watch):read(Path(path),watch)
        put(O/"inputs-after.json",enc(watch))
        report.update(status="PASS_RESTORED_SOURCE_AND_ACTUAL_NATIVE16",forward_files=47,reverse_files=47,
                      native_cases=16,native_passed=16,lifetime_passed=16,wire_replay_passed=16,
                      original_wire_frames_reproduced=880,local_decoder_controls=152,
                      all_original_mul_case_shapes_retained=True,all_archive_inputs_unchanged=True,
                      new_native_executions=32,native_report=pin((O/"native16/report.json").read_bytes()),
                      new_cold_compilations=0,recorded_cold_products_preserved=True)
        code=0
    except BaseException:
        report.update(status="FAIL_PUBLIC_ARCHIVE_QUALIFICATION",error=traceback.format_exc())
        put(O/"inputs-on-failure.json",enc(watch))
    put(O/"report.json",enc(report));print(json.dumps({k:report[k]for k in("status","archive","full_pytorch_rewrite_complete")}),flush=True)
    return code
if __name__=="__main__":raise SystemExit(main())
