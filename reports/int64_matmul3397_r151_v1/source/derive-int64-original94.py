#!/usr/bin/env python3
"""Derive only source/image admission around the complete original94 executors."""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path("/workspace/scratch/26f138161a0c/heptatorch-ng6-r151")
REPO = ROOT / "int64-candidate/repository"
BASIS = REPO / "tests/int64_matmul3033_v1"
OUT = REPO / "tests/int64_matmul3397_r151_v1"
SOURCE = dict(bytes=11127081, sha256="a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569")
IMAGE = dict(bytes=12533760, sha256="37a0ae3f3efbc56c7343628eefe16fc4e7feaa8ba4e0c40f97f25c65c7bd95b3")
COLD = "/data/heptatorch-int64-lowrank-a38-portable-h-r150-v1/paired/cold"

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")

native = (BASIS / "basis-native/prepare-v6.py").read_text()
start = native.index("    need(pair['functions']==count")
end = native.index("    basis=", start)
old_pair = native[start:end]

support = '''
def original_and_inverse_inputs():
    raw=read(BASIS/"source-index.json")
    need(pin(raw)==dict(bytes=6225,sha256="3782c7491d8fdbb6ebfdf19b528ca4ac395dceb5ce1b35b0926eb0e0ad5f6fa4"),"entire original3033 source-index identity")
    index=json.loads(raw);census={p.relative_to(BASIS).as_posix() for p in BASIS.rglob("*") if p.is_file()}
    need(len(index["files"])==40 and census==set(index["files"])|{"source-index.json"},"all original41 physical source members")
    inputs={str(BASIS/"source-index.json"):pin(raw)}
    for name,wanted in index["files"].items():
        need(not Path(name).is_absolute() and ".." not in Path(name).parts,"bounded original member")
        body=read(BASIS/name);need(pin(body)==wanted,"every whole original source member "+name);inputs[str(BASIS/name)]=wanted
    proof_raw=read(HERE/"adapter-inverses.json");proof=json.loads(proof_raw)
    need(set(proof["files"])=={"adapt.py","run.py","source-check.py"},"all original consumer source inverses")
    for name,row in proof["files"].items():
        old=read(BASIS/name);new=read(HERE/name)
        need(pin(old)==row["original"] and pin(new)==row["effective"],"complete consumer inverse identity "+name)
        value=new.decode()
        for edit in reversed(row["edits"]):
            need(value.count(edit["after"])==edit["count"],"whole consumer inverse cardinality "+name)
            value=value.replace(edit["after"],edit["before"])
        need(value.encode()==old,"every original consumer byte restored "+name)
    inputs[str(HERE/"adapter-inverses.json")]=pin(proof_raw)
    return inputs
def shared_actual_cold_admission(cfg):
    import types
    path=HERE/"image_admission.py";raw=read(path)
    module=types.ModuleType("int64_original94_complete_a38_image_admission");module.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    result=module.admit(cfg,read,pin,need)
    result["inputs"][str(path)]=pin(raw)
    return result
def native_pair_admission(cfg):
    return """    need(pin(pair_raw)=="""+repr(cfg["paired_report"])+"""
         and pair['schema']=='heptatorch.original-native-block-current-source.r150.v1'
         and pair['status']=='PASS_COMPLETE_SOURCE_BOUND_PAIRED_NATIVE_PRODUCTS'
         and pair['functions']==count and pair['source']==pin(src) and pair['native']==pin(elf)
         and pair['partition_units']==29 and pair['product_count']==94
         and pair['complete_products_identical'] and pair['all_inputs_unchanged']
         and pair['complete_frozen_builder_copies'] and pair['complete_products_and_reports_reread_after_both_builds']
         and pair['original_native_block_unmodified'] and pair['source_report']=="""+repr(cfg["source_admission"])+""",
         'entire actual a38 paired cold predicates and fixed whole report')
    source_admission_raw=(a.build.parent/'composed/source-admission.json').read_bytes()
    source_admission=json.loads(source_admission_raw)
    need(pin(source_admission_raw)=="""+repr(cfg["source_admission"])+"""
         and source_admission['source']==pin(src) and source_admission['functions']==count
         and source_admission['whole_parent_inverse_exact'] and source_admission['whole_edit_roundtrip_exact']
         and source_admission['all3397_original_SSA_checks'] and source_admission['original_call_ABI_and_DAG_checked']
         and source_admission['original_dense_parser_checked'] and source_admission['all_inputs_unchanged']
         and source_admission['kernel_all170_admission_functions_unchanged']
         and source_admission['actual_kernel_both_admissions_dominate_first_allocation'],
         'complete current parent inverse and every original whole-source static gate')
"""
'''

