"""Finite public clone dispatch controls; fake replies are SOURCE evidence only."""
import struct
import sys
import threading
import types
import weakref

RANKS = (0, 1, 4, 5, 32, 64)
DTYPES = ("float32", "bool", "int64", "float64", "complex64", "complex128")
FORMATS = ("preserve", "none", "contiguous", "channels-last", "channels-last-3d",
           "positional-preserve", "unknown-keyword", "out-keyword", "invalid-format")
HANDLE = (1 << 32) | (1 << 24) | 1
RESULT = (1 << 32) | (1 << 24) | 200


def need(value, message):
    if not value:
        raise ValueError(message)


def expected_default(rank, dtype, grad, candidate):
    if candidate and rank > 4 and dtype == "bool" and not grad:
        return (185, 1, 1, HANDLE)
    if rank <= 4 and dtype in ("float32", "float64", "int64", "bool") \
            and (dtype != "float64" or not grad):
        return (143, HANDLE, 1)
    return (18, HANDLE)


def exercise(raw14, loader, candidate, tag, extra):
    """Execute the real public methods with declared synthetic metadata and transport."""
    records = []
    need(type(candidate) is bool and type(extra) is bool, "exact SOURCE mode flags")
    with loader.import_client(raw14, "/source-only-rankn-bool-clone", tag) as package:
        native_module = sys.modules[tag + "._native"]
        need(callable(package.clone) and "clone" in package.__all__,
             "existing exported public clone function")
        canonical = {tag if path == "heptatorch/__init__.py"
                     else tag + "." + path[len("heptatorch/"):-3].replace("/", ".")
                     for path in raw14}
        need(len(canonical) == 14 and len({id(sys.modules[name]) for name in canonical}) == 14
             and sys.modules[tag + ".nn.functional"] is sys.modules[tag + "._functional"],
             "complete canonical14 and original alias loaded")
        class Gate:
            def __init__(self):
                self.lock = threading.RLock()
                self.depth = 0
            def __enter__(self):
                self.lock.acquire()
                self.depth += 1
                return self
            def __exit__(self, *unused):
                self.depth -= 1
                self.lock.release()
        class Native:
            closed = False
            def __init__(self, owner):
                self.owner = owner
                self.commands = []
                self.packets = []
                self.depths = []
                self.failure = None
                self.reply = None
                self.held_released = None
            def command(self, opcode, *fields):
                command = (opcode, *fields)
                self.commands.append(command)
                self.packets.append(native_module.encode_packet([command]))
                self.depths.append(self.owner._gate.depth)
                if self.failure is not None:
                    error, self.failure = self.failure, None
                    raise error
                reply = self.reply
                self.reply = None
                if reply == "alias":
                    return package.Response(opcode, HANDLE, b"")
                if reply == "zero":
                    return package.Response(opcode, 0, b"")
                if reply == "wrong-kind":
                    return package.Response(opcode, (1 << 32) | (2 << 24) | 3, b"")
                if reply == "no-incarnation":
                    return package.Response(opcode, (1 << 24) | 3, b"")
                if reply == "payload":
                    return package.Response(opcode, RESULT, b"x")
                if reply == "released":
                    return package.Response(opcode, HANDLE + 1, b"")
                need(reply is None, "known SOURCE response plan")
                return package.Response(opcode, RESULT, b"")
        metadata_by_session = {}
        metadata_calls = {}
        def synthetic_metadata(value):
            owner = value._session
            metadata_calls[id(owner)] += 1
            need(owner._gate.depth == 1, "clone holds its gate before metadata")
            owner._handle(value)
            return metadata_by_session[id(owner)]
        package.Tensor.metadata = synthetic_metadata

        def fixture(rank, dtype, grad, empty=False):
            owner = package.TensorSession.__new__(package.TensorSession)
            owner._gate = Gate()
            owner._tensors = weakref.WeakValueDictionary()
            owner._grad_nodes = weakref.WeakValueDictionary()
            owner._requires_partial_backward = False
            owner.native = Native(owner)
            value = owner._wrap(package.Response(0, HANDLE, b""), rankn=rank > 4)
            shape = (1,) * rank
            if empty:
                shape = (0,) + shape[1:]
            metadata_by_session[id(owner)] = types.SimpleNamespace(
                shape=shape, dtype=getattr(package, dtype), requires_grad=grad)
            metadata_calls[id(owner)] = 0
            return owner, value

        def form_arguments(form):
            if form == "default":
                return (), {}
            values = {"preserve": package.preserve_format, "none": None,
                      "contiguous": package.contiguous_format,
                      "channels-last": package.channels_last,
                      "channels-last-3d": package.channels_last_3d}
            if form in values:
                return (), {"memory_format": values[form]}
            if form == "positional-preserve":
                return (package.preserve_format,), {}
            if form == "unknown-keyword":
                return (), {"unexpected": True}
            if form == "out-keyword":
                return (), {"out": None}
            if form == "invalid-format":
                return (), {"memory_format": "preserve_format"}
            raise ValueError("unknown SOURCE argument form")

        def attempt(label, owner, value, rank, dtype, grad, api, form,
                    expected, error_type=None, exact_error=None, expected_metadata=1):
            args, kwargs = form_arguments(form)
            n_commands = len(owner.native.commands)
            n_metadata = metadata_calls[id(owner)]
            found = None
            error = None
            try:
                if api == "method":
                    found = value.clone(*args, **kwargs)
                else:
                    need(api == "function", "declared public API")
                    found = package.clone(value, *args, **kwargs)
            except BaseException as caught:
                error = caught
            expected_commands = [] if expected is None else [expected]
            commands = owner.native.commands[n_commands:]
            packets = owner.native.packets[n_commands:]
            depths = owner.native.depths[n_commands:]
            need(commands == expected_commands, "exact complete command " + label)
            need(owner._gate.depth == 0 and depths == [1] * len(commands),
                 "public clone gate extent " + label)
            need(metadata_calls[id(owner)] - n_metadata == expected_metadata,
                 "exact metadata call extent " + label)
            for command, packet in zip(commands, packets):
                need(type(packet) is bytes and len(packet) == 96
                     and packet[:8] == b"HTORCH03"
                     and struct.unpack_from("<3Q", packet, 8) == (1, 96, 0)
                     and struct.unpack_from("<8Q", packet, 32)
                     == command + (0,) * (8 - len(command)),
                     "complete original encoder frame and zero padding " + label)
            if error_type is None:
                need(error is None and isinstance(found, package.Tensor)
                     and found._session is owner and found._handle == RESULT
                     and found is not value and not found._released
                     and found._rankn is (expected[0] == 185),
                     "independent correctly wrapped SOURCE reply " + label)
                outcome = {"kind": "source-reply-wrapped", "handle": found._handle,
                           "rankn": found._rankn}
            else:
                need(type(error) is error_type
                     and (exact_error is None or error is exact_error),
                     "exact original SOURCE refusal class/identity " + label)
                outcome = {"kind": "refusal", "error_type": error_type.__name__,
                           "error_message": str(error)}
            records.append({"case": label, "rank": rank, "dtype": dtype,
                            "requires_grad": grad, "api": api, "form": form,
                            "commands": [list(item) for item in commands],
                            "complete_packets_hex": [item.hex() for item in packets],
                            "metadata_calls": metadata_calls[id(owner)] - n_metadata,
                            "native_call_gate_depths": depths, "outcome": outcome})

        for rank in RANKS:
            for dtype in DTYPES:
                for grad in (False, True):
                    for api in ("method", "function"):
                        owner, value = fixture(rank, dtype, grad)
                        label = "default/rank%d/%s/grad%d/%s" % (rank, dtype, int(grad), api)
                        attempt(label, owner, value, rank, dtype, grad, api, "default",
                                expected_default(rank, dtype, grad, candidate))
        for rank in (0, 4, 5, 64):
            for api in ("method", "function"):
                for form in FORMATS:
                    owner, value = fixture(rank, "bool", False)
                    label = "explicit/rank%d/%s/%s" % (rank, api, form)
                    if form in FORMATS[5:]:
                        expected, error_type, n_metadata = None, TypeError, 0
                    elif rank > 4:
                        expected, error_type, n_metadata = None, NotImplementedError, 1
                    else:
                        format_value = {"preserve": 1, "none": 1, "contiguous": 0,
                                        "channels-last": 2, "channels-last-3d": 3}[form]
                        expected, error_type, n_metadata = (143, HANDLE, format_value), None, 1
                    attempt(label, owner, value, rank, "bool", False, api, form,
                            expected, error_type, expected_metadata=n_metadata)
        for rank in (5, 64):
            for api in ("method", "function"):
                owner, value = fixture(rank, "bool", False, empty=True)
                attempt("empty/rank%d/%s" % (rank, api), owner, value, rank, "bool",
                        False, api, "default", expected_default(rank, "bool", False, candidate))
        for lifecycle in ("released", "closed"):
            for api in ("method", "function"):
                owner, value = fixture(5, "bool", False)
                if lifecycle == "released":
                    value._released = True
                else:
                    owner.native.closed = True
                attempt("lifecycle/%s/%s" % (lifecycle, api), owner, value, 5, "bool",
                        False, api, "default", None, package.ProtocolError)
        owner, unused = fixture(5, "bool", False)
        attempt("non-tensor-input", owner, 1, 5, "bool", False, "function", "default",
                None, TypeError, expected_metadata=0)
        need(len(records) == 225, "exact shared225 SOURCE observations")

        if extra:
            need(candidate, "extra controls target only new candidate route")
            for status in (1, 2, 3, 6, 7, 8, 9):
                for api in ("method", "function"):
                    owner, value = fixture(5, "bool", False)
                    error = package.NativeError(status)
                    owner.native.failure = error
                    prefix = "native-error/%d/%s" % (status, api)
                    expected = (185, 1, 1, HANDLE)
                    attempt(prefix, owner, value, 5, "bool", False, api, "default",
                            expected, package.NativeError, exact_error=error)
                    attempt(prefix + "/next-call", owner, value, 5, "bool", False, api,
                            "default", expected)
            for reply in ("alias", "zero", "wrong-kind", "no-incarnation", "payload", "released"):
                for api in ("method", "function"):
                    owner, value = fixture(5, "bool", False)
                    if reply == "released":
                        held = owner._wrap(package.Response(0, HANDLE + 1, b""))
                        held._released = True
                        owner.native.held_released = held
                    owner.native.reply = reply
                    prefix = "malformed-reply/%s/%s" % (reply, api)
                    expected = (185, 1, 1, HANDLE)
                    attempt(prefix, owner, value, 5, "bool", False, api, "default",
                            expected, package.ProtocolError)
                    attempt(prefix + "/next-call", owner, value, 5, "bool", False, api,
                            "default", expected)
            need(len(records) == 277, "exact candidate277 SOURCE observations")
        need(len({row["case"] for row in records}) == len(records),
             "unique complete SOURCE observation labels")
        wrapped = sum(row["outcome"]["kind"] == "source-reply-wrapped" for row in records)
        refused = len(records) - wrapped
        need((wrapped, refused) == ((194, 83) if extra else (168, 57)),
             "exact declared SOURCE positive/refusal counts")
    need(not any(name == tag or name.startswith(tag + ".") for name in sys.modules),
         "complete isolated canonical14 and alias cleanup")
    return {"schema": "heptatorch.rankn-bool-public-clone.route-observations.v1",
            "candidate": candidate, "all_controls": len(records),
            "source_replies_wrapped": wrapped, "source_refusals": refused,
            "complete_canonical_module_count": 14, "original_alias_count": 1,
            "isolated_registry_cleaned": True, "controls": records,
            "synthetic_metadata_and_transport": True, "actual_HIA": False,
            "actual_Torch": False, "actual_Owner_observed": False,
            "native_numeric_qualification": False, "public_clone_numeric_qualification": False}


