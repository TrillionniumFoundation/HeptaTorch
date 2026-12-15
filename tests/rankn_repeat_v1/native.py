#!/usr/bin/env python3
"""Execute native repeat/tile against separately collected actual Torch snapshots or explicit analytic development rows."""
import argparse
import gzip
import importlib.util
import json
from pathlib import Path
import re
import struct
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


s = module(HERE.parent / "rankn_index_views/support.py", "repeat_support")
fixtures = module(HERE / "cases.py", "repeat_inputs")


def producer_sources():
    sources = {str(p.relative_to(ROOT)):s.sha(p.read_bytes()) for p in HERE.glob("*.py")}
    sources.update(s.PINS)
    sources["tests/rankn_index_views/support.py"] = s.sha((ROOT/"tests/rankn_index_views/support.py").read_bytes())
    replay = "tests/rankn_shape_views/native_replay.py"
    sources[replay] = "40665cce304da46d58f6d2a648a5474803c5a4a27e7464a079b2eff1a8777f63"
    s.need(s.sha((ROOT/replay).read_bytes()) == sources[replay],"frozen independent wire reader")
    return sources


def operation(wire, source, factors, action=1):
    s.need(action in (1,2), "declared repeat/tile action")
    payload = struct.pack("<" + "q" * len(factors), *factors)
    return (226, 1, action, source, wire.Payload(payload), len(factors), 0, 0)


def bind_build(build_report, binary):
    report = json.loads(build_report.read_text())
    native = binary.read_bytes()
    source = (build_report.parent / "runtime.hepta").read_bytes()
    s.need(report["status"] == "PASS_NATIVE_BUILD_ONLY" and report["functions"] > 2019
           and report["all_inputs_unchanged"] and not report["objects_reused"], "complete native cold build")
    s.need(s.sha(native) == report["native_sha256"] and s.sha(source) == report["source_sha256"],
           "actual source and ELF equal cold build receipts")
    s.need(b"fn rankn_repeat226_offset(" in source, "selected native source contains repeat")
    s.need(len(re.findall(rb"^fn ",source,re.M))==report["functions"],"complete actual source function population")
    for path,expected in report["inputs"].items():
        raw=Path(path).read_bytes()
        s.need(dict(bytes=len(raw),sha256=s.sha(raw))==expected,"every complete native build input: "+path)
    return dict(native_sha256=s.sha(native),native_bytes=len(native),source_sha256=s.sha(source),
        build_report_sha256=s.sha(build_report.read_bytes()),functions=report["functions"],units=report["units_planned"])


def reference_rows(reference):
    report = json.loads((reference / "report.json").read_text())
    raw = (reference / "observations.jsonl.gz").read_bytes()
    samples = fixtures.cases()
    s.need(report["status"] in ("PASS_ACTUAL_TORCH_FINITE_REFERENCE","MODEL_EXPECTATIONS_ONLY")
           and report["cases"] == len(samples) and report["population_sha256"] == fixtures.digest(samples)
           and report["observations_sha256"] == s.sha(raw), "complete actual reference population")
    actual=report["status"]=="PASS_ACTUAL_TORCH_FINITE_REFERENCE"
    s.need(report["torch_executed"] is actual,"actual and analytic reference status remain separate")
    if actual:
        lock=json.loads((ROOT/"compatibility/pytorch-oracle-lock.json").read_bytes())["oracle"]
        s.need(report["torch_version"]==lock["version"] and report["torch_git"]==lock["git_commit"],
               "actual fixed CPU Torch version and build commit")
    for name in ("cases.py","reference.py"):
        s.need(report["source_files"][name] == s.sha((HERE / name).read_bytes()), "unchanged original reference producer")
    rows = [json.loads(line) for line in gzip.decompress(raw).decode().splitlines()]
    s.need(len(rows) == len(samples), "one complete reference record per case")
    for sample,row in zip(samples,rows):
        s.need(row["input"] == sample and row["input_sha256"] == fixtures.digest(sample)
               and row["input_unchanged"] and row["torch_executed"] is actual,
               "entire original reference recipe, input and producer kind")
    return samples,rows,report


