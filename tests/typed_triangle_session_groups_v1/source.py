#!/usr/bin/env python3
"""Complete original3104 source and production2492 group receiving inverses; no native/Torch execution."""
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
_COMMON=ROOT/"tests/typed_view_coexistence_v1/common.py"
_raw=_COMMON.read_bytes()
if hashlib.sha256(_raw).hexdigest() != "119f446b9a10b30f269647567b4da1114f8aad3e8bbe36c73738e77d82ef99c0":
    raise AssertionError("whole published complete runtime common source")
_spec=importlib.util.spec_from_file_location("groups_complete_original_runtime_common",_COMMON)
common=importlib.util.module_from_spec(_spec)
exec(compile(_raw,str(_COMMON),"exec",dont_inherit=True,optimize=0),common.__dict__)
if _COMMON.read_bytes() != _raw:
    raise AssertionError("complete original common source changed on import")
need=common.need
identity=common.byte_identity
admission=common.load(HERE/"native_admission.py","groups_complete_production2492_admission",
    "09fb1d4530a0971da24337b821a6d63af961896a7bf62b6a0e6ecd0fd3deab1f")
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
    need(ledger["schema"] == "heptatorch.typed3104.explicit2492.session-group-source-edits.v1"
         and set(ledger["current_files"]) == set(admission.GROUP_FILES)-{"source-edits.json"},
         "complete explicit2492 receiving ledger and every current physical source")
    for name,pin in ledger["current_files"].items():
        inputs.read(HERE/name,pin)
    for path,pin in ledger["fixed"].items():
        inputs.read(ROOT/path,pin)
    rows=[]
    for record in ledger["whole_sources"]:
        original=inputs.read(ROOT/record["original_path"],record["original"])
        current=inputs.read(ROOT/record["path"],record["current"])
        need(original == record["original_text"].encode("utf-8"),"whole physical original receiving source")
        proof=inverse(original,current,record)
        old,new=definitions(original),definitions(current)
        for name,pin in record["preserved_complete_definitions"].items():
            need(name in old and name in new and old[name] == new[name] and identity(new[name]) == pin,
                 "exact lexical qualified whole original predicate preserved: "+name)
        rows.append(dict(path=record["path"],original_path=record["original_path"],
                         proof=proof,preserved_complete_definitions=record["preserved_complete_definitions"]))
    drafts=[]
    for record in ledger["authored_draft_inverses"]:
        original=record["original_text"].encode("utf-8")
        current=inputs.read(ROOT/record["path"],record["current"])
        proof=inverse(original,current,record)
        drafts.append(dict(path=record["path"],proof=proof,
            original_was_unpublished_author_draft=True,old_numerical_source_claimed=False))
    helpers=[]
    for record in ledger["helper_sources"]:
        whole=inputs.read(ROOT/record["original_path"],record["whole_original_identity"])
        original=definitions(whole)[record["original_name"]]
        current=definitions(inputs.read(ROOT/record["path"]))[record["name"]]
        need(original == record["original_text"].encode("utf-8"),
             "complete original physical helper before its explicit schema-only adaptation")
        helpers.append(dict(path=record["path"],name=record["name"],proof=inverse(original,current,record)))
    for path,record in ledger["unchanged_inputs"].items():
        raw=inputs.read(ROOT/path,record["identity"])
        actual=definitions(raw)
        need(set(actual) == set(record["complete_definitions"])
             and all(identity(actual[name]) == pin for name,pin in record["complete_definitions"].items()),
             "complete original numerical program and exact lexical callable population")
    return dict(whole_sources=rows,authored_draft_inverses=drafts,whole_helper_inverses=helpers,
                complete_original_definitions=ledger["unchanged_inputs"])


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
    names=("native_admission","plan","binding","native","replay","negative","resources",
           "transport","custody","launch","groups","qualify")
    for name in names:
        path=HERE/(name+".py")
        entries[name]=common.load(path,"typed3104_actual_group_source_"+name,
                                 ledger["current_files"][name+".py"]["sha256"])
    predicates=common.program.predicates
    result={name:predicates.assert_actual_module(module) for name,module in entries.items()}
    result["whole_original_program"]=common.program.predicate_census(common.program)
    result["whole_original_activation"]=predicates.assert_actual_module(entries["native"].activation)
    result["whole_current_admission"]=admission.binding_census(predicates)
    need(entries["native"].program.__file__ == entries["replay"].program.__file__ ==
         str(ROOT/"tests/typed_triangle_scoped_complete2487_v1/program.py"),
         "actual original program physical path retained for native and raw replay")
    return entries,result

