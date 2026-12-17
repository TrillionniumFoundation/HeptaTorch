#!/usr/bin/env python3
"""Materialize the fixed native Half/BFloat16 source and execute two cold builds."""
import ast,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
ROOT=Path("/data/heptatorch-root-half-matmul2789-v1")
PACKET=Path("/data/heptatorch-root-half-matmul2789-v1-source.json")
PACKET_SHA="1153059592cd2cf53ad78a9f536a07da21ff05a5036c6eb15087bb53304819d9"
SOURCE="d1bccbec4311f08cbc1ee7de4878379479da92611d1b42aa8c6e2bcdbf2bd8f8"
PARENT=Path("/data/heptatorch-matmul-rankn-r3-v1/parent-f64-emitted/aggregate.hepta")
PROJECT=Path("/data/heptatorch-root26f138-r33-native2743/new2743/project")
COMPILER=Path("/data/heptatorch-root26f138-r33-native2743/new2743/paired/native-first/toolchain/stack-module-compiler")
LINKER=Path("/data/heptatorch-root26f138-r33-native2743/new2743/paired/native-first/toolchain/stack-linker-session")
SUPERVISOR=Path("/data/heptatorch-native2774-v12-retained160-candidate-v1/supervisor/process.py")
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),blob=hashlib.sha1(("blob "+str(len(raw))+"\0").encode()+raw).hexdigest())
def save(path,value):
    with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2)+"\n")
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated launcher")
    raw=PACKET.read_bytes();need(pin(raw)["sha256"]==PACKET_SHA,"whole frozen source packet")
    packet=json.loads(raw);need(len(packet["files"])==9,"exact all source files")
    need(hashlib.sha256(PARENT.read_bytes()).hexdigest()=="7e705dbbde2821c274bb280577ad750c7591ca08ab553cd59b6b193468550147","exact entire previously emitted parent")
    need(hashlib.sha256(SUPERVISOR.read_bytes()).hexdigest()=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523","whole original process supervisor")
    ROOT.mkdir(parents=True,exist_ok=False);source=ROOT/"source";source.mkdir()
    identities={}
    for name,row in packet["files"].items():
        need(Path(name).name==name and name not in (".",".."),"single-level exact source path")
        b=row["text"].encode();need(pin(b)=={k:row[k] for k in ("bytes","sha256","blob")},"all complete source bytes")
        if name.endswith(".py"):ast.parse(b,filename=name)
        p=source/name;p.write_bytes(b);p.chmod(row["mode"])
        need(p.read_bytes()==b and stat.S_IMODE(p.stat().st_mode)==row["mode"],"source bytes and mode")
        identities[name]={**pin(b),"mode":row["mode"]}
    config=json.loads((source/"build-dependencies.json").read_bytes())
    for name,expected in config["project_inputs"].items():
        need({k:pin((PROJECT/name).read_bytes())[k] for k in ("bytes","sha256")}==expected,"all original portable dependencies")
    for path,key in ((COMPILER,"compiler"),(LINKER,"linker_image16")):
        need({k:pin(path.read_bytes())[k] for k in ("bytes","sha256")}==config[key],"whole native tool")
    save(ROOT/"source-materialization.json",dict(status="PASS_COMPLETE_SOURCE_MATERIALIZATION",files=identities,packet=pin(raw),parent=pin(PARENT.read_bytes())))
    spec=importlib.util.spec_from_file_location("half_matmul_exact_original_supervisor",SUPERVISOR)
    process=importlib.util.module_from_spec(spec);spec.loader.exec_module(process)
    (ROOT/"cold-process").mkdir()
    argv=[sys.executable,"-I","-S","-B",str(source/"build.py"),"--project",str(PROJECT),"--parent",str(PARENT),
          "--compiler",str(COMPILER),"--linker-image16",str(LINKER),"--output",str(ROOT/"paired"),"--timeout","1800"]
    receipt=process.execute(argv,ROOT/"cold-process",3000,cwd=ROOT,mirror_stderr=True)
    save(ROOT/"actual-cold-receipt.json",receipt)
    good=receipt.get("started") is True and receipt.get("exit_code")==0 and receipt.get("stdout_EOF") is True and receipt.get("stderr_EOF") is True and receipt.get("stderr_bytes")==0 and receipt.get("forced_cleanup") is False and not any(receipt.get(k) for k in ("timed_out","execution_error","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"))
    need(good,"actual paired builder completed with original full streams")
    paired_raw=(ROOT/"paired/report.json").read_bytes();paired=json.loads(paired_raw)
    need(paired["status"]=="PASS_TYPED_MATMUL2789_PAIRED_COLD_BUILD_ONLY" and paired["source"]["sha256"]==SOURCE
         and paired["functions"]==2789 and paired["complete_products_identical"] and paired["complete_parent_inverse"]
         and paired["all_inputs_unchanged"],"complete exact source and every cold product")
    summary=dict(status="PASS_ACTUAL_TYPED_MATMUL2789_PAIRED_COLD_ONLY",source_sha256=SOURCE,
       native_sha256=paired["native_sha256"],functions=2789,paired_report=pin(paired_raw),
       products=paired["paired_artifacts"],units_each=paired["builds"]["native-first"]["units"],
       root=str(ROOT),actual_receipt=receipt,native_tensor_executed=False,Torch_executed=False,
       numeric_qualification=False,full_pytorch_rewrite_complete=False)
    save(ROOT/"report.json",summary)
    print(json.dumps({k:summary[k] for k in ("status","source_sha256","native_sha256","functions","products","units_each")},sort_keys=True),flush=True)
if __name__=="__main__":main()
