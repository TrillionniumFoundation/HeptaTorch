"""Admit both complete original source graphs and every explicit positive64 control producer."""
import argparse
import ast
import contextlib
import copy
import hashlib
import importlib.util
import inspect
import json
from pathlib import Path
import re
import sys
import tempfile
import textwrap
import types

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
COMMON_SHA="65c3fe435843cbb473a29314442b1aaa050da969dbc19b164bc98737700804d0"
LEDGER_SHA="54f7d8bc0cdd53da343524f55b156bb1a28b82183d893681d2de920dc6ca8fdd"
CONSTRUCT_SHA="be5f8f3160acd2f4746547ab6fa6e3df6370bee9ec754ae506bb31a7246304d2"
PARENT_SHA="3afa97c2da4cf4f0bc942219c2f84c6e67ab463c7a9cf38183e342d2ae8e70fe"
PREDICATES="tests/typed_triangle_canonical_leaf2440_v1/predicates.py"
PREDICATES_SHA="61878df4df968fa6969812c17e4477628003ff23f18eb7e4d1bb2ee4eeaf17f2"
WORKFLOW=".github/workflows/hia-scoped-complete2487-boundaries.yml"
_raw=(HERE/"common.py").read_bytes()
if hashlib.sha256(_raw).hexdigest()!=COMMON_SHA:raise AssertionError("entire controls guard common")
_spec=importlib.util.spec_from_file_location("scope_boundary_guard_common",HERE/"common.py")
common=importlib.util.module_from_spec(_spec)
exec(compile(_raw,str(HERE/"common.py"),"exec",dont_inherit=True,optimize=0),common.__dict__)
need=common.need
construct=common.load(HERE/"construct.py","scope_boundary_guard_constructor",CONSTRUCT_SHA)
predicates=common.load(ROOT/PREDICATES,"scope_boundary_original_complete_CodeTypes",PREDICATES_SHA)


def code_at(code, qualified):
    for name in qualified.split("."):
        matches=[value for value in code.co_consts if type(value)is types.CodeType and value.co_name==name]
        need(len(matches)==1,"one complete lexical compiled CodeType: "+qualified)
        code=matches[0]
    return code


def normalized(code, filename, delta=0):
    return code.replace(co_filename=filename,co_firstlineno=code.co_firstlineno-delta,
        co_consts=tuple(normalized(value,filename,delta) if type(value)is types.CodeType else value
                        for value in code.co_consts))


def actual_module(module, namespace=None):
    scope=module.__dict__ if namespace is None else namespace
    path=Path(module.__file__).resolve(strict=True)
    raw=path.read_bytes()
    tree=ast.parse(raw)
    expected=compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
    result={}
    declared={node.name for node in tree.body if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
    actual={name for name,value in scope.items()
            if (inspect.isfunction(value) or inspect.isclass(value)) and getattr(value,"__module__",None)==module.__name__}
    need(actual==declared,"all actual declared module functions/classes, without an extra callable")
    for node in tree.body:
        if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):
            value=scope[node.name]
            code=code_at(expected,node.name)
            if node.decorator_list:
                need(len(node.decorator_list)==1
                     and ast.unparse(node.decorator_list[0])=="contextlib.contextmanager"
                     and node.name=="package" and hasattr(value,"__wrapped__"),
                     "one explicit ordinary contextmanager wrapper")
                target=value.__wrapped__
                expected_target=types.FunctionType(code,scope)
                expected_wrapper=contextlib.contextmanager(expected_target)
                need(predicates.code_value(value.__code__)==predicates.code_value(expected_wrapper.__code__)
                     and value.__closure__ and value.__closure__[0].cell_contents is target,
                     "entire standard contextmanager wrapper and exact actual wrapped function")
                result[node.name+":contextmanager-wrapper"]=predicates.code_identity(value.__code__)
                value=target
            need(inspect.isfunction(value) and value.__globals__ is scope
                 and predicates.code_value(value.__code__)==predicates.code_value(code),
                 "all nineteen actual immutable fields, line tables, nested constants and actual globals")
            result[node.name]=predicates.code_identity(value.__code__)
        elif isinstance(node,ast.ClassDef):
            cls=scope[node.name]
            names={child.name for child in node.body if isinstance(child,(ast.FunctionDef,ast.AsyncFunctionDef))}
            present={name for name,value in vars(cls).items() if inspect.isfunction(value)}
            need(names==present,"every complete actual declared class method")
            for name in sorted(names):
                value=vars(cls)[name]
                need(predicates.code_value(value.__code__)==predicates.code_value(code_at(expected,node.name+"."+name)),
                     "all nineteen fields of each complete actual class method")
                result[node.name+"."+name]=predicates.code_identity(value.__code__)
    need(path.read_bytes()==raw,"complete actual source stable after code census")
    return dict(path=path.relative_to(ROOT).as_posix(),source=common.byte_identity(raw),callables=result)


