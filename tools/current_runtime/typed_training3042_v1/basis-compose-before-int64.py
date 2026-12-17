#!/usr/bin/env python3
"""Reconstruct the integrated typed and partial-backward runtime from its checkout."""
import argparse,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
BASE="tools/current_runtime/typed_training2971_v1"
BASE_PROFILE="f96fbaed4c041ac4333d61458816a37899f187259aae4e2cb7fdadd2ecf08016"
BASE_COMPOSER="9e062d9e35a6aa77cb60c4595701e6e059cf1e843ac080451c0412c97596af8b"
GRAFT="671c03bd61452b2155183f3e967c0135c376b32dcb6df13e94972a39f29b9431"
INPUT_MANIFEST="20661f674a9cd1c5d63234fb377c64fb7b08a50b42410b4e1ab50389131cc9fc"
PROCESS="tools/current_runtime/combined_matmul2806_v1/leaf/process.py"
PROCESS_SHA="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
PARENT={"bytes":9709380,"sha256":"e5678a0dce4cf6c7d7db67fc0b369532eab7b779233ff9f4208365e573a540fa"}
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 p=Path(path);a=p.lstat()
 need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary original source input")
 raw=p.read_bytes();b=p.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable whole source input")
 return raw
def dump(path,value):
 with Path(path).open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def module(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"use isolated Python -I -S -B")
 p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 p.add_argument("--output",type=Path,required=True)
 a=p.parse_args();inputs={}
 def bind(path,want=None):
  path=Path(path);raw=read(path);identity=pin(raw)
  if isinstance(want,str):need(identity["sha256"]==want,"whole fixed source SHA "+str(path))
  elif want is not None:need(identity==want,"whole fixed source identity "+str(path))
  need(path.resolve(strict=True).is_relative_to(ROOT),"complete checkout source input")
  key=str(path.resolve(strict=True))
  need(key not in inputs or inputs[key]==identity,"previously bound whole source")
  inputs[key]=identity;return raw
 bind(Path(__file__))
 bind(HERE/"graft.py",GRAFT)
 lock=json.loads(bind(HERE/"inputs.json",INPUT_MANIFEST))
 profile=json.loads(bind(ROOT/BASE/"profile.json",BASE_PROFILE))
 bind(ROOT/BASE/"compose.py",BASE_COMPOSER)
 need(profile["functions"]==2971 and profile["source_sha256"]==PARENT["sha256"] and profile["composer_sha256"]==BASE_COMPOSER,"complete exact original2971 profile")
 for name,want in {**profile["source_pins"],**lock["files"]}.items():
  need(not Path(name).is_absolute() and ".." not in Path(name).parts,"bounded repository input")
  bind(ROOT/name,want)
 bind(ROOT/PROCESS,PROCESS_SHA)
 output=a.output.resolve();output.mkdir(parents=True,exist_ok=False)
 supervisor=module("training3042_source_supervisor",ROOT/PROCESS)
 log=output/"processes/base2971";log.mkdir(parents=True,exist_ok=False)
 argv=[sys.executable,"-I","-S","-B",str(ROOT/BASE/"compose.py"),"--output",str(output/"base2971")]
 dump(log/"request.json",dict(argv=argv,cwd=str(ROOT),timeout_seconds=600,original_supervisor_sha256=PROCESS_SHA))
 receipt=supervisor.execute(argv,log,600,cwd=ROOT,mirror_stderr=True)
 dump(output/"base2971-process-receipt.json",receipt)
 need(receipt["argv"]==argv and receipt["started"] is True and receipt["exit_code"]==0 and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True and receipt["stderr_bytes"]==0 and receipt["forced_cleanup"] is False and not any(receipt.get(k) for k in ("timed_out","execution_error","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"complete original2971 composer actually succeeded")
 for channel in ("stdout","stderr"):
  need(pin(read(log/("runner."+channel)))==dict(bytes=receipt[channel+"_bytes"],sha256=receipt[channel+"_sha256"]),"complete original source process stream")
 need(json.loads(read(log/"runner.json"))==receipt,"complete original process receipt")
 parent=read(output/"base2971/aggregate.hepta");base=json.loads(read(output/"base2971/source-admission.json"))
 need(pin(parent)==PARENT and base["source"]==PARENT and base["functions"]==2971,"complete actual2971 reconstructed source")
 for key,want in profile["admission_required_fields"].items():
  need(type(base.get(key)) is type(want) and base[key]==want,"original2971 admission "+key)
 for path,want in base["inputs"].items():bind(Path(path),want)
 inherited=base["parent_inputs"].copy()
 inherited[str(output/"base2971/aggregate.hepta")]=PARENT
 inherited[str(output/"base2971/source-admission.json")]=pin(read(output/"base2971/source-admission.json"))
 graft=module("training3042_full_graft",HERE/"graft.py")
 source,report=graft.generate(parent,ROOT)
 need(report["functions"]==3042 and report["complete_parent_inverse"] is True and report["all3032_original_typed_functions_unchanged"] is True and report["all10_original_partial_bodies_unchanged"] is True,"whole integrated source admission")
 for path,want in report["inputs"].items():bind(Path(path),want)
 for path,want in {**inputs,**inherited}.items():need(pin(read(path))==want,"every original and reconstructed input unchanged")
 (output/"aggregate.hepta").write_bytes(source)
 report.update(schema="heptatorch.unified-training3042.source.v1",status="PASS_UNIFIED_TRAINING3042_SOURCE_ONLY",source_sha256=pin(source)["sha256"],all_new_direct_call_arities_verified=True,snapshot_source_rejoined_exactly=base["snapshot_source_rejoined_exactly"],snapshot_subject=base["snapshot_subject"],snapshot_parts=base["snapshot_parts"],inherited_snapshots=base["inherited_snapshots"],original_composer_reexecuted=True,all_original_source_gates_passed=True,original_composers_reexecuted=base["original_composers_reexecuted"]+["f64_input_accumulation2964_v1","f64_input_layout2970_v1","typed_training3033_v1"],inputs=inputs,parent_inputs=inherited,actual_source_processes=base["actual_source_processes"]+[dict(name="base2971",receipt=receipt)],qualification_scope="complete reconstructed source and lineage; native numerical acceptance requires its own exact image")
 dump(output/"source-admission.json",report)
 print(json.dumps({k:report[k] for k in ("status","functions","source","complete_parent_inverse","all3032_original_typed_functions_unchanged","all10_original_partial_bodies_unchanged")},sort_keys=True),flush=True)
 return 0
if __name__=="__main__":raise SystemExit(main())