def workflow_sources(inputs,ledger):
    path=ROOT/".github/workflows/hia-typed-triangle-session-groups2492.yml"
    record=json.loads(inputs.read(ROOT/"reports/typed_triangle_session_groups_v1/workflow-edits.json"))
    old_path=".github/workflows/hia-typed-triangle-scoped-complete2487.yml"
    need(record["schema"] == "heptatorch.typed3104.explicit2492.session-groups-workflow-inverse.v1"
         and record["path"] == old_path and record["original_path"] == old_path
         and record["current_path"] == path.relative_to(ROOT).as_posix(),
         "entire original and current execution workflow identities")
    original=inputs.read(ROOT/old_path,ledger["fixed"][old_path])
    current=inputs.read(path)
    need(record["original_text"].encode("utf-8") == original,"whole original typed3104 workflow")
    proof=inverse(original,current,record)
    def steps(raw):
        matches=list(re.finditer(rb"(?m)^      - name: ([^\n]+)\n",raw))
        boundaries=[m.start() for m in re.finditer(rb"(?m)^  [A-Za-z0-9_-]+:\n",raw)]
        result={}
        for index,match in enumerate(matches):
            name=match[1].decode("utf-8")
            need(name not in result,"one unique complete named step throughout every job")
            ends=[len(raw),*[x for x in boundaries if x>match.start()]]
            if index+1<len(matches):
                ends.append(matches[index+1].start())
            result[name]=raw[match.start():min(ends)]
        return result
    old_steps,new_steps=steps(original),steps(current)
    need(record["complete_original_step_names"] == list(old_steps)
         and record["current_step_names"] == list(new_steps),
         "complete exact ordered workflow execution-step census")
    for row in record["preserved_steps"]:
        need(new_steps[row["current_name"]] == old_steps[row["original_name"]].replace(
                 b"hia-typed-triangle-scoped-complete2487",b"hia-typed-triangle-session-groups2492"),
             "whole original source/private/bootstrap/receipt step preserved: "+row["original_name"])
    jobs=[m[1].decode("ascii") for m in re.finditer(rb"(?m)^  ([A-Za-z0-9_-]+):\n",current)
          if m[1] not in (b"workflow_dispatch",b"push")]
    need(jobs == record["new_jobs"] ==
         ["cold-reference","group-0","group-1","group-2","group-3","auxiliary","join"]
         and current.count(b"timeout-minutes: 360") == 7,
         "one complete cold/reference job, four complete session groups, all auxiliaries and strict final join")
    return dict(**proof,original_path=old_path,current_path=path.relative_to(ROOT).as_posix(),
        complete_original_step_names=list(old_steps),current_step_names=list(new_steps),
        preserved_steps=record["preserved_steps"],new_jobs=jobs,
        old_runtime_qualification_transferred=False)

