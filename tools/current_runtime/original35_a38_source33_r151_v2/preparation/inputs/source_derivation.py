"""Add mandatory per-frame source-domain evidence to all original resource cases."""
import ast
import hashlib

ADAPTER = 'tests/current_runtime_resources/adapter.py'
QUALIFIER = 'tests/current_runtime_resources/qualify.py'
COORDINATOR = 'tests/qualify_current_runtime.py'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError('original resource frame source derivation: ' + message)


def edits(raw, changes, rewrite):
    current, rows = raw, []
    for label, before, after in changes:
        need(current.count(before.encode()) == 1 and after.encode() not in current,
             'one complete source anchor: ' + label)
        current = current.replace(before.encode(), after.encode(), 1)
        rows.append(dict(label=label, before=before, after=after, count=1))
    old, new = rewrite.definitions(raw), rewrite.definitions(current)
    need(old.keys() == new.keys(), 'entire original definition inventory')
    changed = sorted(name for name in old if old[name] != new[name])
    emitted, proof = rewrite.derive(raw, rows, changed)
    need(emitted == current and proof['whole_file_inverse_exact'], 'complete preceding source restored')
    return current, proof


def adapter(raw, rewrite):
    return edits(raw, [
        ('independent complete frame recorder',
         '        self.owner_domain_capture = None\n',
         '        self.owner_domain_capture = None\n        self.frame_domain_capture = None\n'),
        ('bind full initialization and frame-interior source proof before any child launch',
         '        self.owner_domain_capture = domain.install(owner, self.repo, self.out, group,\n'
         '                                                   self.edits[-1], self.bind)\n',
         '        self.owner_domain_capture = domain.install(owner, self.repo, self.out, group,\n'
         '                                                   self.edits[-1], self.bind)\n'
         "        frame_path = self.repo / 'tools/current_runtime/resource_frame_domain_r151_v1/frame_binding.py'\n"
         "        frame_domain = self.plain(frame_path, 'actual_original_resource_frame_capture')\n"
         '        self.frame_domain_capture = frame_domain.Capture(self.repo, self.build, self.out, group,\n'
         "            self.edits[-1], self.fusion_source_path_proof['actual_original_command_route'], self.bind)\n"),
        ('replace unconditional source claim with explicit conditional proof and mandatory runtime guard',
         "                    and route['all_declared_guards_and_delegations_verified'] is True\n",
         "                    and route['all_declared_guards_and_delegations_verified'] is False\n"
         "                    and route['conditional_source_verified'] is True\n"
         "                    and route['family_trace_required'] is True\n"
         '                    and self.frame_domain_capture is not None\n'
         '                    and self.frame_domain_capture.admit(route) is True\n'),
        ('wrap original r4 and inherited backward input loader after its complete source derivation',
         "        return self.derive(path, 'resource7_r4_driver', edits, ('load_inputs',),\n"
         '            dict(resource7_admit=self.admit, resource7_r4_obligation=self.r4_obligation), existing)\n',
         "        mod = self.derive(path, 'resource7_r4_driver', edits, ('load_inputs',),\n"
         '            dict(resource7_admit=self.admit, resource7_r4_obligation=self.r4_obligation), existing)\n'
         '        return self.frame_domain_capture.install_driver(mod)\n'),
        ('wrap original r3 loader after the complete original recipe inverse check',
         "        require(restored == old, 'R3 resource recipe changed beyond source-binding admission')\n        return mod\n",
         "        require(restored == old, 'R3 resource recipe changed beyond source-binding admission')\n"
         '        return self.frame_domain_capture.install_driver(mod)\n'),
        ('independently reread every observed frame and whole Owner after original finish',
         '        owner_domain_readback = (self.owner_domain_capture.finish()\n'
         '                                 if self.owner_domain_capture is not None else None)\n',
         '        owner_domain_readback = (self.owner_domain_capture.finish()\n'
         '                                 if self.owner_domain_capture is not None else None)\n'
         '        frame_domain_readback = (self.frame_domain_capture.finish()\n'
         '                                 if self.frame_domain_capture is not None else None)\n'),
        ('keep complete frame proof distinct from original numeric and resource results',
         '            actual_owner_domain_readback=owner_domain_readback,\n',
         '            actual_owner_domain_readback=owner_domain_readback,\n'
         '            actual_frame_domain_readback=frame_domain_readback,\n'),
    ], rewrite)


