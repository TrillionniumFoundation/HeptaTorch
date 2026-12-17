#!/usr/bin/env python3
"""Whole original source guards and complete explicit2492 runtime derivations; no native or Torch execution."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
_raw=(HERE/"common.py").read_bytes()
if hashlib.sha256(_raw).hexdigest() != "119f446b9a10b30f269647567b4da1114f8aad3e8bbe36c73738e77d82ef99c0":
    raise AssertionError("complete actual runtime common source")
_spec=importlib.util.spec_from_file_location("coexist_complete_runtime_common",HERE/"common.py")
common=importlib.util.module_from_spec(_spec)
exec(compile(_raw,str(HERE/"common.py"),"exec",dont_inherit=True,optimize=0),common.__dict__)
if (HERE/"common.py").read_bytes() != _raw:
    raise AssertionError("complete common source changed on import")
need=common.need
identity=common.byte_identity
OLD_SOURCE=ROOT/"tests/typed_triangle_scoped_complete2487_v1/source.py"
OLD_SOURCE_SHA="66f152b7c8e401f4ce64641576e02cb6ccf87e685286fc8813445ba419c77933"


def definitions(raw):
    lines=raw.decode("utf-8").splitlines(keepends=True)
    tree=ast.parse(raw)
    result={}
    def walk(node,scope):
        for child in ast.iter_child_nodes(node):
            if isinstance(child,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
                name=".".join((*scope,child.name))
                need(name not in result,"one complete lexical qualified definition: "+name)
                start=min([child.lineno,*[value.lineno for value in child.decorator_list]])
                result[name]="".join(lines[start-1:child.end_lineno]).encode("utf-8")
                walk(child,(*scope,child.name))
            else:
                walk(child,scope)
    walk(tree,())
    return result


def positions(source,part):
    need(bool(part),"nonempty whole inverse context")
    found=[]
    at=source.find(part)
    while at >= 0:
        found.append(at)
        at=source.find(part,at+1)
    return found


def inverse(original,current,record):
    need(identity(original) == record["original"] and identity(current) == record["current"],
         "both entire source identities before all forward/position/global inverse stages")
    derived=original
    for row in record["edits"]:
        before,after=row["before"].encode("utf-8"),row["after"].encode("utf-8")
        wanted=positions(derived,before)
        need(type(row["count"]) is int and row["count"] > 0
             and identity(derived) == row["input"] and wanted == row["positions"]
             and len(wanted) == row["count"],"all original edit positions and complete input")
        derived=derived.replace(before,after)
        expected=[p+i*(len(after)-len(before)) for i,p in enumerate(wanted)]
        need(identity(derived) == row["output"] and expected == row["inverse_positions"]
             and positions(derived,after) == expected,
             "all complete edited output and exact reverse-context positions")
    need(derived == current,"whole forward reconstruction")
    restored=current
    for row in reversed(record["edits"]):
        before,after=row["before"].encode("utf-8"),row["after"].encode("utf-8")
        need(identity(restored) == row["output"] and positions(restored,after) == row["inverse_positions"],
             "complete reverse stage identity and all occurrences")
        positional=restored
        for at in reversed(row["inverse_positions"]):
            need(positional[at:at+len(after)] == after,"exact recorded reverse context")
            positional=positional[:at]+before+positional[at+len(after):]
        global_inverse=restored.replace(after,before)
        need(positional == global_inverse and identity(positional) == row["input"],
             "whole recorded-position and global literal inverses agree")
        restored=positional
    need(restored == original,"entire exact original source restored")
    return dict(original=identity(original),current=identity(current),
                complete_edits=len(record["edits"]),whole_forward=True,
                whole_position_inverse=True,whole_global_inverse=True)


def source_controls():
    fixture=b"def main():\n    def owner():\n        return 1\n    try:\n        def stage():\n            return 2\n    finally:\n        pass\n"
    found=definitions(fixture)
    need(set(found) == {"main","main.owner","main.stage"}
         and found["main.stage"] == b"        def stage():\n            return 2\n",
         "transparent control containers preserve lexical sibling scope and entire body")
    for text in (b"def main():\n    def a():\n        pass\n    def a():\n        pass\n",
                 b"if True:\n    def a():\n        pass\nelse:\n    def a():\n        pass\n"):
        try:
            definitions(text)
        except AssertionError:
            pass
        else:
            raise AssertionError("ambiguous complete definition accepted")
    sample=dict(original=identity(b"before\n"),current=identity(b"after\n"),edits=[
        dict(name="one whole line",before="before\n",after="after\n",count=1,
             positions=[0],inverse_positions=[0],input=identity(b"before\n"),output=identity(b"after\n"))])
    inverse(b"before\n",b"after\n",sample)
    for key,value in (("current",identity(b"other\n")),("original",identity(b"other\n"))):
        changed=json.loads(json.dumps(sample));changed[key]=value
        try:
            inverse(b"before\n",b"after\n",changed)
        except AssertionError:
            pass
        else:
            raise AssertionError("whole source identity corruption accepted")
    for key,value in (("positions",[1]),("inverse_positions",[1]),("count",2)):
        changed=json.loads(json.dumps(sample));changed["edits"][0][key]=value
        try:
            inverse(b"before\n",b"after\n",changed)
        except AssertionError:
            pass
        else:
            raise AssertionError("whole source inverse corruption accepted")
    return dict(exact_qualified_control_container_body=True,duplicate_refusals=2,
                whole_inverse_positive_controls=1,whole_inverse_negative_controls=5)

def runtime_sources(inputs,ledger):
    need(ledger["schema"] == "heptatorch.typed-view-coexistence.runtime-source-edits.v1",
         "complete explicit runtime inverse ledger")
    for path,pin in ledger["current"].items():
        inputs.read(ROOT/path,pin)
    for path,pin in ledger["fixed"].items():
        inputs.read(ROOT/path,pin)
    rows=[]
    for record in ledger["whole_sources"]:
        original=inputs.read(ROOT/record["original_path"],record["original"])
        current=inputs.read(ROOT/record["path"],record["current"])
        need(original == record["original_text"].encode("utf-8"),"complete original physical before-image")
        proof=inverse(original,current,record)
        old,new=definitions(original),definitions(current)
        for name,pin in record["preserved_complete_definitions"].items():
            need(name in old and name in new and old[name] == new[name] and identity(new[name]) == pin,
                 "exact complete qualified original definition preserved: "+name)
        proof.update(path=record["path"],original_path=record["original_path"],
            preserved_complete_definitions=record["preserved_complete_definitions"])
        rows.append(proof)
    helpers=[]
    for record in ledger["helper_sources"]:
        original=definitions(inputs.read(ROOT/record["original_path"]))[record["original_name"]]
        current=definitions(inputs.read(ROOT/record["path"]))[record["name"]]
        need(original == record["original_text"].encode("utf-8"),"whole physical original helper body")
        proof=inverse(original,current,record)
        helpers.append(dict(path=record["path"],name=record["name"],proof=proof))
    for record in ledger["unchanged_helpers"]:
        before=definitions(inputs.read(ROOT/record["original_path"]))[record["original_name"]]
        after=definitions(inputs.read(ROOT/record["path"]))[record["name"]]
        need(before == after == record["body"].encode("utf-8") and identity(after) == record["identity"],
             "entire actual execution/process helper preserved")
    old_definitions={}
    for path,record in ledger["unchanged_inputs"].items():
        raw=inputs.read(ROOT/path,record["identity"])
        actual=definitions(raw)
        need(set(actual) == set(record["complete_definitions"])
             and all(identity(actual[name]) == pin for name,pin in record["complete_definitions"].items()),
             "all complete original isolation, numerical and transport definitions")
        old_definitions[path]=record
    return dict(whole_sources=rows,whole_helper_inverses=helpers,
        unchanged_helpers=ledger["unchanged_helpers"],complete_original_definitions=old_definitions)


def short_callers(inputs,candidate):
    path=ROOT/"tools/current_runtime/typed_view_coexistence_v1/short_portable.py"
    wrapper=common.load(path,"coexist_actual_short_source",common.identity(path)["sha256"])
    image=wrapper.load_image()
    original,original_raw,image_proof=image.module()
    parsed=original.parse_source(candidate)
    owners=inputs.read(ROOT/"tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta")
    owner_parsed=original.parse_source(owners,unit=True)
    signatures=dict(parsed["signatures"])
    for name,value in owner_parsed["signatures"].items():
        if name in signatures:
            need(signatures[name] == value,"complete exact shared production/Owner ABI")
        signatures[name]=value
    limits=dict(original.LIMITS)
    need(limits["parameters"] == 16 and limits["results"] == 3 and limits["objects"] == 64
         and limits["stack_path_bytes"] == 8384512 and limits["stack_bytes"] == 8388608
         and limits["stack_reserve_bytes"] == 4096
         and limits["stack_path_bytes"]+limits["stack_reserve_bytes"] == limits["stack_bytes"],
         "all original physical ABI/object limits and entire reserved native stack remain exact")
    proofs={}
    for capacity in (32,63):
        implementation,derived,proof=wrapper.module(capacity)
        need(proof["complete_original_image16_derivation"] == image_proof
             and implementation.LIMITS == limits and len(proof["edits"]) == 3
             and proof["original_entry"] == "step"
             and proof["actual_link_entry"] == "coexist60028_short"+str(capacity)+"_step",
             "complete original portable gate and one explicit independently linked caller")
        reconstruction=inverse(original_raw,derived,proof)
        raw=inputs.read(ROOT/("tools/current_runtime/typed_view_coexistence_v1/short"+str(capacity)+".hepta"))
        unit=implementation.parse_source(raw,unit=True)
        entry=proof["actual_link_entry"]
        need(unit["functions"] == 1 and unit["exports"] == [entry]
             and set(unit["imports"]) == {"step","coexist60028_record"}
             and unit["calls"][entry] == {"step","coexist60028_record"}
             and unit["signatures"][entry] == signatures["step"]
             and all(unit["imports"][name] == signatures[name] for name in unit["imports"]),
             "every actual caller import/export matches the full production/Owner function ABI")
        proofs[str(capacity)]=dict(complete_derivation=proof,whole_inverse=reconstruction,
            complete_source=identity(raw),definitions=list(unit["definitions"]),
            imports={name:[[part.decode("ascii") for part in group] for group in signature]
                     for name,signature in unit["imports"].items()},
            calls={name:sorted(value) for name,value in unit["calls"].items()},
            functions=unit["functions"],blocks=unit["blocks"],instructions=unit["instructions"],
            all_original_limits=limits,native_execution_required=True)
    return proofs


def entry_census(ledger):
    entries={}
    for name in ("native","replay","isolation_replay","launch","qualify"):
        path=HERE/(name+".py")
        pin=ledger["current"][path.relative_to(ROOT).as_posix()]
        entries[name]=common.load(path,"coexist_source_entry_"+name,pin["sha256"])
    predicates=common.program.predicates
    result={name:predicates.assert_actual_module(module) for name,module in entries.items()}
    original,B=entries["isolation_replay"].original_modules()
    need(set(original.FAMILIES) == {217,220} and original.B is B,
         "the whole original isolation program retains both original unactivated families")
    result["whole_original_isolation"]=predicates.assert_actual_module(original)
    result["whole_original_branching"]=predicates.assert_actual_module(B)
    result["whole_original_scenarios"]=predicates.assert_actual_module(B.S)
    result["whole_original_program"]=common.program.predicate_census(common.program)
    return entries,result

def workflow_sources(inputs,ledger):
    path=ROOT/".github/workflows/hia-typed-view-coexistence2492.yml"
    record=json.loads(inputs.read(ROOT/"reports/explicit_legacy_coexist2492_v1/runtime-workflow-edits.json"))
    old_path=".github/workflows/hia-scoped-complete2487-cold-build.yml"
    need(record["schema"] == "heptatorch.typed-view-coexistence.runtime-workflow-inverse.v1"
         and record["path"] == old_path and record["original_path"] == old_path
         and record["current_path"] == path.relative_to(ROOT).as_posix(),
         "complete original and current workflow paths")
    original=inputs.read(ROOT/old_path,ledger["fixed"][old_path])
    current=inputs.read(path)
    need(record["original_text"].encode("utf-8") == original,"entire actual original cold workflow")
    proof=inverse(original,current,record)
    def steps(raw):
        matches=list(re.finditer(rb"(?m)^      - name: ([^\n]+)\n",raw))
        result={}
        for index,match in enumerate(matches):
            name=match[1].decode("utf-8")
            need(name not in result,"one exact whole named execution step")
            end=matches[index+1].start() if index+1<len(matches) else len(raw)
            result[name]=raw[match.start():end]
        return result
    old_steps,new_steps=steps(original),steps(current)
    preserved=["Check out the pinned HIA compiler source","Preserve all original1025 source predicates and check the complete typed triangle union","Preserve all1284 original source predicates and bind explicit public acquisition","Bind every complete typed3104 producer and execute source Payload and actual CodeType controls before bootstrap","Prove the whole original collector inverse and exact host deadline before private preparation","Admit the exact unused-first-page reader and every complete original typed3104 gate","Admit the complete positive64 receiving sources and every original typed3104 control","Admit every complete parent88 successor16 source inverse and actual callable","Reconstruct all2487 guarded functions and replay every complete receiver inverse","Rebuild the fixed compiler, input32 linker and independent image16 linker","Upload the complete source and cold-build artifact","Retry a failed artifact upload once"]
    need(record["complete_original_step_names"] == list(old_steps)
         and record["current_step_names"] == list(new_steps)
         and record["preserved_step_names"] == preserved
         and len(old_steps) == 18 and len(new_steps) == 22,
         "complete ordered original18 and current22 execution steps")
    for name in preserved:
        need(new_steps[name] == old_steps[name].replace(
                b"hia-scoped-complete2487-cold-build",b"hia-typed-view-coexistence2492"),
             "entire original source, toolchain or artifact step preserved: "+name)
    need(b"timeout-minutes: 360" in current
         and current.count(b"--side parent") == current.count(b"--side candidate") == 1
         and current.count(b"tests/typed_view_coexistence_v1/launch.py") >= 2
         and current.count(b"tests/typed_view_coexistence_v1/qualify.py") >= 2,
         "complete separate parent/candidate cold route and actual native/pure/final entry points")
    return dict(**proof,original_path=old_path,current_path=path.relative_to(ROOT).as_posix(),
                complete_original_step_names=list(old_steps),current_step_names=list(new_steps),
                preserved_step_names=preserved,old_runtime_qualification_transferred=False)

def check():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize and sys.implementation.name == "cpython"
         and sys.version_info[:2] == (3,12),"literal unoptimized isolated CPython3.12 source guard")
    inputs=common.Inputs()
    inputs.read(Path(__file__).resolve())
    ledger=json.loads(inputs.read(HERE/"runtime-edits.json"))
    need({p.name for p in HERE.iterdir() if p.is_file()} == set(common.OWN_TESTS),
         "every current runtime file is explicitly inventoried")
    sources=common.sources()
    current=runtime_sources(inputs,ledger)
    workflow=workflow_sources(inputs,ledger)
    for relative in sorted(sources):
        path=ROOT/relative
        raw=inputs.read(path,sources[relative])
        if path.suffix == ".py":
            compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
    old_source=common.load(OLD_SOURCE,"coexist_whole_original_typed3104_source",OLD_SOURCE_SHA)
    original=old_source.check()
    need(original["status"] == "PASS_COMPLETE_TYPED3104_SCOPED_COMPLETE2487_RECEIVING_SOURCE_CONTROLS"
         and original["cases"] == 3104 and original["native_sessions_required"] == 194
         and original["committed_backwards_required"] == 24832 and original["lifetime_phases_required"] == 49664
         and original["resource_sessions_required"] == 12
         and original["resource_allocation_failures_required"] == 96
         and original["resource_backward_recoveries_required"] == 96
         and len(original["complete_CodeType_fields"]) == 19
         and original["native_executed"] is original["Torch_executed"] is False
         and original["public_qualification"] == "HOLD",
         "entire unchanged existing typed3104 source guard, numerical/resource obligations and actual CodeType controls")
    parent=inputs.read(ROOT/"reports/scoped_complete2487_v1/candidate2487.hepta",
                       common.ADMISSION.BUILDER.SOURCES["2492"]["parent"])
    original_parent,candidate,source=common.ADMISSION.COMPOSER.compose(parent,"2492")
    need(original_parent == parent
         and identity(candidate) == common.ADMISSION.BUILDER.SOURCES["2492"]["candidate"]
         and source["schema"] == "heptatorch.typed-view-coexistence.paired-source.v1"
         and source["status"] == "SOURCE_ONLY_EXPLICIT_TYPED_VIEW_COEXISTENCE2492_DERIVED"
         and source["functions"] == 2492 and source["original_parent_functions"] == 2487
         and source["activation_record"] == [60028,1,1,225,0,0,0,0]
         and len(source["complete_typed_SSA"]) == 8
         and all(source[key] is False for key in ("native_executed","Torch_executed",
             "compiler_executed","runtime_qualified","native_stack_and_Owner_rollback_qualified"))
         and source["public_qualification"] == "HOLD",
         "whole published explicit225 constructor and all original scoped/legacy/canonical source ancestry")
    short=short_callers(inputs,candidate)
    entries,predicates=entry_census(ledger)
    census=common.census()
    plan=common.cases.plan(common.program)
    need(len(plan) == 9 and [row["image"] for row in plan] ==
         ["candidate"]*6+["parent","short32","short63"]
         and common.cases.ACTIVATE == (60028,1,1,225,0,0,0,0)
         and common.cases.SELECTED == (12,1428,1452,2868)
         and len(common.cases.malformed()) == 21,
         "the full explicit boundary plan and original recipe identities")
    parent_path,candidate_path,short_path,output_path=(Path("/ordinary-source-plan")/name
        for name in ("parent","candidate","short-callers","execution"))
    stages=entries["launch"].plan(parent_path,candidate_path,short_path,output_path,Path(sys.executable))
    need([row["name"] for row in stages] == ["old-parent8","old-candidate8","activation-native",
            "activation-pure","old-isolation-pure"]
         and all(row["timeout"] == 7200 for row in stages),
         "both original isolation populations and all boundary native/pure stages retain exact deadlines")
    controls=source_controls()
    need(common.sources() == sources and common.census() == census
         and entry_census(ledger)[1] == predicates,
         "every whole original/current source and every actual entry CodeType unchanged after all source controls")
    complete_inputs=inputs.finish()
    result=dict(schema="heptatorch.typed-view-coexistence.runtime-source.v1",
        status="PASS_COMPLETE_EXPLICIT2492_RUNTIME_SOURCE_ONLY",
        checker=common.identity(Path(__file__).resolve()),sources=sources,
        complete_original_typed3104_source=original,complete_runtime_inverses=current,
        complete_workflow_inverse=workflow,
        complete_explicit2492_source=source,complete_short_caller_source=short,
        actual_entry_CodeTypes=predicates,actual_common_CodeTypes=census,
        complete_runtime_source_controls=controls,complete_boundary_plan=plan,
        complete_supervised_stage_plan=stages,complete_inputs=complete_inputs,
        production_functions=2492,parent_functions=2487,companion_functions_each=2493,
        production_units_each=44,companion_units_each=45,
        production_cold_compile_link_processes=180,companion_compile_link_processes=92,
        original_isolation_native_children=16,new_boundary_native_children=9,
        separately_recorded_successful_activation_frames=5,
        original_typed_setup_and_release_cycles=8,full3104_execution_pending=True,
        original_stack_path_limit=8384512,original_stack_reserve_bytes=4096,
        native_executed=False,Torch_executed=False,compiler_executed=False,
        old_qualification_transferred=False,runtime_qualified=False,public_qualification="HOLD")
    return json.loads(common.canonical(result))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    output=args.output.resolve()
    need(not output.exists(),"fresh complete source preflight output")
    report=check()
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open("x") as stream:
        stream.write(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(common.canonical({key:report[key] for key in
        ("status","production_functions","parent_functions","companion_functions_each",
         "original_isolation_native_children","new_boundary_native_children",
         "native_executed","Torch_executed","public_qualification")}),flush=True)


if __name__ == "__main__":
    main()
