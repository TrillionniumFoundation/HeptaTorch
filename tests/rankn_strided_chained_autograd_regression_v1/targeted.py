#!/usr/bin/env python3
"""Execute every fixed112 layout or fixed60 Version recipe against actual Torch."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
POPULATIONS={
    "layout112":("rankn_strided_leaf_layout_v1",112,"6069e43059d8ca09ad2bd65e0dfe35d45656f8c11a48164ae222431efa9cbb41"),
    "version60":("rankn_strided_version_v1",60,"7e67d89136d72cbc2bf41e80ccbade5ee49cc107c706d5009f8b7a9309e2c499"),
}


def identity(path):
    raw=Path(path).read_bytes()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def load(path,name):
    before=identity(path)
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    if identity(path)!=before:
        raise ValueError("entire imported producer changed")
    return value


native=load(HERE/"native.py","strided2398_target_native")
version=load(HERE/"version.py","strided2398_version_execution")
need=native.s.need


def population(name):
    package,count,digest=POPULATIONS[name]
    cases=load(HERE.parent/package/"cases.py","strided2398_"+name+"_cases")
    reader=load(HERE.parent/package/"reference_rows.py","strided2398_"+name+"_actual")
    recipes=cases.cases()
    need(len(recipes)==count and cases.digest(recipes)==digest,"whole frozen actual population before execution")
    return cases,reader,recipes,digest


def execute(name,run,recipe,observed):
    if name=="layout112":
        return native.execute(run,recipe,observed)
    need(name=="version60","literal fixed population selector")
    return version.execute(native,run,recipe,observed)


def producer_paths(reader):
    paths=set(native.producer_paths()) | {ROOT/name for name in reader.SOURCE_NAMES}
    paths.update((HERE/"targeted.py",HERE/"version.py",ROOT/"tests/differentiable_view_native_review/owner_client.py"))
    return sorted(paths)


def arguments(parser):
    for name in ("runtime","build-report","reference","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    for name in ("source-sha256","native-sha256"):
        parser.add_argument("--"+name,required=True)
    parser.add_argument("--population",choices=sorted(POPULATIONS),required=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    arguments(parser)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated no-site no-bytecode actual native differential")
    binary,build_path,reference_path=(path.resolve(strict=True) for path in (args.runtime,args.build_report,args.reference))
    build=native.bind(binary,build_path,args.source_sha256,args.native_sha256)
    cases,reader,recipes,digest=population(args.population)
    actual,reference=reader.read(reference_path,recipes)
    need(len(actual)==len(recipes),"all literal actual rows")
    args.output.mkdir(parents=True,exist_ok=False)
    sources={str(path.relative_to(ROOT)):identity(path) for path in producer_paths(reader)}
    for name in sources:
        target=args.output/"producer"/name
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes((ROOT/name).read_bytes())
    sessions,summaries=[],[]
    counts=dict(cases=0,forward_success=0,backward_success=0,gradient_clear=0,
                prefix_rollbacks=0,stale_refusals=0,actual_mismatches=0)
    with gzip.open(args.output/"cases.jsonl.gz","xb",compresslevel=3) as stream:
        for index,(recipe,observed) in enumerate(zip(recipes,actual)):
            directory=args.output/("case-%04d" % index)
            directory.mkdir()
            run=native.Runner(binary,directory,owner_cas=True)
            item=dict(id=recipe["id"],recipe_sha256=cases.digest(recipe),
                actual_reference_sha256=cases.digest(observed),directory=directory.name)
            try:
                outcome=execute(args.population,run,recipe,observed)
                need(outcome["backward_calls"]==4 and outcome["clear_calls"]==1
                     and outcome["actual_differences"]==[] and outcome["all_owners_reclaimed"] is True,
                     "all original complete case predicates")
                item.update(status="PASS_NATIVE_ACTUAL_TARGETED_CASE",outcome=outcome)
                counts["forward_success"]+=1
                counts["backward_success"]+=outcome["backward_calls"]
                counts["gradient_clear"]+=outcome["clear_calls"]
                counts["prefix_rollbacks"]+=outcome["complete_prefix_rollbacks"]
                counts["stale_refusals"]+=outcome["stale_refusals"]
            except BaseException as error:
                run.owner("unexpected-comparator-failure-complete-owner")
                item.update(status="OPEN_NATIVE_ACTUAL_TARGETED_CASE",error_type=type(error).__name__,
                    error=repr(error),traceback=traceback.format_exc())
                counts["actual_mismatches"]+=1
            finally:
                run.finish()
            session=dict(directory=directory.name,frames=run.calls,owner_observations=run.owners,
                rollback_frames=run.rollbacks,exit_code=run.session.exit_code,
                stdout_EOF=True,stderr_EOF=True,owner_storage=run.cas.report())
            need(session["exit_code"]==0,"each whole native process exits zero")
            item["session"]=session
            sessions.append(session)
            counts["cases"]+=1
            stream.write(cases.canonical(item)+b"\n")
            stream.flush()
            summaries.append({key:item[key] for key in ("id","status","directory")})
            print(json.dumps(summaries[-1]),flush=True)
    post=native.bind(binary,build_path,args.source_sha256,args.native_sha256)
    need(post==build,"all complete sources and products unchanged after native execution")
    need(reader.read(reference_path,recipes)[1]==reference,"entire actual reference population unchanged")
    need(all(identity(ROOT/name)==pin for name,pin in sources.items()),"every complete producer unchanged")
    count=len(recipes)
    expected=dict(cases=count,forward_success=count,backward_success=4*count,gradient_clear=count,
        prefix_rollbacks=(6 if args.population=="layout112" else 7)*count,
        stale_refusals=5*count,actual_mismatches=0)
    qualified=counts==expected
    report=dict(schema="heptatorch.strided2398.targeted-native.v1",
        status="PASS_NATIVE_ACTUAL_STRIDED2398_TARGETED" if qualified else "OPEN_NATIVE_ACTUAL_STRIDED2398_TARGETED",
        population=args.population,population_sha256=digest,counts=counts,required_counts=expected,
        complete_population_attempted=True,whole_population_qualified=qualified,case_records=summaries,
        build=build,post_execution_build=post,reference=reference,sources=sources,sessions=sessions,
        complete_cases=identity(args.output/"cases.jsonl.gz"),
        frames=sum(item["frames"] for item in sessions),
        owner_observations=sum(item["owner_observations"] for item in sessions),
        rollback_frames=sum(item["rollback_frames"] for item in sessions),
        original_native_derivation=native.DERIVATION,
        original_numerical_and_owner_predicates_unchanged=True,native_executed=True,
        actual_torch_differential=True,actual_torch_executed_this_run=False,
        host_tensor_arithmetic=False,full_pytorch_rewrite_complete=False)
    (args.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({key:report[key] for key in ("status","population","counts")}),flush=True)
    need(qualified,"every fixed original case must pass actual Torch comparison")


if __name__=="__main__":
    main()
