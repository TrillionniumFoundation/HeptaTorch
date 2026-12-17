"""Two explicit sqrt successors inside the byte-identical original239 recipe.

All88 predecessor arithmetic dispatchers and their numerical/Owner predicates
remain unchanged. Only the two ordered Half sqrt slots acquire new checks.
Their exact [one, negative-zero] inputs are shared with actual unary15.
"""
import ast
import hashlib
import importlib.util
from pathlib import Path
import struct
import sys
import types

PARENT = Path('/data/heptatorch-26f138-typedrelu776-unified2662-v2')
REPOSITORY = PARENT / 'repository'
READER = REPOSITORY / 'tests/triangle_write_views_typedrelu776_unary15_successor_v1/unary_controls.py'
READER_SHA = '95f4d7e064b64a076820a19a7115e89c4a5ea008096f2fd75684bad4d1eeb749'
REFERENCE = PARENT / 'execution-v1/unary-reference'
EXECUTION = PARENT / 'execution-v1/processes/unary-reference'
REPORT_SHA = '57c5219bdce46fad05ce0120f042798f39baf926c89b496d3833bc1745687781'
SUCCESSORS = (('unsupported-half5-sqrt', 5, 774, 5), ('unsupported-half6-sqrt', 6, 775, 10))
WORDS = {5: (0x3c00, 0x8000), 6: (0x3f80, 0x8000)}


