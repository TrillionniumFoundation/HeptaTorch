"""Whole frozen coordinators, with explicit existing-build and physical-path inverses."""
import ast,hashlib,json,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
F32=ROOT/"tools/ci/common2711_clone_overlap_fresh_v1/run.py"
PHASE=ROOT/"tools/ci/common2764_clone_coexistence_v1/run.py"
CORE=ROOT/"tools/ci/common2764_f64_boundaries_v1/run.py"
SOURCE="c29ae1b2d817800d2ee8c29bdff5ddc31b60af9ae04fdc9e7e81fcb51f9818fd"
PINS={
 "phase":(24816,"4d5f8b69e4434ad120aa637e90a9b79140145ef21869c3228d081caf33def899"),
 "core":(24404,"7c6764e957f09d4dbf17c10d956fdbb77c0320c1df74ab76c52e6197354cabc0"),
}

def need(value,message):
    if not value:raise ValueError(message)

def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def definition(source,name):
    nodes=[n for n in ast.parse(source).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name==name]
    need(len(nodes)==1,"one complete original definition "+name)
    n=nodes[0]
    return "".join(source.splitlines(keepends=True)[n.lineno-1:n.end_lineno])

def apply(raw,edits,label,allowed_definitions):
    text=raw.decode();original=text
    for before,after,count in edits:
        need(before and after and text.count(before)==count and after not in text,
             "exact whole-source forward site "+label)
        text=text.replace(before,after)
    inverse=text
    for before,after,count in reversed(edits):
        need(inverse.count(after)==count,"exact whole-source inverse site "+label)
        inverse=inverse.replace(after,before)
    need(inverse.encode()==raw,"entire original coordinator bytes restored "+label)
    a={n.name:ast.dump(n,include_attributes=False) for n in ast.parse(original).body
       if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    b={n.name:ast.dump(n,include_attributes=False) for n in ast.parse(text).body
       if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    need(set(a)==set(b),"all whole original definitions retained "+label)
    changed={name for name in a if a[name]!=b[name]}
    need(changed==set(allowed_definitions),"only explicitly admitted complete definitions changed "+label)
    compile(text,label,"exec",dont_inherit=True,optimize=0)
    return text,dict(original=identity(raw),effective=identity(text.encode()),
        whole_original_file_inverse=True,changed_definitions=sorted(changed),
        unchanged_definitions=sorted(set(a)-changed),
        edits=[dict(before=x,after=y,occurrences=z) for x,y,z in edits],
        original_native_Torch_or_pure_execution_claimed=False)

def derive_f32(raw=None):
    raw=F32.read_bytes() if raw is None else raw
    lock=json.loads((HERE/"input-lock.json").read_bytes())
    need(identity(raw)==lock["prototype_files"][str(F32.relative_to(ROOT))],
         "complete original F32 coordinator")
    old='observed = json.loads((output / "cold-observation/report.json").read_bytes())'
    new='observed = json.loads((_EXISTING_BASELINE_EXECUTION / "cold-observation/report.json").read_bytes())'
    edits=[(old,new,1),
      ('schema="heptatorch.common2711.fresh-hosted-resource.v1"',
       'schema="heptatorch.common2778.existing-input-resource.v1"',1),
      ('group="complete-cold-and-fresh-clone2711"',
       'group="complete-existing-eight-inputs-and-fresh-observations2778"',1),
      ('complete_fresh_installation_in_output_accounting=True)',
       'complete_fresh_installation_in_output_accounting=False,\n'
       '        existing_immutable_installation_and_build_inputs_recorded_separately=True)',1)]
    value,proof=apply(raw,edits,"complete-existing-F32-coordinator",{"check_results","resource_limits"})
    proof["only_resource_scope_labels_changed"]=True
    proof["all_original_resource_threshold_numbers_and_native_predicates_unchanged"]=True
    return value,proof

def derive_phase(raw=None):
    raw=PHASE.read_bytes() if raw is None else raw
    need((len(raw),hashlib.sha256(raw).hexdigest())==PINS["phase"],"complete actual37 phase coordinator")
    s=raw.decode();edits=[]
    def edit(old,new,count=1):edits.append((old,new,count))
    edit('"""Run original typed4, F32 8/300, and F64 clone2 on the same complete joint2764 ELF."""',
         '"""Run every original coexistence population on the actual existing-eight-cold2778 ELF."""')
    edit('SOURCE = "d5cbd93455e4e0ce03c84efe988a8e72d769b4964f71617f70ffa282ef11065d"',
         'SOURCE = "'+SOURCE+'"')
    edit('F64CLONE_ORIGINAL = ROOT / "tests/f64_clone_autograd_smoke_v1"',
         'F64CLONE_ORIGINAL = _CONTEXT.current_root / "tests/f64_clone_autograd_smoke_v1"')
    edit('STATUS = "PASS_SAME_JOINT2764_ELF_TYPED4_COMPLETE_F32_8_300_AND_F64_CLONE2_WITH_ORIGINAL_PURE"',
         'STATUS = "PASS_SAME_EXISTING2778_ELF_TYPED4_COMPLETE_F32_8_300_AND_F64_CLONE2_WITH_ORIGINAL_PURE"')
    edit(definition(s,"load"),'def load(path, name):\n    return _CONTEXT.phase_dependency(path, name)\n')
    edit(definition(s,"fixed_inputs"),'def fixed_inputs():\n    return _CONTEXT.fixed_phase_inputs()\n')
    edit(definition(s,"joint_binding"),'def joint_binding(execution):\n    return _CONTEXT.complete_binding(execution)\n')
    edit('row = dict(by_name[name], argv=list(by_name[name]["argv"]))',
         'row = _CONTEXT.remap_f32_stage(dict(by_name[name], argv=list(by_name[name]["argv"])), execution)')
    edit('execution / "common2711-build/native/heptatorch"',
         '_CONTEXT.baseline_execution / "common2711-build/native/heptatorch"',2)
    edit('execution / "common2764-build/native/heptatorch"',
         '_CONTEXT.candidate_binary',4)
    old='''clone_common = ["--binary", str(execution / "common2764-build/native/heptatorch"),
        "--build-report", str(execution / "common2764-build/native/build.json"),
        "--parent-source", str(execution / "common2712-build/aggregate.hepta"),
        "--reference", str(clone_reference)]'''
    # The preceding exact candidate-path edit has already been applied here.
    old=old.replace('execution / "common2764-build/native/heptatorch"','_CONTEXT.candidate_binary')
    edit(old,'clone_common = _CONTEXT.clone_arguments(clone_reference)')
    edit('str(F64CLONE_GATE / "run.py")','str(_CONTEXT.clone_entry)')
    edit('str(execution / "fresh-oracle/bin/python")','str(_CONTEXT.oracle_python)')
    edit('schema="heptatorch.common2764.clone-coexistence.plan.v1"',
         'schema="heptatorch.common2778.existing-clone-coexistence.plan.v1"')
    edit('reused_actual_seven_cold_builds=[2671, 2678, 2699, 2711, 2712, 2713, 2764]',
         'existing_actual_eight_cold_builds=[2671, 2678, 2699, 2711, 2712, 2713, 2764, 2778]')
    edit('source, target = ROOT / relative, captures / relative',
         'source, target = _CONTEXT.source_path(relative), captures / relative')
    edit('''receipt = resources.execute(stage["argv"], directory, stage["timeout_seconds"],
                                        execution, execution, limits)''',
         '''with _CONTEXT.oracle_guard(stage) as oracle_guard:
                receipt = resources.execute(stage["argv"], directory, stage["timeout_seconds"],
                                            execution, execution, limits)
                save(directory / "shared-oracle-lock.json", oracle_guard)''')
    edit('initial_f32 = original.bind_build(execution)',
         'initial_f32 = _CONTEXT.bind_original_f32()')
    edit('and original.bind_build(execution) == initial_f32',
         'and _CONTEXT.bind_original_f32() == initial_f32')
    edit('"complete-seven-build-before.json"','"complete-eight-build-before.json"')
    edit('"complete-seven-build-after.json"','"complete-eight-build-after.json"')
    edit('schema="heptatorch.common2764.clone-coexistence.result.v1"',
         'schema="heptatorch.common2778.existing-clone-coexistence.result.v1"')
    edit('source_sha256=SOURCE, native=candidate, functions=2764',
         'source_sha256=SOURCE, native=candidate, functions=2778')
    edit('complete_seven_build_before_after_equal=True','complete_eight_build_before_after_equal=True')
    edit('"entire same seven-build image and direct10 contract before and after all three populations"',
         '"entire actual eight-build image and direct10 contract before and after every original population"')
    return apply(raw,edits,"complete-existing2778-coexistence",
                 {"load","fixed_inputs","joint_binding","plan","execute"})

def derive_core_qualifiers(raw=None):
    raw=CORE.read_bytes() if raw is None else raw
    need((len(raw),hashlib.sha256(raw).hexdigest())==PINS["core"],"whole actual23 core coordinator")
    s=raw.decode()
    process=definition(s,"complete_process")
    qualifier=definition(s,"qualify_report")
    updated=qualifier.replace("heptatorch.common2764.f64-direct-layout-boundaries.",
                              "heptatorch.common2778.f64-direct-layout-boundaries.")
    updated=updated.replace("complete_seven_build_source_reference_before_after_equal",
                            "complete_eight_build_source_reference_before_after_equal")
    need(updated!=qualifier and updated.replace("heptatorch.common2778.f64-direct-layout-boundaries.",
        "heptatorch.common2764.f64-direct-layout-boundaries.").replace(
        "complete_eight_build_source_reference_before_after_equal",
        "complete_seven_build_source_reference_before_after_equal")==qualifier,
        "entire original terminal qualifier inverse")
    proof=dict(whole_original_coordinator=identity(raw),
        original_complete_process=identity(process.encode()),
        original_complete_process_unchanged=True,
        original_complete_numeric_qualifier=identity(qualifier.encode()),
        effective_numeric_qualifier=identity(updated.encode()),
        complete_numeric_qualifier_inverse=True,
        only_schema_and_complete_build_count_labels_changed=True)
    return process,updated,proof

def derive_core_check(raw=None):
    raw=CORE.read_bytes() if raw is None else raw
    need((len(raw),hashlib.sha256(raw).hexdigest())==PINS["core"],"whole original core for existing-input reader")
    old=definition(raw.decode(),"check_results")
    edits=[
      ('(output/"layout-cold-observation/report.json")','(_CONTEXT.baseline_execution/"layout-cold-observation/report.json")',1),
      ('(output/"joint-cold-observation/report.json")','(_CONTEXT.baseline_execution/"joint-cold-observation/report.json")',1),
      ('(output/"cold-observation/report.json")','(_CONTEXT.baseline_execution/"cold-observation/report.json")',1),
      ('actual_joint["observed_execution"]==gate_binding().execution()',
       'actual_joint["observed_execution"]==_CONTEXT.original_core.gate_binding().execution()',1),
      ('"entire seven-build admission unchanged before and after "+mode',
       '"entire actual eight-build admission unchanged before and after "+mode',1),
      ('"same complete fresh seven-build chain"','"same complete existing eight-build chain"',1),
      ('        if admission is None:admission=before',
       '        current_binding=json.loads(before)\n'
       '        need(current_binding["source_sha256"]==SOURCE and current_binding["native_sha256"]==NATIVE\n'
       '             and current_binding["functions"]==2778 and current_binding["total_actual_cold_builds"]==8\n'
       '             and current_binding["all_physical_inputs_unchanged"] is True,\n'
       '             "entire actual current image and all eight complete original cold inputs")\n'
       '        if admission is None:admission=before',1),
      ('old_four_case_qualification_transferred=False,remaining14_native_qualification_claimed=False)',
       'old_four_case_qualification_transferred=False,remaining14_native_qualification_claimed=False,\n'
       '        actual_existing_eight_build_profile=True,all_fresh23_original_stages_reexecuted=False)',1),
    ]
    value,proof=apply(old.encode(),edits,"complete-existing-eight-core-reader",{"check_results"})
    proof["whole_original_core_coordinator"]=identity(raw)
    proof["all_seven_original_actual_cold_observations_remain_required"]=True
    proof["all_current_admission_fields_added_without_removing_original_predicates"]=True
    return value,proof

