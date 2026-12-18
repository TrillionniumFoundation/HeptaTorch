#!/usr/bin/env python3
"""Finite controls for the factory3485 source consumer. No HIA/native/Torch."""
import argparse,ast,hashlib,importlib.util,json,os,sys,traceback
from pathlib import Path

def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--repository",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    root=a.repository; package=root/"repository/tools/current_runtime/portable_f64_factory3485_source_v1"
    K=load(root/"fixed-e891-cold/custody.py","factory3485_controls_original_custody")
    R=K.load(package/"replay.py","factory3485_controls_readback")
    C=K.load(package/"common.py","factory3485_controls_common")
    S=K.load(package/"support.py","factory3485_controls_support")
    producer=root/"fixed-producer";writers=root/"fixed-writers"
    inputs={str(q):K.read(q)[1] for q in [Path(__file__).resolve(),root/"fixed-e891-cold/custody.py",root/"fixed-support/support-admission.py",*(package/n for n in C.CODE_FILES),*producer.glob("*.py"),*writers.glob("*.py")]}
    positives=[];negatives=[]
    def yes(name,value):
        K.need(bool(value),"positive "+name)
        positives.append({"name":name,"passed":True})
    def no(name,call):
        error=None
        try:call()
        except (AssertionError,ValueError,KeyError,TypeError,FileNotFoundError) as exc:error={"type":type(exc).__name__,"message":str(exc)}
        K.need(error is not None,"must reject "+name)
        negatives.append({"name":name,"rejected":True,"observed_error":error})
    inverses={}
    for name in ("source.py","fixture_routes.py","source_relations.py","fixture_controls.py","dispatch_domain.py"):
        raw=K.read(producer/name)[0];derived,proof=R.adapt(K,raw,name)
        inverse=derived
        for row in reversed(proof["edits"]):
            at=row["offset"];new=row["new"].encode();old=row["old"].encode()
            K.need(inverse[at:at+len(new)]==new,"entire inverse slice")
            inverse=inverse[:at]+old+inverse[at+len(new):]
        yes("complete original CLI inverse "+name,inverse==raw)
        inverses[name]=proof
    raw=K.read(producer/"source.py")[0]
    no("absent output assignment anchor",lambda:R.adapt(K,raw.replace(b"args=parser.parse_args()",b"args=parser.parse_args([])"),"source.py"))
    no("duplicate output assignment anchor",lambda:R.adapt(K,raw+ b"\n    args=parser.parse_args()\n","source.py"))
    no("unrecognized producer",lambda:R.adapt(K,raw,"invented.py"))
    support_raw=K.read(root/"fixed-support/support-admission.py")[0]
    derived,support=S.derive(K,support_raw)
    yes("complete support inverse preserves seven helper bodies",support["whole_inverse_exact"] and len(support["unchanged_complete_functions"])==7)
    yes("exact eight support literals",len(support["edits"])==8)
    no("support original byte corruption",lambda:S.derive(K,support_raw+b"\n"))
    no("support source-type corruption",lambda:S.derive(K,"text"))
    # Use the original bounded source supervisor, creating real Python children.
    stages={};replays={};fixed=C.fixed(K)["groups"]["producer"]
    commands={
      "writer-routes":[sys.executable,"-I","-S","-B",str(producer/"fixture_routes.py"),"--basis",str(writers),"--output",str(a.output/"writer-output")],
      "writer-controls":[sys.executable,"-I","-S","-B",str(producer/"fixture_controls.py"),"--producer",str(producer/"fixture_routes.py"),"--basis",str(writers),"--derived",str(a.output/"writer-output"),"--output",str(a.output/"writer-controls-output")]
    }
    routes=K.load(producer/"fixture_routes.py","factory3485_controls_original_routes")
    populations={"writer-routes":{v[0] for v in routes.SPECS.values()}|{"source-admission.json"},"writer-controls":{"report.json"}}
    for name,argv in commands.items():
        stages[name]=C.stage(K,argv,root,a.output/"processes"/name)
        directory=Path(argv[-1]);original=K.census(directory)
        original_argv=sys.argv
        replays[name]=R.execute(K,Path(argv[4]),fixed[Path(argv[4]).name],argv,directory,populations[name],K.read(a.output/"processes"/name/"stdout")[0])
        yes("actual complete original Python "+name+" replay",K.same(original,K.census(directory)) and sys.argv is original_argv)
    report=K.parse_json(K.read(a.output/"writer-controls-output/report.json")[0])
    yes("all264 original synthetic writer packets and eight refusals",type(report["packet_vectors"]) is int and report["packet_vectors"]==264 and report["semantic_rejection_count"]==8 and report["native_or_Torch_executed"] is False)
    # Every failure below has its own tiny real output population.
    serial=0
    def one(raw=b"original bytes\n"):
        nonlocal serial
        serial+=1;d=a.output/("tiny-%02d"%serial);d.mkdir()
        K.save(d/"a.bin",raw)
        return d,R.Outputs(K,d,{"a.bin"})
    d,v=one();v.output/"a.bin"
    v.accept(d/"a.bin",b"original bytes\n");yes("one whole file exactly consumed",v.finish()["all_complete_outputs_compared"]==["a.bin"])
    d,v=one();no("wrong complete output bytes",lambda:v.accept(d/"a.bin",b"wrong"))
    d,v=one();v.accept(d/"a.bin",b"original bytes\n");no("duplicate whole output",lambda:v.accept(d/"a.bin",b"original bytes\n"))
    d,v=one();no("unconsumed output",v.finish)
    d,v=one();no("unbound output filename",lambda:v.output/"unknown.bin")
    d,v=one();no("output absolute path",lambda:v.output/"/outside")
    d,v=one();no("output parent traversal",lambda:v.output/"../outside")
    d,v=one();no("unbound output object type",lambda:v.output/True)
    d,v=one();no("write bytearray",lambda:v.accept(d/"a.bin",bytearray(b"original bytes\n")))
    d,v=one();f=v.output/"a.bin";no("nonexclusive file open",lambda:f.open("wb"))
    d,v=one();f=v.output/"a.bin";no("chmod bool",lambda:f.chmod(True))
    d,v=one();f=v.output/"a.bin";no("chmod0600",lambda:f.chmod(0o600))
    d,v=one();no("mkdir nonboolean parents",lambda:v.output.mkdir(parents=1))
    d,v=one();no("mkdir changed mode",lambda:v.output.mkdir(mode=0o700))
    d,v=one();no("missing declared output",lambda:R.Outputs(K,d,{"a.bin","missing.bin"}))
    d,v=one();K.save(d/"extra.bin",b"x");no("extra output file",lambda:R.Outputs(K,d,{"a.bin"}))
    d,v=one();(d/"empty-directory").mkdir();no("extra output directory",lambda:R.Outputs(K,d,{"a.bin"}))
    d,v=one();(d/"a.bin").chmod(0o600);no("actual0600 output mode",lambda:R.Outputs(K,d,{"a.bin"}))
    d,v=one();(d/"a.bin").write_bytes(b"changed\n");no("physical output changed after initial census",lambda:v.accept(d/"a.bin",b"changed\n"))
    d,v=one();yes("exclusive writer consumes full bytes",(lambda f:(f.write(b"original bytes\n"),f.close(),v.finish()))( (v.output/"a.bin").open("xb") ))
    argv=commands["writer-routes"];name="writer-routes";directory=Path(argv[-1]);stdout=K.read(a.output/"processes"/name/"stdout")[0]
    no("wrong original source pin",lambda:R.execute(K,Path(argv[4]),{"bytes":1,"sha256":"0"*64},argv,directory,populations[name],stdout))
    no("wrong original command",lambda:R.execute(K,Path(argv[4]),fixed[Path(argv[4]).name],["wrong",*argv[1:]],directory,populations[name],stdout))
    old=sys.argv
    no("wrong complete original stdout",lambda:R.execute(K,Path(argv[4]),fixed[Path(argv[4]).name],argv,directory,populations[name],stdout+b"x"))
    yes("failure restores caller argv",sys.argv is old)
    module_name="factory3485_readback_fixture_routes"
    sys.modules[module_name]=object()
    try:no("existing replay module identity",lambda:R.execute(K,Path(argv[4]),fixed[Path(argv[4]).name],argv,directory,populations[name],stdout))
    finally:del sys.modules[module_name]
    for path,row in inputs.items():K.need(K.same(K.read(Path(path),row,row["mode"])[1],row),"all complete control inputs unchanged")
    result={"schema":"heptatorch.factory3485.source-consumer-finite-controls.v1","status":"PASS_FINITE_ORIGINAL_WRITER_REPLAY_AND_CUSTODY_CONTROLS_ONLY","positive_count":len(positives),"rejection_count":len(negatives),"positive_controls":positives,"rejection_controls":negatives,"whole_five_CLI_inverses":inverses,"complete_support_inverse":support,"actual_original_source_stages":stages,"actual_original_readbacks":replays,"complete_input_census":inputs,"actual_source_children":2,"HIA_executed":False,"Torch_executed":False,"native_compiler_executed":False,"full3485_source_preparation_executed":False,"full3485_native_qualification":False}
    K.save(a.output/"report.json",result)
    print(json.dumps({k:result[k] for k in ("status","positive_count","rejection_count","actual_source_children","HIA_executed","Torch_executed")},sort_keys=True),flush=True)

if __name__=="__main__":main()