def protected_bodies(before, after, bodies):
    original=compile(before,"<complete-original-source>","exec",dont_inherit=True,optimize=0)
    current=compile(after,"<complete-current-source>","exec",dont_inherit=True,optimize=0)
    result={}
    for row in bodies:
        name=row["name"]
        a,b=construct.definition(before,name),construct.definition(after,name)
        need(a==b and common.byte_identity(a.encode())=={key:row[key] for key in ("bytes","sha256")},
             "every complete protected lexical body: "+name)
        old,new=code_at(original,name),code_at(current,name)
        left=normalized(old,"<same-complete-protected-definition>",old.co_firstlineno-1)
        right=normalized(new,"<same-complete-protected-definition>",new.co_firstlineno-1)
        need(predicates.code_value(left)==predicates.code_value(right),
             "all nineteen protected CodeType fields; only declared filename and entire-definition line shift normalized")
        result[name]=dict(source=common.byte_identity(a.encode()),complete_CodeType=predicates.code_identity(left))
    return result


def virtual_code(source, module, filename, physical_root, profile):
    compiled=compile(source,filename,"exec",dont_inherit=True,optimize=0)
    tree=ast.parse(source)
    result={}
    for node in tree.body:
        if not isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):
            continue
        actual=getattr(module,node.name)
        expected=code_at(compiled,node.name)
        need(predicates.code_value(actual.__code__)==predicates.code_value(expected),
             "entire actually loaded virtual function and every nested immutable field")
        fixed=normalized(actual.__code__,
            actual.__code__.co_filename.replace(str(physical_root),"<complete-generated-source>/"+profile))
        result[node.name]=predicates.code_identity(fixed)
    return result


def planned_candidate(cases):
    rows=cases.rows()
    need(len(rows)==16 and len({(s["base"]["dtype"],len(s["base"]["shape"]),
          s["views"][0]["family"],s["base"]["storage_elements"])for s in rows})==16,
         "all two-dtype/two-rank/two-first-family/two-positive-count inputs")
    snapshots=backs=events=0
    for spec in rows:
        need(spec["implementation_domain"]=="supported" and len(spec["views"])==64
             and spec["topology"]=="alternating64" and spec["roots"]==["v63"]
             and spec["base"]["storage_elements"] in (1,2),
             "every complete explicit positive64 input")
        live=set(cases.roles(spec))
        bound=False
        gradients=0
        for event in cases.plan(spec):
            if event["action"]=="backward":
                backs+=1
                if not bound:
                    live.add("grad"+str(gradients));gradients+=1;bound=True
            elif event["action"]=="clear":
                bound=False
            elif event["action"]=="release":
                need(event["label"] in live,"input-only complete release plan")
                live.remove(event["label"])
            snapshots+=len(live);events+=1
        need(not live and gradients==2,"both complete fresh gradient lifetimes in each source plan")
    need((backs,snapshots,17*snapshots,events)==(96,43024,731408,1216),
         "complete input-derived candidate denominator, never an actual result")
    return dict(cases=16,views=1024,backwards=backs,full17_snapshots=snapshots,
                fields=17*snapshots,ordered_plan_events=events,
                independent_reference_required=True,source_only=True,actual_observation=False)


