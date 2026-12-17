#!/usr/bin/env python3
"""Match the fixed AVX2 outer-vector row and cascade NaN operand order."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
PARENT_SHA256="8471744ca445dc0f031986c80623ec244b1c4b0d7279362ba2d198d4cf9512ae"
PARENT_FUNCTIONS=2824
FUNCTIONS=2830
FUNCTION=re.compile(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",re.M)
CALL=re.compile(r'"function"\s*:\s*"([^"]+)"')
def need(value, rule):
    if not value:
        raise ValueError(rule)


def pin(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def functions(source, count):
    rows = list(FUNCTION.finditer(source))
    values = {row[1]: row[0] for row in rows}
    need(len(values) == len(rows) == len(re.findall(r"^fn ", source, re.M)) == count,
         "complete unique function population")
    return values


def rename(body, before, after):
    token = "fn " + before + "("
    need(body.startswith(token) and body.count(token) == 1, "exact function declaration")
    return body.replace(token, "fn " + after + "(", 1)


def graph(bodies):
    edges = {name: set(CALL.findall(body)) for name, body in bodies.items()}
    external = set().union(*edges.values()) - bodies.keys()
    visited, active = set(), set()
    def visit(name):
        need(name not in active, "native call cycle: " + name)
        if name in visited:
            return
        active.add(name)
        for target in sorted(edges[name] & bodies.keys()):
            visit(target)
        active.remove(name)
        visited.add(name)
    for name in sorted(bodies):
        visit(name)
    return external






def replace_once(body, before, after):
    need(body.count(before) == 1 and before != after,
         'exact single whole transformation site')
    changed = body.replace(before, after, 1)
    need(changed.count(after) == 1 and changed.replace(after, before, 1) == body,
         'entire literal transformation inverse')
    return changed


def compose(parent):
    raw = Path(parent).read_bytes()
    need(pin(raw)['sha256'] == PARENT_SHA256, 'entire exact2824 parent')
    source = raw.decode()
    original = functions(source, PARENT_FUNCTIONS)
    changed, added, transformations, helper_derivations = {}, {}, {}, {}

    def edit(name, before, after):
        current = changed.get(name, original[name])
        changed[name] = replace_once(current, before, after)
        transformations.setdefault(name, []).append(dict(before=before, after=after))

    edit('typedseed2815_previous_sum_axis',
        '  branch v13 cascade(outer_s,outer_seed,outer_dtype,outer_first,outer_tail,outer_extent) row(outer_s,outer_seed,outer_dtype,outer_first,outer_tail,outer_extent)\n',
        '''  branch v6 vector_outer(outer_s,outer_seed,outer_dtype,outer_first,outer_tail,outer_extent,v12,v11) scalar_outer(outer_s,outer_seed,outer_dtype,outer_first,outer_tail,outer_extent,v13)
block scalar_outer(so_s:mutbuf,so_seed:u64,so_dtype:u64,so_first:u64,so_tail:u64,so_extent:u64,so_cascade:bool)
  branch so_cascade cascade(so_s,so_seed,so_dtype,so_first,so_tail,so_extent) row(so_s,so_seed,so_dtype,so_first,so_tail,so_extent)
block vector_outer(vo_s:mutbuf,vo_seed:u64,vo_dtype:u64,vo_first:u64,vo_tail:u64,vo_extent:u64,vo_col:u64,vo_prefix:u64)
  vo_grouped:bool = compare.lt(vo_col,vo_prefix)
  branch vo_grouped vector_slot(vo_s,vo_seed,vo_dtype,vo_first,vo_tail,vo_extent,vo_col) vector_tail(vo_s,vo_seed,vo_dtype,vo_first,vo_tail,vo_extent,vo_col)
block vector_slot(vs_s:mutbuf,vs_seed:u64,vs_dtype:u64,vs_first:u64,vs_tail:u64,vs_extent:u64,vs_col:u64)
  vs_group:u64 = const() {"value":32}
  vs_lane:u64 = int.rem.checked(vs_col,vs_group)
  vs_width:u64 = const() {"value":8}
  vs_first_group:bool = compare.lt(vs_lane,vs_width)
  branch vs_first_group cascade_first(vs_s,vs_seed,vs_dtype,vs_first,vs_tail,vs_extent) vector_last(vs_s,vs_seed,vs_dtype,vs_first,vs_tail,vs_extent,vs_lane)
block vector_last(vl_s:mutbuf,vl_seed:u64,vl_dtype:u64,vl_first:u64,vl_tail:u64,vl_extent:u64,vl_lane:u64)
  vl_offset:u64 = const() {"value":24}
  vl_last_group:bool = compare.ge(vl_lane,vl_offset)
  branch vl_last_group cascade_last(vl_s,vl_seed,vl_dtype,vl_first,vl_tail,vl_extent) cascade(vl_s,vl_seed,vl_dtype,vl_first,vl_tail,vl_extent)
block vector_tail(vt_s:mutbuf,vt_seed:u64,vt_dtype:u64,vt_first:u64,vt_tail:u64,vt_extent:u64,vt_col:u64)
  vt_width:u64 = const() {"value":8}
  vt_groups:u64 = int.div.checked(vt_tail,vt_width)
  vt_prefix:u64 = int.mul.wrap(vt_groups,vt_width)
  vt_selected:bool = compare.lt(vt_col,vt_prefix)
  branch vt_selected vector_row(vt_s,vt_seed,vt_dtype,vt_first,vt_tail,vt_extent) row(vt_s,vt_seed,vt_dtype,vt_first,vt_tail,vt_extent)
block vector_row(vr_s:mutbuf,vr_seed:u64,vr_dtype:u64,vr_first:u64,vr_tail:u64,vr_extent:u64)
  vr_pair:u64 = const() {"value":0}
  vr_sum:u64 = call(vr_s,vr_seed,vr_dtype,vr_first,vr_tail,vr_extent,vr_pair) {"function":"outernan2824_vector_row"}
  jump cast(vr_dtype,vr_sum)
block cascade_first(cf_s:mutbuf,cf_seed:u64,cf_dtype:u64,cf_first:u64,cf_tail:u64,cf_extent:u64)
  cf_pair:u64 = const() {"value":0}
  cf_sum:u64 = call(cf_s,cf_seed,cf_dtype,cf_first,cf_tail,cf_extent,cf_pair) {"function":"outernan2824_cascade_first"}
  jump cast(cf_dtype,cf_sum)
block cascade_last(cl_s:mutbuf,cl_seed:u64,cl_dtype:u64,cl_first:u64,cl_tail:u64,cl_extent:u64)
  cl_pair:u64 = const() {"value":0}
  cl_sum:u64 = call(cl_s,cl_seed,cl_dtype,cl_first,cl_tail,cl_extent,cl_pair) {"function":"outernan2824_cascade_last"}
  jump cast(cl_dtype,cl_sum)
''')

    edit('typedseed2815_route',
        '''  group_one:u64 = const() {"value":1}
  group_zero:u64 = const() {"value":0}
  group_result:u64 = select(cascade_selected,group_one,group_zero)
  ret(group_result)
''',
        '''  group_vector_width:u64 = const() {"value":32}
  group_vector:bool = compare.eq(hgroup,group_vector_width)
  branch group_vector vector_decision(tile_index,hcount,cascade_selected) scalar_decision(cascade_selected)
block scalar_decision(sd_cascade:bool)
  group_one:u64 = const() {"value":1}
  group_zero:u64 = const() {"value":0}
  group_result:u64 = select(sd_cascade,group_one,group_zero)
  ret(group_result)
block vector_decision(vd_tile:u64,vd_count:u64,vd_cascade:bool)
  branch vd_cascade vector_cascade(vd_tile) vector_remainder(vd_tile,vd_count)
block vector_cascade(vc_tile:u64)
  vc_group:u64 = const() {"value":32}
  vc_lane:u64 = int.rem.checked(vc_tile,vc_group)
  vc_width:u64 = const() {"value":8}
  vc_first:bool = compare.lt(vc_lane,vc_width)
  branch vc_first vector_first() vector_cascade_tail(vc_lane)
block vector_first()
  vf_code:u64 = const() {"value":4}
  ret(vf_code)
block vector_cascade_tail(vct_lane:u64)
  vct_offset:u64 = const() {"value":24}
  vct_last:bool = compare.ge(vct_lane,vct_offset)
  vct_last_code:u64 = const() {"value":5}
  vct_regular_code:u64 = const() {"value":1}
  vct_code:u64 = select(vct_last,vct_last_code,vct_regular_code)
  ret(vct_code)
block vector_remainder(vr_tile:u64,vr_count:u64)
  vr_width:u64 = const() {"value":8}
  vr_groups:u64 = int.div.checked(vr_count,vr_width)
  vr_prefix:u64 = int.mul.wrap(vr_groups,vr_width)
  vr_vector:bool = compare.lt(vr_tile,vr_prefix)
  vr_vector_code:u64 = const() {"value":3}
  vr_scalar_code:u64 = const() {"value":0}
  vr_code:u64 = select(vr_vector,vr_vector_code,vr_scalar_code)
  ret(vr_code)
''')

    edit('inlinezero2794_sum_axis',
        '  branch use_cascade cascade(cs,cg,cd,cf,ct,ce) row(cs,cg,cd,cf,ct,ce)\n',
        '''  branch use_cascade cascade(cs,cg,cd,cf,ct,ce) outer_choice(cs,cg,cd,cf,ct,ce,cp)
block outer_choice(oc_s:mutbuf,oc_seed:u64,oc_dtype:u64,oc_first:u64,oc_tail:u64,oc_extent:u64,oc_policy:u64)
  oc_three:u64 = const() {"value":3}
  oc_row:bool = compare.eq(oc_policy,oc_three)
  branch oc_row outer_row(oc_s,oc_seed,oc_dtype,oc_first,oc_tail,oc_extent) first_choice(oc_s,oc_seed,oc_dtype,oc_first,oc_tail,oc_extent,oc_policy)
block first_choice(fc_s:mutbuf,fc_seed:u64,fc_dtype:u64,fc_first:u64,fc_tail:u64,fc_extent:u64,fc_policy:u64)
  fc_four:u64 = const() {"value":4}
  fc_first_selected:bool = compare.eq(fc_policy,fc_four)
  branch fc_first_selected outer_first(fc_s,fc_seed,fc_dtype,fc_first,fc_tail,fc_extent) last_choice(fc_s,fc_seed,fc_dtype,fc_first,fc_tail,fc_extent,fc_policy)
block last_choice(lc_s:mutbuf,lc_seed:u64,lc_dtype:u64,lc_first:u64,lc_tail:u64,lc_extent:u64,lc_policy:u64)
  lc_five:u64 = const() {"value":5}
  lc_last_selected:bool = compare.eq(lc_policy,lc_five)
  branch lc_last_selected outer_last(lc_s,lc_seed,lc_dtype,lc_first,lc_tail,lc_extent) row(lc_s,lc_seed,lc_dtype,lc_first,lc_tail,lc_extent)
block outer_row(or_s:mutbuf,or_seed:u64,or_dtype:u64,or_first:u64,or_tail:u64,or_extent:u64)
  or_pair:u64 = const() {"value":0}
  or_sum:u64 = call(or_s,or_seed,or_dtype,or_first,or_tail,or_extent,or_pair) {"function":"outernan2824_vector_row"}
  jump cast(or_dtype,or_sum)
block outer_first(of_s:mutbuf,of_seed:u64,of_dtype:u64,of_first:u64,of_tail:u64,of_extent:u64)
  of_pair:u64 = const() {"value":0}
  of_sum:u64 = call(of_s,of_seed,of_dtype,of_first,of_tail,of_extent,of_pair) {"function":"outernan2824_cascade_first"}
  jump cast(of_dtype,of_sum)
block outer_last(ol_s:mutbuf,ol_seed:u64,ol_dtype:u64,ol_first:u64,ol_tail:u64,ol_extent:u64)
  ol_pair:u64 = const() {"value":0}
  ol_sum:u64 = call(ol_s,ol_seed,ol_dtype,ol_first,ol_tail,ol_extent,ol_pair) {"function":"outernan2824_cascade_last"}
  jump cast(ol_dtype,ol_sum)
''')

    # Keep every finite addition tree and load in its original order.
    # Isolated helpers correct only the NaN operand priority at fixed sites.
    first_name = 'outernan2824_cascade_first'
    first = rename(original['inlineorder2803_cascade'], 'inlineorder2803_cascade', first_name)
    first_before = 'call(finish_a0,finish_a1) {"function":"inlineorder2803_add"}'
    first_after = 'call(finish_a1,finish_a0) {"function":"inlineorder2803_add"}'
    first = replace_once(first, first_before, first_after)
    added[first_name] = first
    helper_derivations[first_name] = dict(basis='inlineorder2803_cascade',
        literal_substitutions=[dict(before=first_before, after=first_after)])
    last_name = 'outernan2824_cascade_last'
    last = rename(original['inlineorder2803_cascade'], 'inlineorder2803_cascade', last_name)
    last_before = 'call(carry3_a3,carry3_a2) {"function":"inlineorder2803_add"}'
    last_after = 'call(carry3_a2,carry3_a3) {"function":"inlineorder2803_add"}'
    last = replace_once(last, last_before, last_after)
    added[last_name] = last
    helper_derivations[last_name] = dict(basis='inlineorder2803_cascade',
        literal_substitutions=[dict(before=last_before, after=last_after)])
    row_name = 'outernan2824_vector_row'
    row = rename(original['inlineorder2803_row'], 'inlineorder2803_row', row_name)
    row_before = '"function":"inlineorder2803_cascade"'
    row_after = '"function":"outernan2824_cascade_first"'
    need(row.count(row_before) == 4 and row_after not in row, 'four complete vector partial cascades')
    row = row.replace(row_before, row_after)
    row = replace_once(row, first_before, first_after)
    added[row_name] = row
    helper_derivations[row_name] = dict(basis='inlineorder2803_row',
        literal_substitutions=[dict(before=row_before, after=row_after, occurrences=4),
                               dict(before=first_before, after=first_after)])

    for name, derivation in helper_derivations.items():
        inverse = added[name]
        for change in reversed(derivation['literal_substitutions']):
            count = change.get('occurrences', 1)
            need(inverse.count(change['after']) == count, 'entire helper literal inverse count')
            inverse = inverse.replace(change['after'], change['before'])
        inverse = rename(inverse, name, derivation['basis'])
        need(inverse == original[derivation['basis']], 'entire original numerical helper inverse')
        derivation.update(original=pin(inverse), derived=pin(added[name]), whole_original_inverse=True)

    for name, body in changed.items():
        inverse = body
        for change in reversed(transformations[name]):
            inverse = replace_once(inverse, change['after'], change['before'])
        need(inverse == original[name], 'entire original public function inverse')
        alias = 'outernan2824_previous_' + name
        need(alias not in original and alias not in added, 'new complete old-function alias')
        added[alias] = rename(original[name], name, alias)
        need(rename(added[alias], alias, name) == original[name], 'complete preserved old function')

    combined = source
    for name, body in changed.items():
        need(combined.count(original[name]) == 1, 'one complete original function body')
        combined = combined.replace(original[name], body, 1)
    suffix = ''.join(added.values())
    combined += suffix
    need(FUNCTION.sub('', combined) == FUNCTION.sub('', source),
         'complete original top-level non-function bytes unchanged')
    successor = functions(combined, FUNCTIONS)
    inverse = combined[:-len(suffix)]
    for name, body in changed.items():
        inverse = replace_once(inverse, body, original[name])
    need(inverse.encode() == raw, 'entire exact parent byte inverse including non-function bytes')
    need(set(successor) == set(original) | set(added), 'no removed or unidentified functions')
    for name in original.keys() - changed.keys():
        need(successor[name] == original[name], 'entire untouched production function: ' + name)
    need(graph(successor) == graph(original), 'no new undeclared native external calls')
    checker_path = Path(__file__).with_name('basis-source-checker.py')
    checker_raw = checker_path.read_bytes()
    need(pin(checker_raw)['sha256'] == '9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7',
         'complete frozen original SSA and block-arity checker')
    spec = importlib.util.spec_from_file_location('outer_nan_complete_original_checker', checker_path)
    checker = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checker)
    for name, body in successor.items():
        checker.check_function(name, body.encode())
    need(checker_path.read_bytes() == checker_raw and Path(parent).read_bytes() == raw,
         'whole original inputs unchanged')
    report = dict(status='PASS_COMPLETE_OUTER_NAN2824_SOURCE_INVERSE',
        schema='heptatorch.outer-nan2830.source.v1', parent=pin(raw), source=pin(combined),
        parent_functions=PARENT_FUNCTIONS, functions=FUNCTIONS,
        complete_parent_source_inverse=True, complete_top_level_non_function_bytes_unchanged=True, changed_functions=list(changed), added_functions=list(added),
        unchanged_parent_functions=PARENT_FUNCTIONS-len(changed), whole_function_transformations=transformations,
        numerical_helper_derivations=helper_derivations,
        complete_original_public_function_aliases=True,
        all_function_SSA_and_block_arities_checked=True, source_checker=pin(checker_raw),
        native_call_graph_acyclic=True, no_new_external_calls=True,
        reference_sum_source=dict(repository='pytorch/pytorch',
            ref='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e',path='aten/src/ATen/native/cpu/SumKernel.cpp',
            bytes=23903,sha256='d9e19a2a6646fc6dac5ea041b8badaf6bd5b8492899899dfff09db650edd5e0d'),
        reference_cpu_library_sha256='afe839bc112b41f97b82776675a0fc44425f7d755c58db700fe75efee0a36170',
        unchanged_finite_addition_tree=True, unchanged_scalar_and_inner_vector_paths=True,
        unchanged_tensor_owner_lifecycle_and_gradient_admission=True,
        semantic_edits=['distinguish 32-column groups, 8-column vector rows and scalar tail',
                        'vector row first partial merge and first cascade-level merge operand order',
                        '32-column first vector first-level merge and last vector third-level carry operand order'],
        native_executed=False, Torch_executed=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)
    return combined.encode(), report


def main():
    parser=argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--parent', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args=parser.parse_args()
    raw, report=compose(args.parent.resolve())
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output/'aggregate.hepta').write_bytes(raw)
    (args.output/'source-admission.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({key:report[key] for key in ('status','functions','source')}))


if __name__=='__main__':main()
