"""Execute only public dtype routing and original clone SOURCE controls; no HIA/Torch."""
import struct
import sys
import threading
import types
import weakref

DTYPES = ("float32", "float64", "int64", "bool")
ALL_DTYPES = DTYPES + ("complex64", "complex128")
CODES = {"float32": 0, "float64": 4, "int64": 2, "bool": 1}
ALIASES = {"float32": "float", "float64": "double", "int64": "long", "bool": "bool"}
HANDLE = (1 << 32) | (1 << 24) | 1
RESULT = (1 << 32) | (1 << 24) | 200


def need(value, message):
    if not value:
        raise ValueError(message)


def exercise(raw14, loader, tag):
    records = []
    with loader.import_client(raw14, "/source-only-dtype-to", tag) as package:
        native_module = sys.modules[tag + "._native"]
        canonical = {tag if path == "heptatorch/__init__.py"
                     else tag + "." + path[len("heptatorch/"):-3].replace("/", ".")
                     for path in raw14}
        need(len(canonical) == 14 and len({id(sys.modules[name]) for name in canonical}) == 14
             and sys.modules[tag + ".nn.functional"] is sys.modules[tag + "._functional"],
             "complete canonical14 and the unique original alias")
        for name in ("to", "float", "double", "long", "bool"):
            need(callable(getattr(package.Tensor, name, None)), "public dtype method " + name)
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
                self.retained = None
            def command(self, opcode, *fields):
                command = (opcode, *fields)
                self.commands.append(command)
                self.packets.append(native_module.encode_packet([command]))
                self.depths.append(self.owner._gate.depth)
                if self.failure is not None:
                    error, self.failure = self.failure, None
                    raise error
                reply, self.reply = self.reply, None
                result = {"alias": HANDLE, "zero": 0, "wrong-kind": (1 << 32) | (2 << 24) | 3,
                          "no-incarnation": (1 << 24) | 3, "released": HANDLE + 1}.get(reply, RESULT)
                need(reply in (None, "alias", "zero", "wrong-kind", "no-incarnation",
                               "payload", "released"), "declared reply case")
                return package.Response(opcode, result, b"x" if reply == "payload" else b"")
        metadata = {}
        metadata_calls = {}
        metadata_failures = {}
        def synthetic_metadata(value):
            owner = value._session
            need(owner._gate.depth == 1, "public to holds its gate before metadata")
            metadata_calls[id(owner)] += 1
            owner._handle(value)
            failure = metadata_failures.pop(id(owner), None)
            if failure is not None:
                raise failure
            return metadata[id(owner)]
        package.Tensor.metadata = synthetic_metadata

        def fixture(rank, source, grad=False, empty=False):
            owner = package.TensorSession.__new__(package.TensorSession)
            owner._gate = Gate()
            owner._tensors = weakref.WeakValueDictionary()
            owner._grad_nodes = weakref.WeakValueDictionary()
            owner._requires_partial_backward = False
            owner.native = Native(owner)
            value = owner._wrap(package.Response(0, HANDLE, b""), rankn=rank > 4)
            shape = (1,) * rank
            if empty:
                need(rank > 0, "empty fixture rank")
                shape = (0,) + shape[1:]
            metadata[id(owner)] = types.SimpleNamespace(
                shape=shape, dtype=getattr(package, source), requires_grad=grad)
            metadata_calls[id(owner)] = 0
            return owner, value

        def invoke(value, target, api):
            dtype = getattr(package, target)
            if api == "positional":
                return value.to(dtype)
            if api == "keyword":
                return value.to(dtype=dtype)
            need(api == "alias" and target in ALIASES, "declared dtype API")
            return getattr(value, ALIASES[target])()

        def attempt(label, owner, value, call, kind, target=None, error_type=None,
                    exact_error=None, expected_metadata=1, send=False):
            start = len(owner.native.commands)
            meta_start = metadata_calls[id(owner)]
            old_rankn = value._rankn
            old_handle = value._handle
            result = error = None
            try:
                result = call()
            except BaseException as caught:
                error = caught
            commands = owner.native.commands[start:]
            packets = owner.native.packets[start:]
            depths = owner.native.depths[start:]
            expected = [(60018, 1, 1, HANDLE, CODES[target], 0, 0, 0)] if send else []
            need(commands == expected, "exact dtype command words " + label)
            need(owner._gate.depth == 0 and depths == [1] * len(commands),
                 "complete dtype gate extent " + label)
            need(metadata_calls[id(owner)] - meta_start == expected_metadata,
                 "exact metadata read count " + label)
            for command, packet in zip(commands, packets):
                need(type(packet) is bytes and len(packet) == 96
                     and packet[:8] == b"HTORCH03"
                     and struct.unpack_from("<3Q", packet, 8) == (1, 96, 0)
                     and struct.unpack_from("<8Q", packet, 32) == command,
                     "complete original encoder, record, and reserved words " + label)
            need(value._handle == old_handle and value._rankn is old_rankn,
                 "input wrapper retained " + label)
            if kind == "identity":
                need(error is None and result is value and result._session is owner
                     and result._handle == HANDLE and not result._released
                     and len(owner._tensors) == 1,
                     "same-dtype returns the exact existing object and no new wrapper " + label)
                outcome = {"kind": kind, "same_object": True, "handle": HANDLE,
                           "rankn": old_rankn}
            elif kind == "conversion":
                need(error is None and isinstance(result, package.Tensor) and result is not value
                     and result._session is owner and result._handle == RESULT
                     and result._rankn is True and not result._released
                     and len(owner._tensors) == 2,
                     "complete independent rankn result wrapper " + label)
                outcome = {"kind": kind, "same_object": False, "handle": RESULT, "rankn": True}
            else:
                need(kind == "refusal" and type(error) is error_type
                     and (exact_error is None or error is exact_error),
                     "exact unmodified refusal class and instance " + label)
                outcome = {"kind": kind, "error_type": type(error).__name__,
                           "error_message": str(error),
                           "same_exception": None if exact_error is None else error is exact_error}
            records.append({"case": label, "commands": [list(x) for x in commands],
                            "complete_packets_hex": [x.hex() for x in packets],
                            "metadata_reads": expected_metadata, "gate_depths": depths,
                            "input_handle": old_handle, "input_rankn": old_rankn,
                            "outcome": outcome})

        def route(rank, source, target, grad, api, empty, group):
            owner, value = fixture(rank, source, grad, empty)
            same = source == target
            allowed = source in DTYPES and target in DTYPES and not grad
            kind = "identity" if same else "conversion" if allowed else "refusal"
            label = "%s/rank%d/%s/%s/grad%d/%s" % (
                group, rank, source, target, int(grad), api)
            attempt(label, owner, value, lambda: invoke(value, target, api), kind,
                    target=target, error_type=NotImplementedError if kind == "refusal" else None,
                    send=kind == "conversion")

        for rank in (0, 1, 4, 5, 64):
            for source in DTYPES:
                for target in DTYPES:
                    for api in ("positional", "keyword", "alias"):
                        route(rank, source, target, False, api, False, "real")
        for rank in (0, 5):
            for source in ("float32", "float64"):
                for target in DTYPES:
                    for api in ("positional", "keyword", "alias"):
                        route(rank, source, target, True, api, False, "autograd")
        for rank in (0, 5):
            for source in ("complex64", "complex128"):
                for target in ALL_DTYPES:
                    for api in ("positional", "keyword"):
                        route(rank, source, target, False, api, False, "complex")
                for target in DTYPES:
                    route(rank, source, target, False, "alias", False, "complex")
        for rank in (1, 5, 64):
            for source in DTYPES:
                for target in DTYPES:
                    for api in ("positional", "keyword", "alias"):
                        route(rank, source, target, False, api, True, "empty")
        need(len(records) == 496, "all 496 finite dtype routes including identities and refusals")

        invalid = [
            ("missing-dtype", lambda v: v.to()),
            ("two-positional", lambda v: v.to(package.float32, False)),
            ("duplicate-dtype", lambda v: v.to(package.float32, dtype=package.float32)),
            ("copy-argument", lambda v: v.to(package.float32, copy=False)),
            ("non-blocking-argument", lambda v: v.to(package.float32, non_blocking=False)),
            ("device-argument", lambda v: v.to(dtype=package.float32, device=None)),
            ("format-argument", lambda v: v.to(package.float32, memory_format=package.preserve_format)),
            ("other-argument", lambda v: v.to(other=v)),
            ("unexpected-argument", lambda v: v.to(package.float32, unknown=None)),
        ]
        invalid.extend(("dtype-" + label, lambda v, x=x: v.to(x))
                       for label, x in (("none", None), ("integer", 0), ("bool", False),
                                        ("float", 0.0), ("string", "float32"), ("class", package.DType),
                                        ("object", object())))
        for alias in ALIASES.values():
            invalid.append((alias + "-positional", lambda v, name=alias: getattr(v, name)(None)))
            invalid.append((alias + "-format", lambda v, name=alias: getattr(v, name)(
                memory_format=package.preserve_format)))
        need(len(invalid) == 24, "24 rejected unsupported argument forms")
        for label, call in invalid:
            owner, value = fixture(5, "int64")
            attempt("arguments/" + label, owner, value, lambda: call(value), "refusal",
                    error_type=TypeError, expected_metadata=0)

        for lifecycle in ("released", "closed"):
            for api in ("positional", "keyword", "alias"):
                owner, value = fixture(5, "int64")
                if lifecycle == "released":
                    value._released = True
                else:
                    owner.native.closed = True
                attempt("lifecycle/" + lifecycle + "/" + api, owner, value,
                        lambda: invoke(value, "float32", api), "refusal",
                        error_type=package.ProtocolError, expected_metadata=0)
        for status in (1, 7, 9):
            for api in ("positional", "keyword", "alias"):
                owner, value = fixture(5, "int64")
                error = package.NativeError(status)
                owner.native.failure = error
                prefix = "native-error/%d/%s" % (status, api)
                attempt(prefix, owner, value, lambda: invoke(value, "float32", api), "refusal",
                        target="float32", error_type=package.NativeError, exact_error=error, send=True)
                attempt(prefix + "/next-call", owner, value, lambda: invoke(value, "float32", api),
                        "conversion", target="float32", send=True)
        for reply in ("alias", "zero", "wrong-kind", "no-incarnation", "payload", "released"):
            owner, value = fixture(5, "int64")
            if reply == "released":
                held = owner._wrap(package.Response(0, HANDLE + 1, b""))
                held._released = True
                owner.native.retained = held
            owner.native.reply = reply
            prefix = "malformed-reply/" + reply
            attempt(prefix, owner, value, lambda: value.float(), "refusal", target="float32",
                    error_type=package.ProtocolError, send=True)
            if reply == "released":
                owner._tensors.pop(HANDLE + 1)
                owner.native.retained = None
            attempt(prefix + "/next-call", owner, value, lambda: value.float(), "conversion",
                    target="float32", send=True)
        for status in (1, 7):
            owner, value = fixture(5, "int64")
            error = package.NativeError(status)
            metadata_failures[id(owner)] = error
            attempt("metadata-error/%d" % status, owner, value, lambda: value.float(), "refusal",
                    error_type=package.NativeError, exact_error=error)
        need(len(records) == 558 and len({x["case"] for x in records}) == 558,
             "complete 558 unique SOURCE dtype observations")
        counts = {kind: sum(x["outcome"]["kind"] == kind for x in records)
                  for kind in ("identity", "conversion", "refusal")}
        need(counts == {"identity": 116, "conversion": 303, "refusal": 139},
             "fixed dtype SOURCE population")
    need(not any(name == tag or name.startswith(tag + ".") for name in sys.modules),
         "complete canonical14/alias registry cleanup")
    return {"schema": "heptatorch.dtype-to.public-route-observations.v1",
            "all_controls": len(records), "counts": counts, "controls": records,
            "complete_canonical_module_count": 14, "original_alias_count": 1,
            "isolated_registry_cleaned": True, "synthetic_metadata_and_transport": True,
            "actual_HIA": False, "actual_Torch": False, "actual_Owner_observed": False,
            "native_numeric_qualification": False, "full_PyTorch_qualification": False}