def virtual_profiles(audit, ledger):
    parent=common.load(HERE/"parent_boundaries.py","scope_boundary_guard_parent",PARENT_SHA)
    results={}
    raw_ledger=json.loads(audit.read(HERE/"producer-edits.json",
        {key:ledger["complete_original_producer_ledger"][key]for key in("bytes","sha256")}))
    for profile in ("parent88","candidate16"):
        files,source=construct.derive(profile)
        current_common_sha=common.byte_identity(audit.read(HERE/"common.py"))["sha256"]
        exact_reference_check='support.sha(common_path.read_bytes())=="'+current_common_sha+'"'
        need(files["reference_binding.py"].decode().count(exact_reference_check)==1,
             "each complete reference reader pins the actual current common before fresh-reference custody")
        current_reader_sha=common.byte_identity(audit.read(HERE/"reference_custody.py"))["sha256"]
        need(files["reference_binding.py"].decode().count('"'+current_reader_sha+'"')==1,
             "each complete reference reader calls the actual current complete custody implementation")
        body_checks={}
        for name,row in raw_ledger["profiles"][profile].items():
            original=audit.read(ROOT/row["original_path"],row["original"]).decode()
            if name.endswith(".py"):
                body_checks[name]=protected_bodies(original,files[name].decode(),row["preserved_complete_definitions"])
        with tempfile.TemporaryDirectory(prefix="heptatorch-complete-scope-source-") as temporary:
            directory=Path(temporary)/profile
            for name,raw in files.items():
                path=directory/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
            need(construct.validate(directory)==source,"all actual temporary generated files equal the complete constructor output")
            with parent.package(directory,("support","cases","model","gate","execution_support","execution_adapter",
                                           "reference_binding")) as package:
                gate=package.gate
                framework=gate.framework(ROOT/"tests/typed_view_vjp_common_v1")
                original_manifest=framework.old.original_inventory()
                code=virtual_code(gate.source,gate.implementation,str(gate.path)+":explicit-mixed88",directory,profile)
                support=package.execution_support
                support_code=virtual_code(support._DERIVED,support._module,
                    str(support._PATH)+":additional-frozen-readers-v3",directory,profile)
                roles={}
                for role in ("qualify","read_record","run"):
                    body,proof=package.execution_adapter.derive(role)
                    frozen=files["frozen/"+role+"221.py"]
                    # The recorded complete whole-body pair is independently invertible without ambiguous numeric-token inverses.
                    need(body!=frozen and len(body)>0 and proof["whole_source_inverse"] is True,
                         "complete original virtual execution source and positional inverse")
                    roles[role]=dict(original=common.byte_identity(frozen),current=common.byte_identity(body),
                                     complete_original_text=frozen.decode(),complete_current_text=body.decode(),
                                     complete_whole_body_forward_and_inverse=True,original_derivation=proof)
                    compile(body,"<complete-generated-source>/"+profile+"/"+role+".py","exec",
                            dont_inherit=True,optimize=0)
                observer=framework.observe
                before=inspect.getsource(observer.original.Memory.view)
                old='words==(MAGIC,1,p["node"],p["incarnation"],n[6],parent[40],words[6],n[80])and 1<=words[6]<=64'
                new='words[0]in(MAGIC,MAGIC_217)and words==(words[0],1,p["node"],p["incarnation"],n[6],parent[40],words[6],n[80])and 1<=words[6]<='+("8"if profile=="parent88"else"64")
                need(before.count(old)==1,"complete original observer method context")
                after=before.replace(old,new,1)
                compiled=compile(textwrap.dedent(after),str(directory/"frozen/observer221.py")+":explicit-creator-tags",
                                 "exec",dont_inherit=True,optimize=0)
                need(predicates.code_value(observer.Memory.view.__code__)==predicates.code_value(code_at(compiled,"view")),
                     "all nineteen fields of the actual complete current physical view decoder")
                helper=None
                if profile=="parent88":
                    _,_,helper=parent.helpers(gate)
                candidates=planned_candidate(package.cases) if profile=="candidate16"else None
                need(package.cases.load(directory/"recipes.jsonl")[0]==files["recipes.jsonl"],
                     "whole exact actual source-generated recipe stream")
                results[profile]=dict(complete_source=source,complete_protected_bodies=body_checks,
                    complete_actual_gate_CodeTypes=code,complete_actual_count_CodeTypes=support_code,
                    complete_virtual_execution_sources=roles,whole_gate_inverse=gate.ADMISSION,
                    whole_observer_inverse=observer.ADMISSION,
                    actual_observer_CodeType=predicates.code_identity(normalized(observer.Memory.view.__code__,
                        "<complete-generated-source>/"+profile+"/frozen/observer221.py:explicit-creator-tags")),
                    complete_original19_manifest=original_manifest,complete_parent_helper_inverses=helper,
                    candidate_input_only_plan=candidates,native_or_Torch_executed=False)
    return results


def source_controls(ledger):
    accepted=[]
    samples=[
        ("main.owner","def main():\n    try:\n        def owner():\n            return 1\n    finally:\n        pass\n"),
        ("Left.owner","class Left:\n    if True:\n        def owner(self):\n            return 2\nclass Right:\n    def owner(self):\n        return 3\n"),
        ("outer.inner","def outer():\n    with object():\n        def inner():\n            return (False, 0, -0.0)\n"),
        ("main.execute","def main():\n    if True:\n        try:\n            def execute():\n                return 'whole'\n        finally:\n            pass\n")]
    for name,raw in samples:
        body=construct.definition(raw,name)
        need(body.startswith(" "* (len(body)-len(body.lstrip()))) and "def "+name.split(".")[-1]+"("in body,
             "one complete ordinary lexical source fixture")
        accepted.append(dict(name=name,source=common.byte_identity(raw.encode()),body=common.byte_identity(body.encode())))
    rejected=[]
    failures=[
        ("missing","def main():\n    pass\n","main.owner"),
        ("sibling","def left():\n    def owner():\n        return 1\ndef right():\n    pass\n","right.owner"),
        ("ambiguous","def main():\n    if True:\n        def owner():\n            return 1\n    else:\n        def owner():\n            return 2\n","main.owner")]
    for label,raw,name in failures:
        try:construct.definition(raw,name)
        except (ValueError,AssertionError):
            rejected.append(label)
        else:raise AssertionError("ordinary lexical source refusal was not preserved: "+label)
    row=copy.deepcopy(ledger["whole_common_inverse"])
    original=row["original_text"]
    for label,mutate in (
        ("wrong-current-whole",lambda r:r["current"].update(sha256="0"*64)),
        ("wrong-recorded-position",lambda r:r["edits"][0]["positions"].__setitem__(0,r["edits"][0]["positions"][0]+1)),
        ("missing-whole-edit",lambda r:r["edits"].pop())):
        changed=copy.deepcopy(row);mutate(changed)
        try:construct.inverse(original,changed)
        except (ValueError,AssertionError):
            rejected.append(label)
        else:raise AssertionError("ordinary complete source journal refusal was not preserved: "+label)
    need(len(accepted)==4 and len(rejected)==6,"all declared ordinary source/whole-inverse controls")
    return dict(accepted=accepted,rejected=rejected,native_or_Torch_executed=False)


