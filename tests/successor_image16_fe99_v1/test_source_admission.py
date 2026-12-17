"""Meaningful fail-closed controls for the FE99 source-only adapter."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--module-directory", type=Path, required=True)
    p.add_argument("--source", type=Path, required=True)
    p.add_argument("--canonical", type=Path, required=True)
    p.add_argument("--support", type=Path, required=True)
    p.add_argument("--contract", type=Path, required=True)
    p.add_argument("--tombstone", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    spec = importlib.util.spec_from_file_location("fe99_control_domain", a.module_directory / "fe_domain.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    partition = m.load("fe99_control_partition", m.PARTITION, "fe_partition.py")
    g = partition.load_guard()
    source, canonical, support = (q.read_bytes() for q in (a.source, a.canonical, a.support))
    contract, tombstone = json.loads(a.contract.read_bytes()), json.loads(a.tombstone.read_bytes())
    basis = m.load("fe99_control_basis", m.BASIS, "fe_routes_basis.py")
    names = basis.selected_names(contract, tombstone)
    arguments = [source, canonical, support, contract, tombstone, names]
    rows = []

    def reject(label, action):
        try:
            action()
        except ValueError as exc:
            rows.append(dict(name=label, expected="REFUSE", actual="REFUSE", reason=str(exc)))
        else:
            raise AssertionError("negative control accepted: " + label)

    def invoke_changed(index, replacement):
        args = list(arguments)
        args[index] = replacement
        return m.prove_bodies(*args)

    reject("entire_actual_source_mutation", lambda: invoke_changed(0, source + b"\n"))
    reject("entire_canonical_source_mutation", lambda: invoke_changed(1, canonical + b"\n"))
    reject("entire_linked_support_mutation", lambda: invoke_changed(2, support + b"\n"))
    modified_contract = json.loads(json.dumps(contract))
    modified_contract['exact_input']['requires_grad'] = True
    reject("original_requires_grad_contract_mutation", lambda: invoke_changed(3, modified_contract))
    modified_tombstone = json.loads(json.dumps(tombstone))
    modified_tombstone['expected_descriptor_words'][83] = 1
    reject("one_original_tombstone_word_mutation", lambda: invoke_changed(4, modified_tombstone))
    reject("one_of_99_names_removed", lambda: invoke_changed(5, names[:-1]))
    actual, old = m.functions(source), m.functions(canonical)
    changed = dict(actual)
    changed['ua2019_tensor_row_release'] = changed['ua2019_tensor_row_release'].replace(
        b'{"function":"view_previous_tensor_row_release"}', b'{"function":"tensor_row_release"}')
    assert changed['ua2019_tensor_row_release'] != actual['ua2019_tensor_row_release']
    reject("full_alias_callee_mutation_without_whole_source_shortcut", lambda: m.complete_inverses(changed, old))
    changed = dict(actual)
    changed['retained_publish_original'] = changed['retained_publish_original'].replace(
        b"  public_word:u64 = select(already_public,previous_public_word,v163)\n",
        b"  public_word:u64 = select(already_public,v163,previous_public_word)\n")
    assert changed['retained_publish_original'] != actual['retained_publish_original']
    reject("publication_semantic_mutation_without_whole_source_shortcut", lambda: m.complete_inverses(changed, old))

    raw = b'''fn partition_probe(a:u64,b:u64) -> (u64) effects(read,write,trap) entry(start)
block start(a:u64,b:u64)
  first:bool = compare.eq(a,b)
  second:bool = compare.eq(a,b)
  consistent:bool = compare.eq(first,second)
  one:u64 = const() {"value":1}
  zero:u64 = const() {"value":0}
  result:u64 = select(consistent,one,zero)
  ret(result)
end
'''
    symbols = (g.Symbol("a"), g.Symbol("b"))
    def require_one(value, vm):
        if value != 1:
            raise ValueError("test requires every completed leaf return one")
        return dict(returned_one=True)
    repeated = partition.complete(g, lambda:g.GuardVM({'partition_probe':raw}),
                                  'partition_probe', symbols, require_one)
    assert repeated['leaf_count'] == 2 and repeated['split_expression_count'] == 1
    rows.append(dict(name="same_complete_comparison_reuses_choice", expected="PASS", actual="PASS",
                     evidence=repeated))
    known = partition.complete(g, lambda:g.GuardVM({'partition_probe':raw}),
                               'partition_probe', (symbols[0], symbols[0]), require_one)
    assert known['leaf_count'] == 1 and known['split_expression_count'] == 0
    rows.append(dict(name="known_comparison_preserves_original_reader", expected="PASS", actual="PASS", evidence=known))
    descriptor = g.Symbol("tagged_descriptor", minimum=1, maximum=g.U64_MAX-672)
    tensor_row = g.Symbol("complete_tensor_row", minimum=1, maximum=g.U64_MAX-64)
    last_descriptor_word = g.add(descriptor,664)
    last_row_word = g.add(tensor_row,56)
    assert last_descriptor_word.maximum == last_row_word.maximum == g.U64_MAX-8
    assert descriptor.minimum <= (1<<63)+4096 <= descriptor.maximum
    try:
        g.compare("gt",descriptor,(1<<63)-1)
    except ValueError as exc:
        assert str(exc)==partition.UNDECIDED
    else:
        raise AssertionError("logical descriptor domain must include both sides of bit63")
    rows.append(dict(name="tagged_logical_addresses_and_every_last_byte_remain_in_domain",
                     expected="PASS",actual="PASS",descriptor=partition.serial(descriptor,g),
                     tensor_row=partition.serial(tensor_row,g),complete_descriptor_bytes=672,
                     complete_tensor_row_bytes=64,last_eight_byte_reads_cannot_wrap=True))
    reject("unfinished_partition_budget_is_not_pass", lambda:partition.complete(
        g, lambda:g.GuardVM({'partition_probe':raw}), 'partition_probe', symbols,
        require_one, maximum_leaves=1))
    changed = raw.replace(b"select(consistent,one,zero)", b"select(first,one,zero)")
    reject("one_bad_opaque_leaf_is_not_discarded", lambda:partition.complete(
        g, lambda:g.GuardVM({'partition_probe':changed}), 'partition_probe', symbols, require_one))
    writing = raw.replace(b"  ret(result)\n", b'  mutation:u64 = call(a,b,result) {"function":"putw"}\n  ret(result)\n')
    reject("write_on_any_completed_branch_is_rejected", lambda:partition.complete(
        g, lambda:g.GuardVM({'partition_probe':writing}), 'partition_probe', symbols, require_one))
    unknown = raw.replace(b"  ret(result)\n", b'  unknown:u64 = call(a,b) {"function":"unapproved_helper"}\n  ret(result)\n')
    reject("unknown_call_is_not_abstracted", lambda:partition.complete(
        g, lambda:g.GuardVM({'partition_probe':unknown}), 'partition_probe', symbols, require_one))
    opaque_arithmetic = raw.replace(b"  ret(result)\n", b"  unknown:u64 = bit.and(a,b)\n  ret(result)\n")
    reject("unknown_opaque_arithmetic_is_not_guessed", lambda:partition.complete(
        g, lambda:g.GuardVM({'partition_probe':opaque_arithmetic}), 'partition_probe', symbols, require_one))
    assert g.compare is not None
    try:
        g.compare("eq", *symbols)
    except ValueError as exc:
        assert str(exc) == partition.UNDECIDED
    else:
        raise AssertionError("private compare was not restored after failure")
    rows.append(dict(name="private_comparison_restored_after_success_and_refusal", expected="PASS", actual="PASS"))
    result = dict(schema="heptatorch.successor-fe99.source-controls.v1", status="PASS_ALL_SOURCE_CONTROLS",
                  controls=rows, positive_controls=sum(x['expected']=='PASS' for x in rows),
                  negative_controls=sum(x['expected']=='REFUSE' for x in rows),
                  actual_source_sha256=m.sha(source), native_execution_performed=False,
                  tensor_numerics_or_owner_assertions_replaced=False,
                  producer=dict(bytes=Path(__file__).stat().st_size,
                                sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()))
    assert not a.output.exists()
    with a.output.open('x') as out:
        json.dump(result,out,sort_keys=True,indent=2,allow_nan=False)
        out.write('\n')
    print(json.dumps({k:result[k] for k in ('status','positive_controls','negative_controls')},sort_keys=True))


if __name__ == '__main__':
    main()