def verify_dtype_to(before14, after14, loader, delta, clone_controls, original_clone_report):
    need(type(before14) is dict and type(after14) is dict and len(before14) == 14
         and set(before14) == set(after14) == set(delta["before"]) == set(delta["after"]),
         "complete before and after client14")
    for path in before14:
        need(type(before14[path]) is bytes and type(after14[path]) is bytes
             and loader.identity(before14[path]) == delta["before"][path]
             and loader.identity(after14[path]) == delta["after"][path],
             "whole fourteen-file identities " + path)
        compile(before14[path], path, "exec", dont_inherit=True, optimize=0)
        compile(after14[path], path, "exec", dont_inherit=True, optimize=0)
    name = "heptatorch/_tensor.py"
    need(delta["target"] == name and len(delta["edits"]) == 1, "single pure insertion")
    edit = delta["edits"][0]
    old, new = edit["before"].encode(), edit["after"].encode()
    need(before14[name].count(old) == after14[name].count(new) == 1
         and before14[name].replace(old, new, 1) == after14[name]
         and after14[name].replace(new, old, 1) == before14[name]
         and all(before14[p] == after14[p] for p in before14 if p != name),
         "whole forward/reverse literal and thirteen unchanged modules")
    original = loader.existing_bodies(before14)
    current = loader.existing_bodies(after14)
    added = {(name, "Tensor", method, ()) for method in ("to", "float", "double", "long", "bool")}
    need(set(current) == set(original) | added and not set(original) & added
         and all(current[key] == original[key] for key in original),
         "only five new complete methods; all original complete callables retained")
    prior = original_clone_report["complete_controls"]
    need(prior["whole_observation_total"] == 502
         and prior["all_seven_mutations_rejected"] is True
         and prior["actual_HIA"] is False and prior["actual_Torch"] is False,
         "same execution complete original clone 502/7")
    preserved = clone_controls.exercise(
        after14, loader, True, "hia_dtype_to_preserved_clone", True)
    need(preserved == prior["complete_after"], "all277 original candidate clone observations equal")
    result = exercise(after14, loader, "hia_dtype_to_candidate")
    mutations = [
        ("wrong-opcode", "60018, 1, 1, handle, dtype.value, 0, 0, 0",
         "185, 1, 1, handle, dtype.value, 0, 0, 0"),
        ("wrong-version", "60018, 1, 1, handle, dtype.value, 0, 0, 0",
         "60018, 0, 1, handle, dtype.value, 0, 0, 0"),
        ("wrong-target", "60018, 1, 1, handle, dtype.value, 0, 0, 0",
         "60018, 1, 1, handle, 2, 0, 0, 0"),
        ("wrong-layout", "60018, 1, 1, handle, dtype.value, 0, 0, 0",
         "60018, 1, 1, handle, dtype.value, 1, 0, 0"),
        ("missing-autograd-refusal", "if metadata.requires_grad:", "if False:"),
        ("lost-identity", "if dtype is metadata.dtype:", "if False:"),
        ("wrong-result-domain", "return self._session._wrap(row, rankn=True)",
         "return self._session._wrap(row, rankn=False)"),
        ("accepted-alias-reply", "if row.value == handle:", "if False:"),
        ("wrong-float-alias", "return self.to(float32)", "return self.to(float64)"),
        ("removed-dtype-domain", "if metadata.dtype not in supported or dtype not in supported:",
         "if False:"),
    ]
    rejected = []
    for number, (label, needle, replacement) in enumerate(mutations):
        needle, replacement = needle.encode(), replacement.encode()
        need(new.count(needle) == 1, "unique targeted new-method mutation " + label)
        mutant = dict(after14)
        mutant[name] = after14[name].replace(new, new.replace(needle, replacement, 1), 1)
        compile(mutant[name], name, "exec", dont_inherit=True, optimize=0)
        try:
            exercise(mutant, loader, "hia_dtype_to_mutant_" + str(number))
        except ValueError as error:
            need(str(error), "complete executed mutation failure")
            rejected.append({"control": label, "error_type": type(error).__name__,
                             "error_message": str(error), "actual_call_exercised": True})
        else:
            raise ValueError("dtype mutation escaped: " + label)
    return {"schema": "heptatorch.dtype-to.public-source-controls.v1",
            "status": "PASS_COMPLETE_DTYPE_TO_PUBLIC_SOURCE_ONLY",
            "complete_dtype_controls": result,
            "complete_preserved_clone_controls": preserved,
            "original_clone_observations": 502, "preserved_clone_observations": 277,
            "dtype_observations": 558, "whole_observation_total": 1337,
            "complete_targeted_mutations": rejected,
            "all_ten_mutations_rejected": len(rejected) == 10,
            "all_fourteen_modules_compiled_and_imported": True,
            "unchanged_complete_callables": len(original), "added_complete_callables": 5,
            "all_other_tensor_bytes_and_thirteen_files_unchanged": True,
            "actual_CPython_SOURCE": True, "synthetic_metadata_and_transport": True,
            "actual_HIA": False, "actual_Torch": False, "actual_Owner_observed": False,
            "native_numeric_qualification": False, "full_PyTorch_qualification": False}