def historical_source_build(audit, ledger):
    path=ROOT/"tests/scoped_legacy_session_v1/admission.py"
    paired=common.load(path,"scope_boundary_guard_paired",common.ORIGINAL_PINS[path.relative_to(ROOT).as_posix()])
    canonical=paired.canonical_parent_source(paired.common.Inputs())
    before=audit.read(ROOT/"reports/public_leaf_canonical_handle_v1/candidate2440.hepta",paired.BUILDER.BASE_PARENT)
    parent=audit.read(ROOT/"reports/scoped_legacy_session_v1/parent2444.hepta",paired.BUILDER.PARENT)
    candidate=audit.read(ROOT/"reports/scoped_legacy_session_v1/candidate2444.hepta",paired.BUILDER.CURRENT)
    actual_parent,actual_candidate,proof=paired.COMPOSER.compose(before,"2444")
    need(actual_parent==parent and actual_candidate==candidate
         and proof["schema"]=="heptatorch.scoped-legacy-session.paired-source.v1"
         and proof["status"]=="SOURCE_ONLY_SCOPED_SESSION_FAMILIES_DERIVED"
         and proof["functions"]==2444 and proof["original_parent_functions"]==2440
         and proof["unchanged_function_count"]==2439 and len(proof["changed_scope_functions"])==5
         and proof["transaction_family_word_offset"]==4088
         and proof["allowed_committed_families"]==[0,217,220,223] and proof["scoped2300_family"]==223
         and all(proof[key] is True for key in ("complete_gateway_source_inverse",
             "complete_historical_gateway_derivation","legacy_version1_only",
             "explicit_v2_v3_routes_unchanged","all_original_numerical_and_owner_inputs_unchanged",
             "transaction_preflight_restored","successful_effect_commit_and_failure_rollback_preserved",
             "whole_forward","whole_position_inverse","whole_global_inverse"))
         and all(proof[key] is False for key in ("Owner_layout_changed","Owner_header_fields_added",
             "function_arity_changed","command_format_or_version_changed","expected_status_or_raw_response_rewritten",
             "compiler_executed","native_executed","Torch_executed","old_qualification_transferred",
             "runtime_qualified","full_pytorch_rewrite_complete")),
         "complete guarded source pair and exact original transaction/ABI and numerical boundaries")
    for name,source in (("parent",parent),("candidate",candidate)):
        row=proof["complete_wrap_profiles"][name]
        need(row["functions"]==2444 and row["complete_original_functions"]==2440
             and row["complete_unchanged_functions"]==2437
             and len(row["complete_original_aliases"])==3 and len(row["complete_gateways"])==4
             and row["current"]==common.byte_identity(source)
             and row["undeclared_native_dependencies_added"] is False
             and row["whole_forward"] is row["whole_position_inverse"] is row["whole_global_inverse"] is True,
             "all2437 original full bodies, three complete original aliases and four typed gateways")
    prior=proof["complete_prior_scope_proof"]
    need(prior["functions"]==2440 and prior["unchanged_function_count"]==2435
         and len(prior["local_edits"])==5 and len(prior["whole_source_edits"])==5
         and len(prior["complete_scope_dependencies"])==225 and len(prior["complete_reverse_callers"])==500
         and prior["legacy218_depth8_unchanged"] is True
         and prior["original_empty_scoped_view_refusal_preserved"] is True
         and prior["complete_original3104_inputs_unchanged"] is True
         and prior["old88_parent_depth9_refusals_preserved"] is True
         and prior["old88_depth9_refusals_apply_to_successor"] is False
         and prior["runtime_qualified"] is False,
         "whole original five-edit scope derivation and every original source/callee/reverse boundary")
    journals={}
    for name in ("tools/current_runtime/scoped_view_positive_depth64_v1/build-edits.json",
                 "tools/current_runtime/scoped_view_positive_depth64_v1/constructor-edits.json",
                 "tests/scoped_view_positive_depth64_v1/admission-edits.json",
                 "tools/current_runtime/scoped_legacy_session_v1/build-edits.json",
                 "tests/scoped_legacy_session_v1/admission-edits.json",
                 "tests/scoped_legacy_session_v1/native-admission-edits.json"):
        record=json.loads(audit.read(ROOT/name,{key:ledger["fixed_sources"][name][key]for key in("bytes","sha256")}))
        raw=audit.read(ROOT/record["original_path"],record["original"]).decode()
        current=audit.read(ROOT/record["path"],record["current"]).decode()
        need(raw==record["original_text"],"entire original native/source/cold before-image")
        working=raw;stages=[]
        for edit in record["edits"]:
            count=edit.get("count",1)
            need(working.count(edit["before"])==count>0,"whole fixed constructor/builder edit population")
            positions=[];start=0
            for _ in range(count):
                at=working.index(edit["before"],start)
                working=working[:at]+edit["after"]+working[at+len(edit["before"]):]
                positions.append(at);start=at+len(edit["after"])
            stages.append((edit,positions))
        need(working==current,"entire actual builder/source/admission forward derivation")
        positional=global_inverse=current
        for edit,positions in reversed(stages):
            for at in reversed(positions):
                need(positional[at:at+len(edit["after"])]==edit["after"],"every actual source inverse position")
                positional=positional[:at]+edit["before"]+positional[at+len(edit["after"]):]
            need(global_inverse.count(edit["after"])==edit.get("count",1),"whole fixed source global inverse population")
            global_inverse=global_inverse.replace(edit["after"],edit["before"])
        need(positional==global_inverse==raw,"both complete original source inverse directions")
        retained=record["preserved_complete_definitions"]
        bodies=[dict(name=key,**fact)for key,fact in retained.items()] if isinstance(retained,dict)else retained
        journals[name]=dict(original=record["original"],current=record["current"],
            edits=len(record["edits"]),complete_protected_bodies=protected_bodies(raw,current,bodies),
            whole_forward_and_position_and_global_inverses=True)
    return dict(complete_canonical_parent=canonical,complete_positive64_source=prior,
                complete_guarded2444_source=proof,
                complete_source_cold_inverses=journals,native_compiler_or_application_executed=False)



