#!/usr/bin/env python3
"""Declare reversible F64-48 wrapper and physical-reader successor source edits."""
PINS = {
    "tests/current_runtime_f64_fixtures.py":"c0f3118720803c911d69c9ea8a96950fec58df49075408c38634c72663630031",
    "tests/current_runtime_f64_readback.py":"370fdc2ea17824aee7c9d941bccd3ea0b8804142cd20c4c4521258e29b9fab9e",
}


def need(value, message):
    if not value:
        raise ValueError("F64 successor source derivation: " + message)


def derive(relative, raw, rewrite):
    need(relative in PINS and rewrite.sha(raw) == PINS[relative],
         "complete actual1173 original observer input")
    edits = []
    def add(label, before, after):
        need(before != after and raw.count(before.encode()) == 1,
             "one predeclared complete source anchor: " + label)
        edits.append(dict(label=label, before=before, after=after, count=1))
    if relative.endswith("current_runtime_f64_fixtures.py"):
        before = (
            "        adapter = view_adapter_type(adapter, repository, directory, public_f64_view)\n"
            "        with bridge.original_modules() as (originals, old_run, startup):\n"
        )
        after = (
            "        adapter = view_adapter_type(adapter, repository, directory, public_f64_view)\n"
            "        sqrt_path = Path(repository).resolve() / 'tools/current_runtime/original35_activation1173_dtype_bound_controls_only/f64_sqrt_successor.py'\n"
            "        sqrt = load_module(sqrt_path.read_bytes(), sqrt_path, 'current_original87_sqrt_successor')\n"
            "        adapter = sqrt.adapter_type(adapter, repository, directory)\n"
            "        with bridge.original_modules() as (originals, old_run, startup):\n"
        )
        add("compose exact original87 sqrt with all prior handlers", before, after)
        changed = {"current_reader"}
    else:
        before = "    bindings = {name: method_binding(function, bound) for name, function in methods.items()}\n"
        after = (
            "    sqrt_successor = adapter.f64_sqrt_successor\n"
            "    methods.update({'sqrt.observe': sqrt_successor.observe,\n"
            "                    'sqrt.prepare_entry': sqrt_successor.prepare_entry})\n"
            + before
        )
        add("bind exact physical source methods for the explicit sqrt successor", before, after)
        before = (
            "                        and details['actual_refusals'] == 61 and details['actual_successful_views'] == 2\n"
            "                        and details['actual_successful_negations'] == 1\n"
        )
        after = (
            "                        and details['actual_refusals'] == 60 and details['actual_successful_views'] == 2\n"
            "                        and details['actual_successful_sqrts'] == 1\n"
            "                        and details['actual_successful_negations'] == 1\n"
        )
        add("exactly one previously refused sqrt now has actual numerical and owner evidence", before, after)
        add("state the new original87 finite census explicitly",
            "'all original87 requests,61 retained refusals,two checked views,one checked negation and23 checked arithmetic results'",
            "'all original87 requests,60 retained refusals,two checked views,one checked sqrt,one checked negation and23 checked arithmetic results'")
        before = (
            "        unchanged_other_refusal_expectations=59, retained_refusals=61,\n"
            "        actual_numeric_successors=24, actual_view_successors=2, public_f64_view_successor=view_proof,\n"
        )
        after = (
            "        unchanged_other_refusal_expectations=58, retained_refusals=60,\n"
            "        actual_numeric_successors=25, actual_view_successors=2, public_f64_view_successor=view_proof,\n"
            "        actual_sqrt_successors=1, explicit_f64_sqrt_successor=adapter.f64_sqrt_successor.proof,\n"
        )
        add("record sqrt success separately from unchanged historical failure scope", before, after)
        changed = {"prepare_originals", "qualify_f64_48"}
    derived, proof = rewrite.derive(raw, edits, changed)
    need(rewrite.definitions(derived).keys() == rewrite.definitions(raw).keys(),
         "all original declarations and order retained")
    return derived, proof