def check(shared_inputs=None):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize and sys.implementation.name == "cpython"
         and sys.version_info[:2] == (3,12),"literal unoptimized isolated CPython3.12 source guard")
    inputs=admission.reference.Inputs()
    inputs.read(Path(__file__).resolve())
    ledger=json.loads(inputs.read(HERE/"source-edits.json"))
    need({p.name for p in HERE.iterdir() if p.is_file()} == set(admission.GROUP_FILES),
         "every receiving file explicitly inventoried without an unlisted implementation")
    current=runtime_sources(inputs,ledger)
    workflow=workflow_sources(inputs,ledger)
    sources=admission.source_inventory(inputs)
    for relative in sorted(sources):
        path=ROOT/relative
        raw=inputs.read(path,sources[relative])
        if path.suffix == ".py":
            compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
    old_source=common.load(OLD_SOURCE,"groups_whole_original_typed3104_source",OLD_SOURCE_SHA)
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
         "whole original source guard, every3104/refusal/resource predicate and all19 CodeType fields")
    gate=admission.current_binding()
    parent=inputs.read(ROOT/"reports/scoped_complete2487_v1/candidate2487.hepta",admission.PARENT_SOURCE)
    original_parent,candidate,source=gate.COMPOSER.compose(parent,"2492")
    need(original_parent == parent and identity(candidate) == admission.CANDIDATE_SOURCE
         and source["schema"] == "heptatorch.typed-view-coexistence.paired-source.v1"
         and source["status"] == "SOURCE_ONLY_EXPLICIT_TYPED_VIEW_COEXISTENCE2492_DERIVED"
         and source["functions"] == 2492 and source["original_parent_functions"] == 2487
         and source["activation_record"] == [60028,1,1,225,0,0,0,0]
         and len(source["complete_typed_SSA"]) == 8
         and all(source[key] is False for key in ("native_executed","Torch_executed",
             "compiler_executed","runtime_qualified","native_stack_and_Owner_rollback_qualified"))
         and source["public_qualification"] == "HOLD",
         "whole2492 source constructor and full original scoped/legacy/canonical ancestry")
    entries,codes=entry_census(ledger)
    plan=entries["plan"].controls()
    need(plan["partition"]["sessions"] == 194 and plan["partition"]["cases"] == 3104
         and [row["selected_sessions"] for row in plan["partition"]["groups"]] == [49,49,48,48]
         and [row["selected_cases"] for row in plan["partition"]["groups"]] == [784,784,768,768]
         and plan["partition"]["main_session_activation_frames"] == 194
         and plan["partition"]["separate_resource_activation_frames"] == 12
         and plan["partition"]["total_activation_frames"] == 206
         and plan["partition"]["original_numerical_counters_include_activation"] is False,
         "entire declared3104 population in194 indivisible original sessions plus separate activation records")
    ordinary=Path("/ordinary-source-plan")
    argv=[]
    for group in range(4):
        rows=entries["launch"].stages(ordinary/"candidate/cold-a/heptatorch",
            ordinary/"candidate/candidate.json",ordinary/"reference",ordinary/("group-"+str(group)),
            ordinary/"domain-reference","group",group)
        need([row[0] for row in rows] == ["native","replay"]
             and all(row[3] == 7200 for row in rows)
             and all(row[1] == HERE/(row[0]+".py") for row in rows),
             "every whole-session native/pure group retains physical entries and7200-second deadlines")
        argv.extend([dict(name=row[0],path=str(row[1]),argv=row[2],timeout_seconds=row[3]) for row in rows])
    auxiliary=entries["launch"].stages(ordinary/"candidate/cold-a/heptatorch",
        ordinary/"candidate/candidate.json",ordinary/"reference",ordinary/"auxiliary",
        ordinary/"domain-reference","auxiliary")
    need([row[0] for row in auxiliary] ==
             ["negative-native","negative-replay","resources-native","resources-replay"]
         and [row[3] for row in auxiliary] == [600,600,1800,1800]
         and entries["resources"].LOW == 20<<20 and entries["resources"].HIGH == 128<<20
         and len(entries["resources"].resource_population()) == 12
         and len(entries["negative"].domain_fixtures.cases()) == 8
         and entries["native"].activation.ACTIVATE == (60028,1,1,225,0,0,0,0),
         "all original auxiliary populations, memory/process limits and exact explicit activation")
    argv.extend([dict(name=row[0],path=str(row[1]),argv=row[2],timeout_seconds=row[3]) for row in auxiliary])
    control=source_controls()
    need(admission.source_inventory(inputs) == sources and entry_census(ledger)[1] == codes,
         "all whole receiving source bytes and actual live CodeType values unchanged")
    complete=inputs.recheck()
    if shared_inputs is not None:
        for path,pin in complete.items():
            shared_inputs.read(Path(path),pin)
    return json.loads(admission.canonical(dict(
        schema="heptatorch.typed3104.explicit2492.session-groups-source.v1",
        status="PASS_COMPLETE_EXPLICIT2492_TYPED3104_SESSION_GROUP_SOURCE_ONLY",
        current_receiving_sources=current,complete_workflow_inverse=workflow,sources=sources,
        complete_original_typed3104_source=original,complete_explicit2492_source=source,
        complete_actual_CodeType_census=codes,complete_source_controls=control,
        complete_partition_controls=plan,complete_supervised_stage_plan=argv,
        main_sessions=194,main_cases=3104,main_backwards=24832,main_lifetime_phases=49664,
        main_session_activation_frames=194,separate_resource_activation_frames=12,total_activation_frames=206,
        noncontiguous_sessions=8,noncontiguous_backwards=48,noncontiguous_activation_frames=0,
        resource_sessions=12,resource_allocation_failures=96,resource_recoveries=96,
        total_actual_native_children_required=214,supervised_native_and_pure_stages=12,
        original_stack_path_limit=8384512,original_stack_reserve_bytes=4096,
        complete_inputs=complete,all_inputs_unchanged=True,
        native_executed=False,Torch_executed=False,compiler_executed=False,
        previous_qualification_transferred=False,runtime_qualified=False,public_qualification="HOLD")))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    report=check()
    output=args.output.resolve()
    need(not output.exists(),"fresh source-only preflight output")
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open("x") as stream:
        stream.write(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(admission.canonical({key:report[key] for key in (
        "status","main_sessions","main_cases","main_backwards","main_lifetime_phases",
        "main_session_activation_frames","separate_resource_activation_frames",
        "native_executed","Torch_executed","public_qualification")}),flush=True)


if __name__ == "__main__":
    main()