def complete_receiving_inverses(audit, ledger):
    path=HERE/"receiving-edits.json"
    receiving=json.loads(audit.read(path))
    need(receiving["schema"]=="heptatorch.scoped-complete2487.boundary-receiving-inverses.v1"
         and receiving["original_directory"]==ledger["complete_mother_directory"]
         and receiving["current_directory"]==HERE.relative_to(ROOT).as_posix()
         and receiving["source_only"] is True
         and receiving["old_runtime_qualification_transferred"] is False,
         "one complete current2487 physical and virtual receiving ledger")
    expected={"common.py","construct.py","guarded_reference.py","collect.py","reference_custody.py",
              "parent_boundaries.py","run.py","qualify.py","check.py","producer-edits.json",
              "source-edits.json","README.md"}
    need(set(receiving["files"])==expected,"all twelve migrated physical complete-source inverses")
    physical={}
    for name,row in receiving["files"].items():
        need(row["original_path"]==ledger["complete_mother_directory"]+"/"+name
             and row["current_path"]==(HERE/name).relative_to(ROOT).as_posix(),
             "exact original and current complete receiving paths")
        original=audit.read(ROOT/row["original_path"],row["original"]).decode()
        current=audit.read(HERE/name,row["current"]).decode()
        need(original==row["original_text"] and construct.inverse(original,row)==current,
             "complete physical forward, recorded-position inverse and global inverse")
        protected=protected_bodies(original,current,row["preserved_complete_definitions"]) if name.endswith(".py") else {}
        physical[name]=dict(original=row["original"],current=row["current"],
            edits=len(row["edits"]),complete_protected_bodies=protected,
            whole_forward_and_position_and_global_inverses=True)
    original_path=ROOT/ledger["complete_mother_directory"]/"construct.py"
    original_constructor=common.load(original_path,"scope_complete2487_fixed_mother_constructor",
        ledger["fixed_sources"][original_path.relative_to(ROOT).as_posix()]["sha256"])
    need(set(receiving["virtual_profiles"])=={"parent88","candidate16"},
         "both full original and candidate virtual receiving profiles")
    virtual={}
    for profile in ("parent88","candidate16"):
        old_files,old_proof=original_constructor.derive(profile)
        new_files,new_proof=construct.derive(profile)
        need(set(old_files)==set(new_files) and len(new_files)==29,
             "every original generated file including the complete configuration")
        changes={name for name in old_files if old_files[name]!=new_files[name]}
        rows=receiving["virtual_profiles"][profile]
        need(changes==set(rows)=={"reference_binding.py","build_binding.py","execution_adapter.py"},
             "only three whole receiving files differ; all twenty-five producer files and configuration stay exact")
        checks={}
        for name,row in rows.items():
            before,after=old_files[name].decode(),new_files[name].decode()
            need(before==row["original_text"] and common.byte_identity(old_files[name])==row["original"]
                 and common.byte_identity(new_files[name])==row["current"]
                 and construct.inverse(before,row)==after,
                 "entire actual old/current virtual before-image and both full inverses")
            checks[name]=dict(original=row["original"],current=row["current"],edits=len(row["edits"]),
                protected=protected_bodies(before,after,row["preserved_complete_definitions"]),
                whole_forward_and_position_and_global_inverses=True)
        virtual[profile]=dict(original_complete_admission=old_proof,current_complete_admission=new_proof,
            changed_receiving_files=checks,unchanged_files={name:common.byte_identity(old_files[name])
                for name in old_files if name not in changes})
    need(receiving["all_original_numerical_inputs_and_predicates_unchanged"] is True
         and receiving["all_original_private_reference_and_native_deadlines_unchanged"] is True,
         "explicit original full numerical and process contracts retained")
    return dict(source=common.byte_identity(audit.read(path)),complete_physical_inverses=physical,
        complete_virtual_inverses=virtual,native_or_Torch_executed=False,
        old_runtime_qualification_transferred=False)


