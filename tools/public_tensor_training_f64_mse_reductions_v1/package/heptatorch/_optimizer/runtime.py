"""Optimizer bridge to the exact continuation Runtime and its Owner journal.

This adapter does not start another process or bypass the existing session.
The versioned request path derives from the complete Runtime exchange method.
"""
from pathlib import Path
import struct
import weakref

from heptatorch.tensors import Runtime, Tensor, NativeError, _identity, _need, _read, _decode
from .protocol import packet, Payload, qwords

_SOURCE = {"bytes":13271231,"sha256":"2760852b8cdb9e3382168386200c228a03265e6256bf5c84d6d8ef668a4ef97e"}
_PUBLIC_PROFILE = "public-tensor-training-f64-mse-reductions-v1"
_REQUIRED = {"optim.py", "_optimizer/__init__.py", *(
    "_optimizer/" + name + ".py" for name in
    ("options", "protocol", "state", "stateio", "loading", "owned", "sgd", "adamw", "runtime")
)}
_PENDING = weakref.WeakKeyDictionary()
_PENDING_FAILURE = weakref.WeakKeyDictionary()


class ProtocolError(RuntimeError):
    pass


def _queue_optimizer_release(reference, handle):
    # A finalizer never performs I/O. The Owner also releases everything on close.
    runtime = reference()
    if runtime is not None and not runtime._closed:
        _PENDING.setdefault(runtime, []).append(handle)


def _active_contract(runtime):
    specification = runtime._spec
    if (specification.get("source") != _SOURCE
            or specification.get("profile") != "main3908-unified-f64-mse-scalar-broadcast-native-v1"
            or specification.get("optimizer_public_profile") != _PUBLIC_PROFILE
            or specification.get("native_execution_enabled") is not True
            or specification.get("native") is None):
        raise RuntimeError("optimizer requires its own qualified3997 Runtime/Owner")
    proof = runtime._proof
    if (proof.get("source") != _SOURCE
            or proof.get("native") != specification["native"]
            or proof.get("actual_ELF_relocation_rows_per_cold") != 32455
            or proof.get("all_source_call_sites") != 45141
            or proof.get("old_image_qualification_transferred") is not False):
        raise RuntimeError("complete3997 source/image/Owner admission is required")
    sources = specification.get("optimizer_sources")
    if not isinstance(sources, dict) or set(sources) != _REQUIRED:
        raise RuntimeError("complete source-owned optimizer package is required")
    root = Path(__file__).resolve().parents[1]
    for name, wanted in sources.items():
        raw, fact = _read(root / name, wanted)
        runtime._observed.append(fact)
    return dict(source=dict(_SOURCE), native=dict(specification["native"]),
                profile=specification["profile"],
                optimizer_sources={name:dict(pin) for name,pin in sources.items()})


