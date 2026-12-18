"""Append full Owner domain capture/readback without changing original7 cases."""
import ast
import hashlib

ADAPTER = "tests/current_runtime_resources/adapter.py"
QUALIFIER = "tests/current_runtime_resources/qualify.py"
COORDINATOR = "tests/qualify_current_runtime.py"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("actual original7 Owner source derivation: " + message)


def edits(raw, changes, rewrite):
    current = raw
    rows = []
    for label, before, after in changes:
        need(current.count(before.encode()) == 1 and after.encode() not in current,
             "one whole source anchor: " + label)
        current = current.replace(before.encode(), after.encode(), 1)
        rows.append(dict(label=label, before=before, after=after, count=1))
    old, new = rewrite.definitions(raw), rewrite.definitions(current)
    need(old.keys() == new.keys(), "the complete original definition inventory")
    changed = sorted(name for name in old if old[name] != new[name])
    emitted, proof = rewrite.derive(raw, rows, changed)
    need(emitted == current and proof["whole_file_inverse_exact"], "whole source inverse with all original predicates")
    return current, proof


def adapter(raw, rewrite):
    return edits(raw, [
        ("explicit new complete-observation recorder state", "        self.current = None\n",
         "        self.current = None\n        self.owner_domain_capture = None\n"),
        ("complete original decode and verification before every added source-domain observation",
         "        self.derive(root / 'owner_view05.py', 'owner_view05', edits,\n"
         "                    ('pin_profile', 'decode_owner'))\n",
         "        owner = self.derive(root / 'owner_view05.py', 'owner_view05', edits,\n"
         "                    ('pin_profile', 'decode_owner'))\n"
         "        domain_path = self.repo / 'tools/current_runtime/original35_a38_dispatch_r151_v1/resource_owner_binding.py'\n"
         "        domain = self.plain(domain_path, 'actual_resource_complete_owner_capture')\n"
         "        self.owner_domain_capture = domain.install(owner, self.repo, self.out, group,\n"
         "                                                   self.edits[-1], self.bind)\n"),
        ("every raw Owner independently read after original recipe execution",
         "    def finish(self):\n        for path, row in list(self.inputs.items()):\n",
         "    def finish(self):\n"
         "        owner_domain_readback = (self.owner_domain_capture.finish()\n"
         "                                 if self.owner_domain_capture is not None else None)\n"
         "        for path, row in list(self.inputs.items()):\n"),
        ("new complete domain evidence stays distinct from the unchanged original resource proof",
         "            actual_current_source_inverse=self.actual_current_inverse,\n",
         "            actual_current_source_inverse=self.actual_current_inverse,\n"
         "            actual_owner_domain_readback=owner_domain_readback,\n"),
    ], rewrite)


def qualifier(raw, rewrite):
    before = '                    transports=[]\n'
    after = '''                    domain_path = repo/'tools/current_runtime/original35_a38_dispatch_r151_v1/resource_owner_binding.py'
                    bind(domain_path)
                    owner_domain = module(domain_path,'actual_resource7_independent_owner_domain')
                    owner_readback = owner_domain.readback(directory/'adaptation/actual-owner-domains',bind)
                    require(owner_readback['status']=='PASS_ALL_ORIGINAL_OWNER_AND_ADDITIONAL_DOMAIN_CHECKS'
                        and owner_readback['observations']>0
                        and owner_readback==proof['actual_owner_domain_readback'],
                        'every actual raw Owner and complete original verifier independently reread')
                    row['actual_owner_domain_readback']=owner_readback
                    transports=[]
'''
    return edits(raw, [("independent full Owner join after the complete original seven-case execution", before, after)], rewrite)


def coordinator(raw, rewrite):
    text = raw.decode()
    nodes = [node for node in ast.parse(raw).body if isinstance(node, ast.FunctionDef)
             and node.name == "qualify_resource7"]
    need(len(nodes) == 1, "one complete original resource7 final reader")
    old = ast.get_source_segment(text, nodes[0])
    before = "        transports = row['native_transports']\n"
    after = '''        domain_path = ROOT / 'tools/current_runtime/original35_a38_dispatch_r151_v1/resource_owner_binding.py'
        inputs.bind(domain_path)
        owner_spec = importlib.util.spec_from_file_location('final_original7_complete_owner_domain', domain_path)
        owner_domain = importlib.util.module_from_spec(owner_spec)
        owner_spec.loader.exec_module(owner_domain)
        owner_readback = owner_domain.readback(folder / 'adaptation/actual-owner-domains', inputs.bind)
        require(owner_readback['status'] == 'PASS_ALL_ORIGINAL_OWNER_AND_ADDITIONAL_DOMAIN_CHECKS'
                and owner_readback['observations'] > 0
                and owner_readback == row['actual_owner_domain_readback']
                and owner_readback == proof['actual_owner_domain_readback'],
                'final original35 reader recomputes every raw Owner and original assertion plus explicit actual domain')
        transports = row['native_transports']
'''
    need(old.count(before) == 1, "one original final resource transport join")
    new = old.replace(before, after, 1)
    return edits(raw, [("full Owner domain is an additional mandatory final original35 readback", old, new)], rewrite)


def apply(derived, records, rewrite):
    proofs = {}
    for relative, function in ((ADAPTER, adapter), (QUALIFIER, qualifier), (COORDINATOR, coordinator)):
        before = derived[relative]
        need(records["files"][relative]["derived_sha256"] == sha(before), "whole preceding source stage")
        after, proof = function(before, rewrite)
        records["files"][relative]["stages"].append(proof)
        records["files"][relative]["derived_sha256"] = sha(after)
        derived[relative] = after
        proofs[relative] = proof
    return dict(schema="heptatorch.actual2831.original7-complete-owner-domain-source.v1",
        source_derivations=proofs, original_cases=7, original_suites=3,
        original_request_bytes_and_numeric_refusal_resource_assertions_modified=False,
        complete_owner_raw_capture_added=True, original_decoder_and_original_verifier_bodies_unchanged=True,
        actual_Owner_observations_executed=False, native_execution_performed=False,
        numerical_qualification_transferred=False)
