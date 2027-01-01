#!/usr/bin/env python3
import ast,base64,hashlib,importlib.util,io,json,os,resource,signal,time,zipfile,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
PACKAGE=Path("/workspace/library-files/heptatorch-execution-cp175/precision/final96-on-c9a-complete113-v1/package")
ORIGINAL=Path("/workspace/scratch/d5c0a953b5f8/heptatorch-local-cp175/original-artifact-18382311829/candidate-preparation/package/source82/tools/current_runtime/source/runtime.hepta")
def need(x,m):
    if not x: raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def exact(p,w):
    b=p.read_bytes()
    for k,v in w.items():
        if k in ("bytes","sha256","git_blob_sha","sha"):need(pin(b)["git_blob_sha" if k=="sha" else k]==v,"full "+str(p)+"/"+k)
    return b
def main():
    start=time.monotonic();cpu=time.process_time()
    resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(19-os.getpriority(os.PRIO_PROCESS,0))
    out=ROOT/"preflight-v1";out.mkdir(exist_ok=False)
    derivation=json.loads((ROOT/"controls/COMPLETE_WORKER_DERIVATION.json").read_bytes())
    worker=exact(ROOT/"controls/CHECK_PUBLIC_FINAL_AF72.py",dict(bytes=24738,sha256="550c118b22c93f7b0c241f43bb3a19c1178bc77ae5159d4521b952be459ce46b"))
    old=exact(ROOT/"frozen/CHECK_PUBLIC.v9.py",derivation["original"])
    need(old.decode()==derivation["original"]["complete_source"] and worker.decode()==derivation["candidate"]["complete_source"],"full worker relation bodies")
    reconstructed=old.decode()
    for e in derivation["edits"]:
        need(reconstructed.count(e["from"])==1,"one forward edit");reconstructed=reconstructed.replace(e["from"],e["to"])
    need(reconstructed==worker.decode(),"whole forward")
    for e in reversed(derivation["edits"]):
        need(reconstructed.count(e["to"])==1,"one reverse edit");reconstructed=reconstructed.replace(e["to"],e["from"])
    need(reconstructed==old.decode(),"whole reverse")
    old_ast=ast.parse(old);new_ast=ast.parse(worker)
    old_funcs={n.name:ast.get_source_segment(old.decode(),n) for n in ast.walk(old_ast) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
    new_funcs={n.name:ast.get_source_segment(worker.decode(),n) for n in ast.walk(new_ast) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
    preserved=sorted(set(old_funcs)-{"main"})
    for name in preserved:need(old_funcs[name]==new_funcs[name],"complete retained worker function "+name)
    runner=exact(ROOT/"controls/RUN_STAGE_TOTAL_CPU.py",dict(bytes=3688,sha256="46746aaef96ae382e5090b61f9c1de3a84de6afdca58a71e7ec8224439fb59c4"))
    ast.parse(runner)
    sr=json.loads((ROOT/"controls/COMPLETE_SUPERVISOR_DERIVATION.json").read_bytes())
    original_runner=exact(ROOT/"frozen/RUN_STAGE.py",sr["original"])
    need(original_runner.decode()==sr["original"]["complete_source"] and runner.decode()==sr["candidate"]["complete_source"],"complete supervisor endpoints")
    restored=runner.decode()
    for e in reversed(sr["edits"]):
        need(restored.count(e["to"])==1,"one supervisor inverse");restored=restored.replace(e["to"],e["from"])
    need(restored==original_runner.decode(),"whole supervisor inverse")
    spec=importlib.util.spec_from_file_location("new_final_worker",ROOT/"controls/CHECK_PUBLIC_FINAL_AF72.py");w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
    a=type("Args",(),{})();a.package=PACKAGE;a.original=ORIGINAL;a.candidate=PACKAGE/"source82/tools/current_runtime/source/runtime.hepta";a.vm=ROOT/"frozen/ORIGINAL_SOURCE_VM.py";a.cases=ROOT/"frozen/CASES.json"
    bindings=w.bind_final_inputs(a)
    old_source=w.source(w.fixed(a.original,w.OLD),4483);new_source=w.source(w.fixed(a.candidate,w.NEW),4524)
    need(set(old_source)<=set(new_source) and len(set(new_source)-set(old_source))==41,"entire original functions plus exact41 new")
    cases=json.loads(a.cases.read_bytes())
    need(len(cases["cases"])==28 and [c["case"] for c in cases["cases"]]==list(range(28)),"complete fixed28")
    index_raw=exact(ROOT/"frozen/REFERENCE_INDEX.json",dict(bytes=30257,sha256="094f2af98f4a7b97db263390f02a973d27f0f189637df2a59e8be58e79f9b6b9"))
    part_raw=exact(ROOT/"frozen/REFERENCE_PART000.json",dict(bytes=126230,sha256="d06566bafffd5dc541f8095d2383d3f9292c8c6d67304fd09b5609d6c50123e5"))
    index=json.loads(index_raw);part=json.loads(part_raw);archive=base64.b64decode(part["content_base64"],validate=True)
    need(pin(archive)==index["ZIP"] and part["offset"]==0 and part["chunk"]==pin(archive),"complete original reference ZIP")
    expected={m["path"]:m for m in index["members"]};need(len(expected)==37,"reference37 members")
    ref=ROOT/"reference";ref.mkdir(exist_ok=False);members=[]
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        need(len(z.infolist())==37 and set(z.namelist())==set(expected),"entire reference ZIP population")
        for name in z.namelist():
            rel=Path(name);need(not rel.is_absolute() and ".." not in rel.parts,"safe reference member")
            b=z.read(name);m=expected[name];q=pin(b)
            need(all(q[k]==m[k] for k in q) and zlib.crc32(b)==m["zip_crc32"]==z.getinfo(name).CRC,"whole reference member "+name)
            p=ref/rel;p.parent.mkdir(parents=True,exist_ok=True)
            with p.open("xb") as f:f.write(b)
            need(p.read_bytes()==b,"reference readback");members.append(dict(path=name,**q))
    rr=json.loads((ref/"actual-v1/result/REPORT.json").read_bytes());tt=json.loads((ref/"actual-v1/process/TERMINAL.json").read_bytes())
    need(rr["status"]=="PASS_ALL_28_ACTUAL_FIXED_TORCH_CASES_ONLY" and len(rr["cases"])==28,"actual original reference")
    need(tt["exit_code"]==0 and tt["stdout_EOF"] and tt["stderr_EOF"] and tt["reaped"] and tt["process_group_gone"] and not tt["timed_out"],"original reference terminal")
    for i,case in enumerate(cases["cases"]):
        b=exact(ref/("actual-v1/result/case-%02d.json"%i),rr["cases"][i]["report"])
        need(json.loads(b)["exact_source_fixture_spec"]==case,"entire reference fixture "+str(i))
    after=w.recheck_final_inputs(bindings);need(after==bindings,"all116 physical bindings")
    elapsed=time.monotonic()-start;used=time.process_time()-cpu;need(elapsed<=15 and used<=10,"original preflight cap")
    report=dict(schema="heptatorch.finalaf72.public28-preflight.v1",status="PASS_SOURCE_BINDINGS_AND_RETAINED_REFERENCE_ONLY",program=pin(Path(__file__).read_bytes()),worker=pin(worker),runner=pin(runner),worker_edits=len(derivation["edits"]),whole_worker_and_supervisor_inverses=True,complete_unchanged_original_functions=preserved,original_runtime_functions=4483,final_runtime_functions=4524,package_files=113,fixed_cases=28,complete_inputs=bindings,reference_ZIP=pin(archive),reference_members=members,new_HIA_executed=False,new_Torch_executed=False,native_executed=False,Owner_qualification=False,elapsed_seconds=elapsed,cpu_seconds=used,observed_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),observed_AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.getpriority(os.PRIO_PROCESS,0))
    (out/"REPORT.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n");signal.alarm(0)
    print(json.dumps(dict(status=report["status"],elapsed_seconds=elapsed,cpu_seconds=used,report=pin((out/"REPORT.json").read_bytes()))))
if __name__=="__main__":main()
