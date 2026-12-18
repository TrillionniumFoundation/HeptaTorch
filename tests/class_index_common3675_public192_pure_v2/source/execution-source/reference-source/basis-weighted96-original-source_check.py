"""Check complete reference custody derivatives and all fixed raw input bytes."""
import argparse,ast,contextlib,hashlib,io,json,math,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary whole source")
    b=p.read_bytes();z=p.lstat()
    need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable whole source");return b
def inverse(original,derived,spec):
    need(pin(original)==spec["original"] and pin(derived)==spec["derived"] and spec["whole_original_inverse"] is True,"whole declared original and derived bytes")
    forward=original.decode()
    for e in spec["edits"]:
        need(forward.count(e["before"])==e["count"],"whole forward cardinality")
        forward=forward.replace(e["before"],e["after"])
    restored=derived.decode()
    for e in reversed(spec["edits"]):
        need(restored.count(e["after"])==e["count"],"whole reverse cardinality")
        restored=restored.replace(e["after"],e["before"])
    need(forward.encode()==derived and restored.encode()==original,"entire original restored in both directions")
def validate(files):
    for stem,wanted in (("run",dict(bytes=7926,sha256="d4babc247d94d3e5fd6b703857816ea851c3ee5c6a1ee8b61b0f8e01f96e2e58")),
                        ("collect",dict(bytes=7358,sha256="7d04e4b72d00c3da6999f47b1731bd02cb8f6fede7af16f5e645e15bdf45fe2d")),
                        ("observer",dict(bytes=6791,sha256="e4b4723131b52f564e35e283246a9b97ba391dc79aa94be27a9d19dea025eae2"))):
        need(pin(files["basis-"+stem+".py"])==wanted,"whole original "+stem)
        inverse(files["basis-"+stem+".py"],files[stem+".py"],json.loads(files[stem+"-inverse.json"]))
    def functions(raw):
        text=raw.decode();return {n.name:ast.get_source_segment(text,n) for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)}
    old,new=functions(files["basis-collect.py"]),functions(files["collect.py"])
    need(all(old[n]==new[n] for n in ("audit","pin","need","f32","frombits")),"whole original anti-process audit and scalar helpers")
    old,new=functions(files["basis-run.py"]),functions(files["run.py"])
    need(all(old[n]==new[n] for n in ("need","pin","load")),"whole original coordinator helpers")
    O=json.loads(files["observer-inverse.json"])
    need(len(O["edits"])==1 and O["edits"][0]==dict(before='{"torch.float32": 0, "torch.float64": 4}',after='{"torch.float32": 0, "torch.float64": 4, "torch.int64": 2}',count=1),"only exact I64 enum extends whole original fourteen-field observer")
    buf=io.StringIO()
    with contextlib.redirect_stdout(buf):exec(compile(files["make_cases.py"],"complete-fixed-raw-input-generator","exec"),{"__name__":"fixed_input_generation"})
    need(buf.getvalue().encode()==files["cases.json"],"all fixed raw fixture and case bytes independently regenerated")
    plan=json.loads(files["cases.json"])
    need(plan["expected_case_count"]==len(plan["cases"])==203 and len({r["name"] for r in plan["cases"]})==203,"complete fixed cases")
    need(plan["expected_cycle_count"]==387 and sum(1 if r["expect_backward_error"] else r["cycles"] for r in plan["cases"])==387,"all declared cycles")
    need(sum(r["expect_forward_error"] for r in plan["cases"])==8 and sum(r["expect_backward_error"] for r in plan["cases"])==3 and len(plan["native_rejections"])==12,"all declared accept and refuse populations")
    expected=["dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","is_view","retains_grad","logical_hex","storage_hex"]
    need(plan["original_tensor_fields"]==expected,"all original fourteen fields without projection")
    for f in plan["fixtures"].values():
        need(-(1<<63)<=int(f["ignore_index"])<(1<<63),"entire signed I64 ignore index")
        for v in (f["input"],f["target"]):
            width={0:4,2:8}[v["dtype"]];raw=bytes.fromhex(v["raw_hex"])
            count=v["storage_count"] if "strides" in v else math.prod(v["shape"])
            need(len(raw)==count*width and (v["dtype"]!=2 or v["requires"]==0),"complete original raw typed input")
            if "strides" in v:
                need(len(v["shape"])==len(v["strides"]) and all(n>=0 for n in v["shape"]+v["strides"]) and v["offset"]>=0,"declared full view geometry")
                if math.prod(v["shape"]):need(v["offset"]+sum((n-1)*s for n,s in zip(v["shape"],v["strides"]))<count,"entire physical view extent")
    need(all(plan[k] is False for k in ("host_expected_numeric_values_computed","fixed_Torch_reference_executed","native_executed")),"inputs have no generated numerical expected values")
    return plan
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated source gate")
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--report",type=Path,required=True);a=p.parse_args()
    raw=read(HERE/"source-index.json");lock=json.loads(raw)
    need(set(lock["files"])|{"source-index.json"}=={p.name for p in HERE.iterdir()},"all and only full reference sources")
    files={n:read(HERE/n) for n in lock["files"]}
    for n,b in files.items():
        need(pin(b)==lock["files"][n],"whole frozen reference source "+n)
        if n.endswith(".py"):ast.parse(b)
    plan=validate(files);controls=[]
    tests=[("run.py",b"fcntl.flock(lock,fcntl.LOCK_EX)",b"pass"),
           ("run.py",b"after=custody.verify(a.environment,a.environment_sha256)",b"after={}"),
           ("run.py",b"process.execute(command,directory,1200",b"process.execute(command,directory,1199"),
           ("collect.py",b'need(O.main()==0,"actual unchanged eleven predicates")',b"pass"),
           ("collect.py",b'sys.addaudithook(audit)',b"pass"),
           ("observer.py",b'"torch.int64": 2',b'"torch.int64": 0'),
           ("cases.json",b'"expected_case_count": 203',b'"expected_case_count": 202')]
    for n,old,new in tests:
        bad=dict(files);need(old in bad[n],"real bad-source mutation");bad[n]=bad[n].replace(old,new,1)
        try:validate(bad)
        except (ValueError,AssertionError):controls.append(dict(file=n,status="REJECTED"))
        else:raise ValueError("reference source corruption accepted: "+n)
    need(len(controls)==7 and read(HERE/"source-index.json")==raw and all(read(HERE/n)==b for n,b in files.items()),"all seven corruptions and whole input reread")
    result=dict(schema="heptatorch.class-index-ce.fixed-reference-source.v1",status="PASS_COMPLETE_REFERENCE_SOURCE_ONLY",
        inputs={n:pin(b) for n,b in files.items()},source_index=pin(raw),cases=203,cycles=387,native_rejections=12,whole_original_inverses=3,
        complete_original_observer_fields=plan["original_tensor_fields"],negative_controls=controls,Torch_executed=False,native_executed=False)
    with a.report.open("x") as f:f.write(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:result[k] for k in ("status","cases","cycles","native_rejections")}),flush=True)
if __name__=="__main__":main()