def source_build(audit, ledger):
    historical=historical_source_build(audit,ledger)
    path=ROOT/"tests/scoped_complete2487_v1/admission.py"
    paired=common.load(path,"scope_boundary_complete2487_paired",
        common.ORIGINAL_PINS[path.relative_to(ROOT).as_posix()])
    canonical=paired.canonical_parent_source(paired.common.Inputs())
    legacy=paired.complete_legacy_parent_source(paired.common.Inputs())
    before=audit.read(ROOT/"reports/scoped_complete2487_v1/original2487.hepta",paired.BUILDER.BASE_PARENT)
    parent=audit.read(ROOT/"reports/scoped_complete2487_v1/parent2487.hepta",paired.BUILDER.PARENT)
    candidate=audit.read(ROOT/"reports/scoped_complete2487_v1/candidate2487.hepta",paired.BUILDER.CURRENT)
    actual_parent,actual_candidate,proof=paired.COMPOSER.compose(before,"2487")
    need(actual_parent==parent and actual_candidate==candidate
         and proof["schema"]=="heptatorch.scoped-complete2487.paired-source.v1"
         and proof["status"]=="SOURCE_ONLY_COMPLETE2487_SCOPED_SESSION_FAMILIES_AND_POSITIVE64_DERIVED"
         and proof["functions"]==proof["original_parent_functions"]==2487
         and proof["unchanged_function_count"]==2482 and len(proof["changed_scope_functions"])==5
         and len(proof["changed_gateway_functions"])==3
         and proof["base_parent"]==common.byte_identity(before)
         and proof["original_source"]==common.byte_identity(parent)
         and proof["source"]==common.byte_identity(candidate)
         and proof["transaction_family_word_offset"]==4088
         and proof["allowed_committed_families"]==[0,217,220,223] and proof["scoped2300_family"]==223
         and all(proof[key] is True for key in ("complete_gateway_source_inverse",
             "complete_historical_gateway_derivation","legacy_version1_only","explicit_v2_v3_routes_unchanged",
             "original_call_graph_unchanged","existing_entry_unchanged",
             "complete_original3104_inputs_unchanged","old88_parent_depth9_refusals_preserved",
             "successor_depth65_refusals_require_actual_qualification",
             "original_empty_scoped_view_refusal_preserved","legacy218_depth8_unchanged",
             "whole_forward","whole_position_inverse","whole_global_inverse"))
         and all(proof[key] is False for key in ("nested_wrapper_added","Owner_layout_changed",
             "Owner_header_fields_added","function_arity_changed","command_format_or_version_changed",
             "expected_status_or_raw_response_rewritten","compiler_executed","native_executed","Torch_executed",
             "old_qualification_transferred","runtime_qualified","full_pytorch_rewrite_complete")),
         "entire complete2487 source pair, all existing ABI/call edges and original numerical boundaries")
    need(proof["complete_prior_scoped2444_source_admission"]==historical["complete_guarded2444_source"],
         "complete historical scoped2444 proof is retained in its own actual namespace")
    paired.BUILDER.historical_scoped_source_proof(proof["complete_prior_scoped2444_source_admission"])
    paired.BUILDER.historical_legacy_source_proof(proof["complete_prior_legacy_source_admission"])
    for name,source,unchanged,changed in (("parent",parent,2484,3),("candidate",candidate,2479,8)):
        row=proof["complete_profiles"][name]
        need(row["functions"]==row["complete_original_functions"]==2487
             and row["complete_unchanged_functions"]==unchanged
             and len(row["changed_functions"])==changed and row["appended_functions"]==[]
             and len(row["complete_original_aliases"])==3
             and row["original"]==common.byte_identity(before)
             and row["current"]==common.byte_identity(source)
             and row["complete_typed_SSA"]==proof["complete_typed_SSA"][name]
             and len(row["complete_typed_SSA"])==9
             and all(row[key] is True for key in ("whole_forward","whole_position_inverse","whole_global_inverse",
                 "complete_original_call_sequence_unchanged","existing_entry_unchanged"))
             and row["undeclared_native_dependencies_added"] is row["nested_wrapper_added"] is False,
             "every complete current2487 source body, all nine typed gateway/scope functions and original aliases")
    graph=proof["complete_current_scope_graph"]
    need(len(graph["dependencies"])==graph["dependencies_count"]==235
         and len(graph["reverse_callers"])==graph["reverse_callers_count"]==512
         and graph["complete_original_call_sequence_unchanged"] is graph["legacy218_depth8_unchanged"] is True,
         "entire current dependency and reverse-caller closure")
    partitions=proof["complete_partition"]
    need(partitions["base_to_parent_changed_groups"]==[0,35,40]
         and partitions["parent_to_candidate_changed_groups"]==[2,13]
         and partitions["pair_unchanged_units"]==42 and partitions["complete_partition_membership_unchanged"] is True
         and partitions["grouping_limits"]==dict(assignments=3600,blocks=1000,functions=65),
         "all current partition membership and exact complete changed groups")
    for name in ("base","parent","candidate"):
        row=partitions[name]
        need(row["total_units"]==len(row["units"])==44
             and [row[key] for key in ("maximum_group_assignments","maximum_group_blocks","maximum_group_functions")]
                 ==[3597,995,65]
             and row["compiler_executed"] is row["objects_produced"] is row["runtime_qualified"] is False,
             "entire original source checker and each complete 44-unit static partition")
    journals={}
    for name,bodies in ledger["complete_current_core_preserved_definitions"].items():
        record=json.loads(audit.read(ROOT/name,{key:ledger["fixed_sources"][name][key]for key in("bytes","sha256")}))
        raw=audit.read(ROOT/record["original_path"],record["original"]).decode()
        current=audit.read(ROOT/record["path"],record["current"]).decode()
        need(raw==record["original_text"] and construct.inverse(raw,record)==current,
             "whole current constructor/builder/admission source and both exact inverse directions")
        journals[name]=dict(original=record["original"],current=record["current"],edits=len(record["edits"]),
            complete_protected_bodies=protected_bodies(raw,current,bodies),
            whole_forward_and_position_and_global_inverses=True)
    need(set(journals)=={
        "tools/current_runtime/scoped_complete2487_v1/constructor-edits.json",
        "tools/current_runtime/scoped_complete2487_v1/build-edits.json",
        "tests/scoped_complete2487_v1/admission-edits.json",
        "tests/scoped_complete2487_v1/native-admission-edits.json"},
        "all four complete current source and receiver derivation journals")
    return dict(complete_historical_source_and_cold=historical,
        complete_canonical2440_parent=canonical,complete_legacy2487_base=legacy,
        complete_guarded2487_source=proof,complete_current_source_cold_inverses=journals,
        native_compiler_or_application_executed=False,old_runtime_qualification_transferred=False)


