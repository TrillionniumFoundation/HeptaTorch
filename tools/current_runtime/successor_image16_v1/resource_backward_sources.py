"""Whole-file inverses for the original backward allocation source/Owner join."""
import ast
import hashlib

ADAPTER = 'tests/current_runtime_resources/adapter.py'
QUALIFIER = 'tests/current_runtime_resources/qualify.py'
COORDINATOR = 'tests/qualify_current_runtime.py'
CASE = 'backward_private_preserve_allocation_oom_recovery'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError('original backward complete source entries: ' + message)


def definition(raw, name):
    text = raw.decode()
    rows = [node for node in ast.walk(ast.parse(text)) if isinstance(node, ast.FunctionDef) and node.name == name]
    need(len(rows) == 1, 'one entire original definition: ' + name)
    return ast.get_source_segment(text, rows[0])


def edits(raw, changes, rewrite):
    current, rows = raw, []
    for label, before, after in changes:
        need(before and current.count(before.encode()) == 1 and after.encode() not in current,
             'one whole exact source anchor: ' + label)
        current = current.replace(before.encode(), after.encode(), 1)
        rows.append(dict(label=label, before=before, after=after, count=1))
    old, new = rewrite.definitions(raw), rewrite.definitions(current)
    need(old.keys() == new.keys(), 'every whole original definition retained')
    changed = sorted(name for name in old if old[name] != new[name])
    result, proof = rewrite.derive(raw, rows, changed)
    need(result == current and proof['whole_file_inverse_exact'], 'complete original source recovered byte for byte')
    return result, proof


def adapter(raw, rewrite):
    original = definition(raw, 'backward_driver')
    current = original.replace("        holder = {}\n",
        "        holder = {}\n"
        "        helper = self.plain(self.repo / 'tools/current_runtime/successor_image16_v1/resource_backward_integration.py',\n"
        "                            'complete_original_backward_geometry_integration')\n"
        "        integration = helper.Integration(self)\n"
        "        self.backward_source_integration = integration\n", 1)
    current = current.replace("        mod = self.derive(path, 'resource7_backward_driver', edits, ('main',),\n",
        "        edits.append(('all24 actual source obligations retain full original bodies and explicit graph preconditions',\n"
        "            \"            guard(sha(functions[name])==pin,'exact-HIA-allocation-function',name=name)\\n\",\n"
        "            '            resource7_backward_obligation(functions,name,pin)\\n', 1))\n"
        "        mod = self.derive(path, 'resource7_backward_driver', edits, ('main',),\n", 1)
    current = current.replace('dict(resource7_original=original, resource7_original_source=R4_SOURCE))',
        'dict(resource7_original=original, resource7_original_source=R4_SOURCE,\n'
        '                               resource7_backward_obligation=integration.obligation))', 1)
    current = current.replace("        holder['module'] = mod\n",
        "        mod.geometry = integration.wrap_geometry(mod.geometry)\n        holder['module'] = mod\n", 1)
    need(current != original and current.count('wrap_geometry(mod.geometry)') == 1,
         'only the original returned geometry is wrapped, with every original recipe byte unchanged')
    return edits(raw, [
        ('explicit backward-only source recorder state', '        self.current = None\n',
         '        self.current = None\n        self.backward_source_integration = None\n'),
        ('complete original24 obligations and every raw original geometry return', original, current),
        ('complete backward evidence independently read after original child EOF',
         '    def finish(self):\n',
         '    def finish(self):\n'
         '        backward_readback = (self.backward_source_integration.finish()\n'
         '                             if self.backward_source_integration is not None else None)\n'),
        ('full backward source and observation record remains separate from original numeric assertions',
         '            actual_process_identities=process_identity_readback,\n',
         '            actual_process_identities=process_identity_readback,\n'
         '            actual_backward_source_readbacks=backward_readback,\n'),
    ], rewrite)