def verify_public_clone(before14, after14, loader, delta):
    need(type(before14) is dict and type(after14) is dict
         and set(before14) == set(after14) == set(delta["before"]) == set(delta["after"])
         and len(before14) == 14, "fixed complete before/after14")
    for path in before14:
        need(type(before14[path]) is bytes and type(after14[path]) is bytes
             and loader.identity(before14[path]) == delta["before"][path]
             and loader.identity(after14[path]) == delta["after"][path],
             "complete fixed client identity " + path)
        compile(before14[path], path, "exec", dont_inherit=True, optimize=0)
        compile(after14[path], path, "exec", dont_inherit=True, optimize=0)
    name = "heptatorch/_tensor.py"
    old, new = delta["before_method"].encode(), delta["after_method"].encode()
    need(before14[name].count(old) == after14[name].count(new) == 1
         and before14[name].replace(old, new, 1) == after14[name]
         and after14[name].replace(new, old, 1) == before14[name],
         "whole clone literal forward and inverse")
    need(all(before14[path] == after14[path] for path in before14 if path != name),
         "all thirteen other source files unchanged")
    before_bodies = loader.existing_bodies(before14)
    after_bodies = loader.existing_bodies(after14)
    target = (name, "Tensor", "clone", ())
    need(set(before_bodies) == set(after_bodies) and target in before_bodies
         and before_bodies[target] != after_bodies[target]
         and all(before_bodies[key] == after_bodies[key] for key in before_bodies if key != target),
         "only the complete Tensor.clone callable changed")
    before = exercise(before14, loader, False, "hia_bool_clone_public_before", False)
    after = exercise(after14, loader, True, "hia_bool_clone_public_after", True)
    shared_after = after["controls"][:225]
    changed = [old["case"] for old, new in zip(before["controls"], shared_after) if old != new]
    expected_changed = {"default/rank%d/bool/grad0/%s" % (rank, api)
                        for rank in (5, 32, 64) for api in ("method", "function")}
    expected_changed.update("empty/rank%d/%s" % (rank, api)
                            for rank in (5, 64) for api in ("method", "function"))
    need(len(changed) == 10 and set(changed) == expected_changed,
         "only ten declared high-rank Bool noAD default observations differ")
    mutations = [
        ("wrong-opcode", "self._session.native.command(185, 1, 1, handle)",
         "self._session.native.command(18, 1, 1, handle)"),
        ("wrong-action", "self._session.native.command(185, 1, 1, handle)",
         "self._session.native.command(185, 1, 2, handle)"),
        ("removed-dtype-gate", "len(metadata.shape) > 4 and metadata.dtype is bool_dtype",
         "len(metadata.shape) > 4 and True"),
        ("removed-grad-gate", "and not metadata.requires_grad):",
         "and True):"),
        ("expanded-low-rank-domain", "len(metadata.shape) > 4 and metadata.dtype is bool_dtype",
         "len(metadata.shape) >= 4 and metadata.dtype is bool_dtype"),
        ("incorrect-result-domain", "return self._session._wrap(row, rankn=True)",
         "return self._session._wrap(row, rankn=False)"),
        ("missing-independent-handle-check", "if row.value == handle:",
         "if False and row.value == handle:"),
    ]
    rejected = []
    for number, (label, needle, replacement) in enumerate(mutations):
        needle, replacement = needle.encode(), replacement.encode()
        need(new.count(needle) == 1, "unique mutation within complete clone method " + label)
        changed_method = new.replace(needle, replacement, 1)
        mutant = dict(after14)
        mutant[name] = after14[name].replace(new, changed_method, 1)
        compile(mutant[name], name, "exec", dont_inherit=True, optimize=0)
        try:
            exercise(mutant, loader, True, "hia_bool_clone_public_mutant_" + str(number), True)
        except ValueError as error:
            need(str(error), "actual finite mutation refusal explanation")
            rejected.append({"control": label, "error_type": type(error).__name__,
                             "error_message": str(error), "actual_call_exercised": True})
        else:
            raise ValueError("targeted clone route mutation escaped: " + label)
    return {"schema": "heptatorch.rankn-bool-public-clone.source-controls.v1",
            "status": "PASS_COMPLETE_FINITE_HIGH_RANK_BOOL_CLONE_SOURCE_ONLY",
            "complete_before": before, "complete_after": after,
            "before_total": 225, "candidate_total": 277, "whole_observation_total": 502,
            "shared_observation_total": 225, "changed_shared_observations": changed,
            "unchanged_shared_observation_total": 215,
            "candidate_extra_observation_total": 52,
            "complete_targeted_mutations": rejected,
            "all_seven_mutations_rejected": len(rejected) == 7,
            "all_fourteen_modules_compiled_and_imported": True,
            "unchanged_complete_callables": len(before_bodies) - 1,
            "changed_complete_callables": 1,
            "all_other_tensor_bytes_and_thirteen_files_unchanged": True,
            "actual_CPython_SOURCE": True,
            "synthetic_metadata_and_transport": True,
            "whole_prior_expanded_truth_SOURCE_qualification_transferred": False,
            "actual_HIA": False, "actual_Torch": False, "actual_Owner_observed": False,
            "native_numeric_qualification": False, "public_clone_numeric_qualification": False,
            "full_PyTorch_qualification": False}
