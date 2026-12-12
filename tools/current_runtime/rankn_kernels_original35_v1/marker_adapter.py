#!/usr/bin/env python3
"""Complete original-to-current resource marker source derivation."""
import ast
import hashlib
import types

ORIGINAL = "3e0eb3b5c40de2e983aa749357f0b24a96de8af6d46c880e309980c55222ea87"
SOURCE = "d764c800fd50f693ae33e65999eb9603399e2245952535eda51eaca0240ed180"
IMAGE = "aecf086a4ea89c4fc0f256f60639f2b5bd610dc9bf37122f7fb0e6ecd58096c0"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
ALIAS = "ec60a2c72c7592c98f98c00f43923c28d0336f10f07db2b2ec36c6fa46caff01"
VALID = b'''fn valid(s:mutbuf,x:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,x:u64)
  v1:u64 = call(s,x) {"function":"rankn_previous_valid"}
  v2:u64 = const() {"value":0}
  v3:bool = compare.eq(v1,v2)
  branch v3 done(v1) inspect(s,x,v1)
block inspect(s_inspect:mutbuf,x_inspect:u64,r_inspect:u64)
  v4:u64 = call(s_inspect,x_inspect) {"function":"dptr"}
  v5:u64 = call(s_inspect,v4) {"function":"getw"}
  v6:u64 = const() {"value":4}
  v7:bool = compare.gt(v5,v6)
  branch v7 refuse(s_inspect) done(r_inspect)
block done(r_done:u64)
  ret(r_done)
block refuse(s_refuse:mutbuf)
  v8:u64 = const() {"value":7}
  v9:u64 = call(s_refuse,v8) {"function":"terror"}
  ret(v9)
end
'''


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise ValueError("kernels1466 resource marker: " + message)


def definitions(raw):
    lines = raw.splitlines(keepends=True)
    return {node.name: b"".join(lines[node.lineno - 1:node.end_lineno])
            for node in ast.parse(raw).body
            if isinstance(node, (ast.FunctionDef, ast.ClassDef))}