def qualifier(raw, rewrite):
    return edits(raw, [
        ('explicit original backward-only observation population', '                    allocation_readbacks={}\n',
         "                    allocation_readbacks={}\n                    backward_readback=None\n"
         "                    require((proof['actual_backward_source_readbacks'] is not None)==(suite=='backward'),\n"
         "                            'only the original backward recipe consumes this source graph domain')\n"),
        ('parent replays all complete original backward geometry observations',
         "                        transport_dir=directory/'actual'/case['name']/'transport'\n",
         "                        require(('actual_backward_geometry' in case)==\n"
         "                                (case['name']=='backward_private_preserve_allocation_oom_recovery'),\n"
         "                                'no other original recipe inherits backward graph premises')\n"
         "                        if case['name']=='backward_private_preserve_allocation_oom_recovery':\n"
         "                            backward_path=repo/'tools/current_runtime/successor_image16_v1/resource_backward_integration.py'\n"
         "                            bind(backward_path)\n"
         "                            backward_reader=module(backward_path,'parent_complete_original_backward_source_join')\n"
         "                            backward_readback=backward_reader.readback_case(repo,directory/'actual'/case['name'],case,\n"
         "                                proof['actual_backward_source_readbacks']['complete_source_record'],bind)\n"
         "                            require(backward_reader.same(backward_readback,proof['actual_backward_source_readbacks']),\n"
         "                                    'all original backward source and complete geometry readback fields independently reproduce')\n"
         "                        transport_dir=directory/'actual'/case['name']/'transport'\n"),
        ('retain the entire independently replayed backward source record',
         'native_transports=transports,actual_allocation_source_readbacks=allocation_readbacks)',
         'native_transports=transports,actual_allocation_source_readbacks=allocation_readbacks,\n'
         '                        actual_backward_source_readbacks=backward_readback)'),
    ], rewrite)


def coordinator(raw, rewrite):
    original = definition(raw, 'qualify_resource7')
    anchor = "        transports = row['native_transports']\n"
    first = "        require((row['actual_backward_source_readbacks'] is not None)==(name=='backward')\n" \
            "                and (proof['actual_backward_source_readbacks'] is not None)==(name=='backward'),\n" \
            "                'the final reader keeps the complete original backward domain separate')\n" + anchor
    point = "            child = folder / 'actual' / case['name'] / 'transport'\n"
    added = '''            require(('actual_backward_geometry' in case)==
                    (case['name']=='backward_private_preserve_allocation_oom_recovery'),
                    'only the original backward recipe carries the complete geometry-source join')
            if case['name']=='backward_private_preserve_allocation_oom_recovery':
                backward_path=ROOT / 'tools/current_runtime/successor_image16_v1/resource_backward_integration.py'
                inputs.bind(backward_path)
                backward_spec=importlib.util.spec_from_file_location('final_original_backward_complete_source_join',backward_path)
                backward_reader=importlib.util.module_from_spec(backward_spec)
                backward_spec.loader.exec_module(backward_reader)
                backward_readback=backward_reader.readback_case(ROOT,folder / 'actual' / case['name'],case,
                    proof['actual_backward_source_readbacks']['complete_source_record'],inputs.bind)
                require(backward_reader.same(backward_readback,proof['actual_backward_source_readbacks'])
                        and backward_reader.same(backward_readback,row['actual_backward_source_readbacks']),
                        'final original35 independently recomputes every original backward geometry-source field')
''' + point
    need(original.count(anchor) == original.count(point) == 1, 'one original source/transport join in the final reader')
    current = original.replace(anchor, first, 1).replace(point, added, 1)
    return edits(raw, [('complete final original35 backward source/Owner readback', original, current)], rewrite)


def apply(derived, records, rewrite):
    proofs = {}
    for relative, function in ((ADAPTER, adapter),(QUALIFIER, qualifier),(COORDINATOR, coordinator)):
        original=derived[relative]
        need(records['files'][relative]['derived_sha256'] == sha(original), 'complete immediately preceding source stage')
        actual, proof=function(original, rewrite)
        records['files'][relative]['stages'].append(proof)
        records['files'][relative]['derived_sha256']=sha(actual)
        derived[relative]=actual
        proofs[relative]=proof
    return dict(schema='heptatorch.actual2831.original-backward-source-geometry-entries.v1',
        stages=proofs,original_recipes=7,original_backward_cases=1,original_allocation_functions=24,
        complete_original_geometry_and_run_case_bodies_unchanged=True,
        every_original_obligation_and_observed_geometry_mandatory=True,
        original_numeric_Owner_resource_rollback_recovery_predicates_modified=False,
        actual_original7_executed=False,family_trace_pending=True,full_original35_qualified=False)
