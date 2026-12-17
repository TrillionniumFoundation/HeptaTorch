#!/usr/bin/env python3
"""Compose bounded noncontiguous typed-leaf layouts over exact actual2849."""
from __future__ import annotations
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

PARENT_BYTES = 9302597
PARENT_SHA256 = '80205f134cbe38355687f0d3ab7ddcc86010e1f8b776247785faf6246409fb07'
PARENT_FUNCTIONS = 2849
FUNCTIONS = 2873
KERNEL_SHA256 = 'a0259be133ff149573e765f278bb512efe9658a2eb653541cb998d3fd4c7138a'
SOURCE_BYTES = 9381699
SOURCE_SHA256 = '0b778db8ef648ec5c0335d8dd7e1ab46c37f0ca26c4f6b1c847a2ca32eab68f3'
CHECKER_SHA256 = '9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7'
FUNCTION = re.compile(r'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n', re.M)
CALL = re.compile(r'"function"\s*:\s*"([^"]+)"')


def need(value, rule):
    if not value:
        raise ValueError(rule)


def pin(raw):
    if isinstance(raw, str):
        raw = raw.encode('ascii')
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def functions(source, expected):
    rows = list(FUNCTION.finditer(source))
    result = {row[1]: row[0] for row in rows}
    need(len(rows) == len(result) == len(re.findall(r'^fn ', source, re.M)) == expected,
         'complete unique function population')
    return result


def rename(body, before, after):
    token = 'fn ' + before + '('
    need(body.startswith(token) and body.count(token) == 1, 'exact complete declaration')
    return body.replace(token, 'fn ' + after + '(', 1)


def replace_once(body, before, after):
    need(before != after and body.count(before) == 1, 'exact unique complete substitution')
    result = body.replace(before, after, 1)
    need(result.count(after) == 1 and result.replace(after, before, 1) == body,
         'independent complete substitution inverse')
    return result


def graph(bodies):
    edges = {name: set(CALL.findall(body)) for name, body in bodies.items()}
    visited, active = set(), set()
    def visit(name):
        need(name not in active, 'native call cycle: ' + name)
        if name in visited:
            return
        active.add(name)
        for target in sorted(edges[name] & bodies.keys()):
            visit(target)
        active.remove(name)
        visited.add(name)
    for name in sorted(bodies):
        visit(name)
    return set().union(*edges.values()) - bodies.keys()