class Backend:
    def __init__(self, runtime):
        if not isinstance(runtime, Runtime):
            raise TypeError("optimizer requires the actual continuation Runtime")
        runtime._check_open()
        self.runtime = runtime
        self.expected = _active_contract(runtime)

    def check_locked(self):
        runtime = self.runtime
        runtime._check_open()
        if (runtime._spec.get("source") != self.expected["source"]
                or runtime._spec.get("native") != self.expected["native"]
                or runtime._spec.get("profile") != self.expected["profile"]
                or runtime._spec.get("native_execution_enabled") is not True
                or runtime._spec.get("optimizer_public_profile") != _PUBLIC_PROFILE
                or runtime._spec.get("optimizer_sources") != self.expected["optimizer_sources"]):
            raise RuntimeError("optimizer Runtime binding changed")
        if runtime in _PENDING_FAILURE:
            raise _PENDING_FAILURE[runtime]

    def begin_locked(self):
        self.check_locked()
        runtime = self.runtime
        runtime._drain_locked()
        queue = _PENDING.get(runtime)
        while queue:
            handle = queue[0]
            try:
                row, = self.optimizer_locked([(78, handle)], versioned=False)
                if row["value"] != 1 or row["payload"]:
                    self.protocol_failure("invalid deferred optimizer release acknowledgement")
            except BaseException as error:
                _PENDING_FAILURE[runtime] = error
                raise
            del queue[0]

    def protocol_failure(self, message):
        error = ProtocolError(message)
        runtime = self.runtime
        runtime._broken = True
        runtime._errors.append(dict(stage="optimizer-protocol", type=type(error).__name__,
                                    message=str(error)))
        runtime._save_failure("FAILED_OPTIMIZER_PROTOCOL", error)
        raise error

    def tensor_locked(self, parameter):
        self.check_locked()
        runtime = self.runtime
        runtime._require_tensor(parameter)
        fact = runtime._metadata_locked(parameter)
        typed, = runtime._exchange_locked([(96, parameter._handle, 0)])
        if len(typed["payload"]) != 32 or typed["value"] != fact["dtype_code"]:
            self.protocol_failure("complete public96 dtype/incarnation/leaf payload")
        dtype, width, incarnation, leaf = struct.unpack("<4Q", typed["payload"])
        if not incarnation or leaf not in (0, 1):
            self.protocol_failure("public96 exact native incarnation and leaf flag")
        if ((dtype, width, incarnation, bool(leaf)) !=
                (fact["dtype_code"], fact["dtype_width"], fact["incarnation"], fact["is_leaf"])):
            self.protocol_failure("public13/public96 and repeated typed identity disagree")
        if (dtype, width) not in ((0, 4), (4, 8)):
            raise TypeError("typed optimizer state requires native CPU F32 or F64")
        if len(fact["shape"]) > 4:
            raise NotImplementedError("optimizer component supports rank0..4")
        return dict(fact, incarnation=incarnation, is_leaf=bool(leaf),
                    native_public96_payload=typed["payload"].hex())

    def parameter_locked(self, parameter, algorithm):
        if type(algorithm) is not int or algorithm not in (0, 2):
            raise ValueError("exact SGD0 or AdamW2 parameter policy")
        fact = self.tensor_locked(parameter)
        if algorithm == 0 and (fact["dtype_code"], fact["dtype_width"]) != (0, 4):
            raise TypeError("the preserved SGD component requires F32 parameters")
        if not fact["is_leaf"]:
            raise ValueError("optimizer parameters must be native leaf Tensors")
        return fact

    def default_scalar_dtype_locked(self):
        row, = self.runtime._exchange_locked([(60081,)])
        if row["value"] not in (0, 4) or row["payload"]:
            self.protocol_failure("complete native default-dtype getter")
        # Pinned nonfused Adam step follows the default scalar dtype,
        # independently of each parameter and its moment tensors.
        return row["value"]

    def published_state_locked(self, row, incarnation, expected_shape, expected_types):
        runtime = self.runtime
        handle = row["value"]
        if row["payload"] or type(handle) is not int or not handle:
            self.protocol_failure("complete nonzero native state-Tensor publication")
        reference = runtime._handles.get(handle)
        created = reference is None
        if created:
            value = runtime._adopt_locked(row)
        else:
            value = reference()
            if value is None or value._closed:
                self.protocol_failure("published state has one live canonical Python wrapper")
            runtime._require_tensor(value)
        try:
            facts = self.tensor_locked(value)
            if (facts["incarnation"] != incarnation or facts["requires_grad"] != 0
                    or facts["shape"] != tuple(expected_shape)
                    or (facts["dtype_code"], facts["dtype_width"]) not in expected_types):
                self.protocol_failure("native state Tensor identity, shape or gradient flag changed")
            return value
        except BaseException as error:
            if created and not runtime._broken:
                try:
                    value.close()
                except BaseException as cleanup_error:
                    error.add_note("new state wrapper cleanup also failed: " + repr(cleanup_error))
            raise

    def configure_locked(self, handle, algorithm, configurations):
        if type(algorithm) is not int or algorithm not in (0, 2):
            raise ValueError("optimizer config selector is exactly SGD0 or AdamW2")
        if not isinstance(configurations, (tuple, list)) or not 1 <= len(configurations) <= 1024:
            raise ValueError("complete ordered optimizer group configuration required")
        width = 6 if algorithm == 0 else 8
        words = []
        for ordinal, config in enumerate(configurations):
            if not isinstance(config, (tuple, list)) or len(config) != width:
                raise ValueError("complete algorithm-specific config row required")
            words.extend((ordinal, *config))
        return self.optimizer_locked(
            [(60201, handle, algorithm, len(configurations), Payload(qwords(words)))],
            versioned=False)

    def optimizer_locked(self, commands, *, versioned=False):
        runtime = self.runtime
        self.check_locked()
        runtime._check_open()
        opcodes = [command[0] for command in commands]
        row, terminal_written = None, False
        try:
            row = runtime._eventlog.start(opcodes)
            runtime._save("OPEN_REQUEST_IN_PROGRESS")
            raw = runtime._session.exchange(packet(commands, versioned=versioned))
            status, records = runtime._wire.parse(raw)
            row.update(native_frame=runtime._session.frames, response=_identity(raw),
                       native_status=status, response_records=len(records))
            if status:
                _need(not records, "refused frames publish no trial result")
                row["status"] = "NATIVE_REFUSAL"
                runtime._eventlog.finish(row)
                terminal_written = True
                runtime._save("OPEN")
                raise NativeError(status, opcodes)
            _need(len(records) == len(commands)
                  and [record["opcode"] for record in records] == opcodes,
                  "complete original response sequence")
            row["status"] = "SUCCESS"
            runtime._eventlog.finish(row)
            terminal_written = True
            runtime._save("OPEN")
            return records
        except NativeError:
            raise
        except BaseException as error:
            runtime._broken = True
            if row is not None and not terminal_written:
                row.update(status="TRANSPORT_OR_PROTOCOL_FAILURE",
                           error=dict(type=type(error).__name__, message=str(error)))
                try:
                    runtime._eventlog.finish(row)
                except BaseException as journal_error:
                    runtime._errors.append(dict(stage="request-journal-write",
                        type=type(journal_error).__name__, message=str(journal_error)))
                    error.add_note("terminal request journal also failed: " + repr(journal_error))
            runtime._errors.append(dict(stage="request", type=type(error).__name__, message=str(error)))
            runtime._save_failure("FAILED_TRANSPORT", error)
            raise

