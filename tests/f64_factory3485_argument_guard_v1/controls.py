"""Exercise real rank routing and full-source refusals without native execution."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

def encoded(v):return (json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(v,m):
    if not v:raise ValueError("argument control: "+m)
def load(path):
    raw=path.read_bytes();m=types.ModuleType("_rank_control_source")
    m.__file__=str(path);sys.modules[m.__name__]=m
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
    need(path.read_bytes()==raw,"source loader unchanged")
    return m
def replace_once(raw,old,new):
    need(raw.count(old)==1,"exact one mutation source")
    return raw.replace(old,new,1)

def run(args):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12),"isolated CPython3.12")
    need(not args.output.exists(),"fresh complete control output")
    src=load(args.producer);config=src.configuration()
    relations=src.module("guard_relations.py",config)
    basis=src.module("command_routes_basis.py",config)
    guard=src.module("bounded_guard.py",config)
    paths=[args.parent,args.candidate,*src.source_paths(),Path(__file__).resolve()]
    before={str(p):src.snapshot(p) for p in paths}
    need(len({(x["physical"]["st_dev"],x["physical"]["st_ino"]) for x in before.values()})==len(before),
         "no aliased physical control inputs")
    parent=args.parent.read_bytes();candidate=args.candidate.read_bytes()
    constructed,derivation=src.transform(parent)
    need(constructed==candidate,"whole independently supplied candidate is the actual transform")
    positive=relations.prove(parent,candidate,basis,guard)
    parent_functions=relations.funcs(parent);candidate_functions=relations.funcs(candidate)
    cases=[]
    def trial(label,name,old,new,both=False,reader="full"):
        original=candidate_functions[name]
        changed=replace_once(original,old,new)
        mutant=replace_once(candidate,original,changed)
        previous=parent
        if both:
            need(parent_functions[name]==original,"same complete underlying original function")
            previous=replace_once(parent,original,changed)
        try:
            if reader=="full":relations.prove(previous,mutant,basis,guard)
            elif reader=="local":relations.local_rank_necessity(relations.funcs(mutant),basis,guard)
            elif reader=="graph":relations.graph_rank_necessity(relations.funcs(mutant),basis,guard)
            elif reader=="reads":relations.readonly(relations.funcs(mutant),relations.funcs(previous),basis,guard)
            else:raise AssertionError("unconfigured control reader")
        except (ValueError,KeyError,AssertionError,TypeError) as exc:
            cases.append(dict(name=label,mode="internal_semantic_reader_without_outer_source_pin",
                reader=reader,changed_function=name,parent_also_changed=both,
                original_function=identity(original),mutated_function=identity(changed),
                complete_mutated_function=changed.decode(),parent=identity(previous),candidate=identity(mutant),
                error_type=type(exc).__name__,error=str(exc),complete_traceback=traceback.format_exc(),
                rejected=True))
        else:raise AssertionError("semantic mutation incorrectly admitted: "+label)
    four=b'  original_rank_four:u64 = const() {"value":4}\n'
    comparison=b'compare.gt(original_rank_value,original_rank_four)'
    low=b'previous(original_rank_s,original_rank_opcode,original_rank_position,original_rank_handle)'
    high=b'graph(original_rank_s,original_rank_opcode,original_rank_position,original_rank_handle,original_rank_node)'
    edge=b'  branch original_rank_extended '+high+b' '+low+b'\n'
    trial("reject_rank_boundary_three","command_argument",four,four.replace(b'4}',b'3}'))
    trial("reject_rank_boundary_five","command_argument",four,four.replace(b'4}',b'5}'))
    trial("reject_inclusive_rank_four","command_argument",comparison,comparison.replace(b'compare.gt',b'compare.ge'))
    trial("reject_reversed_rank_comparison","command_argument",comparison,comparison.replace(b'compare.gt',b'compare.lt'))
    trial("reject_swapped_fallback_arguments","command_argument",low,
          b'previous(original_rank_s,original_rank_opcode,original_rank_handle,original_rank_position)')
    trial("reject_lowrank_zero_instead_of_original_fallback","command_argument",edge,
          b'  branch original_rank_extended '+high+b' zero()\n')
    trial("reject_highrank_unconditional_fallback","command_argument",edge,
          b'  branch original_rank_extended '+low+b' '+low+b'\n')
    trial("reject_highrank_unconditional_node","command_argument",edge,
          b'  branch original_rank_extended done(original_rank_node) '+low+b'\n')
    trial("reject_highrank_argument_drift","command_argument",high,
          b'graph(original_rank_s,original_rank_opcode,original_rank_handle,original_rank_position,original_rank_node)')
    lookup=b'  branch v8 original_rank(lookup_s,lookup_opcode,lookup_position,lookup_handle,v6) zero()\n'
    trial("reject_changed_lookup_failure","command_argument",lookup,
          lookup.replace(b' zero()',b' previous(lookup_s,lookup_opcode,lookup_position,lookup_handle)'))
    read=b'  original_rank_value:u64 = call(original_rank_s,original_rank_p) {"function":"getw"}\n'
    trial("reject_error_write_in_rank_prefix","command_argument",four,
          four+b'  original_rank_error:u64 = call(original_rank_s,original_rank_four) {"function":"terror"}\n')
    trial("reject_dtype_read_instead_of_rank","command_argument",read,
          b'  original_rank_dtype_offset:u64 = const() {"value":576}\n'
          b'  original_rank_dtype_pointer:u64 = int.add.wrap(original_rank_p,original_rank_dtype_offset)\n'
          b'  original_rank_value:u64 = call(original_rank_s,original_rank_dtype_pointer) {"function":"getw"}\n')
    trial("reject_unrelated_function_change","terror",
          b'  v9:u64 = const() {"value":0}\n',b'  v9:u64 = const() {"value":8}\n')
    trial("reject_graph_rank_boundary_drift","ranknf64prefix_previous_ranknf64suffix_graph",
          b'compare.gt(v10,v11)',b'compare.ge(v10,v11)',both=True)
    trial("reject_leaf_rank_boundary_drift","ranknf64prefix_leaf",
          b'compare.gt(v10,v11)',b'compare.ge(v10,v11)',both=True)
    trial("reject_local_rank_condition_drift","ranknf64suffix_local",
          b'compare.gt(v8,v66)',b'compare.ge(v8,v66)',both=True)
    trial("reject_error_writer_offset_drift","terror",
          b'  v9:u64 = const() {"value":0}\n',b'  v9:u64 = const() {"value":8}\n',both=True)
    trial("reject_mutating_rank_read_primitive","getw",
          b'  v2:u64 = call(v0,v1) {"function":"object_address"}\n',
          b'  v2:u64 = call(v0,v1,v1) {"function":"putw"}\n',both=True)
    need(len(cases)==18 and all(c["rejected"] for c in cases),"all eighteen semantic refuses actually executed")
    outer=[]
    for name,raw in (("appended_parent_bytes",parent+b"\n"),("changed_parent_header",parent.replace(b"\n",b"\r\n",1))):
        try:src.transform(raw)
        except ValueError as exc:
            outer.append(dict(name=name,mutant=identity(raw),error=str(exc),rejected=True))
        else:raise AssertionError("whole-parent pin admitted "+name)
    after={str(p):src.snapshot(p) for p in paths}
    need(before==after,"all producer, basis, source and control physical inputs unchanged")
    report=dict(schema="heptatorch.argument-rank-negative-controls.v1",
        status="PASS_SOURCE_RELATIONS_AND_SEMANTIC_CONTROLS_ONLY",positive=positive,
        positive_cases=1,semantic_refusals=len(cases),whole_parent_refusals=len(outer),
        complete_semantic_cases=cases,whole_parent_cases=outer,derivation=derivation,
        whole_inputs_before=before,whole_inputs_after=after,all_inputs_unchanged=True,
        native_executed=False,Torch_executed=False,full_original35_qualified=False,
        source_static_admission_must_be_supplied_by_separate_actual_producer=True)
    args.output.mkdir(parents=True,exist_ok=False)
    target=args.output/"report.json";src.write(target,encoded(report))
    print(json.dumps(dict(status=report["status"],positive=1,semantic_refusals=len(cases),
        whole_parent_refusals=len(outer),report=src.snapshot(target)),sort_keys=True))
def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ("producer","parent","candidate","output"):p.add_argument("--"+name,type=Path,required=True)
    run(p.parse_args())
if __name__=="__main__":main()