def workflow(audit,ledger,own):
    journal=json.loads(audit.read(HERE/"workflow-edits.json"))
    original=ledger["original_workflow"]
    before=audit.read(ROOT/original["path"],{key:original[key]for key in("bytes","sha256")}).decode()
    current=audit.read(ROOT/WORKFLOW).decode()
    need(journal["schema"]=="heptatorch.scoped-complete2487.boundary-workflow-source-inverse.v1"
         and journal["original_path"]==original["path"] and journal["current_path"]==WORKFLOW
         and journal["original_text"]==before and journal["original"]=={key:original[key]for key in("bytes","sha256")}
         and construct.inverse(before,journal)==current,"whole original workflow forward and both complete inverses")
    expected={path:{key:row[key]for key in("bytes","sha256")}for path,row in ledger["fixed_sources"].items()}
    expected.update({(HERE/name).relative_to(ROOT).as_posix():fact for name,fact in own.items() if name!="workflow-edits.json"})
    expected[original["path"]]={key:original[key]for key in("bytes","sha256")}
    marker="          boundary_pins = "
    need(current.count(marker)==1,"one explicit complete boundary source pin block")
    actual_loader='assert dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()) == boundary_pins["tests/scoped_complete2487_controls_v1/check.py"]'
    need(current.count(actual_loader)==1,"the actual preflight exec binds the same complete current pin dictionary")
    parsed,_=json.JSONDecoder().raw_decode(current.split(marker,1)[1])
    need(parsed==dict(sorted(expected.items())) and journal["pins"]==parsed,
         "every complete fixed/current source byte and SHA256 in actual workflow")
    need("timeout-minutes: 360" in current and journal["original_native_child_deadline_seconds"]==3600
         and journal["original_private_actual_deadline_seconds"]==3600
         and journal["old_failure_reclassified"] is False
         and journal["old_qualification_transferred"] is False,
         "original process limits and honest distinct numerical qualification")
    def steps(text):
        found=list(re.finditer(r"^      - name: (.+)$",text,re.M))
        names=[match.group(1)for match in found]
        need(len(names)==len(set(names)),"unique actual workflow step names")
        return {match.group(1):text[match.start():found[i+1].start()if i+1<len(found)else len(text)]
                for i,match in enumerate(found)}
    old_steps,new_steps=steps(before),steps(current)
    for row in journal["complete_preserved_steps"]:
        old=old_steps[row["original_name"]]
        expected_step=old.replace(journal["old_temporary_root"],journal["new_temporary_root"])
        for edit in row.get("permitted_literal_changes",[]):
            need(expected_step.count(edit["before"])==edit["count"],"whole explicit archived-step substitution")
            expected_step=expected_step.replace(edit["before"],edit["after"])
        need(new_steps[row["current_name"]]==expected_step
             and common.byte_identity(old.encode())==row["original"]
             and common.byte_identity(expected_step.encode())==row["current"],
             "whole original source/toolchain/private/cold/archive step retained")
    need(list(new_steps)==journal["execution_steps"],"every ordered actual current workflow step")
    return dict(original=original,current=common.byte_identity(current.encode()),
        whole_forward_and_position_and_global_inverses=True,
        complete_preserved_steps=journal["complete_preserved_steps"],execution_steps=list(new_steps),
        source_pins=len(parsed),native_or_Torch_executed=False)