def execute(run, sample, reference, number):
    label = sample["id"]
    root = run.call([s.create(run.wire,sample["input"])],label=label+"/create")[0]["value"]
    source = root
    is_view = sample["retained_view"]
    if is_view:
        source = run.call([(159,1,1,root,0,max(0,len(sample["input"]["shape"])-1),0,0)],
                          label=label+"/view")[0]["value"]
        run.call([(147,1,5,root)],label=label+"/release-public-root")
    queries = run.call([(147,1,2,source),(147,1,3,source)],label=label+"/source")
    memory = run.observer.Memory(run.owner(label+"/source-owner")["bytes"])
    population = [root,source] if is_view else [source]
    memory.population(population,[source])
    original = s.observed_tensor(memory,source,reference["source"],queries[0],queries[1],
                                is_view=is_view,base_handle=root if is_view else 0)
    s.need(original["version"]==reference["source"]["version"],"actual original source Version equals its reference observation")
    witness = run.observer.source_witness(memory,source)
    if reference["status"] == "error":
        s.need(reference["exception_type"] in ("RuntimeError","IndexError","OverflowError"),"bounded dimension refusal")
        run.call([operation(run.wire,source,sample["factors"],sample["action"])],label=label+"/dimension-refusal",error=2)
        output = None
    else:
        s.need(reference["status"] == "success" and reference["storage_independent"],"declared independent copied output")
        replies = run.call([operation(run.wire,source,sample["factors"],sample["action"]),
            (147,1,2,run.wire.reference(1)),(147,1,3,run.wire.reference(1))],label=label+"/repeat")
        output = replies[0]["value"]
        after = run.observer.Memory(run.owner(label+"/repeated-owner")["bytes"])
        actual = s.observed_tensor(after,output,reference["output"],replies[1],replies[2],is_view=False,base_handle=0)
        s.need(actual["version"]==reference["output"]["version"],"actual fresh output Version equals its reference observation")
        s.need(replies[0]["payload"] == b"" and output not in population and not actual["requires_grad"],
               "fresh no-grad output identity")
        s.need(actual["storage"] != original["storage"] and actual["version_handle"] != original["version_handle"],
               "output owns distinct Storage and Version")
        s.need(run.observer.source_witness(after,source) == witness,"entire input unchanged by repeat")
        after.population(population+[output],[source,output])
        output_witness = run.observer.source_witness(after,output)
        ack = run.call([(201,1,1,source,0,0,0,0)],label=label+"/mutate-source")[0]
        s.need(ack["value"] == 1 and ack["payload"] == b"","original native fill acknowledgment")
        mutated = run.observer.Memory(run.owner(label+"/mutated-owner")["bytes"])
        s.need(mutated.tensor(source)["version"]==original["version"]+1==reference["source_mutated_version"],
               "source fill advances the independently owned Version exactly once")
        s.need(run.observer.source_witness(mutated,output) == output_witness,
               "source mutation leaves the independently returned repeat output unchanged")
    run.call([(147,1,5,source)],label=label+"/release-input")
    surviving = run.observer.Memory(run.owner(label+"/input-released")["bytes"])
    surviving.population([] if output is None else [output],[] if output is None else [output])
    if output is not None:
        queries = run.call([(147,1,2,output),(147,1,3,output)],label=label+"/surviving-output",readonly=True)
        survived = run.observer.Memory(run.owner(label+"/survived")["bytes"])
        remaining=s.observed_tensor(survived,output,reference["output"],queries[0],queries[1],is_view=False,base_handle=0)
        s.need(remaining["version"]==reference["output"]["version"],"surviving output retains its observed reference Version")
        run.call([(147,1,5,output)],label=label+"/release-output")
    run.observer.Memory(run.owner(label+"/reclaimed")["bytes"]).population([],[])
    return dict(index=number,id=label,status="PASS",reference_status=reference["status"],
                retained_view=is_view,output=output,input_unchanged=True,all_owners_reclaimed=True,
                output_survives_mutation_and_release=output is not None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary","build-report","reference","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--limit",type=int)
    args = parser.parse_args()
    s.need(__debug__,"assertions enabled")
    s.pin_helpers()
    bound = bind_build(args.build_report.resolve(),args.binary.resolve())
    samples,rows,reference = reference_rows(args.reference.resolve())
    if args.limit is not None:
        s.need(1 <= args.limit <= len(samples),"bounded smoke population")
        samples,rows = samples[:args.limit],rows[:args.limit]
    wire = s.load("tests/differentiable_view_native_review/protocol.py","repeat_wire")
    observer = s.load("tests/rankn_views/observer.py","repeat_physical_owner")
    storage = s.load("tests/rankn_views/owner_cas.py","repeat_owner_cas")
    args.output.mkdir(parents=True,exist_ok=False)
    sources = producer_sources()
    for relative,digest in sources.items():
        target = args.output/"producer"/relative
        target.parent.mkdir(parents=True,exist_ok=True)
        raw = (ROOT/relative).read_bytes()
        s.need(s.sha(raw) == digest,"complete original producer snapshot")
        target.write_bytes(raw)
    s.save(args.output/"inputs.json",dict(build=bound,sources=sources,reference_path=str(args.reference.resolve()),
        reference_sha256=s.sha((args.reference/"observations.jsonl.gz").read_bytes()),limit=args.limit))
    cas = storage.Writer(args.output/"owner-cas")
    active,sessions,completed = None,[],0
    try:
        with (args.output/"cases.jsonl").open("x") as stream:
            for number,(sample,row) in enumerate(zip(samples,rows)):
                if active is None:
                    active = s.Run(args.binary.resolve(),args.output/f"batch-{len(sessions):04d}",cas,wire,observer)
                    active.call([],label="initialize")
                result = execute(active,sample,row,number)
                result["session"] = active.path.name
                stream.write(json.dumps(result,sort_keys=True,separators=(",",":"))+"\n")
                stream.flush()
                completed += 1
                if completed % 16 == 0:
                    sessions.append(dict(active.finish(),name=active.path.name))
                    active = None
                    print(json.dumps(dict(stage="native-repeat",completed=completed)),flush=True)
            if active is not None:
                sessions.append(dict(active.finish(),name=active.path.name))
                active = None
        s.need(bind_build(args.build_report.resolve(),args.binary.resolve()) == bound,"selected build unchanged")
        s.need(all(s.sha((ROOT/p).read_bytes()) == h for p,h in sources.items()),"test source unchanged")
        report = dict(schema="heptatorch.rankn-repeat.native.v1",status=("PASS_NATIVE_REPEAT_FINITE_DIFFERENTIAL" if reference["status"] == "PASS_ACTUAL_TORCH_FINITE_REFERENCE" else "PASS_NATIVE_REPEAT_ANALYTIC_CASES"),
            cases=completed,coverage=fixtures.coverage(samples),build=bound,sessions=sessions,
            frames=sum(x["frames"] for x in sessions),owner_observations=sum(x["owner_observations"] for x in sessions),
            owner_cas=cas.report(),actual_torch_comparison=reference["status"] == "PASS_ACTUAL_TORCH_FINITE_REFERENCE",reference_torch_version=reference.get("torch_version"),
            reference_scope=reference["reference_scope"],smoke=args.limit is not None,
            native_executed=True,torch_executed_in_native_process=False,
            whole_pytorch_contract_qualified=False,full_pytorch_rewrite_complete=False)
        s.save(args.output/"report.json",report)
        print(json.dumps({k:v for k,v in report.items() if k not in ("sessions","owner_cas")},sort_keys=True))
    except BaseException:
        if active is not None:
            active.failure()
        s.save(args.output/"failure.json",dict(cases=completed,traceback=traceback.format_exc()))
        raise


if __name__ == "__main__":
    main()