def qualifier(raw, rewrite):
    before = "                    row['actual_owner_domain_readback']=owner_readback\n"
    after = before + '''                    frame_path = repo/'tools/current_runtime/resource_frame_domain_r151_v1/frame_binding.py'
                    bind(frame_path)
                    frame_domain = module(frame_path,'actual_resource7_independent_frame_domain')
                    frame_readback = frame_domain.readback(directory/'adaptation/actual-frame-domains',bind)
                    require(frame_readback['status']=='PASS_ALL_ORIGINAL_RESOURCE_FRAME_DOMAINS'
                        and frame_readback['sessions']==len(CASES[suite])
                        and frame_readback['frames']==actual['frames_before_EOF']
                        and list(frame_readback['cases'])==CASES[suite]
                        and frame_readback==proof['actual_frame_domain_readback'],
                        'every original request and response plus complete pre/post Owner has independent frame-domain proof')
                    row['actual_frame_domain_readback']=frame_readback
'''
    return edits(raw, [('mandatory complete frame join after every unchanged original case', before, after)], rewrite)


def coordinator(raw, rewrite):
    nodes = [node for node in ast.parse(raw).body if isinstance(node, ast.FunctionDef)
             and node.name == 'qualify_resource7']
    need(len(nodes) == 1, 'one whole final original7 reader')
    old = ast.get_source_segment(raw.decode(), nodes[0])
    before = "        transports = row['native_transports']\n"
    after = '''        frame_path = ROOT / 'tools/current_runtime/resource_frame_domain_r151_v1/frame_binding.py'
        inputs.bind(frame_path)
        frame_spec = importlib.util.spec_from_file_location('final_original7_complete_frame_domain', frame_path)
        frame_domain = importlib.util.module_from_spec(frame_spec)
        frame_spec.loader.exec_module(frame_domain)
        frame_readback = frame_domain.readback(folder / 'adaptation/actual-frame-domains', inputs.bind)
        require(frame_readback['status'] == 'PASS_ALL_ORIGINAL_RESOURCE_FRAME_DOMAINS'
                and frame_readback['sessions'] == len(expected[name])
                and frame_readback['frames'] == actual['frames_before_EOF']
                and list(frame_readback['cases']) == expected[name]
                and frame_readback == row['actual_frame_domain_readback']
                and frame_readback == proof['actual_frame_domain_readback'],
                'final original35 reader recomputes all complete frames and the conditional source-domain evidence')
        transports = row['native_transports']
'''
    need(old.count(before) == 1, 'one original final transport join')
    new = old.replace(before, after, 1)
    return edits(raw, [('complete frame domain is an additional mandatory final readback', old, new)], rewrite)


def apply(derived, records, rewrite):
    proofs = {}
    for relative, function in ((ADAPTER, adapter), (QUALIFIER, qualifier), (COORDINATOR, coordinator)):
        before = derived[relative]
        need(records['files'][relative]['derived_sha256'] == sha(before), 'complete preceding consumer source')
        after, proof = function(before, rewrite)
        records['files'][relative]['stages'].append(proof)
        records['files'][relative]['derived_sha256'] = sha(after)
        derived[relative] = after
        proofs[relative] = proof
    return dict(schema='heptatorch.original7-complete-frame-domain-source.r151.v1',
        source_derivations=proofs, original_cases=7, original_suites=3,
        original_request_response_numeric_refusal_resource_owner_assertions_modified=False,
        unconditional_source_claim_replaced_by_explicit_conditional_plus_runtime_obligation=True,
        conditional_false_source_field_preserved=True,
        complete_initialization_and_frame_interior_source_proof_required_before_native=True,
        complete_frame_trace_and_independent_final_readback_required=True,
        actual_frame_observations_executed=False, native_execution_performed=False,
        numerical_qualification_transferred=False)
