#!/usr/bin/env python3
"""Live source/build-bound supervision and terminal closure for activation gates."""
import argparse
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import signal
import stat
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
COMMON = "05c1fe6b1dfe7ca3f6b201c93fcd1411c1ec958805a640906f4c3ec4e0b41477"
PROFILE = "6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"
CUSTODY = "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
STRICT = "83758dc6f15982d5004419ef7d60ef0c455b703fc1c05a809dbf3d3771fd3539"
HELPERS = "9f5996a4020a146b441ecdc4340f3c9b88ffca2bb3abca42f421cfed359496e7"
FROZEN_SUPERVISOR = "7656dc6797c75b68a5df7294edeb6f4168e1fe6aa913cdb14fed734d0e1e02bd"
PROCESS_SCHEMA = "heptatorch.activation-matrix.reference-intent.v1"
SPEC_SCHEMA = "heptatorch.activation-matrix.execution-spec.v1"
CLEAN = dict(PATH="/bin:/usr/bin", LANG="C.UTF-8", LC_ALL="C.UTF-8",
             ATEN_CPU_CAPABILITY="avx2", OMP_NUM_THREADS="1",
             MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")


def bootstrap():
    path = ROOT/"tools/current_runtime/hard_sigmoid_swish_layout_f32/capture_common.py"
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != COMMON:
        raise ValueError("entire fixed input-binding support")
    spec = importlib.util.spec_from_file_location("activation_physical_binding_support",path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module


support=bootstrap()
Inputs,encoded,load,need,parse,regular,save_new,sha,write_new = (
    getattr(support,name) for name in
    ("Inputs","encoded","load","need","parse","regular","save_new","sha","write_new"))

def identity(path):
    return regular(Path(path).resolve(strict=True))[1]


def process(directory,argv,environment,timeout,custody,schema):
    directory.mkdir()
    supervisor=custody.actual_process(Path(__file__).resolve(),include_environment=False)
    supervisor['name']='supervisor'
    for name,row in (('supervisor-python.bin',supervisor['python']),('supervisor-script.py',supervisor['script'])):
        raw=regular(row['path'],row['sha256'])[0]
        need(len(raw)==row['bytes'],'complete original supervisor snapshot')
        write_new(directory/name,raw)
    intent=dict(schema=schema,argv=argv,cwd=str(ROOT),environment=environment,timeout_seconds=timeout,
        python=identity(argv[0]),script=identity(argv[3] if argv[2]=='-B' else argv[4]),
        supervisor=supervisor,started=False,stdout_EOF=False,stderr_EOF=False)
    save_new(directory/'intent.json',intent)
    started=time.monotonic()
    child=subprocess.Popen(argv,cwd=ROOT,env=environment,stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
    timed_out=False
    try:
        stdout,stderr=child.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out=True
        os.killpg(child.pid,signal.SIGTERM)
        try:
            stdout,stderr=child.communicate(timeout=5)
        except subprocess.TimeoutExpired:
            os.killpg(child.pid,signal.SIGKILL)
            stdout,stderr=child.communicate()
    write_new(directory/'runner.stdout',stdout)
    write_new(directory/'runner.stderr',stderr)
    row=dict(intent,started=True,pid=child.pid,exit_code=child.returncode,timed_out=timed_out,
        forced_cleanup=timed_out,seconds=time.monotonic()-started,stdout_EOF=True,stderr_EOF=True,
        stdout_bytes=len(stdout),stdout_sha256=sha(stdout),stderr_bytes=len(stderr),stderr_sha256=sha(stderr))
    if schema=='heptatorch.hard-activation.reference-intent.v1':
        output=Path(argv[argv.index('--output')+1])
        for key,path in (('capture_manifest',output/'capture/manifest.json'),('qualification_report',output/'report.json')):
            row[key]=({k:v for k,v in identity(path).items() if k!='mode'} if path.is_file() else None)
    save_new(directory/'process.json',row)
    need(identity(argv[0])==intent['python'] and identity(intent['script']['path'])==intent['script'],
         'actual child interpreter and script remained unchanged')
    return row



def recheck(output,records):
    for path,row in records.items():
        raw,record=regular(path,row['sha256'])
        need(record=={k:row[k] for k in ('path','bytes','sha256','mode')},'complete original input mode and bytes unchanged')
        snapshot,stored=regular(output/row['snapshot'],row['sha256'])
        need(snapshot==raw and stored['mode']==0o400,'complete original frozen snapshot remains unchanged')




def digest(value):
    return isinstance(value,str) and len(value)==64 and all(c in "0123456789abcdef" for c in value)


def source_role(row):
    need(isinstance(row,dict) and set(row)=={"path","sha256"} and digest(row["sha256"]),
         "exact frozen source role")
    spelling=row["path"]
    need(isinstance(spelling,str),"text source path")
    path=PurePosixPath(spelling)
    need(str(path)==spelling and not path.is_absolute() and "\\" not in spelling
         and not {"",".",".."} & set(path.parts), "canonical repository source role")
    return ROOT/path


def flag(argv,name):
    need(argv.count(name)==1 and argv.index(name)+1<len(argv),"one required child flag: "+name)
    return argv[argv.index(name)+1]


def validate_spec(spec,output):
    need(isinstance(spec,dict) and set(spec)=={"schema","label","kind","argv","environment",
         "timeout_seconds","qualifier","qualifier_sha_argument","source_callback","preload_sources",
         "additional_sources","builds","source_sha256","native_sha256","functions",
         "expected_report_fields"} and spec["schema"]==SPEC_SCHEMA,"exact supervised execution spec")
    need(isinstance(spec["label"],str) and spec["label"] and len(spec["label"])<160,
         "one bounded execution label")
    need(spec["kind"] in ("main","lifecycle","backward-resource","scalar-refusal"),
         "explicit bounded activation gate kind")
    need(digest(spec["source_sha256"]) and digest(spec["native_sha256"])
         and type(spec["functions"]) is int and spec["functions"]>0,"exact native target")
    need(type(spec["timeout_seconds"]) is int and 1<=spec["timeout_seconds"]<=172800,
         "explicit bounded whole worker timeout including lock wait")
    output=Path(output)
    need(output.is_absolute() and output.resolve()==output and not output.is_relative_to(ROOT),
         "canonical external evidence destination")
    argv=spec["argv"]
    need(isinstance(argv,list) and len(argv)>=4 and all(isinstance(x,str) and x and "\0" not in x for x in argv)
         and Path(argv[0]).is_absolute() and argv[1:3]==["-I","-B"],
         "actual isolated unoptimized Python child argv")
    qualifier=source_role(spec["qualifier"])
    need(argv[3]==str(qualifier),"the exact pinned qualifier is the actual child script")
    source_role(spec["source_callback"])
    need(spec["source_callback"]["path"].endswith(".py"),"Python whole-source inverse callback")
    need(spec["qualifier_sha_argument"] in
         ("--expected-qualifier-sha256","--expected-resource-qualifier-sha256","--expected-scalar-qualifier-sha256")
         and flag(argv,spec["qualifier_sha_argument"])==spec["qualifier"]["sha256"],
         "the child receives its own complete frozen source identity")
    need(flag(argv,"--output")==str(output/"qualification"),"one exact fresh child output")
    need(Path(flag(argv,"--oracle-lock")).is_absolute(),"explicit shared oracle lock path")
    need(spec["environment"]==dict(CLEAN,TORCHINDUCTOR_CACHE_DIR=str(output/"qualification/torchinductor-cache")),
         "exact strict single-thread AVX2 environment")
    builds=spec["builds"]
    need(isinstance(builds,list) and len(builds)==2,"both actual cold builds required")
    for item in builds:
        need(isinstance(item,dict) and set(item)=={"directory","sha256"}
             and Path(item["directory"]).is_absolute() and digest(item["sha256"]),
             "explicit complete build receipt identity")
    need(builds[0]["directory"]!=builds[1]["directory"],"distinct two-cold directories")
    for name,value in (("--build",builds[0]["directory"]),("--second-build",builds[1]["directory"]),
        ("--expected-first-build-sha256",builds[0]["sha256"]),
        ("--expected-second-build-sha256",builds[1]["sha256"])):
        need(flag(argv,name)==value,"actual child uses the admitted pair: "+name)
    seen={spec["qualifier"]["path"],spec["source_callback"]["path"]}
    for group in ("preload_sources","additional_sources"):
        need(isinstance(spec[group],list),"complete explicit source roles")
        for item in spec[group]:
            source_role(item)
            need(item["path"] not in seen,"one source identity per explicit role")
            seen.add(item["path"])
            if group=="preload_sources":
                need(item["path"].endswith(".py"),"preloaded source-only module")
    expected=spec["expected_report_fields"]
    need(isinstance(expected,dict) and all(isinstance(k,str) and k for k in expected)
         and isinstance(expected.get("schema"),str) and isinstance(expected.get("status"),str)
         and expected["status"].startswith("PASS"),"explicit expected scoped child report")
    return spec


def frozen_process_proof(inputs):
    old_path=ROOT/"tools/current_runtime/canonical1009_activations/run_hard1044_v2.py"
    old=inputs.bind(old_path,FROZEN_SUPERVISOR).decode()
    current=inputs.bind(Path(__file__).resolve()).decode()
    def definitions(text):
        tree=ast.parse(text)
        return {node.name:ast.get_source_segment(text,node) for node in tree.body
                if isinstance(node,ast.FunctionDef)}
    left,right=definitions(old),definitions(current)
    need(all(left[name]==right[name] for name in ("identity","process","recheck")),
         "entire frozen live-intent, PID, timeout, doubleEOF and input-recheck definitions")
    return dict(frozen_supervisor_sha256=FROZEN_SUPERVISOR,
        definitions=["identity","process","recheck"],whole_definition_bytes_identical=True)


def freeze_inputs(output,inputs):
    destination=output/"inputs"
    destination.mkdir()
    records={}
    for spelling,row in sorted(list(inputs.files.items())):
        raw=inputs.bind(Path(spelling),row["sha256"])
        snapshot=destination/(row["sha256"]+".bin")
        if not snapshot.exists():write_new(snapshot,raw,0o400)
        need(regular(snapshot,row["sha256"])[0]==raw,"entire immutable pre-spawn input snapshot")
        records[spelling]=dict(row,snapshot=str(snapshot.relative_to(output)))
    save_new(output/"input-manifest.json",dict(schema="heptatorch.activation-matrix.frozen-inputs.v1",
                                             files=records))
    recheck(output,records)
    return records


def census(directory):
    need(directory.is_dir() and not directory.is_symlink(),"physical actual child output directory")
    files={}
    directories=[]
    for path in sorted(directory.rglob("*")):
        relative=path.relative_to(directory).as_posix()
        value=path.lstat()
        need(not path.is_symlink() and path.resolve(strict=True)==path,
             "no symlink in actual child evidence")
        if stat.S_ISDIR(value.st_mode):
            directories.append(relative)
        else:
            need(stat.S_ISREG(value.st_mode),"no special entity in actual child evidence")
            raw,row=regular(path)
            files[relative]={key:row[key] for key in ("bytes","sha256","mode")}
    need("report.json" in files or "failure.json" in files,
         "actual worker terminal report or failure evidence exists")
    return dict(files=files,directories=directories,file_count=len(files),
                bytes=sum(row["bytes"] for row in files.values()))


def bind_child_sources(target,frozen):
    manifest=parse(regular(target/"source-input-manifest.json")[0])
    need(isinstance(manifest,dict) and manifest,"actual child source/build inventory")
    for spelling,row in manifest.items():
        need(spelling in frozen,"every executed child source/build entity was frozen before spawning: "+spelling)
        previous=frozen[spelling]
        need(all(row[key]==previous[key] for key in ("bytes","sha256","mode")),
             "actual child input has the exact pre-spawn byte/mode identity")
        relative=PurePosixPath(row["snapshot"])
        need(not relative.is_absolute() and not {"",".",".."} & set(relative.parts)
             and str(relative)==row["snapshot"],"canonical child snapshot role")
        raw,metadata=regular(target/relative,row["sha256"])
        need(len(raw)==row["bytes"] and metadata["mode"]==0o400,
             "entire original worker input snapshot")
    return dict(child_source_files=len(manifest),all_child_inputs_prebound=True,
                source_manifest_sha256=sha(regular(target/"source-input-manifest.json")[0]))


def run(args):
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize and "torch" not in sys.modules,"isolated stdlib-only live supervisor")
    args.output=args.output.absolute()
    args.spec=args.spec.absolute()
    inputs=Inputs()
    inputs.bind(Path(__file__).resolve(),args.expected_supervisor_sha256)
    spec=validate_spec(parse(inputs.bind(args.spec,args.expected_spec_sha256)),args.output)
    need(not args.output.exists(),"fresh supervisor and child evidence directories")
    args.output.mkdir(parents=True)
    sys.pycache_prefix=str(args.output/"NO_BYTECODE_CACHE")
    custody=load(ROOT/"tests/pinned_reference_custody.py","activation_live_custody",CUSTODY,inputs)
    profile_module=load(ROOT/"tools/current_runtime/successor_admission/profile.py",
                        "activation_live_physical_pair",PROFILE,inputs)
    project=load(source_role(spec["source_callback"]),"activation_live_source_inverse",
                 spec["source_callback"]["sha256"],inputs)
    builds=spec["builds"]
    profile,admission=profile_module.admit_pair(Path(builds[0]["directory"]),Path(builds[1]["directory"]),
        project.verify_source,expected_build_sha256=(builds[0]["sha256"],builds[1]["sha256"]),bind=inputs.bind)
    need(profile["source_sha256"]==spec["source_sha256"] and profile["native_sha256"]==spec["native_sha256"]
         and profile["functions"]==spec["functions"],"full actual cold pair and source ancestry match spec")
    strict=load(ROOT/"tools/current_runtime/parameterized_elu_layout_f32/qualify.py",
                "activation_live_strict_custody",STRICT,inputs)
    helper=load(ROOT/"tools/current_runtime/empty_saved_view_lifetime/qualify.py",
                "activation_live_capture_helpers",HELPERS,inputs)
    ctx=helper.helpers()
    qualifier=load(source_role(spec["qualifier"]),"activation_live_child_source",
                   spec["qualifier"]["sha256"],inputs)
    preloaded=[]
    for index,row in enumerate(spec["preload_sources"]):
        preloaded.append(load(source_role(row),"activation_preloaded_%d"%index,row["sha256"],inputs))
    for row in spec["additional_sources"]:inputs.bind(source_role(row),row["sha256"])
    for path,raw in helper.witness.source_inventory(
        [project,profile_module,strict,helper,custody,qualifier,*preloaded,*ctx["modules"],
         *list(sys.modules.values())]).items():
        need(inputs.bind(path,sha(raw))==raw,"every source-only executed producer/helper")
    inputs.bind(ROOT/"tests/pytorch_oracle.py",strict.ORACLE)
    inputs.bind(ROOT/"compatibility/pytorch-oracle-lock.json",strict.LOCK)
    inputs.bind(Path(spec["argv"][0]).resolve(strict=True))
    inputs.bind(Path(sys.executable).resolve(strict=True))
    control_flow=frozen_process_proof(inputs)
    need(not any(name=="torch" or name.startswith("torch.") for name in sys.modules),
         "supervisor preflight never imports Torch")
    frozen=freeze_inputs(args.output,inputs)
    save_new(args.output/"preflight.json",dict(status="PASS_SOURCE_AND_TWO_COLD_ONLY",
        label=spec["label"],kind=spec["kind"],source_sha256=spec["source_sha256"],
        native_sha256=spec["native_sha256"],functions=spec["functions"],
        spec_sha256=args.expected_spec_sha256,complete_two_cold_admission=admission,
        frozen_inputs=len(frozen),original_process_controls=control_flow,numerical_qualification_transferred=False))
    print(json.dumps(dict(stage=spec["label"],status="STARTING_FROZEN_WORKER",
         oracle_lock_owned_by_child=True,timeout_includes_lock_wait=True)),flush=True)
    worker=process(args.output/"execution",spec["argv"],spec["environment"],spec["timeout_seconds"],
                   custody,PROCESS_SCHEMA)
    target=args.output/"qualification"
    terminal_census=census(target)
    save_new(args.output/"terminal-evidence.json",dict(
        schema="heptatorch.activation-matrix.terminal-evidence.v1",root="qualification",
        created_after_worker_exit=True,worker_pid=worker["pid"],worker_exit_code=worker["exit_code"],
        stdout_EOF=worker["stdout_EOF"],stderr_EOF=worker["stderr_EOF"],**terminal_census))
    recheck(args.output,frozen)
    worker_ok=(worker["exit_code"]==0 and not worker["timed_out"] and not worker["forced_cleanup"]
               and worker["stdout_EOF"] and worker["stderr_EOF"] and worker["stderr_bytes"]==0)
    report=parse(regular(target/"report.json")[0]) if (target/"report.json").is_file() else None
    if worker_ok:
        need(report is not None and all(report.get(key)==value for key,value in spec["expected_report_fields"].items())
             and report["source_sha256"]==spec["source_sha256"] and report["native_sha256"]==spec["native_sha256"],
             "actual scoped child report matches the predeclared fields and exact image")
        source_binding=bind_child_sources(target,frozen)
        reference=parse(regular(target/"reference-capsule/reference-inputs.json")[0])["actual_process"]
        need(reference["pid"]==worker["pid"] and
             all(reference["script"][key]==worker["script"][key] for key in ("path","bytes","sha256"))
             and all(reference["python"][key]==worker["python"][key] for key in ("path","bytes","sha256")),
             "strict reference custody belongs to this actual spawned child/interpreter/qualifier")
    else:
        source_binding=None
    need(census(target)==terminal_census,"whole actual child file/directory census unchanged after binding")
    need(not Path(sys.pycache_prefix).exists(),"no unbound Python bytecode cache")
    status="PASS_SUPERVISED_ACTUAL_WORKER_ONLY" if worker_ok else "SEALED_ACTUAL_WORKER_FAILURE"
    seal=dict(schema="heptatorch.activation-matrix.live-seal.v1",status=status,label=spec["label"],kind=spec["kind"],
        source_sha256=spec["source_sha256"],native_sha256=spec["native_sha256"],functions=spec["functions"],
        spec_sha256=args.expected_spec_sha256,
        execution_sha256=sha(regular(args.output/"execution/process.json")[0]),
        intent_sha256=sha(regular(args.output/"execution/intent.json")[0]),
        terminal_evidence_sha256=sha(regular(args.output/"terminal-evidence.json")[0]),
        input_manifest_sha256=sha(regular(args.output/"input-manifest.json")[0]),
        actual_child_pid=worker["pid"],actual_child_exit_code=worker["exit_code"],
        all_inputs_unchanged=True,complete_terminal_evidence_census=True,
        created_by_original_live_supervisor=True,source_binding=source_binding,
        independent_physical_readback_completed=False,numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    save_new(args.output/"seal.json",seal)
    print(json.dumps({key:seal[key] for key in ("status","label","source_sha256","native_sha256",
         "actual_child_pid","actual_child_exit_code")}),flush=True)
    need(worker_ok,"actual worker failed; complete terminal failure evidence remains sealed")
    return seal


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec",type=Path,required=True)
    parser.add_argument("--expected-spec-sha256",required=True)
    parser.add_argument("--expected-supervisor-sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    try:run(args)
    except BaseException:
        if args.output.is_dir() and not (args.output/"supervisor-failure.json").exists():
            save_new(args.output/"supervisor-failure.json",dict(status="FAIL",
                traceback=traceback.format_exc(),numerical_qualification_transferred=False))
        raise


if __name__=="__main__":main()
