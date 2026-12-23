#!/usr/bin/env python3
"""Read-only source admission sweep; executes no native or Torch computation."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


class Inputs:
    def __init__(self):
        self.items = {}

    def bind(self, path, expected=None):
        path = Path(path).absolute()
        need(path.resolve(strict=True) == path and path.is_file() and not path.is_symlink(),
             'regular exact source input: ' + str(path))
        raw = path.read_bytes()
        row = dict(path=str(path), bytes=len(raw), sha256=sha(raw),
                   mode=stat.S_IMODE(path.stat().st_mode))
        need(expected is None or row['sha256'] == expected, 'exact source SHA: ' + str(path))
        need(str(path) not in self.items or self.items[str(path)] == row,
             'source unchanged across all reads: ' + str(path))
        self.items[str(path)] = row
        return raw

    def verify(self):
        for path, pin in list(self.items.items()):
            self.bind(path, pin['sha256'])


def load(path, name, inputs):
    inputs.bind(path)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(Path(module.__file__).resolve(strict=True) == Path(path).resolve(strict=True),
         'exact bound module path')
    return module


def top_body(raw, name):
    node = next(n for n in ast.parse(raw).body
                if isinstance(n, ast.FunctionDef) and n.name == name)
    return b''.join(raw.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])


def nested_terminal(raw):
    tree = ast.parse(raw)
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'Successor')
    outer = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == 'wrap_entry')
    node = next(n for n in outer.body if isinstance(n, ast.FunctionDef) and n.name == 'execute')
    return b''.join(raw.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-directory', type=Path, required=True)
    parser.add_argument('--previous-helpers', type=Path, required=True)
    parser.add_argument('--candidate', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), 'fresh source-review output')
    args.output.mkdir(parents=True)
    inputs = Inputs()
    inputs.bind(Path(__file__).resolve())
    current = args.source_directory.resolve(strict=True)
    previous = args.previous_helpers.resolve(strict=True)
    candidate = args.candidate.resolve(strict=True)
    admission_dir = candidate / 'tools/current_runtime/canonical933_admission'
    original_raw = inputs.bind(admission_dir / 'original-inputs.json',
        'a9fe2901e18c335016ed9095776c5a8e8400b3a21ca95e9df609d79602ce2c78')
    original = json.loads(original_raw)
    inventory = original['original_files']
    need(len(inventory) == 205, 'all original205 inputs')
    api_raw = inputs.bind(current / 'semantic-api.json')
    api = json.loads(api_raw)
    old_api = json.loads(inputs.bind(previous / 'semantic-api.json',
        '8785be7ebe656bde8e64ce66696dd0b2c34d10fd8fd9d4b617d5ea386f72e877'))
    need(api['runtime_helper_revision'] == 3 and len(api['source_files']) == 17,
         'the complete explicit successor helper revision')
    old_pins = {row['name']: row for row in old_api['source_files']}
    need(set(old_pins) == {row['name'] for row in api['source_files']}, 'same seventeen helper files')
    admission = load(admission_dir / 'runtime.py', 'actual_v3_donor_source_admission', inputs)
    config, loaded_inventory = admission.configuration(inputs.bind)
    need(loaded_inventory == original, 'the bound original205 configuration')
    original_root = Path(config['original_repository']).resolve(strict=True)
    derived = json.loads(inputs.bind(admission_dir / 'derivations.json', config['derivations_sha256']))
    before205 = {relative: sha(inputs.bind(candidate / relative)) for relative in inventory}
    need(len(derived['files']) == 50, 'the preserved v3 fifty-file explicit transformation')
    hash_to_paths = {}
    for relative, digest in inventory.items():
        hash_to_paths.setdefault(digest, []).append(relative)
    changed_helpers = []
    source_rows = []
    hash_hits = []
    explicit_expected_binds = []
    all_source_reads = []
    for row in api['source_files']:
        name = row['name']
        raw = inputs.bind(current / name, row['sha256'])
        need(len(raw) == row['bytes'], 'complete new source input')
        before = inputs.bind(previous / name, old_pins[name]['sha256'])
        need(len(before) == old_pins[name]['bytes'], 'complete retained old source input')
        # The preserved live candidate must still have the old helper bytes.
        inputs.bind(candidate / 'tools/current_runtime/canonical927_integration' / name,
                    old_pins[name]['sha256'])
        if raw != before:
            changed_helpers.append(name)
        literals = sorted(set(re.findall(rb'(?<![a-fA-F0-9])[a-f0-9]{64}(?![a-fA-F0-9])', raw)))
        matches = []
        for literal in literals:
            digest = literal.decode()
            for relative in hash_to_paths.get(digest, []):
                occurrence = dict(helper=name, original_path=relative, original_sha256=digest)
                hash_hits.append(occurrence)
                matches.append(occurrence)
        if name.endswith('.py'):
            tree = ast.parse(raw)
            compile(raw, str(current / name), 'exec', dont_inherit=True, optimize=0)
            for node in ast.walk(tree):
                if not isinstance(node, ast.Call):
                    continue
                label = node.func.attr if isinstance(node.func, ast.Attribute) else (
                    node.func.id if isinstance(node.func, ast.Name) else '')
                if label in ('bind', 'read_bytes', 'read_text', 'getsource', 'module', 'load'):
                    detail = dict(helper=name, line=node.lineno, expression=ast.unparse(node))
                    all_source_reads.append(detail)
                    if label == 'bind' and (len(node.args) > 1 or node.keywords):
                        explicit_expected_binds.append(detail)
        else:
            json.loads(raw)
        source_rows.append(dict(**row, unchanged_from_v3=raw == before,
            sha256_literal_count=len(literals), original_whole_file_pin_hits=matches))
    need(changed_helpers == ['semantic_half47_terminal.py'],
         'only terminal source admission changed among the seventeen helpers')
    pin_paths = {row['original_path'] for row in hash_hits}
    donors = {
        'tests/current_runtime_typed_relu_controls.py': 'half-neg-comparator-derivation.json',
        'tests/current_runtime_half_div_successor.py': 'half47-terminal-derivation.json',
    }
    case_path = 'tests/half_neg/cases.py'
    contract_paths = set()
    for name in ('registered-refusal-contract.json', 'successful-control-contract.json'):
        contract_paths.update(json.loads(inputs.bind(current / name))['files'])
    need(len(contract_paths) == 18 and pin_paths == contract_paths | set(donors) | {case_path},
         'every original whole-file identity has an explicit source-only or unchanged-case role')
    review_rows = []
    for relative in sorted(pin_paths):
        actual = inputs.bind(candidate / relative)
        retained = inputs.bind(original_root / relative, inventory[relative])
        if sha(actual) == inventory[relative]:
            need(actual == retained, 'unchanged actual file equals complete retained original')
            inverse = dict(whole_file_inverse_exact=True, stages=0,
                native_execution_performed=False, historical_PASS_transferred=False)
            restored = actual
        else:
            restored, inverse = admission.restore_observer(relative, actual, inputs.bind)
            need(restored == retained and inverse['whole_file_inverse_exact'] is True
                and inverse['native_execution_performed'] is False,
                'complete source-only actual-to-original byte restoration')
        if relative in donors:
            classification = 'actual donor bound, full original restored, copied predicate body unchanged'
            proof = json.loads(inputs.bind(current / donors[relative]))
            need(proof['donor_path'] == relative and proof['donor_file_sha256'] == sha(retained),
                 'complete original donor identity')
            extract = nested_terminal if relative.endswith('half_div_successor.py') else (
                lambda raw: top_body(raw, 'compare'))
            need(extract(actual) == extract(retained), 'actual copied donor predicate byte identity')
            body_sha = sha(extract(actual))
        elif relative == case_path:
            classification = 'unchanged complete original371 case source, strict current whole-file pin'
            need(actual == retained, 'the current cases.py strict whole-file pin remains valid')
            body_sha = None
        else:
            classification = 'historical identity inside mechanical source transform; complete recorded inverse'
            body_sha = None
        review_rows.append(dict(path=relative, classification=classification,
            original_sha256=sha(retained), actual_sha256=sha(actual), actual_changed=actual != retained,
            complete_source_inverse=inverse, copied_actual_predicate_sha256=body_sha))
    terminal = load(current / 'semantic_half47_terminal.py', 'new_terminal_donor_source_gate', inputs)
    terminal_proof = terminal.verify(candidate, inputs)
    old_terminal = inputs.bind(previous / 'semantic_half47_terminal.py')
    new_terminal = inputs.bind(current / 'semantic_half47_terminal.py')
    need(top_body(old_terminal, 'terminal') == top_body(new_terminal, 'terminal'),
         'the complete executed numerical terminal function is unchanged')
    need(top_body(old_terminal, 'require') == top_body(new_terminal, 'require'),
         'the assertion implementation is unchanged')
    need(sha(top_body(new_terminal, 'terminal')) ==
         '8d36c30d4aa162bd40d60bcd4258c00e787d5397a6b67b9dbde0cfb302c99823',
         'pinned complete terminal body')
    before_plan = json.loads(inputs.bind(previous / 'semantic-wire-plan.json'))
    after_plan = json.loads(inputs.bind(current / 'semantic-wire-plan.json'))
    for key in ('both', 'count_derivation', 'half47', 'half_neg'):
        need(before_plan[key] == after_plan[key], 'every predeclared frame and owner denominator unchanged')
    after205 = {relative: sha(inputs.bind(candidate / relative)) for relative in inventory}
    need(after205 == before205, 'all205 frozen v3 current files untouched')
    inputs.verify()
    report = dict(schema='heptatorch.canonical933.semantic-donor-pin-audit.v3',
        status='PASS_SOURCE_ONLY_NO_NUMERIC_EXECUTION', native_execution_performed=False,
        Torch_execution_performed=False, numeric_qualification_transferred=False,
        full_project_status='HOLD', candidate=str(candidate), semantic_api_sha256=sha(api_raw),
        source_helpers=17, source_helper_changes=changed_helpers, original_inputs=205,
        original_input_inventory_sha256=sha(original_raw), preserved_derived_files=50,
        source_rows=source_rows, all_source_read_sites=all_source_reads,
        explicit_expected_bind_sites=explicit_expected_binds, original_whole_file_pin_hits=hash_hits,
        distinct_original_whole_file_pin_paths=len(pin_paths), classified_pin_paths=review_rows,
        donor_paths=len(donors), source_transform_paths=len(contract_paths), unchanged_case_paths=1,
        terminal_verify_against_actual_v3_donor=terminal_proof,
        complete_terminal_body_sha256=sha(top_body(new_terminal, 'terminal')),
        all_predeclared_wire_denominators_unchanged=True, frozen_v3_205_unchanged=True,
        inputs=inputs.items)
    raw = (json.dumps(report, indent=2, sort_keys=True) + '\n').encode()
    path = args.output / 'report.json'
    path.write_bytes(raw)
    print(json.dumps(dict(status=report['status'], path=str(path), bytes=len(raw), sha256=sha(raw),
        source_helpers=17, distinct_pins=len(pin_paths), donors=2, source_transform_paths=18,
        unchanged_case_paths=1, actual_terminal_donor_sha256=terminal_proof['actual_donor_file_sha256'],
        terminal_body_sha256=report['complete_terminal_body_sha256'],
        native_execution_performed=False, Torch_execution_performed=False), sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