def compose(parent):
    parent = Path(parent)
    raw = parent.read_bytes()
    need(pin(raw) == dict(bytes=PARENT_BYTES, sha256=PARENT_SHA256), 'entire exact actual2849 parent')
    source = raw.decode('ascii')
    original = functions(source, PARENT_FUNCTIONS)
    kernel_path = Path(__file__).with_name('kernels.hepta')
    kernel_raw = kernel_path.read_bytes()
    need(pin(kernel_raw)['sha256'] == KERNEL_SHA256, 'entire frozen authored HIA kernels')
    kernels = functions(kernel_raw.decode('ascii'), 15)
    need(FUNCTION.sub('', kernel_raw.decode('ascii')) == '', 'only complete authored HIA functions')
    public = ['typedclone2711_leaf_valid', 'typedclone2711_identity_gradient',
              'typed_autograd217_gradient_valid', 'typed_autograd217_backward', 'tvjp216_tensor',
              'typed_autograd217_accumulate', 'typedclone2711_retained_fill']
    authored_public = set(public) & kernels.keys()
    need(authored_public == {'typedclone2711_identity_gradient', 'typed_autograd217_gradient_valid', 'tvjp216_tensor', 'typedclone2711_retained_fill'},
         'exact four authored public wrappers')
    changed = {name: kernels[name] for name in public if name in kernels}
    added = {name: body for name, body in kernels.items() if name not in authored_public}
    derivations = {}

    def derive(name, basis, substitutions, replace_public=False):
        body = rename(original[basis], basis, name)
        for before, after in substitutions:
            body = replace_once(body, before, after)
        inverse = body
        for before, after in reversed(substitutions):
            inverse = replace_once(inverse, after, before)
        need(rename(inverse, name, basis) == original[basis], 'whole independent derived-body inverse: ' + name)
        target = changed if replace_public else added
        need(name not in target, 'unique explicit derived target: ' + name)
        target[name] = body
        derivations[name] = dict(basis=basis, basis_identity=pin(original[basis]), derived=pin(body),
            substitutions=[dict(before=before, after=after, count=1) for before, after in substitutions],
            complete_original_body_inverse=True)

    derive('typedclone2711_leaf_valid', 'typedclone2711_leaf_valid', [
        ('"function":"strided60015_contiguous"', '"function":"leaflayout2849_geometry"')], True)
    original_branch = '  branch nonempty_root relayout(s_inspect,root_inspect,seed_inspect,base_inspect,floor_inspect,contribution_inspect) versioned(s_inspect,root_inspect,seed_inspect,base_inspect,floor_inspect,contribution_inspect)\n'
    new_branch = ('  leaflayout_contiguous:u64 = call(s_inspect,base_inspect) {"function":"strided60015_contiguous"}\n'
                  '  leaflayout_one:u64 = const() {"value":1}\n'
                  '  leaflayout_original:bool = compare.eq(leaflayout_contiguous,leaflayout_one)\n'
                  '  leaflayout_relayout:bool = bool.and(nonempty_root,leaflayout_original)\n'
                  '  branch leaflayout_relayout relayout(s_inspect,root_inspect,seed_inspect,base_inspect,floor_inspect,contribution_inspect) versioned(s_inspect,root_inspect,seed_inspect,base_inspect,floor_inspect,contribution_inspect)\n')
    derive('typed_autograd217_backward', 'typed_autograd217_backward', [
        ('"function":"u1555_rankn_typed_view_vjp_base_contiguous"', '"function":"leaflayout2849_geometry"'),
        (original_branch, new_branch)], True)
    derive('typed_autograd217_accumulate', 'typed_autograd217_accumulate', [
        ('"function":"rankn_half_arithmetic_fill"', '"function":"leaflayout2849_accumulate_fill"')], True)
    derive('leaflayout2849_nonoverlap', 'u1555_rankn_typed_view_vjp_nonoverlap', [
        ('  av102:u64 = const() {"value":262144}\n', '  av102:u64 = const() {"value":536870912}\n')])
    derive('leaflayout2849_reduced_nonoverlap', 'typed_vjp215_reduced_nonoverlap', [
        ('  av102:u64 = const() {"value":262144}\n', '  av102:u64 = const() {"value":536870912}\n')])
    derive('leaflayout2849_available', 'u1555_rankn_typed_view_vjp_available', [
        ('  av20:u64 = const() {"value":524288}\n', '  av20:u64 = const() {"value":1073741824}\n')])
    derive('leaflayout2849_view_span_nonempty', 'u1555_rankn_typed_view_vjp_view_span', [
        ('  av13:u64 = call(av0,av12) {"function":"getw"}\n',
         '  av13:u64 = call(av0,av1) {"function":"leaflayout2849_available"}\n')])
    derive('leaflayout2849_gradient_valid', 'typedinline2757_gradient_valid', [
        ('  a45:u64 = const() {"value":4}\n', '  a45:u64 = const() {"value":64}\n'),
        ('"function":"u1555_rankn_typed_view_vjp_base_contiguous"', '"function":"leaflayout2849_dense"')])
    derive('leaflayout2849_admit', 'multizero2831_admit', [
        ('  av73:bool = compare.gt(av28,av72)\n', '  av73:bool = compare.ge(av28,av72)\n'),
        ('  av77:bool = compare.gt(av31,av76)\n', '  av77:bool = compare.ge(av31,av76)\n'),
        ('  av114:u64 = call(av109,av111) {"function":"u1555_rankn_typed_view_vjp_available"}\n',
         '  av114:u64 = call(av109,av111) {"function":"leaflayout2849_available"}\n'),
        ('  av118:bool = compare.gt(av115,av117)\n',
         '  leaflayout_nonempty_available:bool = compare.gt(av115,av117)\n'
         '  leaflayout_view_pointer:u64 = call(av109,av110) {"function":"dptr"}\n'
         '  leaflayout_count_field:u64 = const() {"value":8}\n'
         '  leaflayout_count_address:u64 = int.add.wrap(leaflayout_view_pointer,leaflayout_count_field)\n'
         '  leaflayout_view_count:u64 = call(av109,leaflayout_count_address) {"function":"getw"}\n'
         '  leaflayout_empty_view:bool = compare.eq(leaflayout_view_count,av117)\n'
         '  av118:bool = bool.or(leaflayout_nonempty_available,leaflayout_empty_view)\n'),
        ('"function":"u1555_rankn_typed_view_vjp_base_contiguous"', '"function":"leaflayout2849_geometry"'),
        ('"function":"u1555_rankn_typed_view_vjp_view_span"', '"function":"leaflayout2849_view_span"'),
        ('"function":"multizero2831_domain"', '"function":"leaflayout2849_view_domain"')])

    aliases = {
        'typedclone2711_leaf_valid': 'leaflayout2849_previous_leaf_valid',
        'typedclone2711_identity_gradient': 'leaflayout2849_previous_identity_gradient',
        'typed_autograd217_gradient_valid': 'leaflayout2849_previous_gradient_valid',
        'typed_autograd217_backward': 'leaflayout2849_previous_backward',
        'tvjp216_tensor': 'leaflayout2849_previous_tvjp216_tensor',
        'typed_autograd217_accumulate': 'leaflayout2849_previous_accumulate',
        'typedclone2711_retained_fill': 'leaflayout2849_previous_retained_fill',
    }
    for name, alias in aliases.items():
        need(alias not in original and alias not in added, 'fresh entire public-body alias')
        added[alias] = rename(original[name], name, alias)
    need(set(changed) == set(public) and len(added) == 24 and not (set(added) & original.keys()),
         'exact seven changed and twenty-four added functions')
    combined = source
    for name in public:
        combined = replace_once(combined, original[name], changed[name])
    suffix = ''.join(added.values())
    combined += suffix
    need(pin(combined) == dict(bytes=SOURCE_BYTES, sha256=SOURCE_SHA256), 'entire frozen successor source')
    successor = functions(combined, FUNCTIONS)
    need(FUNCTION.sub('', combined) == FUNCTION.sub('', source), 'all original nonfunction bytes unchanged')
    need(set(successor) == original.keys() | added.keys(), 'complete whole successor function population')
    inverse = combined[:-len(suffix)]
    for name in reversed(public):
        preserved = rename(successor[aliases[name]], aliases[name], name)
        need(preserved == original[name], 'complete preserved body: ' + name)
        inverse = replace_once(inverse, successor[name], preserved)
    need(inverse.encode('ascii') == raw, 'independent whole exact2849 source byte inverse')
    for name in original.keys() - changed.keys():
        need(successor[name] == original[name], 'whole unchanged original function: ' + name)
    need(graph(successor) == graph(original), 'complete acyclic native graph and identical external population')
    arities = {name: 0 if not (signature := re.match(r'^fn [^(]+\(([^)]*)\)', body)[1])
               else len(signature.split(',')) for name, body in successor.items()}
    checked_calls = 0
    for name in changed.keys() | added.keys():
        for arguments, target in re.findall(r'call\(([^)]*)\)\s+\{"function":"([^"]+)"\}', successor[name]):
            if target in arities:
                need((len(arguments.split(',')) if arguments else 0) == arities[target], 'new complete call arity: ' + name + '->' + target)
                checked_calls += 1
    checker_path = Path(__file__).with_name('basis-source-checker.py')
    checker_raw = checker_path.read_bytes()
    need(pin(checker_raw)['sha256'] == CHECKER_SHA256, 'entire original SSA/block checker')
    spec = importlib.util.spec_from_file_location('leaflayout_complete_original_checker', checker_path)
    checker = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checker)
    for name, body in successor.items():
        checker.check_function(name, body.encode('ascii'))
    need(parent.read_bytes() == raw and kernel_path.read_bytes() == kernel_raw and checker_path.read_bytes() == checker_raw,
         'every full production input unchanged during source analysis')
    protected = ['rankn_make_descriptor', 'rankn_clone_ad_identity_fill', 'rankn_clone_common_fill',
                 'rankn_half_arithmetic_fill', 'typed_autograd217_binding_valid',
                 'typed_autograd217_gradient_structure', 'typedclone2711_leaf_structure', 'typedclone2711_leaf_census',
                 'rankn_checked_linear_offset', 'rankn_as_strided_vjp_overlap_add', 'multizero2831_stages',
                 'multizero2831_stage_allocate', 'multizero2831_stage_reduce', 'hold_release', 'finish_command',
                 'tensor_row_release']
    need(all(successor[name] == original[name] for name in protected), 'every original mathematical/ownership primitive unchanged')
    report = dict(
        schema='heptatorch.typed-leaf-layout2873.source.v1',
        status='PASS_COMPLETE_ACTUAL2849_SOURCE_INVERSE_ONLY',
        parent=pin(raw), source=pin(combined), parent_functions=PARENT_FUNCTIONS, functions=FUNCTIONS,
        changed_functions=public, added_functions=list(added), unchanged_parent_functions=PARENT_FUNCTIONS-len(changed),
        complete_parent_source_inverse=True, complete_top_level_nonfunction_bytes_unchanged=True,
        complete_original_public_function_aliases=aliases, complete_helper_derivations=derivations,
        complete_unchanged_primitives={name: pin(original[name]) for name in protected},
        kernels=pin(kernel_raw), source_checker=pin(checker_raw),
        all_function_SSA_and_block_arities_checked=True, new_internal_call_arities_checked=checked_calls,
        native_call_graph_acyclic=True, no_new_external_calls=True,
        layout_policy=dict(dense_permutation='Preserve original leaf strides and store using them',
                           positive_stride_holes='Allocate canonical row-major gradient and map actual leaf storage coordinates',
                           empty='Preserve leaf strides; no size-minus-one, division, reduction, or element access',
                           old_nonempty_contiguous='Original identity and direct-view public bodies remain routed through full aliases'),
        admitted_leaf_domain='Empty, or rank<=64/count<=262144 positive active strides satisfying the pinned upstream non-overlap sufficient predicate',
        excluded_leaf_domain='Nonempty input layouts classified maybe-overlapping by the pinned upstream predicate, including some interleaved injective layouts; input-multiplicity division is not implemented here',
        admitted_view_domain='Original complete typed/public/shape/Storage/Version conditions; count<=262144; every surviving view address must decode to a visible input leaf element',
        resource_bounds=dict(rank_max=64, logical_count_max=262144, gradient_data_bytes_max=524288,
            existing_live_storage_bytes_max=1073741824, geometry_bytes_max=1088,
            axis_plan_payload_bytes_max=1544, axis_plan_allocation_aligned_bytes_max=1552,
            expanded_zero_stages='Entire original reversed-axis typed-intermediate algorithm',
            success_plan_cleanup='Original hold_release; no mid-backward graph collection',
            failure_atomicity='Original trial/rollback and allocator retry; failure does not commit new temporaries'),
        native_executed=False, Torch_executed=False, runtime_qualified=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    return combined.encode('ascii'), report


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--parent', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    raw, report = compose(args.parent.resolve())
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output/'aggregate.hepta').write_bytes(raw)
    (args.output/'source-admission.json').write_text(json.dumps(report, sort_keys=True, indent=2)+'\n')
    print(json.dumps({key: report[key] for key in ['status', 'functions', 'source']}, sort_keys=True))


if __name__ == '__main__':
    main()
