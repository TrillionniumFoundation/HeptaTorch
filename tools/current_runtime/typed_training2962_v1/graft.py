#!/usr/bin/env python3
"""Compose the native F64 matmul/unary implementation with the typed training base."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

PARENT = {'bytes':9503602,'sha256':'78fcc927f4f2cd40cf4244fc085511f8648797c6a3386a8459b68bb47b46539e'}
PARENT_COUNT = 2914
DONOR = {'bytes':9482881,'sha256':'a570c2f9dcb71bb73c7267c05bf65973a8a4f93d492b731143e452795d8e990f'}
FUNCTION = re.compile(r'^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\) -> \([^\n]*\n[\s\S]*?^end\n',re.M)
CALL = re.compile(r'call\(([^\n]*)\) \{"function":"([^"]+)"\}')
PREFIX = 'trainingf64_'
EXACT = ('f64ad_node_valid','f64ad_backward','f64ad_chain_check','f64ad_vjp_word','clone')
ROW = 'typedclone2711_previous_tensor_row_release'
CHANGED = (*EXACT,ROW,'matmul','command_argument')
ARGUMENT = '''fn command_argument(start_s:mutbuf,start_opcode:u64,start_position:u64,start_handle:u64) -> (u64) effects(read,write,trap) entry(start)
block start(start_s:mutbuf,start_opcode:u64,start_position:u64,start_handle:u64)
  clone_opcode:u64 = const() {"value":18}
  clone_selected:bool = compare.eq(start_opcode,clone_opcode)
  first_position:u64 = const() {"value":1}
  first_selected:bool = compare.eq(start_position,first_position)
  clone_match:bool = bool.and(clone_selected,first_selected)
  matmul_opcode:u64 = const() {"value":32}
  matmul_selected:bool = compare.eq(start_opcode,matmul_opcode)
  second_position:u64 = const() {"value":2}
  second_selected:bool = compare.eq(start_position,second_position)
  matmul_position:bool = bool.or(first_selected,second_selected)
  matmul_match:bool = bool.and(matmul_selected,matmul_position)
  match:bool = bool.or(clone_match,matmul_match)
  branch match lookup(start_s,start_opcode,start_position,start_handle) previous(start_s,start_opcode,start_position,start_handle)
block lookup(lookup_s:mutbuf,lookup_opcode:u64,lookup_position:u64,lookup_handle:u64)
  lookup_node:u64 = call(lookup_s,lookup_handle) {"function":"rankn_previous_public_node"}
  lookup_zero:u64 = const() {"value":0}
  lookup_present:bool = compare.ne(lookup_node,lookup_zero)
  branch lookup_present route(lookup_s,lookup_opcode,lookup_position,lookup_handle,lookup_node) zero()
block route(route_s:mutbuf,route_opcode:u64,route_position:u64,route_handle:u64,route_node:u64)
  route_matmul:u64 = const() {"value":32}
  route_selected:bool = compare.eq(route_opcode,route_matmul)
  branch route_selected matmul(route_s,route_opcode,route_position,route_handle,route_node) clone(route_s,route_opcode,route_position,route_handle,route_node)
block matmul(matmul_s:mutbuf,matmul_opcode2:u64,matmul_position2:u64,matmul_handle:u64,matmul_node:u64)
  matmul_dtype:u64 = call(matmul_s,matmul_node) {"function":"tensor_dtype"}
  matmul_four:u64 = const() {"value":4}
  matmul_f64:bool = compare.eq(matmul_dtype,matmul_four)
  matmul_pointer:u64 = call(matmul_s,matmul_node) {"function":"dptr"}
  matmul_rank:u64 = call(matmul_s,matmul_pointer) {"function":"getw"}
  matmul_lowrank:bool = compare.le(matmul_rank,matmul_four)
  matmul_admit:bool = bool.and(matmul_f64,matmul_lowrank)
  branch matmul_admit accepted(matmul_node) previous(matmul_s,matmul_opcode2,matmul_position2,matmul_handle)
block clone(clone_s:mutbuf,clone_opcode2:u64,clone_position:u64,clone_handle:u64,clone_node:u64)
  clone_valid:u64 = call(clone_s,clone_node) {"function":"f64ad_node_valid"}
  clone_one:u64 = const() {"value":1}
  clone_admit:bool = compare.eq(clone_valid,clone_one)
  branch clone_admit accepted(clone_node) previous(clone_s,clone_opcode2,clone_position,clone_handle)
block accepted(accepted_node:u64)
  ret(accepted_node)
block previous(previous_s:mutbuf,previous_opcode:u64,previous_position:u64,previous_handle:u64)
  previous_result:u64 = call(previous_s,previous_opcode,previous_position,previous_handle) {"function":"trainingf64_previous_command_argument"}
  ret(previous_result)
block zero()
  result_zero:u64 = const() {"value":0}
  ret(result_zero)
end
'''


def need(value,message):
    if not value:
        raise ValueError(message)


def pin(raw):
    if isinstance(raw,str):
        raw=raw.encode('ascii')
    return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}


def functions(source,count=None):
    matches=list(FUNCTION.finditer(source));result={m[1]:m[0] for m in matches}
    need(len(matches)==len(result)==len(re.findall(r'^fn ',source,re.M)),'entire unique function population')
    if count is not None:
        need(len(matches)==count,'exact original function count')
    return result


def rename(body,old,new):
    a,b='fn '+old+'(','fn '+new+'('
    need(body.startswith(a) and body.count(a)==1,'whole declaration rename')
    return body.replace(a,b,1)


def redirect(body,old,new):
    a,b='"function":"'+old+'"','"function":"'+new+'"'
    need(a in body and b not in body,'exact callee rebinding '+old)
    return body.replace(a,b)


def generate(parent_raw,donor_raw,checker):
    need(pin(parent_raw)==PARENT,'entire fixed training base')
    need(pin(donor_raw)==DONOR,'entire fixed2850 donor')
    parent=parent_raw.decode('ascii');donor=donor_raw.decode('ascii')
    old=functions(parent,PARENT_COUNT);take=functions(donor,2850)
    need(not any(n.startswith(PREFIX) for n in old|take),'fresh integration namespace')
    roots={n for n in take if n.startswith('f64mm') and '_previous_' not in n}
    closure=set(roots);todo=list(roots)
    while todo:
        name=todo.pop()
        need(name not in old,'new donor helper cannot shadow current base')
        for _,callee in CALL.findall(take[name]):
            if callee in take and callee not in old and callee not in closure:
                closure.add(callee);todo.append(callee)
    need(len(closure)==41,'complete fixed41 F64 helper closure')
    added={n:take[n] for n in take if n in closure}
    replaced={};aliases={};proof={}
    for name in EXACT:
        alias='f64mmad2806_previous_'+name
        preserved=rename(take[alias],alias,name)
        need(preserved==old[name],'entire original F64 base matches donor ancestor '+name)
        aliases[name]=alias
        if alias not in added:
            added[alias]=take[alias]
        replaced[name]=take[name]
        proof[name]={'base':pin(old[name]),'donor_previous':pin(take[alias]),'entire_body_equal_after_declaration_rename':True}
    # The donor row wrapper's original is the exact implementation beneath the
    # current typed-clone wrapper. Replacing here retains every outer Half/view
    # route and the complete original non-F64 fallback.
    donor_row='clonemix2670_previous_tensor_row_release'
    donor_row_alias='f64mmad2806_previous_'+donor_row
    need(rename(take[donor_row_alias],donor_row_alias,ROW)==old[ROW],
         'complete row-release implementation has exact base equivalent')
    replaced[ROW]=rename(take[donor_row],donor_row,ROW)
    for name in (ROW,'matmul','command_argument'):
        alias=PREFIX+'previous_'+name
        aliases[name]=alias;added[alias]=rename(old[name],name,alias)
    # Keep the already-corrected current F64 leaf gradient seed. A forward
    # clone uses the complete preserved pre-Version seed, because its result
    # must start at Version0. Retained copies use the unchanged current seed.
    need(rename(old['f64seedversion_original_seed'],'f64seedversion_original_seed','f64ad_seed')==take['f64ad_seed'],
         'complete donor seed matches current preserved original')
    seed_before=added['f64mmad2806_clone_native']
    added['f64mmad2806_clone_native']=redirect(seed_before,'f64ad_seed','f64seedversion_original_seed')
    need(redirect(added['f64mmad2806_clone_native'],'f64seedversion_original_seed','f64ad_seed')==seed_before,
         'whole forward-clone callee inverse')
    donor_matmul='matmulrankn2791_previous'
    body=rename(take[donor_matmul],donor_matmul,'matmul')
    body=redirect(body,'f64matmul2781_previous',aliases['matmul'])
    before='  v6:bool = compare.eq(v4,v5)\n'
    after=('  trainingf64_dtype:bool = compare.eq(v4,v5)\n'
        '  trainingf64_pointer:u64 = call(inspect_s,inspect_a) {"function":"dptr"}\n'
        '  trainingf64_rank:u64 = call(inspect_s,trainingf64_pointer) {"function":"getw"}\n'
        '  trainingf64_lowrank:bool = compare.le(trainingf64_rank,v5)\n'
        '  v6:bool = bool.and(trainingf64_dtype,trainingf64_lowrank)\n')
    need(body.count(before)==1,'exact F64 low-rank dispatch narrowing')
    replaced['matmul']=body.replace(before,after,1)
    replaced['command_argument']=ARGUMENT
    need(set(replaced)==set(CHANGED),'exact8 base entry changes')
    result=parent
    for name,body in replaced.items():
        need(result.count(old[name])==1,'unique complete original replacement')
        result=result.replace(old[name],body,1)
    suffix=''.join(added.values());result+=suffix
    current=functions(result,PARENT_COUNT+48)
    need(len(added)==48,'exact48 new functions')
    recovered=result[:-len(suffix)]
    for name in reversed(CHANGED):
        preserved=rename(current[aliases[name]],aliases[name],name)
        need(preserved==old[name] and recovered.count(replaced[name])==1,'whole preserved base-body inverse')
        recovered=recovered.replace(replaced[name],preserved,1)
    need(recovered.encode('ascii')==parent_raw,'every original training source byte recovered')
    need(all(current[n]==body for n,body in old.items() if n not in CHANGED),'all untouched base functions unchanged')
    need(FUNCTION.sub('',result)==FUNCTION.sub('',parent),'complete nonfunction envelope preserved')
    need(current['f64ad_seed']==old['f64ad_seed'],'current F64 seed Version fix preserved byte for byte')
    need(all(current[n]==body for n,body in old.items() if n.startswith(('halfclone','halfad','typedview','leaflayout','leafversion','unifiedhalf'))),
         'all complete Half and typed-view/layout/version helpers unchanged')
    arities={m[1]:len(m[2].split(',')) if m[2] else 0 for m in FUNCTION.finditer(result)}
    external={'cg_putw':3,'rng_next':1,'rng_next64':1,'rng_restore':3,'rng_seed':2,'rng_unit32':1,
              'rng_unit64':1,'round_bf16':1,'round_f16':1}
    arities.update(external)
    edges={n:{c for _,c in CALL.findall(body)} for n,body in current.items()}
    need(set().union(*edges.values())-current.keys()==set(external),'same nine native external functions')
    calls=0
    for name,body in current.items():
        checker.check_function(name,body.encode('ascii'))
        for arguments,callee in CALL.findall(body):
            need(callee in arities and arities[callee]==(len(arguments.split(',')) if arguments else 0),
                 'complete native call arity '+name+' -> '+callee)
            calls+=1
    active,done=set(),set()
    def visit(name):
        need(name not in active,'whole acyclic native call graph '+name)
        if name in done:return
        active.add(name)
        for callee in sorted(edges[name]&current.keys()):visit(callee)
        active.remove(name);done.add(name)
    for name in current:visit(name)
    readonly=set();todo=['f64ad_node_valid']
    while todo:
        name=todo.pop()
        if name in readonly:continue
        readonly.add(name)
        need(not (edges[name]-current.keys()),'readonly validator has no external call')
        forbidden=('"function":"putw"','"function":"terror"','"function":"typed_store"',
                   '"function":"so_put"','buffer.store(','buffer.store_bytes(','buffer.try_new(','owner.drop(')
        need(not any(fragment in current[name] for fragment in forbidden),'complete readonly F64 validator '+name)
        todo.extend(edges[name]&current.keys())
    report=dict(schema='heptatorch.combined-f64-training.source.v1',status='PASS_COMPLETE_COMPOSED_SOURCE_ONLY',
        parent=PARENT,donor=DONOR,source=pin(result),functions=len(current),parent_functions=PARENT_COUNT,
        changed_functions=list(CHANGED),added_functions=list(added),complete_original_aliases=aliases,
        complete_parent_inverse=True,unchanged_parent_functions=PARENT_COUNT-8,
        full_call_graph_acyclic=True,all_native_call_arities_valid=True,all_function_SSA_and_block_arities_checked=True,
        native_calls_checked=calls,complete_readonly_f64_validator_functions=len(readonly),
        complete_donor_helper_closure=41,byte_identical_donor_helpers=40,
        preserved_current_f64_seed=True,preserved_current_half_view_layout_version_helpers=True,
        whole_equivalent_base_functions=proof,
        forward_clone_seed_rebinding={'original':pin(seed_before),'derived':pin(added['f64mmad2806_clone_native']),
                                     'entire_original_seed_body_equal':True,'complete_function_inverse':True},
        native_executed=False,runtime_qualified=False,numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    delta=''.join(list(replaced.values())+list(added.values()))
    return result.encode('ascii'),report,delta.encode('ascii')


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--parent',type=Path,required=True)
    parser.add_argument('--donor',type=Path,required=True)
    parser.add_argument('--checker',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    need(pin(args.checker.read_bytes())['sha256']=='9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7','whole fixed original source checker')
    spec=importlib.util.spec_from_file_location('combined_f64_source_checker',args.checker)
    checker=importlib.util.module_from_spec(spec);spec.loader.exec_module(checker)
    source,report,delta=generate(args.parent.read_bytes(),args.donor.read_bytes(),checker)
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/'aggregate.hepta').write_bytes(source)
    (args.output/'complete-delta.hepta').write_bytes(delta)
    (args.output/'source-admission.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({key:report[key] for key in ('status','source','functions','complete_parent_inverse')}))

if __name__=='__main__':main()
