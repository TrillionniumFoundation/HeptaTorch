#!/usr/bin/env python3
"""Append a whole-file-invertible resource admission derivation."""
import ast

PATH = "tests/current_runtime_resources/adapter.py"
BASE_ADAPTER = "__ACTUAL1173_BASE_ADAPTER_REQUIRED__"


def need(ok, message):
    if not ok:
        raise ValueError("resource7 adapter derivation: " + message)


def method(raw, name):
    cls = next(n for n in ast.parse(raw).body if isinstance(n, ast.ClassDef) and n.name == "Adapter")
    node = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == name)
    return b"".join(raw.splitlines(keepends=True)[node.lineno-1:node.end_lineno]).decode()


def derive(raw, marker_sha256, rewrite):
    need(rewrite.sha(raw) == BASE_ADAPTER, "complete actual1173 base adapter from the fixed preparation")
    edits = []

    def replace_method(name, after):
        before = method(raw, name)
        need(after != before, "real declared method derivation")
        edits.append(dict(label="explicit actual preserve-marker source proof in " + name,
                          before=before, after=after, count=1))

    before = method(raw, "__init__")
    after = before + (
        '        marker_path = self.repo / "tools/current_runtime/successor_resource_allocation/marker_proof.py"\n'
        '        self.bind(marker_path, "' + marker_sha256 + '")\n'
        '        marker_module = self.plain(marker_path, "actual1173_resource_marker_proof")\n'
        '        self.resource_marker = marker_module.MarkerProof(self, current_admission)\n'
    )
    replace_method("__init__", after)

    after = r'''    def backward_driver(self):
        path = self.repo / BACKWARD / 'driver.py'
        holder = {}
        def original(directory):
            require(directory.resolve() == (self.repo / R4).resolve(), 'original parent path changed')
            loaded = holder['module'].original_module(directory)
            return self.r4_driver(loaded)
        edits = [('source identity', R4_SOURCE, SOURCE, 1), ('native identity', R4_IMAGE, IMAGE, 1),
            ('bind unchanged parent then derive current admission',
             'mod=original_module(a.resource_source);custody=mod.Custody()',
             'mod=resource7_original(a.resource_source);custody=mod.Custody()', 1),
            ('retain original obligation source identity separately',
             "guard(obligations['source_sha256']==SOURCE,'source-obligations-pin')",
             "guard(obligations['source_sha256']==resource7_original_source,'source-obligations-pin')", 1),
            ('complete actual marker and original-domain conditional source inverse',
             "            guard(sha(functions[name])==pin,'exact-HIA-allocation-function',name=name)\n",
             "            resource7_backward_obligation(functions,name,pin)\n", 1),
            ('observe every actual before-budget graph domain without changing geometry',
             'state,proof=geometry(c,x,y,seed,count)\n',
             'state,proof=resource7_geometry(c,x,y,seed,count)\n', 3)]
        mod = self.derive(path, 'resource7_backward_driver', edits, ('main', 'run_case'),
            dict(resource7_original=original, resource7_original_source=R4_SOURCE,
                 resource7_backward_obligation=self.resource_marker.backward_obligation,
                 resource7_geometry=lambda *args:self.resource_marker.backward_geometry(
                     holder['module'].geometry, *args)))
        holder['module'] = mod
        old = definitions(self.bind(path))
        new = definitions((self.out / 'resource7_backward_driver.py').read_bytes())
        restored = new['run_case'].replace(
            b'state,proof=resource7_geometry(c,x,y,seed,count)\n',
            b'state,proof=geometry(c,x,y,seed,count)\n', 3)
        require(restored == old['run_case'] and new['geometry'] == old['geometry'],
                'all original backward geometry, allocation budgets, state, rollback and recovery predicates remain exact')
        return mod
'''
    replace_method("backward_driver", after)

    before = method(raw, "r3_driver")
    old_call = "resource7_budget_proof(functions,budget,c,state,nodes)"
    new_call = "resource7_budget_proof(functions,budget,c,state,nodes,root,q)"
    need(before.count(old_call) == 2, "only source-hook call and its complete recipe inverse")
    replace_method("r3_driver", before.replace(old_call, new_call, 2))

    before = method(raw, "r3_budget_proof")
    old = (
        "            require(sha(body)==wrapper_pin and sha(parsed[alias])==alias_pin,\n"
        "                    'reviewed wrapper or retained alias changed: '+name)\n"
        "            original = parsed[alias].replace(('fn '+alias+'(').encode(),('fn '+name+'(').encode(),1)\n"
    )
    new = (
        "            outer_relation = self.resource_marker.r3_outer(parsed, name, wrapper_pin)\n"
        "            proof_only_alias, specialization = self.resource_marker.r3_alias(\n"
        "                parsed, alias, alias_pin, case, state, nodes, root, root_tensor)\n"
        "            original = proof_only_alias.replace(('fn '+alias+'(').encode(),('fn '+name+'(').encode(),1)\n"
    )
    need(before.count(old) == 1, "one original R3 alias source-admission block")
    after = before.replace(old, new, 1)
    signature = "def r3_budget_proof(self, parsed, budget, case, state, nodes):"
    need(after.count(signature) == 1, "one original resource source-admission signature")
    after = after.replace(signature, "def r3_budget_proof(self, parsed, budget, case, state, nodes, root, root_tensor):", 1)
    old = "                alias=alias,alias_sha256=alias_pin,exact_function_name_inverse=True)\n"
    new = (
        "                alias=alias,alias_sha256=sha(parsed[alias]),historical_alias_sha256=alias_pin,\n"
        "                exact_function_name_inverse=specialization is None,\n"
        "                conditional_complete_source_inverse=specialization,\n"
        "                historical_body_substituted_for_native_execution=False)\n"
    )
    need(after.count(old) == 1, "one original R3 alias proof record")
    after = after.replace(old, new, 1)
    old_description = (
        "                row.update(relation='original marker executes first; op3-only new marker is unreachable for actual op0/op44 nodes',\n"
        "                    extra_scan_writes_or_allocations_on_actual_path=False)\n"
    )
    new_description = (
        "                row.update(relation='complete previous marker executes first; actual covered nonempty targets remain one through the added merge',\n"
        "                    complete_outer_wrapper_source_relation=outer_relation,\n"
        "                    extra_scan_has_no_allocations_on_actual_path=True,\n"
        "                    extra_scan_success_net_owner_bytes_unchanged=True,\n"
        "                    conditional_on_actual_original_marker_success=True)\n"
    )
    need(after.count(old_description) == 1, "one original marker source-relation description")
    after = after.replace(old_description, new_description, 1)
    replace_method("r3_budget_proof", after)

    before = method(raw, "finish")
    old = "            actual_current_source_inverse=self.actual_current_inverse,\n"
    new = old + "            resource_marker_allocation_source_proof=self.resource_marker.finish(),\n"
    need(before.count(old) == 1, "one complete actual-source proof record")
    replace_method("finish", before.replace(old, new, 1))

    changed = {
        "Adapter", "Adapter.__init__", "Adapter.backward_driver", "Adapter.r3_driver", "Adapter.r3_budget_proof", "Adapter.finish",
    }
    result, proof = rewrite.derive(raw, edits, changed)
    # No added definition, case, expected value, threshold or HIA source edit is permitted.
    need(rewrite.definitions(raw).keys() == rewrite.definitions(result).keys(), "exact definition inventory")
    return result, proof