def derive(original):
    need(sha(original) == ORIGINAL, "entire fixed predecessor marker helper")
    valid = (
        "    original_valid = actual['rankn_previous_valid'].replace(\n"
        "        b'fn rankn_previous_valid(', b'fn valid(', 1)\n"
        "    need(original_valid == historical['valid'], 'complete original valid body retained')\n"
        "    need(actual['valid'] == " + repr(VALID) + ",\n"
        "         'entire read-only inline-rank guard and unchanged old-result delegation')\n"
        "    valid_relation = dict(actual_wrapper_sha256=sha(actual['valid']),\n"
        "        retained_alias_sha256=sha(actual['rankn_previous_valid']),\n"
        "        original_body_sha256=sha(original_valid), original_inline_rank_domain=[0,1,2,3,4],\n"
        "        complete_original_body_retained=True, complete_current_wrapper_verified=True,\n"
        "        old_failure_zero_returns_immediately=True, old_success_returns_unchanged_for_inline_ranks=True,\n"
        "        new_reads_only=['dptr','getw'], all_original_resource_runtime_checks_required=True)\n"
    )
    rows = [
        ("actual complete aggregate identity",
         'SOURCE = "241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6"',
         'SOURCE = "' + SOURCE + '"'),
        ("actual complete linked image identity",
         "IMAGE = 'f5a14acf6c0176af2a61c0bfa818e9d9664994180095facf8edb85c77eb8714b'",
         "IMAGE = '" + IMAGE + "'"),
        ("actual full scalar marker body",
         'ACTUAL_ALIAS = "93027b5597df3bb4399f811a9968700e1abf887cb0338f88f0dd91ed2e736f56"',
         'ACTUAL_ALIAS = "' + ALIAS + '"'),
        ("complete pure predicate truth set includes graph6 but old0/3/44 equivalence remains checked",
         "PREDICATE_OPS = frozenset((44,62,66,69,70,71,72,73,74,75,76,79,80,81,82,83))",
         "PREDICATE_OPS = frozenset((6,44,62,66,69,70,71,72,73,74,75,76,79,80,81,82,83))"),
        ("actual source function census",
         'need(len(actual) == 1247 and len(historical) == 800,"fixed complete function denominators")',
         'need(len(actual) == 1466 and len(historical) == 800,"fixed complete function denominators")'),
        ("complete original valid body and exact actual wrapper before unchanged setup checks",
         '    extra = ("valid","alloc","memory_fill","dtype_backward_admit","dtype_original_partial_admit")\n',
         valid + '    extra = ("alloc","memory_fill","dtype_backward_admit","dtype_original_partial_admit")\n'),
        ("report actual function count with separately labelled conditional validity",
         "canonical_sha256=CANONICAL,functions=1247,scalar_predicate=relation,",
         "canonical_sha256=CANONICAL,functions=1466,scalar_predicate=relation,\n"
         "        conditional_original_validity=valid_relation,"),
        ("the actual physical resource domain must retain inline rank",
         '        need(w[5] in allowed and w[72] in dtypes,"all live descriptors retain original op/dtype domain")\n',
         '        need(w[0] <= 4,"all live original resource descriptors retain inline rank0 through4")\n'
         '        need(w[5] in allowed and w[72] in dtypes,"all live descriptors retain original op/dtype domain")\n'),
        ("record observed physical rank domain",
         "        scalar_predicate_results_unchanged=True,graph66_absent=True,added_activation_graphs_absent=True,",
         "        original_inline_rank_domain=[0,1,2,3,4], all_live_descriptor_ranks_checked=True,\n"
         "        scalar_predicate_results_unchanged=True,graph66_absent=True,added_activation_graphs_absent=True,"),
        ("actual full adapter function count",
         "need(actual == adapter.hia and len(actual) == 1247,'complete actual1173 function inventory')",
         "need(actual == adapter.hia and len(actual) == 1466,'complete actual1466 function inventory')"),
        ("actual command-domain count",
         "need(domain['source_sha256'] == SOURCE and domain['functions'] == 1247",
         "need(domain['source_sha256'] == SOURCE and domain['functions'] == 1466"),
        ("explicit original-domain projections are source proofs only and bind the actual validity wrapper",
         "             and domain['historical_bodies_substituted_for_actual_bodies'] is False\n",
         "             and domain['historical_bodies_substituted_for_actual_bodies'] is True\n"
         "             and domain['source_projection_only'] is True and domain['projected_source_compiled'] is False\n"
         "             and domain['original_domain_scope']['actual_source_sha256'] == SOURCE\n"
         "             and domain['original_domain_scope']['valid']['actual_wrapper_sha256'] == sha(actual['valid'])\n"
         "             and domain['original_domain_scope']['valid']['retained_body_sha256'] == sha(historical['valid'])\n"),
        ("honest complete execution subject label",
         "native_execution_source_is_complete_actual1173=True,historical_specialization_is_source_proof_only=True,",
         "native_execution_source_is_complete_actual1466=True,historical_specialization_is_source_proof_only=True,"),
        ("current subject description",
         "Conditional source proof for the original resource fixtures on activation1173.",
         "Conditional source proof for the original resource fixtures on kernels1466."),
    ]
    current, edits = original, []
    for label, before, after in rows:
        a, b = before.encode(), after.encode()
        need(current.count(a) == 1 and b not in current, "one exact declared marker source anchor: " + label)
        current = current.replace(a, b, 1)
        edits.append(dict(label=label, before=before, after=after, count=1))
    restored = current
    for edit in reversed(edits):
        a, b = edit["before"].encode(), edit["after"].encode()
        need(restored.count(b) == 1, "one exact inverse source anchor")
        restored = restored.replace(b, a, 1)
    need(restored == original, "all fixed predecessor marker bytes recovered")
    compile(current, "derived-kernels1466-marker", "exec", dont_inherit=True, optimize=0)
    old, new = definitions(original), definitions(current)
    need(old.keys() == new.keys(), "complete helper function/class declaration domain")
    changed = [name for name in old if old[name] != new[name]]
    need(changed == ["verify_source", "validate_domain", "MarkerProof"],
         "only declared source/profile proof and stronger physical rank admission change")
    for name in ("specialize", "root_source_relation", "physical_domain"):
        need(old[name] == new[name], "unchanged complete original marker/Owner decoder: " + name)
    proof = dict(schema="heptatorch.rankn1466.resource-marker-derivation.v1",
        original_sha256=sha(original), derived_sha256=sha(current), edits=edits,
        whole_file_inverse_exact=True, changed_definitions=changed,
        unchanged_definitions={name:sha(raw) for name,raw in old.items() if name not in changed},
        original_marker_specialization_and_owner_decoding_unchanged=True,
        original_numeric_expectations_changed=False, original_resource_thresholds_changed=False,
        original_owner_equations_changed=False, native_executed=False,
        numerical_qualification_granted=False)
    return current, proof


def check_source(derived, source, canonical):
    need(sha(source) == SOURCE and sha(canonical) == CANONICAL,
         "entire actual1466 and separately labelled canonical800 source bytes")
    module = types.ModuleType("kernels1466_actual_resource_marker")
    exec(compile(derived, "derived-kernels1466-marker", "exec", dont_inherit=True, optimize=0), module.__dict__)
    actual, historical = module.functions(source), module.functions(canonical)
    proof = module.verify_source(actual, historical)
    need(proof["source_sha256"] == SOURCE and proof["functions"] == 1466
         and proof["conditional_original_validity"]["complete_current_wrapper_verified"] is True
         and proof["scalar_predicate"]["predicate_graph_ops"] == [6,44,62,66,69,70,71,72,73,74,75,76,79,80,81,82,83]
         and proof["scalar_predicate"]["complete_actual_body_round_trip_exact"] is True
         and proof["native_executed"] is False and proof["native_or_resource_PASS_granted"] is False,
         "actual complete marker predicate, support closure, inline-rank validity and original source inverse")
    return proof
