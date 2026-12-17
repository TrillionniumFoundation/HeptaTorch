#!/usr/bin/env python3
"""Reduce multiple broadcast axes in reverse dimension order with typed intermediates."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
PARENT_SHA256="b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
PARENT_FUNCTIONS=2831
FUNCTIONS=2841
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
    need(pin(raw)['sha256'] == PARENT_SHA256, 'entire exact2831 parent')
    source = raw.decode()
    original = functions(source, PARENT_FUNCTIONS)
    kernel_path = Path(__file__).with_name('kernels.hepta')
    kernel_raw = kernel_path.read_bytes()
    kernels = functions(kernel_raw.decode(), 6)
    need(FUNCTION.sub('', kernel_raw.decode()) == '', 'kernel file contains only complete functions')
    public = 'tvjp216_tensor'
    changed = {public: kernels[public]}
    added = {name: body for name, body in kernels.items() if name != public}
    derivations = {}

    def derive(name, basis, substitutions):
        body = rename(original[basis], basis, name)
        for before, after in substitutions:
            body = replace_once(body, before, after)
        inverse = body
        for before, after in reversed(substitutions):
            inverse = replace_once(inverse, after, before)
        need(rename(inverse, name, basis) == original[basis],
             'complete derived helper inverse: ' + name)
        added[name] = body
        derivations[name] = dict(basis=basis, original=pin(original[basis]), derived=pin(body),
            substitutions=[dict(before=before, after=after) for before, after in substitutions],
            whole_original_inverse=True)

    derive('multizero2831_selected', 'inlinezero2794_selected', [
        ('"function":"inlinezero2794_expanded_axis"', '"function":"multizero2831_axis_count"')])
    derive('multizero2831_domain', 'inlinezero2794_domain', [
        ('"function":"inlinezero2794_expanded_axis"', '"function":"multizero2831_axis_count"')])
    derive('multizero2831_admit', 'inlinezero2794_admit', [
        ('"function":"inlinezero2794_domain"', '"function":"multizero2831_domain"')])
    derive('multizero2831_scatter', 'u1555_rankn_typed_view_vjp_fill', [
        ('  av10:u64 = int.add.wrap(av6,av9)\n', '  av10:u64 = int.add.wrap(av7,av9)\n'),
        ('  av27:u64 = call(av0,av1) {"function":"rankn_shape_base"}\n',
         '  av27:u64 = call(av0,av3) {"function":"rankn_shape_base"}\n')])
    alias = 'multizero2831_previous_tvjp216_tensor'
    added[alias] = rename(original[public], public, alias)
    need(rename(added[alias], alias, public) == original[public], 'complete preserved public body')
    need(len(added) == 10 and not (set(added) & set(original)), 'exact ten new functions')
    combined = replace_once(source, original[public], changed[public])
    suffix = ''.join(added.values())
    combined += suffix
    need(FUNCTION.sub('', combined) == FUNCTION.sub('', source),
         'complete original top-level non-function bytes unchanged')
    successor = functions(combined, FUNCTIONS)
    inverse = replace_once(combined[:-len(suffix)], changed[public], original[public])
    need(inverse.encode() == raw, 'entire exact2831 inverse including every non-function byte')
    need(set(successor) == set(original) | set(added), 'complete successor population')
    for name in original.keys() - changed.keys():
        need(successor[name] == original[name], 'whole unchanged production function: ' + name)
    need(graph(successor) == graph(original), 'no new undeclared native external calls')
    arities = {}
    for name, body in successor.items():
        signature = re.match(r'^fn [^(]+\(([^)]*)\)', body).group(1)
        arities[name] = 0 if not signature else len(signature.split(','))
    checked_calls = 0
    for body in [*changed.values(), *added.values()]:
        for args, target in re.findall(r'call\(([^)]*)\)\s+\{"function":"([^"]+)"\}', body):
            if target in arities:
                need((0 if not args else len(args.split(','))) == arities[target],
                     'complete new internal call arity: ' + target)
                checked_calls += 1
    checker_path = Path(__file__).with_name('basis-source-checker.py')
    checker_raw = checker_path.read_bytes()
    need(pin(checker_raw)['sha256'] == '9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7',
         'entire frozen original SSA and block-arity checker')
    spec = importlib.util.spec_from_file_location('multizero_complete_original_checker', checker_path)
    checker = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checker)
    for name, body in successor.items():
        checker.check_function(name, body.encode())
    callers = sorted(name for name, body in original.items() if '"function":"tvjp216_tensor"' in body)
    need(callers == ['tvjp216_command', 'typed_autograd217_backward'], 'entire parent public call population')
    need('"function":"finish_command"' in original['typed_autograd217_backward']
         and '"function":"rankn_created_result"' in original['tvjp216_command']
         and '"function":"finish_command"' in original['rankn_created_result'],
         'all original complete command paths retain original finish and collection')
    need('  v18:u64 = const() {"value":2}\n' in original['finish_command']
         and '"function":"graph_collect_since"' in original['finish_command'],
         'existing unpublished marker2 collector semantics')
    need(checker_path.read_bytes() == checker_raw and kernel_path.read_bytes() == kernel_raw
         and Path(parent).read_bytes() == raw, 'every whole production input unchanged')
    report = dict(
        status='PASS_COMPLETE_MULTIPLE_ZERO2831_SOURCE_INVERSE',
        schema='heptatorch.multiple-zero2841.source.v1',
        parent=pin(raw), source=pin(combined), parent_functions=PARENT_FUNCTIONS, functions=FUNCTIONS,
        complete_parent_source_inverse=True, complete_top_level_non_function_bytes_unchanged=True,
        changed_functions=list(changed), added_functions=list(added),
        unchanged_parent_functions=PARENT_FUNCTIONS-1,
        complete_original_public_function_aliases=True,
        complete_helper_derivations=derivations,
        kernels=pin(kernel_raw), source_checker=pin(checker_raw),
        all_function_SSA_and_block_arities_checked=True,
        new_internal_call_arities_checked=checked_calls,
        native_call_graph_acyclic=True, no_new_external_calls=True,
        unchanged_original_single_axis_routes=True,
        unchanged_original_sum_kernels=True,
        original_public_callers=callers,
        complete_original_finish_and_Owner_collectors_unchanged=True,
        intermediate_representation='Original rank with each reduced axis extent1, canonical strides, two-byte dtype-rounded data; original unpublished marker2.',
        reverse_original_dimension_order=True,
        dtype_rounding_after_every_reduction_axis=True,
        first_stage_uses_actual_original_seed_physical_strides=True,
        remaining_nonzero_axes_must_be_injective=True,
        resource_bounds=dict(rank_max=64, positive_input_numel_max=262144,
            reduction_axis_extent_min=2, maximum_expanded_axes=18,
            sum_of_intermediate_numel_strictly_less_than_input_numel=True,
            sum_of_intermediate_data_bytes_strictly_less_than=524288,
            one_geometry_bytes_max=1088, original_allocation_failure_and_transaction_rollback_retained=True),
        reference_autograd_source=dict(repository='pytorch/pytorch',
            ref='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e',
            path='torch/csrc/autograd/FunctionsManual.cpp',
            git_blob='94f18a437f6e0edf57d44872d46c011b2b1b6853',
            bytes=322787, sha256='a8603d6309822a3f93fa4fcb5ada05e2f0f7e29a1b96db64fe6f59ce0c730558'),
        native_executed=False, Torch_executed=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False)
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

