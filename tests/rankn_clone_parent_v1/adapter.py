#!/usr/bin/env python3
"""Execute frozen parent suites on one separately pinned clone successor."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FLOAT = ROOT / "tests/rankn_combined_float_v1"
FLOAT_SHA = "2d8af23c61e22d206ad29bead60fd7c2a317c958045130d2ec53319e9ec9b57a"
FROZEN_SHA = "9c47edd5a47756952be9f70d5fff7af80dde1d19ab6b9e12d9a5f67981a6c449"
raw = (FLOAT / "suite.py").read_bytes()
if hashlib.sha256(raw).hexdigest() != FLOAT_SHA:
    raise AssertionError("complete frozen original float adapter")
q = types.ModuleType("clone_parent_original_float_adapter")
q.__file__ = str(FLOAT / "suite.py")
exec(compile(raw,q.__file__,"exec"),q.__dict__)
FLOAT_FAMILIES = ("f32_binary","f64_binary","f32_div","f64_div")
FAMILIES = ("relu","half",*FLOAT_FAMILIES)
CONTROLS = ("relu","half","float")


def source(path, fixed):
    relative = str(Path(path).relative_to(ROOT))
    return q.load(path,"clone_parent_frozen_" + Path(path).stem,fixed["original_sources"][relative])


def frozen():
    fixed = q.document(q.read(HERE / "frozen.json",FROZEN_SHA))
    q.need(fixed["schema"] == "heptatorch.rankn-clone-parent.frozen.v1"
           and fixed["target_final"] is True,"final separately pinned clone image required")
    for relative,digest in fixed["original_sources"].items():
        q.read(ROOT/relative,digest)
        if relative.endswith(".py"):
            q.need(not Path(importlib.util.cache_from_source(str(ROOT/relative))).exists(),
                   "frozen original dependency must load source, not cached bytecode")
    q.need(q.frozen() == fixed["original_float_contract"],"entire original float contract unchanged")
    for family in ("relu","half"):
        old = source(ROOT/"tests/rankn_combined_v1"/(family+".py"),fixed)
        old.frozen_suite()
    return fixed


def selected(bound, fixed):
    target=fixed["target"]
    q.need(bound["functions"] == target["functions"] and bound["objects"] == target["units"]
           and bound["source_sha256"] == target["source_sha256"]
           and bound["native_sha256"] == target["native_sha256"]
           and bound["profile_sha256"] == target["profile_sha256"]
           and bound["complete_common1877_inverse"] is True
           and bound["parent_native_acceptance_inherited"] is False,
           "only the complete fixed clone successor; no parent acceptance transfer")
    return bound


def binding(fixed):
    target=fixed["target"]
    path=ROOT/target["reader"]
    production=q.load(path,"clone_parent_explicit_production_reader",target["reader_sha256"])
    q.need(production.PROFILE_SHA256 == target["profile_sha256"],"fixed new production profile")
    reader=production.reader(ROOT)
    q.need(reader.PRODUCTION == path.parent
           and reader.PROFILE_SHA256 == target["profile_sha256"]
           and reader.LIMITS["link_bytes"] == 33554432,
           "complete original build gates with explicit successor selection")
    return reader


def evidence_paths(fixed):
    paths={HERE/"adapter.py",HERE/"frozen.json",HERE/"matrix.py"}
    paths.update(ROOT/name for name in fixed["original_sources"])
    target=fixed["target"]
    production=(ROOT/target["reader"]).parent
    profile=q.document(q.read(production/"profile.json",target["profile_sha256"]))
    paths.update(production/name for name in ("profile.json","check_build.py","compose.py","build.py"))
    for field in ("hia_sources","support_sources"):
        paths.update(production/name for name in profile[field])
    paths.update(ROOT/name for name in (
        "tools/current_runtime/linker_input32_v1/portable.py",
        "tools/stack_budget/inspect_stack.py"))
    return sorted(paths)


def retain_sources(output,fixed):
    inventory={}
    for path in evidence_paths(fixed):
        raw=q.read(path);name=str(path.relative_to(ROOT))
        destination=output/"producer"/name
        destination.parent.mkdir(parents=True,exist_ok=True)
        destination.open("xb").write(raw)
        inventory[name]=dict(bytes=len(raw),sha256=q.sha(raw))
    return inventory


def verify_sources(output,inventory,fixed):
    q.need(set(inventory)=={str(p.relative_to(ROOT)) for p in evidence_paths(fixed)},
           "entire adapter, original suite and target source inventory")
    for name,identity in inventory.items():
        raw=q.read(ROOT/name,identity["sha256"])
        q.need(len(raw)==identity["bytes"] and q.read(output/"producer"/name)==raw,
               "every complete original producer source unchanged")


def legacy(family, reader, fixed):
    old=source(ROOT/"tests/rankn_combined_v1"/(family+".py"),fixed)
    original_paths=old.evidence_paths
    old.evidence_paths=lambda:sorted(set(original_paths())|set(evidence_paths(fixed)))
    return old


def file_identity(path):
    before=path.lstat()
    q.need(path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode),"ordinary complete reference original")
    digest,count=hashlib.sha256(),0
    with path.open("rb") as stream:
        for block in iter(lambda:stream.read(1<<20),b""):
            digest.update(block);count+=len(block)
    after=path.lstat()
    attrs=("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")
    q.need(all(getattr(before,k)==getattr(after,k) for k in attrs) and count==before.st_size,
           "complete provided reference stable while hashed")
    return dict(bytes=count,sha256=digest.hexdigest())


def reference_inventory(path):
    if path is None:
        return None
    path=Path(path).resolve(strict=True)
    inventory={}
    for item in sorted(path.rglob("*")):
        if item.is_dir():
            q.need(not item.is_symlink(),"ordinary provided reference directories")
            continue
        inventory[str(item.relative_to(path))]=file_identity(item)
    q.need(inventory,"complete nonempty provided reference inventory")
    return dict(path=str(path),files=inventory,torch_collection_performed_by_this_entry=False)


def require_reference(args):
    needed=(args.family in ("relu","half") and args.command=="native") or args.family=="half"
    q.need(not needed or args.reference is not None,"original suite requires complete Torch reference")


def census(inner,family,fixed,reference):
    expected=fixed["populations"][family]
    value={key:inner[key] for key in ("cases","calls","frames","owner_observations")}
    q.need(value=={key:expected[key] for key in value},"entire original recipe/call/frame/Owner population")
    if family=="half":
        q.need(inner["half_results"]==expected["values"],"complete original Half output-value count")
        value["values"]=inner["half_results"]
    elif family=="relu":
        report=q.document(q.read(reference/"report.json"))
        q.need(report["value_results"]==expected["values"],"complete validated ReLU output-value count")
        value["values"]=report["value_results"]
    return value


def execute(args,fixed,reader):
    require_reference(args)
    bound=selected(reader.bind_build(args.build_report,args.binary),fixed)
    output=args.output
    output.mkdir(parents=True,exist_ok=False)
    inventory=retain_sources(output,fixed)
    reference=reference_inventory(args.reference)
    inputs=dict(schema="heptatorch.rankn-clone-parent.inputs.v1",kind=args.command,
        family=args.family,build=bound,sources=inventory,provided_reference=reference,
        original_results_inherited=False,original_image_predicates_modified=False,
        torch_reference_collected_by_this_entry=False)
    q.save(output/"inputs.json",inputs)
    try:
        if args.family in ("relu","half"):
            old=legacy(args.family,reader,fixed)
            adapted=argparse.Namespace(command=args.command,binary=args.binary,build_report=args.build_report,
                output=output/"original",reference=args.reference,limit=None)
            result=old.execute(adapted,reader)
            inner=q.document(q.read(output/"original/execution/report.json"))
        else:
            name="qualify" if args.command=="native" else "controls"
            old=q.suite(name,reader,fixed["original_float_contract"])
            result=(old.run(args.family,args.binary,args.build_report,output/"original")
                    if args.command=="native" else old.run(args.binary,args.build_report,output/"original"))
            inner=result
        q.need(result["build"]==bound and inner["build"]==bound,"original gates used actual new image")
        actual=(census(inner,args.family,fixed,args.reference) if args.command=="native" else {})
        if args.family in ("relu","half") and args.command=="native":
            q.need(result["complete_fixed_population"] is True and inner["actual_torch_arithmetic" if args.family=="half" else "actual_torch_comparison"] is True,
                   "original full reference comparison; no limited smoke")
        verify_sources(output,inventory,fixed)
        q.need(reference_inventory(args.reference)==reference,"provided reference originals unchanged")
        q.need(frozen()==fixed and selected(reader.bind_build(args.build_report,args.binary),fixed)==bound,
               "all original source and new image bindings unchanged")
        original_raw=q.read(output/"original/report.json")
        report=dict(schema="heptatorch.rankn-clone-parent.execution.v1",
            status="PASS_CLONE_SUCCESSOR_PARENT_"+args.family.upper()+"_"+args.command.upper(),
            kind=args.command,family=args.family,build=bound,census=actual,
            inputs_sha256=q.sha(q.read(output/"inputs.json")),
            original_report=dict(bytes=len(original_raw),sha256=q.sha(original_raw)),
            legacy_original_status=result["status"],legacy_inner_labels_retained=True,
            all_original_semantic_predicates_preserved=True,original_image_predicates_modified=False,
            original_results_inherited=False,provided_reference_reused=reference is not None,
            torch_reference_collected_by_this_entry=False,
            actual_torch_comparison=(args.family=="half" or args.family=="relu" and args.command=="native"),
            native_executed=True,torch_executed=False,whole_native_image_qualified=False,
            full_pytorch_rewrite_complete=False)
        q.save(output/"report.json",report)
        return report
    except BaseException:
        q.save(output/"failure.json",dict(traceback=traceback.format_exc()))
        raise


def retained(args,fixed,reader):
    report=q.document(q.read(args.execution/"report.json"))
    inputs=q.document(q.read(args.execution/"inputs.json",report["inputs_sha256"]))
    q.need(report["schema"]=="heptatorch.rankn-clone-parent.execution.v1"
           and inputs["schema"]=="heptatorch.rankn-clone-parent.inputs.v1"
           and report["kind"]==inputs["kind"] in ("native","controls")
           and report["family"]==inputs["family"]
           and report["original_results_inherited"] is False
           and report["original_image_predicates_modified"] is False
           and report["all_original_semantic_predicates_preserved"] is True
           and report["native_executed"] is True and report["torch_executed"] is False,
           "actual new-image execution with unchanged original semantics")
    q.need(report["status"]=="PASS_CLONE_SUCCESSOR_PARENT_"+report["family"].upper()+"_"+report["kind"].upper(),
           "exact original new-image execution status")
    verify_sources(args.execution,inputs["sources"],fixed)
    original=q.read(args.execution/"original/report.json",report["original_report"]["sha256"])
    q.need(len(original)==report["original_report"]["bytes"],"complete original semantic receipt")
    bound=selected(reader.bind_build(args.build_report,args.build_report.parent/"heptatorch"),fixed)
    q.need(report["build"]==inputs["build"],"one complete original execution image")
    q.same_build(bound,inputs["build"])
    if inputs["provided_reference"] is not None:
        q.need(args.reference is not None and reference_inventory(args.reference)==inputs["provided_reference"],
               "same complete provided reference originals")
    return report,inputs,bound


def replay(args,fixed,reader):
    report,inputs,bound=retained(args,fixed,reader)
    family=report["family"]
    if family in ("relu","half"):
        old=legacy(family,reader,fixed)
        child=argparse.Namespace(execution=args.execution/"original",build_report=args.build_report,
                                reference=args.reference)
        result=old.replay(child,reader)
        counts=result["original_replay"]
    else:
        old=q.suite("qualify" if report["kind"]=="native" else "controls",reader,fixed["original_float_contract"])
        result=(old.replay(family,args.execution/"original",args.build_report)
                if report["kind"]=="native" else old.replay(args.execution/"original",args.build_report))
        counts=result
    if report["kind"]=="native":
        expected=fixed["populations"][family]
        q.need(all(counts[k]==expected[k] for k in ("cases","calls","frames","owner_observations")),
               "complete original population physically replayed on selected clone image")
    verify_sources(args.execution,inputs["sources"],fixed)
    q.need(frozen()==fixed,"all complete frozen source bindings unchanged")
    return dict(schema="heptatorch.rankn-clone-parent.replay.v1",
        status="PASS_CLONE_SUCCESSOR_PARENT_PHYSICAL_REPLAY",family=family,kind=report["kind"],build=bound,
        original_replay=result,all_original_semantic_predicates_preserved=True,
        original_image_predicates_modified=False,original_results_inherited=False,
        provided_reference_reused=inputs["provided_reference"] is not None,
        torch_reference_collected_by_this_entry=False,native_executed=False,torch_executed=False,
        full_pytorch_rewrite_complete=False)


def compare(args,fixed,reader):
    q.need(args.family in FLOAT_FAMILIES,"closed four original float comparisons")
    report,inputs,bound=retained(args,fixed,reader)
    q.need(report["kind"]=="native" and report["family"]==args.family,
           "entire original requested family executed on clone successor")
    before_reference=reference_inventory(args.reference)
    custody_name="reference_f64.py" if args.family=="f64_binary" else "reference.py"
    custody=source(FLOAT/custody_name,fixed)
    reference_report,original_reference=custody.verify_retained(args.reference,args.wheel)
    q.need(reference_report["family"]==args.family,"same complete provided reference family")
    original=q.suite("compare_reference",reader,fixed["original_float_contract"])
    portable=None
    if args.family=="f64_binary":
        portable=source(FLOAT/"f64_portable.py",fixed)
        original_loader=original.module
        def explicit_entry(path,name):
            if Path(path).resolve(strict=True)==ROOT/"tests/rankn_f64_binary_v1/read_reference.py":
                return portable.reader()
            return original_loader(path,name)
        original.module=explicit_entry
    result=original.verify(args.family,args.execution/"original",args.build_report,original_reference,args.wheel)
    expected=fixed["populations"][args.family]
    q.need(all(result[k]==expected[k] for k in ("cases","calls","frames","owner_observations"))
           and result["logical_words"]==expected["values"],"entire original numeric and physical census")
    q.need(result["native_sha256"]==fixed["target"]["native_sha256"]
           and result["source_sha256"]==fixed["target"]["source_sha256"]
           and result["actual_torch_comparison"] is True and result["independent_integer_oracle"] is True
           and result["all_original_native_predicates_preserved"] is True
           and result["all_original_reference_predicates_preserved"] is True,
           "every unchanged original numerical, layout, ownership and replay predicate")
    if portable is not None:
        result=dict(result)
        result["all_original_reference_predicates_preserved"]=False
        result["all_original_reference_semantic_predicates_preserved"]=True
        result["historical_reference_entry_metadata_predicate_replaced"]=True
    verify_sources(args.execution,inputs["sources"],fixed)
    q.need(reference_inventory(args.reference)==before_reference and frozen()==fixed,
           "complete reference originals and all original source bytes unchanged")
    return dict(schema="heptatorch.rankn-clone-parent.native-reference-comparison.v1",
        status="PASS_CLONE_SUCCESSOR_PARENT_"+args.family.upper()+"_ACTUAL_TORCH_COMPARISON",
        family=args.family,build=bound,cases=result["cases"],calls=result["calls"],
        frames=result["frames"],owner_observations=result["owner_observations"],values=result["logical_words"],
        original_comparison=result,complete_private_custody=reference_report,
        provided_reference=before_reference,provided_reference_reused=True,
        torch_reference_collected_by_this_entry=False,
        all_original_reference_semantic_predicates_preserved=True,
        reference_entry_metadata_adapted=portable is not None,
        original_image_predicates_modified=False,original_results_inherited=False,
        actual_torch_comparison=True,independent_integer_oracle=True,
        complete_private_before_after_inventory_verified=True,
        continuous_outer_reference_lock_claimed=False,
        native_executed=False,torch_executed=False,whole_native_image_qualified=False,
        full_pytorch_rewrite_complete=False)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    commands=p.add_subparsers(dest="command",required=True)
    for name in ("native","controls"):
        child=commands.add_parser(name)
        child.add_argument("--family",choices=FAMILIES if name=="native" else CONTROLS,required=True)
        for item in ("binary","build-report","output"):
            child.add_argument("--"+item,type=Path,required=True)
        child.add_argument("--reference",type=Path)
    child=commands.add_parser("replay")
    for item in ("execution","build-report","output"):
        child.add_argument("--"+item,type=Path,required=True)
    child.add_argument("--reference",type=Path)
    child=commands.add_parser("compare")
    child.add_argument("--family",choices=FLOAT_FAMILIES,required=True)
    for item in ("execution","build-report","reference","wheel","output"):
        child.add_argument("--"+item,type=Path,required=True)
    args=p.parse_args()
    q.need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode,
           "isolated original assertions without bytecode substitution")
    for key,value in vars(args).items():
        if isinstance(value,Path):
            setattr(args,key,value.resolve())
    fixed=frozen();reader=binding(fixed)
    if args.command in ("native","controls"):
        result=execute(args,fixed,reader)
    else:
        result=replay(args,fixed,reader) if args.command=="replay" else compare(args,fixed,reader)
        args.output.parent.mkdir(parents=True,exist_ok=True)
        q.save(args.output,result)
    print(json.dumps({k:result[k] for k in ("status","family","kind","census","cases","calls","values",
        "frames","owner_observations","native_executed","torch_executed") if k in result},sort_keys=True))


if __name__=="__main__":
    main()

