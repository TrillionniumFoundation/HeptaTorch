#!/usr/bin/env python3
"""Record every frozen1032 chained-view refusal on the exact old2398 machine image."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import traceback

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ORIGINAL=HERE.parent/"rankn_strided_autograd_v1/native.py"
ORIGINAL_SHA="d494b1907cd50f4967483ba84f0d7cb1edae8842df0cbf7d94c7420facb81157"
SOURCE="99e4dcf62a115bd1fc757d97c4250f712562e8f523f0a11d7cdb93724412bb5d"
NATIVE="28239c489fee5664dc6d66b98a3b5a4641585228ca3787ede28e8fa8bb8aab95"
POPULATION="6c91b6643fadc12adbddef41cf4d6b24b890d66f177bfa82b3e721dab603d729"
CHECKER=ROOT/"tools/current_runtime/rankn_strided_autograd_fix_v1/recheck.py"
CHECKER_SHA="ff87fb989bed2ac5c5b279232f9342592641bea4ce227a6be31aa3c681752434"


def load(path,name,sha=None):
    raw=path.read_bytes()
    if sha is not None and hashlib.sha256(raw).hexdigest()!=sha:
        raise ValueError("entire original producer: "+str(path))
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if path.read_bytes()!=raw:
        raise ValueError("entire producer changed during import")
    return module


old=load(ORIGINAL,"chain1032_exact_old_native",ORIGINAL_SHA)
s,need=old.s,old.s.need
cases=load(HERE/"cases.py","chain1032_fixed_population")
reader=load(HERE/"reference_rows.py","chain1032_complete_actual_reader")
Runner=old.Runner


def identity(path):
    return reader.identity(Path(path))


def bind(binary,report):
    need(identity(CHECKER)["sha256"]==CHECKER_SHA,"entire exact old2398 complete build reader")
    with tempfile.TemporaryDirectory(prefix="chain1032-baseline-full-build-") as directory:
        output=Path(directory)/"proof.json"
        process=subprocess.run([sys.executable,"-I","-S","-B",str(CHECKER),"--build-report",str(report),
            "--source-sha256",SOURCE,"--native-sha256",NATIVE,"--output",str(output)],
            stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=1800,check=False)
        need(process.returncode==0 and not process.stderr,("full frozen2398 build reader",process.stderr.decode()))
        proof=json.loads(output.read_bytes())
    top=json.loads(report.read_bytes())
    need(top["functions"]==2398 and proof["source_sha256"]==SOURCE and proof["native_sha256"]==NATIVE
         and proof["status"]=="PASS_COMPLETE_STRIDED_AUTOGRAD_FIX_BUILD_RECORD_RECHECK"
         and binary.resolve()==Path(top["builds"]["native-first"]["path"])/"heptatorch"
         and identity(binary)["sha256"]==NATIVE,"exact old2398 complete source and machine image")
    need(proof["counts"]==dict(native_products=272,native_processes=88,
        coordinator_processes=4 if top["parent_mode"]=="provided_exact_2394" else 5),
        "every old2398 cold product and process")
    return dict(functions=2398,source_sha256=SOURCE,native_sha256=NATIVE,
        paired_build_report=identity(report),complete_build_proof=proof)


def direct_expected(state):
    need(len(state["views"])<=1,"old2398 constructed prefix has at most one view")
    view=state["views"][0] if state["views"] else None
    return dict(state,view=view,view_gradient=None if view is None else state["view_gradients"][0],
        relationships=state["relationships"][0] if view is not None else dict(
            view_base_is_leaf=False,view_shares_storage=False,view_and_leaf_version_equal=False))


def execute(run,row,actual):
    need(actual["recipe"]==row and actual["outcome"]["status"]=="success"
         and len(actual["outcome"]["constructions"])==row["chain_depth"]
         and len(actual["outcome"]["backward"])==4
         and all(step["status"]=="success" for step in actual["outcome"]["backward"]),
         "every literal frozen actual chain and backward result")
    label=row["id"]
    leaf=run.call([s.create(row["leaf"]),(202,1,1,s.wire.reference(1))],label+":leaf")[0]["value"]
    seeds=[reply["value"] for reply in run.call([s.create(seed) for seed in row["seeds"]],label+":seeds")]
    owned=[leaf,*seeds]
    initial=old.checked_state(run,row,direct_expected(actual["initial"]),leaf,None,None,owned,owned,label+":initial")
    memory=run.memory(label+":seeds-before")
    memory.population(owned,owned)
    before=[memory.snapshot(seed,leaf) for seed in seeds]
    for value,expected in zip(before,actual["seeds_before"]):
        need(all(value[key]==expected[key] for key in old.observer.VALUES),"every original seed byte and geometry")
    create=old.view_command(leaf,row["views"][0])
    run.call([create,old.BAD_HEADER],label+":first-construction-prefix-rollback",status=7)
    replies=run.call([create,old.command(5,s.wire.reference(1)),old.command(6,s.wire.reference(1))],
        label+":first-construction")
    view=replies[0]["value"]
    owned.append(view)
    first=old.checked_state(run,row,direct_expected(actual["outcome"]["constructions"][0]["after"]),
        leaf,view,None,owned,owned,label+":first-state")
    old.check_wire(first["view"],view,replies[1],replies[2])
    run.call([old.view_command(view,row["views"][1])],label+":second-construction-refused",status=7)
    refused=old.checked_state(run,row,direct_expected(actual["outcome"]["constructions"][1]["before"]),
        leaf,view,None,owned,owned,label+":refused-unchanged-state")
    need(refused==first,"complete old2398 Tensor/Storage/Version state unchanged by the actual refusal")
    after_memory=run.memory(label+":seeds-after")
    after_memory.population(owned,owned)
    after=[after_memory.snapshot(seed,leaf) for seed in seeds]
    need(before==after,"all complete seed Owners unchanged across the real failed request")
    run.call([old.command(7,view),old.command(7,leaf),*[(147,1,5,seed) for seed in seeds]],label+":release")
    run.memory(label+":reclaimed").population([],[])
    run.call([old.command(5,view)],label+":stale-view",status=1)
    return dict(id=row["id"],recipe_sha256=cases.digest(row),actual_reference_sha256=cases.digest(actual),
        status="OBSERVED_OLD2398_CHAIN_CONSTRUCTION_REFUSAL",initial=initial,first_view=first,
        after_refusal=refused,seeds_before=before,seeds_after=after,
        native_opcode=60015,construction_success=1,construction_refusal=1,refused_construction_index=1,
        native_refusal_status=7,actual_construction_status="success",planned_constructions=row["chain_depth"],
        remaining_constructions_not_attempted=row["chain_depth"]-2,backward_not_attempted=4,
        actual_backward_success=4,complete_prefix_rollbacks=1,stale_refusals=1,
        actual_difference=dict(stage="construction",index=1,native_status=7,actual_status="success"),
        all_owners_reclaimed=True,native_executed=True,torch_executed_this_run=False)


def producer_paths():
    paths=set(old.producer_paths())
    paths.update(ROOT/name for name in reader.SOURCE_NAMES)
    paths.update((Path(__file__).resolve(),ORIGINAL,CHECKER,HERE/"cases.py",HERE/"reference.py",
        HERE/"reference_rows.py",HERE/"observe.py",HERE/"observed_rows.py",HERE/"reference-derivation.json"))
    return sorted(paths)


def arguments(parser):
    for name in ("runtime","build-report","reference","output"):
        parser.add_argument("--"+name,type=Path,required=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    arguments(parser)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated complete raw baseline")
    binary,report,reference_dir=(p.resolve(strict=True) for p in (args.runtime,args.build_report,args.reference))
    build=bind(binary,report)
    recipes=cases.cases()
    need(len(recipes)==1032 and cases.digest(recipes)==POPULATION,"all fixed1032 recipes unchanged")
    actual,reference=reader.read(reference_dir,recipes)
    args.output.mkdir(parents=True,exist_ok=False)
    sources={}
    for path in producer_paths():
        relative=path.relative_to(ROOT).as_posix()
        raw=path.read_bytes()
        sources[relative]=dict(bytes=len(raw),sha256=s.sha(raw))
        copied=args.output/"producer"/relative
        copied.parent.mkdir(parents=True,exist_ok=True)
        copied.write_bytes(raw)
        need(identity(copied)==sources[relative],"complete baseline producer copy")
    sessions,failures=[],[]
    completed=0
    with gzip.open(args.output/"cases.jsonl.gz","xb",compresslevel=3) as output:
        for index,(row,observed) in enumerate(zip(recipes,actual)):
            directory=args.output/("case-%04d"%index)
            directory.mkdir()
            run=Runner(binary,directory,owner_cas=True)
            try:
                result=execute(run,row,observed)
                completed+=1
            except BaseException as error:
                extra=None
                try:run.owner("unexpected-baseline-failure-whole-owner")
                except BaseException as capture:extra=repr(capture)
                result=dict(id=row["id"],status="FAIL_BASELINE_CAPTURE",recipe_sha256=cases.digest(row),
                    actual_reference_sha256=cases.digest(observed),error=repr(error),
                    traceback=traceback.format_exc(),owner_capture_error=extra)
                failures.append(dict(id=row["id"],directory=directory.name,error=repr(error)))
            run.finish()
            session=dict(directory=directory.name,frames=run.calls,owner_observations=run.owners,
                rollback_frames=run.rollbacks,exit_code=run.session.exit_code,stdout_EOF=True,
                stderr_EOF=True,owner_storage=run.cas.report())
            sessions.append(session)
            result.update(directory=directory.name,session=session)
            output.write(cases.canonical(result)+b"\n")
            output.flush()
            if (index+1)%64==0 or index+1==len(recipes):
                print(json.dumps(dict(attempted=index+1,completed=completed,planned=len(recipes),capture_failures=len(failures))),flush=True)
    post=bind(binary,report)
    need(post==build and reader.read(reference_dir,recipes)[1]==reference,"whole old image and actual oracle unchanged")
    need(all(identity(ROOT/name)==pin for name,pin in sources.items()),"every original baseline producer unchanged")
    counts=dict(cases_attempted=len(recipes),complete_refusals=completed,actual_construction_success=len(recipes),
        actual_backward_success=4*len(recipes),native_backward_executed=0,capture_failures=len(failures))
    result=dict(schema="heptatorch.chained-as-strided2398.baseline.v1",
        status="OPEN_OLD2398_CHAINED_AS_STRIDED_DIFFERENTIAL" if not failures else "FAIL_COMPLETE_BASELINE_CAPTURE",
        population_sha256=POPULATION,counts=counts,planned_view_constructions=sum(r["chain_depth"] for r in recipes),
        build=build,post_execution_build=post,reference=reference,sources=sources,sessions=sessions,failures=failures,
        complete_cases=identity(args.output/"cases.jsonl.gz"),complete_population_attempted=True,
        frames=sum(x["frames"] for x in sessions),owner_observations=sum(x["owner_observations"] for x in sessions),
        rollback_frames=sum(x["rollback_frames"] for x in sessions),native_executed=True,
        actual_torch_differential=True,actual_torch_executed_this_run=False,
        original_tensor_arithmetic_predicates_unchanged=True,host_tensor_arithmetic=False,
        old2398_sources_modified=False,old2398_failure_relabelled_as_success=False,
        native_chained_autograd_qualified=False,full_pytorch_rewrite_complete=False)
    (args.output/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps({key:result[key] for key in ("status","counts","frames","owner_observations","rollback_frames")}),flush=True)
    need(not failures,"all original population baseline rows captured completely")


if __name__=="__main__":
    main()
