"""Whole original resource helpers around the unchanged ordinary F64 observer."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import resource
import struct
import types

HERE = Path(__file__).resolve().parent
PINS = {
    'basis-resource-run.py': '3e94675fd38396e6d391573f066f24f941e0b029ddeb7913e4e5e2fb9e431242',
    'basis-resource-read.py': '9de48fcec8c1b1e18e673a03b7d53643fcdd13b379534253098fa960b0f7c421',
    'resource_cases.py': '092b51d0e4ef6ae00d7078a274ba0c43c5bce47769de8ce7f51b6461ad677b87',
    'resource_limits.py': '0b2f706c64ccdbb174ba3d26daac55e08b3c318be77d02b5dca2e0bd9d8df217',
    'resource_read.py': 'd3ffabc7fb381185189cb55ecb98c77a3251a0015003557bf5135eccdcb1c67c',
    'error_contract.py': '98576b50c3f54967d025f612d3136650d3aff1e3fcee7c1856b6c2b3835f9e07',
}


def need(value, rule):
    if not value:
        raise ValueError(rule)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def definitions(path, names, inputs):
    raw = inputs.bind(path, PINS[path.name])
    parsed = ast.parse(raw)
    all_names = {node.name: ast.get_source_segment(raw.decode(), node)
                 for node in parsed.body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    need(all(name in all_names for name in names), 'every whole original helper definition')
    selected = '\n\n'.join(all_names[name] for name in names) + '\n'
    proof = dict(source=str(path), bytes=len(raw), sha256=sha(raw),
                 unchanged_whole_definitions={name: dict(bytes=len(all_names[name].encode()),
                     sha256=sha(all_names[name].encode())) for name in names})
    return selected, proof


def configure(original, wire, inputs):
    """Bind complete originals and compile only unchanged resource definitions."""
    proofs = {}
    for name, digest in PINS.items():
        inputs.bind(HERE / name, digest)
    path = HERE / 'resource_limits.py'
    spec = importlib.util.spec_from_file_location('f64_resource2504_original_limits', path)
    limits = importlib.util.module_from_spec(spec)
    exec(compile(inputs.bind(path), str(path), 'exec'), limits.__dict__)
    path = HERE / 'error_contract.py'
    spec = importlib.util.spec_from_file_location('f64_resource2504_original_error_contract', path)
    error_contract = importlib.util.module_from_spec(spec)
    exec(compile(inputs.bind(path), str(path), 'exec'), error_contract.__dict__)

    # This is the existing complete literal rank-N request writer. It performs
    # serialization only and uses the exact same Payload class as the observer.
    def create(row):
        words = [row["dtype"], len(row["shape"]), row["offset"], row["storage_elements"],
                 *row["shape"], *row["strides"]]
        geometry = struct.pack("<" + "Q" * len(words), *words)
        raw = bytes.fromhex(row["physical_hex"])
        return (147, 1, 1, wire.Payload(geometry), len(geometry), wire.Payload(raw), len(raw), 0)

    facade_s = types.SimpleNamespace(need=need, sha=sha, wire=wire, create=create)

    class Memory(original.Memory):
        def live_rows(self, kind):
            need(1 <= kind <= 8, 'one of all eight actual owner tables')
            base = self.start - 144 - 552 * self.slots
            rows = []
            for slot in range(self.slots):
                offset = base + 128 + ((kind - 1) * self.slots + slot) * 64
                need(offset + 64 <= self.start, 'whole actual role-table row extent')
                row = struct.unpack_from('<8Q', self.raw, offset)
                need(row[1] in (0, 1), 'actual live role-table flag')
                if row[1]:
                    need(row[0] > 0, 'live row generation')
                    token = (row[0] << 32) | (kind << 24) | (slot + 1)
                    need(tuple(self.row(kind, token)) == row, 'original full row admission')
                    rows.append([token, list(row)])
            return rows

    class Base:
        def __init__(self, session, observer, directory):
            self.session, self.observer = session, observer
            self.output = self.directory = Path(directory)
            self.rollback_frames = 0
            self.resource_records = []
            self.finished = None

        def call(self, commands, label, status=0):
            request = wire.packet(commands)
            actual, replies, before, after = self.observer.issue(request)
            need(actual == status, ('actual resource request status', label, status, actual))
            if status:
                need(before == after and replies == [], 'whole Owner pointer/length/bytes and no partial responses')
                self.rollback_frames += 1
            return replies

        def memory(self, label):
            return Memory(self.session.owner()['bytes'])

        def finish(self):
            self.finished = self.session.finish()
            return self.finished

    facade = types.SimpleNamespace(Runner=Base, s=facade_s)
    raw = inputs.bind(HERE / 'resource_cases.py')
    dummy_nodes = [node for node in ast.parse(raw).body if isinstance(node, ast.Assign)
                   and any(isinstance(target, ast.Name) and target.id == 'DUMMY' for target in node.targets)]
    need(len(dummy_nodes) == 1, 'unique original literal pressure tensor')
    selected, proofs['pressure'] = definitions(HERE / 'resource_cases.py',
        ('alias', 'table_state', 'pressure', 'release_pressure'), inputs)
    scope = dict(native=facade, s=facade_s, need=need, struct=struct)
    exec(compile(ast.get_source_segment(raw.decode(), dummy_nodes[0]) + '\n' + selected,
                 str(HERE / 'unchanged-original-pressure.py'), 'exec'), scope)
    selected, proofs['native_limits'] = definitions(HERE / 'basis-resource-run.py',
        ('process_stat', 'runner_class', 'same_mappings'), inputs)
    limit_scope = dict(native=facade, s=facade_s, limits=limits, resource=resource, Path=Path,
                       need=need, json=json)
    exec(compile(selected, str(HERE / 'unchanged-original-native-limits.py'), 'exec'), limit_scope)
    Runner = limit_scope['runner_class']()

    selected, proofs['pure_kernel'] = definitions(HERE / 'resource_read.py',
        ('limits_values', 'process_stat', 'Replay'), inputs)
    kernel_body = selected
    raw = inputs.bind(HERE / 'basis-resource-read.py')
    makers = [node for node in ast.parse(raw).body if isinstance(node, ast.FunctionDef) and node.name == 'make_reader']
    need(len(makers) == 1, 'complete original mapping-reader factory')
    classes = [node for node in makers[0].body if isinstance(node, ast.ClassDef) and node.name == 'Replay']
    need(len(classes) == 1, 'complete original mapping and transaction-entry Replay class')
    mapping_body = ast.get_source_segment(raw.decode(), classes[0])
    proofs['pure_mappings'] = dict(source=str(HERE / 'basis-resource-read.py'),
        whole_file_sha256=sha(raw), unchanged_complete_class=dict(bytes=len(mapping_body.encode()), sha256=sha(mapping_body.encode())))

    def replay_class(session, observer):
        class Transport(Base):
            def __init__(self, directory, build):
                super().__init__(session, observer, directory)
                self.transport = session.transport
                self.witnesses = session.owners

            @property
            def owners(self):
                return session.owner_at

            def finish(self, expected):
                result = session.finish()
                need(result == expected['finish'], 'all original transport frames/Owner reads and EOFs consumed')
                need(session.frame_endpoints == expected['frame_endpoints'], 'every complete physical frame endpoint reproduced')
                need(self.rollback_frames == expected['resource_rollbacks'], 'all actual resource refusals replayed')
                self.finished = result
                return dict(**result, complete_owner_bytes_read=sum(row['length'] for row in session.owners))

        kernel_scope = dict(OriginalReplay=Transport, need=need, json=json, Path=Path,
                            execution=types.SimpleNamespace(limits=limits))
        exec(compile(kernel_body, str(HERE / 'unchanged-original-kernel-replay.py'), 'exec'), kernel_scope)
        mapping_scope = dict(resource_replay=kernel_scope['Replay'], need=need, json=json, s=facade_s,
                             limits_values=kernel_scope['limits_values'])
        exec(compile(mapping_body, str(HERE / 'unchanged-original-mapping-replay.py'), 'exec'), mapping_scope)
        Mapped = mapping_scope['Replay']

        class Replay(Mapped):
            def limit_address_space(self, label):
                # The ordinary Session records each direct owner() call. The
                # unchanged native limit helper performs this exact extra read.
                session.owner()
                return super().limit_address_space(label)

            def entry_address_space(self, label):
                session.owner()
                return super().entry_address_space(label)

        return Replay

    return dict(Runner=Runner, replay_class=replay_class, Memory=Memory, pressure=scope['pressure'],
                table_state=scope['table_state'], release_pressure=scope['release_pressure'],
                same_mappings=limit_scope['same_mappings'], proofs=proofs,
                error_contract=error_contract, complete_original_kernel_helpers_unchanged=True)


def hook_observer(original, session, wire, reference, helpers, case):
    """Run the original numerical engine without changing any mathematical predicate."""
    class Observer(original.Observer):
        def __init__(self):
            super().__init__(session, wire, reference)
            self.backward_index = 0
            self.run = None

        def one(self, *command):
            if command[0] == 57:
                if self.backward_index == case['target_backward']:
                    self.resource_boundary(command)
                self.backward_index += 1
            return super().one(*command)

        def resource_boundary(self, command):
            run = self.run
            need(run is not None and not run.resource_records, 'exactly one declared resource boundary per child')
            label = case['kind'] + '-op-' + str(case['operation'])
            memory = run.memory(label + ':graph-before-pressure')
            bindings = []
            for token, row in memory.live_rows(1):
                node = memory.node(token)
                if node[72] == 4 and node[4] == 1:
                    bindings.append(dict(tensor=token, operation=node[5], gradient_present=node[45],
                                         gradient_descriptor=node[48], gradient_incarnation=node[49]))
            need(len(bindings) == 2, 'the selected original single-operation F64 graph has two actual nodes')
            need(all(row['gradient_present'] == int(case['target_backward'] == 1) for row in bindings),
                 'actual absent initial or already-held leaf/nonleaf gradient bindings')
            if case['kind'] == 'transaction-entry':
                crowded = None
                limit = run.entry_address_space(label)
                bounded_metadata = False
            else:
                crowded = helpers['pressure'](run, case['free_storage'], label + ':pressure')
                limit = run.limit_address_space(label)
                query = run.call([(94, command[1])], label + ':bounded-retained-query')
                need(len(query) == 1 and query[0]['value'] == 1 and query[0]['payload'] == b'',
                     'ordinary bounded metadata transaction succeeds before the backward allocation refusal')
                bounded_metadata = True
            _, before = helpers['table_state'](run, label + ':all-eight-tables-before')
            maps_before = run.mapping_point(label + '-mappings-before')
            request = wire.packet([command])
            run.call([command], label + ':actual-status3', status=3)
            maps_after = run.mapping_point(label + '-mappings-after')
            helpers['same_mappings'](maps_before, maps_after)
            _, after = helpers['table_state'](run, label + ':all-eight-tables-after')
            need(after == before, 'all whole Owner bytes and all eight role tables exactly restored')
            restored = run.restore_address_space(label)
            if crowded is not None:
                helpers['release_pressure'](run, crowded, label)
            need(wire.packet([command]) == request, 'identical complete backward request for the original engine recovery')
            run.resource_records.append(dict(kind=case['kind'], reference_index=case['reference_index'],
                target_backward=case['target_backward'], operation=case['operation'], actual_error=3,
                request=dict(bytes=len(request), sha256=sha(request)), existing_gradient_bindings=bindings,
                pressured_storage_free=case['free_storage'], pressure=crowded, bounded_metadata_request_succeeded=bounded_metadata,
                allocation_limit=limit, restored_limit=restored, complete_owner_before=before,
                complete_owner_after=after, whole_owner_and_pointer_rollback=True,
                mappings_before=maps_before, mappings_after=maps_after, whole_mapping_rollback=True,
                identical_request_recovery_executed_by_unchanged_engine=True,
                internal_specific_allocation_instruction_qualified=False))

    return Observer()