def check():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.version_info[:2]==(3,12) and sys.implementation.name=="cpython",
         "complete current source admission requires unoptimized isolated CPython3.12")
    need({p.name for p in HERE.iterdir() if p.is_file()}==set(common.LOCAL_SOURCES),
         "all fourteen current control files; no producer omitted from custody")
    audit=common.Inputs()
    raw=audit.read(HERE/"source-edits.json",dict(sha256=LEDGER_SHA))
    ledger=json.loads(raw)
    need(ledger["schema"]=="heptatorch.scoped-complete2487.complete-boundary-sources.v1"
         and ledger["actual_torch_or_native_executed_here"] is False
         and ledger["old_runtime_qualification_transferred"] is False,
         "complete explicit current source ledger")
    for path,fact in ledger["fixed_sources"].items():
        audit.read(ROOT/path,{key:fact[key]for key in("bytes","sha256")})
    for name,fact in ledger["current_sources"].items():
        audit.read(HERE/name,{key:fact[key]for key in("bytes","sha256")})
    common_record=ledger["whole_common_inverse"]
    original=audit.read(ROOT/common_record["original_path"],common_record["original"]).decode()
    need(original==common_record["original_text"]
         and construct.inverse(original,common_record)==(HERE/"common.py").read_text(),
         "entire original process/input/custody primitive source recovered")
    common_bodies=protected_bodies(original,(HERE/"common.py").read_text(),
                                  common_record["preserved_complete_definitions"])
    need(len(predicates.CODE_FIELDS)==19,"every original immutable CodeType field retained")
    modules={}
    for name in ("common","construct","guarded_reference","collect","reference_custody","parent_boundaries","run","qualify"):
        fact=ledger["current_sources"][name+".py"]
        module=common.load(HERE/(name+".py"),"scope_boundary_complete_actual_"+name,fact["sha256"])
        modules[name]=actual_module(module)
    self_module=types.SimpleNamespace(__file__=__file__,__name__=__name__)
    modules["check"]=actual_module(self_module,globals())
    const_controls=predicates.code_constant_controls()
    stability=predicates.code_reference_stability()
    controls=source_controls(ledger)
    virtual=virtual_profiles(audit,ledger)
    build=source_build(audit,ledger)
    receiving=complete_receiving_inverses(audit,ledger)
    own={name:common.byte_identity(audit.read(HERE/name)) for name in sorted(common.LOCAL_SOURCES)}
    whole_workflow=workflow(audit,ledger,own)
    need(all(common.identity(ROOT/path)=={key:fact[key]for key in("bytes","sha256")}
             for path,fact in ledger["fixed_sources"].items()),
         "all fixed original source bytes unchanged after the complete guard")
    complete=audit.recheck()
    return dict(schema="heptatorch.scoped-complete2487.boundary-source.v1",
        status="PASS_COMPLETE_PARENT88_SUCCESSOR16_BOUNDARY_SOURCE",
        current_sources=own,complete_inputs=complete,complete_original_common_inverse=common_bodies,
        actual_current_CodeTypes=modules,complete_CodeType_fields=sorted(predicates.CODE_FIELDS),
        complete_original_CodeType_constant_controls=const_controls,
        complete_original_CodeType_reference_stability=stability,ordinary_source_controls=controls,
        complete_generated_profiles=virtual,complete_current_source_and_cold=build,
        complete_receiving_inverses=receiving,functions=2487,current_scoped_image=True,
        complete_workflow=whole_workflow,parent_cases=88,parent_supported=80,parent_refusals=8,
        successor_cases=16,paired_parent_boundary_cases=16,planned_actual_native_children=120,
        planned_actual_fresh_reference_cases=104,
        old88_inputs_and_predicates_retained=True,original_parent_depth9_refusals_not_reclassified=True,
        original_empty0_and_legacy218_source_contracts_unchanged=True,
        old_failure_reclassified=False,old_runtime_qualification_transferred=False,
        native_executed=False,Torch_executed=False,full_pytorch_rewrite_complete=False,public_qualification="HOLD")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    result=check()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    common.dump(args.output,result)
    print(common.canonical(result),flush=True)


if __name__=="__main__":
    main()