admission_old = '''    need(paired["functions"]==3397 and paired["source"]==cfg["source"] and paired["native_sha256"]==cfg["image"]["sha256"]
         and paired["complete_products_identical"] and paired["complete_parent_inverse"] and paired["all_inputs_unchanged"],
         "original entire paired cold predicates remain required")
    need(paired["paired_artifacts"]==cfg["products_per_build"] and all(len(paired["builds"][name]["artifacts"])==cfg["products_per_build"] and paired["builds"][name]["units"]==cfg["units_planned"] for name in ("native-first","native-second")),"both complete paired product and unit counts")
'''
admission_new = '''    cold=shared_actual_cold_admission(cfg)
    need(cold["status"]=="PASS_SHARED_A38_ORIGINAL_COLD_READER_AND_BOTH94_PRODUCTS"
         and cold["source"]==cfg["source"] and cold["native"]==cfg["image"]
         and cold["complete_products_and_modes_identical"] and cold["all_inputs_unchanged"]
         and cold["original_shared_object_link_stack_process_predicates_executed"],
         "original paired, source-inverse, object, process, stack and whole94 product predicates through the established shared reader")
'''

proofs = {}
for name in ("adapt.py", "run.py", "source-check.py"):
    original = (BASIS / name).read_text()
    current = original
    edits = []
    def edit(before, after, count=None):
        global current
        actual = current.count(before)
        if count is None:
            count = actual
        need(before != after and actual == count and count > 0 and after not in current,
             ("one declared source derivation", name, before[:100], count, actual))
        current = current.replace(before, after)
        edits.append(dict(before=before, after=after, count=count))
    edit("3033", "3397", original.count("3033"))
    edit("HERE=Path(__file__).resolve().parent",
         'HERE=Path(__file__).resolve().parent\nBASIS=HERE.parent/"int64_matmul3033_v1"', 1)
    if 'HERE/"basis-' in current:
        edit('HERE/"basis-', 'BASIS/"basis-')
    if name == "adapt.py":
        edit('source=HERE/("basis-"+section)', 'source=BASIS/("basis-"+section)', 1)
        edit("    return inputs\ndef edit_all", "    return {**inputs,**original_and_inverse_inputs()}\n" + support + "\ndef edit_all", 1)
        edit(admission_old, admission_new, 1)
        edit("    return cfg,{p:pin(b) for p,b in bodies.items()}",
             "    return cfg,{**{p:pin(b) for p,b in bodies.items()},**cold['inputs']},cold", 1)
        edit("    return edit_all(original,changes)\ndef derive_strict",
             "    changes.append((" + repr(old_pair) + ",native_pair_admission(cfg),1))\n"
             "    return edit_all(original,changes)\ndef derive_strict", 1)
        edit("cfg,external=config_inputs(a.config,a.config_sha256)", "cfg,external,cold=config_inputs(a.config,a.config_sha256)", 1)
        edit('report=dict(status="PASS_NEW3397_COMPLETE_SOURCE_ADAPTATION_ONLY",image=cfg,inputs={**inputs,**external},whole_producer_inverses=proofs,',
             'report=dict(status="PASS_NEW3397_COMPLETE_SOURCE_ADAPTATION_ONLY",image=cfg,inputs={**inputs,**external},whole_producer_inverses=proofs,complete_current_cold_admission=cold,', 1)
    elif name == "run.py":
        edit("cfg,external=A.config_inputs(a.config,a.config_sha256)", "cfg,external,cold=A.config_inputs(a.config,a.config_sha256)", 1)
        edit('config=cfg,inputs={**original_inputs,**external},processes={},reports={},',
             'config=cfg,inputs={**original_inputs,**external},complete_current_cold_admission=cold,processes={},reports={},', 1)
    else:
        edit('dict(bytes=9933377,sha256="4d8699975dbb49f11f90109bdba7b9e36b031b49e179dad7809e2dfab36113e7")',
             'dict(bytes=11127081,sha256="a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569")', 1)
    inverse = current
    for item in reversed(edits):
        need(inverse.count(item["after"]) == item["count"], "whole original inverse count " + name)
        inverse = inverse.replace(item["after"], item["before"])
    need(inverse == original, "entire original source restored " + name)
    ast.parse(current)
    compile(current, str(OUT / name), "exec", dont_inherit=True, optimize=0)
    (OUT / name).write_text(current)
    proofs[name] = dict(original=pin(original), effective=pin(current), edits=edits, whole_original_inverse=True)

def whole_function(raw, wanted, nested=False):
    nodes = [node for node in ast.walk(ast.parse(raw)) if isinstance(node, ast.FunctionDef) and node.name == wanted]
    need(len(nodes) == 1, "one whole original resource function " + wanted)
    return ast.get_source_segment(raw, nodes[0])

unchanged = {}
for name, functions in (("adapt.py", ("need", "pin", "read", "save")), ("run.py", ("module", "stage", "full_report"))):
    old, new = (BASIS / name).read_text(), (OUT / name).read_text()
    for function in functions:
        a, b = whole_function(old, function), whole_function(new, function)
        need(a == b, "unchanged entire original admission/process function " + function)
        unchanged[name + ":" + function] = pin(b)
need((BASIS / "basis-pure/pure.py").read_bytes() == (ROOT / "int64-original/tests/int64_matmul3033_v1/basis-pure/pure.py").read_bytes(),
     "pure94 remains byte-identical")
