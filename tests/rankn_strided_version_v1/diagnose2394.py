#!/usr/bin/env python3
"""Retain all240 old Version refusals against the frozen actual60 oracle."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PARENT = HERE.parent / "rankn_strided_autograd_v1/native.py"
NATIVE_SHA = "d494b1907cd50f4967483ba84f0d7cb1edae8842df0cbf7d94c7420facb81157"
SOURCE = "896cacbabece358c5d29f19b4e779f5ec45877cacedd846ca1c3dcbd419f00b3"
ELF = "7e9295ced3f48f46d6d7dcb6c18749dbc0b2904c9063403fac5d919aa3329b4c"
POPULATION = "7e67d89136d72cbc2bf41e80ccbade5ee49cc107c706d5009f8b7a9309e2c499"


def identity(path):
    raw = Path(path).read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name, expected=None):
    before = identity(path)
    if expected is not None and before["sha256"] != expected:
        raise ValueError("whole pinned input " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if identity(path) != before:
        raise ValueError("loaded input changed")
    return module


native = load(PARENT, "version60_original_native", NATIVE_SHA)
s, need = native.s, native.s.need
cases = load(HERE / "cases.py", "version60_frozen_recipes", "5dd95f5270659c0836da2f41d311c492f2293480c95a2642926138593c2f2179")
reader = load(HERE / "reference_rows.py", "version60_complete_actual_reader")


def alias_command(leaf, geometry):
    values = [geometry["dtype"], len(geometry["shape"]), geometry["offset"], geometry["storage_elements"],
              *geometry["shape"], *geometry["strides"]]
    raw = struct.pack("<" + "Q" * len(values), *values)
    return (147, 1, 6, leaf, s.wire.Payload(raw), len(raw), 0, 0)


def observe_state(run, leaf, alias, view, seed, owned, public, expected, label):
    memory = run.memory(label)
    value = memory.state(leaf, view, seed, owned, public)
    value["alias"] = memory.snapshot(alias, leaf)
    value["relationships"].update(
        alias_shares_storage=value["alias"]["identity"]["storage_impl"] == value["leaf"]["identity"]["storage_impl"],
        alias_and_leaf_version_equal=value["alias"]["version"] == value["leaf"]["version"])
    differences = native.observer.compare_state(value, expected, label)
    for key in (*native.observer.VALUES, "torch_dtype", "shares_storage"):
        if value["alias"][key] != expected["alias"][key]:
            differences.append(dict(path=label+".alias."+key, native=value["alias"][key], torch=expected["alias"][key]))
    for key in native.observer.FLAGS:
        if value["alias"]["identity"][key] != expected["alias"]["identity"][key]:
            differences.append(dict(path=label+".alias.identity."+key,
                native=value["alias"]["identity"][key], torch=expected["alias"]["identity"][key]))
    return value, differences


def execute(run, recipe, observed):
    label = recipe["id"]
    leaf = run.call([s.create(recipe["leaf"])], label+":plain-leaf")[0]["value"]
    alias = run.call([alias_command(leaf, recipe["leaf"])], label+":detach-before-requires")[0]["value"]
    run.call([(202,1,1,leaf)], label+":enable-leaf")
    seeds = [r["value"] for r in run.call([s.create(seed) for seed in recipe["seeds"]], label+":seeds")]
    owned = [leaf,alias,*seeds]
    def state(expected, suffix, view=None, seed=None):
        return observe_state(run, leaf, alias, view, seed, owned, owned, expected, label+suffix)
    initial, found = state(observed["initial"], ":initial")
    need(not found, (label,"whole actual initial state",found))
    view = run.call([native.view_command(leaf,recipe["view"])], label+":construct")[0]["value"]
    owned.append(view)
    result = observed["outcome"]
    constructed, found = state(result["after_construct"], ":constructed", view)
    need(not found, (label,"whole actual construction",found))
    before, found = state(result["mutation"]["before"], ":before-mutation", view)
    need(not found, (label,"complete mutation input",found))
    run.call([(204,1,2,alias,2,9,0,0)], label+":alias-fill9")
    after, found = state(result["mutation"]["after"], ":after-mutation", view)
    need(not found and result["mutation"]["status"] == "success", (label,"whole actual mutation",found))
    attempts, differences = [], []
    for step,seed in enumerate(seeds):
        expected = result["backward"][step]
        before_step, before_diff = state(expected["before"], ":before-"+str(step), view, seed)
        run.call([native.command(2,view,seed,int(recipe["retain_graph"][step]))],
                 label+":legacy-version-refusal-"+str(step), status=7)
        after_step, after_diff = state(expected["after"], ":after-"+str(step), view, seed)
        got = run.call([native.command(3,leaf)], label+":actual-absent-gradient-"+str(step))[0]
        need(got["value"] == 0 and not got["payload"], "legacy refusal produces no gradient")
        status_diff = dict(path=label+".backward["+str(step)+"].status",native=7,torch=expected["status"])
        item = dict(index=step,retain_graph=recipe["retain_graph"][step],native_status=7,
            actual_torch_status=expected["status"],before=before_step,after=after_step,
            differences=[status_diff,*before_diff,*after_diff],complete_owner_and_pointer_rollback=True)
        differences.extend(item["differences"])
        if step == recipe["clear_gradient_after_backward"]:
            run.call([native.command(4,leaf)],label+":clear")
            cleared, clear_diff = state(expected["clear_gradient"]["after"],":after-clear",view,seed)
            item["clear_gradient"] = dict(after=cleared,differences=clear_diff)
            differences.extend(clear_diff)
        attempts.append(item)
    final, final_diff = state(observed["final"], ":final",view)
    differences.extend(final_diff)
    run.call([native.command(4,leaf),native.command(7,view),native.command(7,leaf),
              (147,1,5,alias),*[(147,1,5,seed) for seed in seeds]], label+":release-all")
    run.memory(label+":reclaimed").population([],[])
    return dict(id=label,recipe_sha256=cases.digest(recipe),actual_reference_sha256=cases.digest(observed),
        status="OPEN_NATIVE2394_SHARED_VERSION",initial=initial,after_construct=constructed,
        mutation=dict(before=before,after=after),backward=attempts,final=final,
        differences=differences,all_owners_reclaimed=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("runtime", "build-report", "reference", "output"):
        parser.add_argument("--"+name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated no-site no-bytecode diagnostic")
    recipes = cases.cases()
    need(len(recipes) == 60 and cases.digest(recipes) == POPULATION, "all fixed60 before native execution")
    actual, reference = reader.read(args.reference, recipes)
    need(all(row["outcome"]["status"] == "success" and row["outcome"]["mutation"]["status"] == "success"
             and len(row["outcome"]["backward"]) == 4 and
             all(step["status"] == "success" for step in row["outcome"]["backward"]) for row in actual),
         "all actual60 mutations and240 backward executions remain successful")
    build = native.bind(args.runtime,args.build_report,SOURCE,ELF)
    args.output.mkdir(parents=True,exist_ok=False)
    paths = set(native.producer_paths()) | {ROOT/name for name in reader.SOURCE_NAMES}
    paths.update((Path(__file__).resolve(),ROOT/"tests/differentiable_view_native_review/owner_client.py"))
    sources = {str(path.relative_to(ROOT)):identity(path) for path in sorted(paths)}
    for name in sources:
        target = args.output/"producer"/name
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes((ROOT/name).read_bytes())
    sessions, summaries = [], []
    with gzip.open(args.output/"cases.jsonl.gz","xb",compresslevel=3) as stream:
        for index,(recipe,observed) in enumerate(zip(recipes,actual)):
            directory = args.output/("case-%04d" % index)
            directory.mkdir()
            run = native.Runner(args.runtime,directory,owner_cas=True)
            try:
                item = execute(run,recipe,observed)
            finally:
                run.finish()
            session = dict(directory=directory.name,frames=run.calls,owner_observations=run.owners,
                rollback_frames=run.rollbacks,exit_code=run.session.exit_code,
                stdout_EOF=True,stderr_EOF=True,owner_storage=run.cas.report())
            need(session["exit_code"] == 0, "each diagnostic native child exits zero")
            item.update(directory=directory.name,session=session)
            sessions.append(session)
            stream.write(cases.canonical(item)+b"\n")
            stream.flush()
            summaries.append(dict(id=recipe["id"],directory=directory.name,status=item["status"],
                                  difference_count=len(item["differences"])))
            print(json.dumps(summaries[-1]),flush=True)
    post = native.bind(args.runtime,args.build_report,SOURCE,ELF)
    need(build == post, "entire2394 source and native build unchanged")
    need(reader.read(args.reference,recipes)[1] == reference, "entire actual60 reference unchanged")
    need(all(identity(ROOT/name) == pin for name,pin in sources.items()), "every complete producer unchanged")
    need(len(summaries) == 60 and all(item["status"] == "OPEN_NATIVE2394_SHARED_VERSION"
                                     and item["difference_count"] > 0 for item in summaries),
         "all original240 refusals remain explicit compatibility differences")
    report = dict(schema="heptatorch.strided-version2394.original-diagnostic.v1",
        status="OPEN_NATIVE2394_SHARED_VERSION_DIFFERENTIAL",cases=60,
        complete_population_attempted=True,mutation_success=60,native_backward_refusals=240,
        actual_torch_backward_success=240,open_cases=60,case_records=summaries,
        population_sha256=POPULATION,build=build,post_execution_build=post,reference=reference,
        sources=sources,sessions=sessions,complete_cases=identity(args.output/"cases.jsonl.gz"),
        frames=sum(item["frames"] for item in sessions),
        owner_observations=sum(item["owner_observations"] for item in sessions),
        rollback_frames=sum(item["rollback_frames"] for item in sessions),
        native_executed=True,actual_torch_executed_this_run=False,
        numerical_expected_values_computed=False,failure_reclassified_as_pytorch_success=False,
        whole_population_qualified=False,full_pytorch_rewrite_complete=False)
    (args.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({key:report[key] for key in ("status","cases","native_backward_refusals")}),flush=True)


if __name__ == "__main__":
    main()