def require(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def closure(function):
    return dict(zip(function.__code__.co_freevars,
                    (cell.cell_contents for cell in function.__closure__ or ())))


def read_shared_reference(inputs):
    """Run the complete original unary reader at its real physical repository."""
    inputs.bind(Path(__file__).resolve())
    inputs.bind(REFERENCE / 'report.json', REPORT_SHA)
    raw = inputs.bind(READER, READER_SHA)
    prefixes = ('typed_relu', 'wide_neg', 'half_neg', 'numeric_predicates')
    selected = lambda name: any(name == prefix or name.startswith(prefix + '.') for prefix in prefixes)
    saved = {name: value for name, value in sys.modules.items() if selected(name)}
    old_path = list(sys.path)
    try:
        for name in saved:
            del sys.modules[name]
        sys.path.insert(0, str(REPOSITORY / 'tests'))
        spec = importlib.util.spec_from_file_location('half47_original_actual_unary15_reader', READER)
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        require(Path(module.__file__).resolve(strict=True) == READER and module.ROOT == REPOSITORY,
                'whole unary reader retains its actual file and computed source root')
        require(inputs.bind(READER, READER_SHA) == raw, 'complete unary reader unchanged after import')
        for name, value in sorted(sys.modules.items()):
            if selected(name) and getattr(value, '__file__', None):
                path = Path(value.__file__).resolve(strict=True)
                require(path.is_relative_to(REPOSITORY / 'tests'), 'every actual reader dependency uses its producer repository')
                inputs.bind(path)
        reference = module.read_reference(REFERENCE, EXECUTION, inputs)
        require(reference['report_sha256'] == REPORT_SHA and reference['report']['cases'] == 15,
                'all15 original rows, blobs, argv, PID, streams and source modes verified')
        return reference
    finally:
        for name in list(sys.modules):
            if selected(name):
                del sys.modules[name]
        sys.modules.update(saved)
        sys.path[:] = old_path


class Successor:
    def __init__(self, division, inputs):
        self.division = division
        self.addsub, self.negation, self.multiplication = division.addsub, division.negation, division.multiplication
        self.repository, self.reader = division.repository, division.reader
        self.reference = read_shared_reference(inputs)
        self.rows, self.dtypes = {}, {}
        legacy = self.multiplication.legacy
        raw = inputs.bind(self.reader / legacy.ORIGINAL_MEMBER, legacy.ORIGINAL_SOURCE_SHA256)
        nodes = [node for node in ast.parse(raw).body if isinstance(node, ast.FunctionDef) and node.name == 'entry_controls']
        require(len(nodes) == 1, 'one complete original239 entry recipe')
        node = nodes[0]
        entry = b''.join(raw.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])
        require(len(entry) == legacy.ORIGINAL_ENTRY_BYTES == 7497 and sha(entry) == legacy.ORIGINAL_ENTRY_SHA256,
                'all original239 recipe bytes remain untouched')
        mappings = []
        for label, dtype, typed_index, row_index in SUCCESSORS:
            selected = self.reference['controls']['typed_relu', typed_index, 11]
            row, mapping = selected['row'], selected['mapping']
            literal = struct.pack('<2H', *WORDS[dtype])
            require(row == self.reference['report']['rows'][row_index] and row['index'] == row_index
                    and row['spec']['unary_control_operation'] == 11 and row['observed_operation'] == 'sqrt'
                    and row['spec']['input'] == dict(dtype=dtype, shape=[2], strides=None, offset=0,
                                                   storage_count=2, words=list(WORDS[dtype]))
                    and self.reference['blob'](row['input']['logical']) == literal
                    and self.reference['blob'](row['input']['storage']) == literal
                    and row['input']['shape'] == row['result']['shape'] == [2]
                    and row['input']['strides'] == row['result']['strides'] == [1]
                    and row['accepted'] is True and row['fresh_tensor'] is True and row['fresh_storage'] is True,
                    'exact original Half sqrt literals have actual independent Torch outputs')
            self.rows[label], self.dtypes[label] = row, dtype
            mappings.append(dict(label=label, dtype=dtype, typed_reference_index=typed_index,
                actual_unary_row=row_index, original_operation=11, literal_sha256=sha(literal),
                complete_shared_mapping=mapping))
        self.proof = dict(schema='heptatorch.common2662.half47.sqrt2-successor.v1',
            original_request_count=239, predecessor_refusals=151, retained_refusals=149,
            accepted_successors=2, existing_arithmetic_successors=88,
            labels=[row[0] for row in SUCCESSORS], mappings=mappings,
            original_controls_sha256=legacy.ORIGINAL_SOURCE_SHA256,
            original_entry_bytes=7497, original_entry_sha256=legacy.ORIGINAL_ENTRY_SHA256,
            reference_directory=str(REFERENCE), reference_execution=str(EXECUTION),
            reference_sha256=REPORT_SHA, reference_admission=self.reference['admission'],
            shared_reference_cases=15, selected_original_sqrt_requests=2,
            full_original239_code_object_preserved=True,
            original88_arithmetic_reject_and_Owner_predicates_reused_unchanged=True,
            actual_Torch_reference_verified=True, host_expected_values_computed=False,
            original_v2_native_failure_preserved=True, previous_native_PASS_transferred=False)

    def observe(self, driver, token, expected, label):
        return type(self.multiplication).observe(self, driver, token, expected, label)

    def wrap_entry(self, original_entry):
        old_execute = self.division.wrap_entry(original_entry)
        old = closure(old_execute)
        require(set(old) == {'accepted_mul', 'accepted_neg', 'accepted_addsub', 'accepted_fe', 'accepted_div', 'cloned', 'self'}
                and old['self'] is self.division, 'exact whole predecessor division terminal closure')
        entry = old['cloned']
        accepted_mul, accepted_neg = old['accepted_mul'], old['accepted_neg']
        accepted_addsub, accepted_fe, accepted_div = old['accepted_addsub'], old['accepted_fe'], old['accepted_div']
        require(entry.__code__ is original_entry.__code__
                and not any((accepted_mul, accepted_neg, accepted_addsub, accepted_fe, accepted_div)),
                'complete original code and fresh predecessor ordered logs')
        old_reject = entry.__globals__['reject']
        codes = [code for code in self.division.wrap_entry.__code__.co_consts
                 if isinstance(code, types.CodeType) and code.co_name == 'reject']
        cells = closure(old_reject)
        require(len(codes) == 1 and old_reject.__code__ is codes[0] and cells['self'] is self.division
                and cells['accepted_div'] is accepted_div, 'all88 original dispatch and numerical/Owner checks reused')
        accepted_sqrt = []

        def reject(driver, label, body, expected, **kwargs):
            if label not in self.rows:
                return old_reject(driver, label, body, expected, **kwargs)
            require(not kwargs and expected == 7 and len(accepted_sqrt) < 2
                    and label == self.proof['labels'][len(accepted_sqrt)], 'only two ordered original sqrt slots change')
            row, dtype = self.rows[label], self.dtypes[label]
            source = driver.live['F16' if dtype == 5 else 'BF16']
            exact = b'HTORCH03' + struct.pack('<3Q', 1, 96, 0)
            exact += struct.pack('<8Q', 3, 11, source, 0, 0, 0, 0, 0)
            require(body == exact, 'entire original sqrt opcode operand padding and envelope')
            before = self.observe(driver, source, row['input'], label + '/input')
            owner_before, _, _ = driver.n.capture(label + '/native-sqrt-before')
            status, records = driver.n.exchange(body, label)
            owner_after, _, _ = driver.n.capture(label + '/native-sqrt-after')
            driver.operations.append(dict(label=label, request_sha256=sha(body), actual_status=status,
                expected_status=0, record_count=len(records), predecessor_expected_status=7,
                successor_reference_index=row['index']))
            driver.check(label + '/actual-frame-status', status, 0)
            driver.check(label + '/one-sqrt-result', [record['opcode'] for record in records], [3])
            result = records[0]['value']
            source_node = driver.owner.public_node(owner_before, source)
            result_node = driver.owner.public_node(owner_after, result)
            driver.owner._f64_source_unchanged(owner_before, owner_after, source_node)
            native_role = driver.owner.half_role(owner_after, result_node)
            require(native_role['dtype'] == dtype, 'sqrt retains the exact actual Half dtype')
            driver.owner._half_fresh_result(owner_before, owner_after, result_node, [source_node])
            role = 'half-sqrt-successor-result/' + label
            require(role not in driver.live, 'fresh temporary sqrt result role')
            driver.live[role] = result
            got = self.observe(driver, result, row['result'], label + '/result')
            for key in ('tensor_identity', 'storage_identity', 'native_version_identity'):
                driver.check(label + '/fresh-' + key, got[key] != before[key], True)
            after = driver.n.tensor(source)
            require(set(after) == set(before), 'all complete original input observation fields')
            for key in before:
                if key != 'owner':
                    driver.check(label + '/input-unchanged/' + key, after[key], before[key])
            driver.rng_unchanged(label + '/successful-sqrt')
            driver.drop(role)
            accepted_sqrt.append(label)
            return status

        namespace = dict(entry.__globals__)
        namespace['reject'] = reject
        cloned = types.FunctionType(original_entry.__code__, namespace, original_entry.__name__,
                                    original_entry.__defaults__, original_entry.__closure__)
        cloned.__kwdefaults__ = original_entry.__kwdefaults__
        require(cloned.__code__ is original_entry.__code__, 'complete original239 request code object')

        def execute(driver):
            require(not driver.operations and not any((accepted_mul, accepted_neg, accepted_addsub,
                    accepted_fe, accepted_div, accepted_sqrt)), 'fresh original239 driver and all six successor logs')
            details = cloned(driver)
            require(details['actual_refusals'] == len(driver.operations) == 239
                    and accepted_mul == self.multiplication.proof['labels']
                    and accepted_neg == self.negation.proof['labels']
                    and accepted_addsub == self.addsub.proof['single_command_labels']
                    and accepted_fe == self.addsub.proof['same_frame_FE_labels']
                    and accepted_div == self.division.proof['labels'] and accepted_sqrt == self.proof['labels'],
                    'all239 original requests and all90 successes execute in exact original order')
            successful = [row for row in driver.operations if row['expected_status'] == 0]
            retained = [row for row in driver.operations if row['expected_status'] != 0]
            domains = ((self.multiplication.rows, accepted_mul), (self.negation.rows, accepted_neg),
                (self.addsub.rows, accepted_addsub), (self.addsub.fe_rows, accepted_fe),
                (self.division.rows, accepted_div), (self.rows, accepted_sqrt))
            require(len(successful) == 90 and len(retained) == 149
                    and all([row['label'] for row in successful if row['label'] in domain] == labels for domain, labels in domains)
                    and [row['label'] for row in successful if row['label'] in self.addsub.rows or row['label'] in self.addsub.fe_rows] == self.addsub.proof['labels']
                    and all(row['actual_status'] == row['expected_status'] for row in driver.operations),
                    '149 retained refusals and22/2/40/2/22/2 explicit successes without unmatched requests')
            for labels in (self.addsub.proof['retained_actual_Bool_error_labels'], self.addsub.proof['retained_private3_protocol_refusal_labels']):
                actual = [row for row in retained if row['label'] in labels]
                require([row['label'] for row in actual] == labels and all(row['expected_status'] == row['actual_status'] == 7 for row in actual),
                        'all four actual Bool subtraction errors and eight private3 add/sub refusals stay intact')
            private_div = [f'half-binary-{side}-{half}-3-4' for half in (5, 6) for side in ('left', 'right')]
            actual = [row for row in retained if row['label'] in private_div]
            require([row['label'] for row in actual] == private_div and all(row['actual_status'] == row['expected_status'] == 7 for row in actual),
                    'all four original private3 division requests remain explicit refusals')
            require(sum(self.addsub.operations[label] == 1 for label in accepted_addsub) == 22
                    and sum(self.addsub.operations[label] == 2 for label in accepted_addsub) == 18,
                    'unchanged complete predecessor addition/subtraction partition')
            return dict(details, actual_refusals=149, actual_successful_multiplications=22,
                actual_successful_negations=2, actual_successful_additions=24, actual_successful_subtractions=18,
                actual_successful_addsub=42, actual_successful_single_command_addsub=40, actual_successful_FE_addsub=2,
                actual_successful_divisions=22, actual_successful_sqrt=2, original_entry_requests=239,
                multiplication_successor=self.multiplication.proof, negation_successor=self.negation.proof,
                addsub_successor=self.addsub.proof, division_successor=self.division.proof, sqrt_successor=self.proof)
        return execute