save(OUT / "adapter-inverses.json", dict(schema="heptatorch.int64-original94.complete-consumer-source-inverses.r151.v1",
     files=proofs, unchanged_whole_resource_functions=unchanged,
     shared_cold_reader_main="42e0159b3fd3f915ba1f6878dd70328875e74ada",
     original_all94_case_and_numeric_predicates_unchanged=True,
     original_all_pure94_raw_predicates_unchanged=True, original_all_strict92_provenance_predicates_unchanged=True,
     original_process_budgets_unchanged=True, original_reference_rerun=False, native_executed=False))

readme = """# Original Int64 94 on the a38/37a candidate

This namespace derives the complete original3033 adapter, supervisor and source
checker through counted, reversible whole-source edits. The original41 files
remain byte-identical in the sibling int64_matmul3033_v1 namespace.

The numerical population remains 80 supported Int64 forwards with 351 values,
11 matmul refusals, two native resource controls and one UInt64 factory-only
control. UInt64 Tensor/matmul support is not claimed. The original pure94 program
is unchanged. The fixed existing92 reference and the entire strict reader keep
all original11 PID/argv/flags predicates, complete custody, 262 tensor snapshots,
14 fields each, input immutability, raw frames and complete Owner endpoints.

The shared cold reader is the exact seven-file capsule from 42e0159b3fd3f915ba1f6878dd70328875e74ada.
Both actual cold builds are re-admitted with the original object/link/stack/EOF
predicates, every one of the94 complete products and modes, all41 original cold
inputs, and the complete a38 source parent-inverse report. No compiler, native
application or Torch is executed by source admission.

Only explicit new-image admission changes. Full numerical qualification requires
the separate actual native94, pure94 and fixed92 strict stages; older unknown
native2856-v6 and cloud2973 requests are never replayed or relabelled.
"""
(OUT / "README.md").write_text(readme)
index = {p.relative_to(OUT).as_posix(): pin(p.read_bytes()) for p in sorted(OUT.rglob("*"))
         if p.is_file() and p.name != "source-index.json"}
save(OUT / "source-index.json", dict(schema="heptatorch.int64-original94.current-consumer-source-index.r151.v1", files=index))
shared = {p.relative_to(REPO).as_posix(): pin(p.read_bytes()) for p in sorted((REPO / "tools").rglob("*")) if p.is_file()}
need(len(shared) == 7, "all seven exact common cold reader files")
config = dict(schema="heptatorch.int643397-complete-image-admission.v1", functions=3397, units_planned=29,
    products_per_build=94, source=SOURCE, image=IMAGE, build_directory=COLD + "/native-first",
    paired_report_path=COLD + "/report.json",
    build_report=dict(bytes=45184, sha256="e2d2a384eef66a03b9aa7ee1bb635b8d9f543fa62e2db805e8b6bae8c6efe384"),
    paired_report=dict(bytes=29110, sha256="433e8e635b174d16580dfff3365c82d09d1ae339cdf208c0be8fbb51bba1a3d6"),
    source_admission=dict(bytes=3891, sha256="bbada99c74cac82789e17d8b6210dd7715695920338e004cab39c4d6b8985d88"),
    product_inventory=dict(bytes=13824, sha256="98dd74419a2482e956295b6f2de8f50ad2e27c0388e2fca8e9b27867d02a88ed"),
    both_build_reports={
       "native-first": dict(bytes=45184, sha256="e2d2a384eef66a03b9aa7ee1bb635b8d9f543fa62e2db805e8b6bae8c6efe384"),
       "native-second": dict(bytes=45179, sha256="468940fe6f481b72b5a538d20579233fd2d24095011207f2898f9acf941fb31e")},
    shared_cold_reader_main="42e0159b3fd3f915ba1f6878dd70328875e74ada",
    shared_cold_reader_files=shared,
    reference_directory="/data/heptatorch-int64-matmul92-fixed-reference-v1/actual92",
    reference_suite=dict(bytes=12978, sha256="863d1e9c5092c8509ab2a816c103430880f6ea8942a0faaffcd0e5cbd27da021"),
    source_preflight_main="387d180ff713d2fa4c1a82302281176d83892e24",
    actual_cold_evidence_main="72bfac6545e0b2b7681d924d935694e99a6332b0")
save(ROOT / "int64-candidate/config.json", config)
save(ROOT / "int64-candidate/derivation-report.json", dict(status="PASS_ORIGINAL94_COMPLETE_CONSUMER_DERIVATION_ONLY",
     original_namespace_files=41, current_namespace_files=len(index)+1, shared_cold_reader_files=7,
     config=pin((ROOT / "int64-candidate/config.json").read_bytes()),
     whole_inverses=pin((OUT / "adapter-inverses.json").read_bytes()),
     unchanged_whole_resource_functions=unchanged, original_native_cases=94,
     original_numeric_forwards=80, original_strict_reference_cases=92, native_executed=False, Torch_executed=False))
print(json.dumps(dict(status="PASS_ORIGINAL94_COMPLETE_CONSUMER_DERIVATION_ONLY",
                     new_source_files=len(index)+1, shared_reader_files=7,
                     config=pin((ROOT / "int64-candidate/config.json").read_bytes()))))
