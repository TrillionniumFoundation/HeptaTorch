#!/usr/bin/env python3
"""Bind seven frozen resource recipes to the current HIA runtime.

The original packages remain untouched. Only profile admission is derived in
memory; every edit has an exact whole-file inverse. Actual resource recipes,
owner equations, references, allocation thresholds and recovery expectations
remain the original code. A separate parent supervises this worker.
"""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import sys
import traceback
import types

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
SOURCE = '0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6'
IMAGE = 'babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c'
SOURCES = '863e4cc4a101d6280c8cfc69090e1097bcd6e0df7f9c8508a3c74a39d2e0b96a'
FUSION_RESOURCE_SHA = 'cf48e7d5f186965954aa712a5de58514aff32d9d139d977d177a1aedd8288840'
R4_SOURCE = 'c436e21c45355891f8423f174a47e7c40fc8e1d6aef9a112043fac8787255d7a'
R4_IMAGE = '0799496559ffdfb051e34bc7a543db238b81d09c970a5cb4a8235151e0335b74'
R3_SOURCE = '3c2c0a125bcac6d47075bf58fc3f78c0e7b9a0b1370757981b99dcd3793b21c6'
R3_IMAGE = '7841b19051960b6fa13cb98841dbb8e4d6ead97f03e2ad65af415e1a35b03221'
R4 = 'tests/wrapped_scalar_resource_review/portable07b'
BACKWARD = 'tests/backward_private_cache_resource_review'
R3 = 'tests/differentiable_view_preserve_resource_review'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def dump(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n')


def definitions(raw):
    text = raw.decode()
    return {node.name: ast.get_source_segment(text, node).encode()
            for node in ast.parse(text).body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}


def functions(raw):
    rows = list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\(.*?^end\n', raw, re.M | re.S))
    result = {row[1].decode(): row[0] for row in rows}
    require(len(result) == len(rows), 'duplicate HIA function')
    return result


resource7_admission_path = HERE / 'admission.py'
require(sha(resource7_admission_path.read_bytes()) == '49604deeb08ba05e7323437eca95c05231e3d55db42168ce4ff219581073681a', 'exact complete2019 admission producer')
resource7_admission_spec = importlib.util.spec_from_file_location('original_resource7_current2019_admission', resource7_admission_path)
resource7_admission = importlib.util.module_from_spec(resource7_admission_spec)
resource7_admission_spec.loader.exec_module(resource7_admission)


class Adapter:
    def __init__(self, repository, build, evidence, expected_build_sha):
        resource7_admission.initialize(self, repository, build, evidence, expected_build_sha)

    def bind(self, path, pin=None):
        path = Path(path).absolute()
        before = path.lstat()
        require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
                'unique regular input required: ' + str(path))
        raw = path.read_bytes()
        after = path.stat()
        fields = ('st_dev', 'st_ino', 'st_size', 'st_mode', 'st_mtime_ns', 'st_ctime_ns')
        require(all(getattr(before, key) == getattr(after, key) for key in fields),
                'input changed while reading: ' + str(path))
        row = dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(after.st_mode))
        require(pin is None or row['sha256'] == pin, 'input SHA mismatch: ' + str(path))
        require(str(path) not in self.inputs or self.inputs[str(path)] == row,
                'bound input changed: ' + str(path))
        self.inputs[str(path)] = row
        return raw

    def plain(self, path, name):
        raw = self.bind(path)
        mod = types.ModuleType(name)
        mod.__file__ = str(path)
        sys.modules[name] = mod
        exec(compile(raw, str(path), 'exec'), mod.__dict__)
        return mod

    def derive(self, path, name, edits=(), allowed_definitions=(), inject=None, existing=None):
        before = self.bind(path)
        after = before
        rows = []
        for label, old, new, count in edits:
            old = old.encode() if isinstance(old, str) else old
            new = new.encode() if isinstance(new, str) else new
            require(old and new and old != new and after.count(old) == count,
                    'non-exact source edit: ' + label)
            after = after.replace(old, new, count)
            rows.append(dict(label=label, before_hex=old.hex(), after_hex=new.hex(), count=count))
        inverse = after
        for row in reversed(rows):
            old, new = bytes.fromhex(row['before_hex']), bytes.fromhex(row['after_hex'])
            require(inverse.count(new) == row['count'], 'inverse is not unique: ' + row['label'])
            inverse = inverse.replace(new, old, row['count'])
        require(inverse == before, 'whole source inverse differs')
        old_defs, new_defs = definitions(before), definitions(after)
        require(old_defs.keys() == new_defs.keys(), 'definitions were added or removed')
        changed = [key for key in old_defs if old_defs[key] != new_defs[key]]
        require(set(changed) == set(allowed_definitions), 'unexpected changed definitions: ' + repr(changed))
        # All owner predicates are retained apart from literal identity checks.
        output = self.out / (name + '.py')
        output.write_bytes(after)
        proof = dict(original_path=str(path), original_sha256=sha(before), derived_path=output.name,
                     derived_sha256=sha(after), edits=rows, whole_byte_inverse_exact=True,
                     changed_definitions=changed,
                     unchanged_definitions={key:sha(value) for key,value in old_defs.items() if key not in changed})
        self.edits.append(proof)
        mod = existing or types.ModuleType(name)
        mod.__file__ = str(path)
        sys.modules[name] = mod
        if inject:
            mod.__dict__.update(inject)
        exec(compile(after, str(output), 'exec'), mod.__dict__)
        return mod

    def package_checks(self, group):
        checks = []
        if group in ('r4', 'backward'):
            root = self.repo / 'tests/wrapped_scalar_resource_review'
            validator = self.plain(root / 'validate_package.py', 'resource7_r4_validator')
            checks.append(validator.verify_package())
        if group == 'backward':
            validator = self.plain(self.repo / BACKWARD / 'validate_package.py', 'resource7_backward_validator')
            checks.append(validator.verify_package(self.repo))
        if group == 'r3':
            root = self.repo / R3
            manifest = json.loads(self.bind(root / 'source-manifest.json'))
            package = json.loads(self.bind(root / 'package-manifest.json'))
            require({str(path.relative_to(root)) for path in root.rglob('*') if path.is_file()}
                    == set(package['files']) | {'package-manifest.json'}, 'R3 member set changed')
            require(set(package['files']) == set(manifest['files']) | {'source-manifest.json'}
                    and package['source02_manifest_sha256']==sha((root/'source-manifest.json').read_bytes()),
                    'R3 outer package and inner source manifest disagree')
            for relative, row in manifest['files'].items():
                raw = self.bind(root / relative, row['sha256'])
                require(len(raw) == row['bytes'] and (root / relative).stat().st_mode & 511 == row['mode'],
                        'R3 member mode or size changed')
            checks.append(dict(status='PASS_SOURCE_CUSTODY_ONLY', original_payloads=len(manifest['files']),
                               native_executed=False, all_members_bound=True))
        dump(self.out / 'original-package-checks.json', checks)

    def owners(self, group):
        root = self.repo / (R3 if group == 'r3' else R4)
        old_source, old_image = (R3_SOURCE, R3_IMAGE) if group == 'r3' else (R4_SOURCE, R4_IMAGE)
        state_tag, backing_tag = ('HTVAD003', 'HTOVAD03') if group == 'r3' else ('HTVSHP02', 'HTOVSHP2')
        old_profile = 'differentiable-view-r3-627' if group == 'r3' else 'wrapped-scalar07b-658'
        raw = self.bind(root / 'owner_view05.py')
        edits = [(label, old, new, raw.count(old.encode())) for label, old, new in (
            ('source identity', old_source, SOURCE), ('native identity', old_image, IMAGE),
            ('profile name', old_profile, 'current2019-resource7-' + group),
            ('state tag', state_tag, 'HTSINT02'), ('backing tag', backing_tag, 'HTOSIN02'))]
        self.derive(root / 'owner_view05.py', 'owner_view05', edits,
                    ('pin_profile', 'decode_owner'))
        self.derive(root / 'owner_state.py', 'owner_state', (
            ('state tag', state_tag, 'HTSINT02', 1), ('backing tag', backing_tag, 'HTOSIN02', 1)), ('State',))
        self.plain(root / 'support.py', 'support')
        self.plain(root / 'case_transport.py', 'case_transport')
        resource7_admission.install_owner_domain(self)

    def admit(self, args, custody):
        return resource7_admission.admit(self, args, custody)

    def r4_obligation(self, parsed, name, old_pin):
        return resource7_admission.obligation(self, parsed, name, old_pin)

    def r4_driver(self, existing=None):
        path = self.repo / R4 / 'test_wrapped_scalar_resources.py'
        raw = self.bind(path).decode()
        begin = raw.index("    raw = custody.bind(a.native_build / 'runtime.hepta', SOURCE)\n")
        end = raw.index("    evidence = json.loads(custody.bind(HERE / 'source-obligations.json'))\n", begin)
        edits = [('source identity', R4_SOURCE, SOURCE, 1), ('native identity', R4_IMAGE, IMAGE, 1),
            ('actual current cold-build admission', raw[begin:end],
             '    functions, build, binary = resource7_admit(a, custody)\n', 1),
            ('actual HIA obligations plus unchanged dispatcher delegation',
             '        assert sha(functions[name]) == pin, name\n',
             '        resource7_r4_obligation(functions, name, pin)\n', 1)]
        return self.derive(path, 'resource7_r4_driver', edits, ('load_inputs',),
            dict(resource7_admit=self.admit, resource7_r4_obligation=self.r4_obligation), existing)

    def backward_driver(self):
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
             "guard(obligations['source_sha256']==resource7_original_source,'source-obligations-pin')", 1)]
        edits.append(('explicit current allocation body inverse',
             "            guard(sha(functions[name])==pin,'exact-HIA-allocation-function',name=name)\n",
             "            resource7_r4_obligation(functions,name,pin)\n", 1))
        mod = self.derive(path, 'resource7_backward_driver', edits, ('main',),
                          dict(resource7_original=original, resource7_original_source=R4_SOURCE,
                               resource7_r4_obligation=self.r4_obligation))
        holder['module'] = mod
        return mod

    def r3_driver(self):
        path = self.repo / R3 / 'test_preserve_resources.py'
        raw = self.bind(path).decode()
        begin = raw.index("    native=a.native_build.resolve();image=native/'tensor-differentiable-view-session'\n")
        end = raw.index('    assert len(functions)==627\n', begin) + len('    assert len(functions)==627\n')
        edits = [('source identity', R3_SOURCE, SOURCE, 1), ('native identity', R3_IMAGE, IMAGE, 1),
            ('retain original historical profile identity separately',
             "assert profile['source_sha256']==SOURCE and profile['native_sha256']==IMAGE",
             "assert profile['source_sha256']==resource7_original_source and profile['native_sha256']==resource7_original_image", 1),
            ('actual current cold-build admission', raw[begin:end],
             '    functions,info,image=resource7_admit(a,custody)\n', 1),
            ('explicit actual allocation-path proof for two preserved aliases',
             "    for name,pin in budget['source_sha256'].items():assert sha(functions[name])==pin\n",
             '    resource7_budget_proof(functions,budget,c,state,nodes)\n', 1)]
        mod = self.derive(path, 'resource7_r3_driver', edits,
            ('load_inputs','preserve_capacity_oom_recovery'), dict(resource7_admit=self.admit,
                resource7_original_source=R3_SOURCE, resource7_original_image=R3_IMAGE,
                resource7_budget_proof=self.r3_budget_proof))
        # The sole recipe edit above changes only HIA source admission. Reverse it
        # independently and require the complete original recipe bytes, including
        # every numeric bound, comparison, rollback and recovery assertion.
        old = definitions(self.bind(path))['preserve_capacity_oom_recovery']
        derived = (self.out / 'resource7_r3_driver.py').read_bytes()
        new = definitions(derived)['preserve_capacity_oom_recovery']
        restored = new.replace(b'    resource7_budget_proof(functions,budget,c,state,nodes)\n',
            b"    for name,pin in budget['source_sha256'].items():assert sha(functions[name])==pin\n",1)
        require(restored == old, 'R3 resource recipe changed beyond source-binding admission')
        return mod

    def r3_budget_proof(self, parsed, budget, case, state, nodes):
        return resource7_admission.r3_budget(self, parsed, budget, case, state, nodes)

    def finish(self):
        for path, row in list(self.inputs.items()):
            self.bind(Path(path), row['sha256'])
        dump(self.out / 'source-bindings.json', dict(
            schema='heptatorch.resource7.current-2019-adaptation.v1',
            source_sha256=SOURCE, native_sha256=IMAGE, actual_build_sha256=self.expected_build_sha,
            state_format='HTSINT02', backing_format='HTOSIN02', functions=2019, units=37,
            edits=self.edits, hia_obligations=self.obligations, inputs=self.inputs,
            fusion_source_path_proof=self.fusion_source_path_proof,
            complete_current_build_records=self.current.records,
            owner_route_observations=self.owner_domain_observations,
            original_full_owner_called_before_each_route_check=True,
            all_original_inputs_unchanged=True, whole_file_inverse_exact=True,
            original_pass_transferred=False, numeric_expectations_modified=False,
            resource_thresholds_modified=False, owner_equations_modified=False))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--repository', type=Path, required=True)
    ap.add_argument('--build-directory', type=Path, required=True)
    ap.add_argument('--expected-current-build-sha256', required=True)
    ap.add_argument('--evidence', type=Path, required=True)
    ap.add_argument('--suite', choices=('r4','backward','r3'), required=True)
    a, rest = ap.parse_known_args()
    require(not sys.flags.optimize, 'assertions must be enabled')
    adapter = None
    code = 1
    try:
        adapter = Adapter(a.repository, a.build_directory, a.evidence, a.expected_current_build_sha256)
        adapter.package_checks(a.suite)
        adapter.owners(a.suite)
        if a.suite == 'r4':
            driver = adapter.r4_driver()
        elif a.suite == 'backward':
            driver = adapter.backward_driver()
        else:
            driver = adapter.r3_driver()
        sys.argv = [str(driver.__file__)] + rest
        code = driver.main()
    except BaseException as error:
        a.evidence.mkdir(parents=True, exist_ok=True)
        dump(a.evidence / 'adapter-error.json', dict(error=repr(error), traceback=traceback.format_exc()))
        traceback.print_exc()
        code = 1
    finally:
        if adapter is not None:
            try:
                adapter.finish()
            except BaseException as error:
                dump(a.evidence / 'finish-error.json', dict(error=repr(error), traceback=traceback.format_exc()))
                traceback.print_exc()
                code = 1
    return code


if __name__ == '__main__':
    raise SystemExit(main())
