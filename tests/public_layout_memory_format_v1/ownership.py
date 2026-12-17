"""Additional actual static-type/context controls; original dtype controls stay required.

Every native callback keeps its complete real request/result journal. These
are ordinary host allocation/reference controls, not independent Torch rows.
"""
import copy
import gc
import json
from pathlib import Path
import sys
import weakref

def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def gc_complete():
    need(gc.isenabled() and gc.get_debug() == 0, "ordinary enabled CPython cyclic collection")
    return [gc.collect() for _ in range(3)]


def mapped(library):
    raw = Path("/proc/self/maps").read_bytes()
    lines = [line for line in raw.decode("utf-8").splitlines()
             if str(library) in line]
    return raw, lines


def creation_metadata(namespace):
    groups = namespace._value_adapter.values(namespace)
    names = []
    for family, values in enumerate(groups):
        for scalar, value in enumerate(values):
            text = repr(value)
            need(text.startswith("torch."), "native qualified representation identifies its primary binding")
            primary = text[6:]
            need(getattr(namespace, primary) is value, "actual primary binding owns the actual value")
            aliases = [key for key, selected in vars(namespace).items()
                       if selected is value and key != primary]
            need(len(aliases) <= 1, "the fixed current value core has at most one alias")
            names.append(dict(family=family, value=scalar, primary=primary,
                              alias=aliases[0] if aliases else ""))
    complete = 2 + sum(4 + len(row["primary"].encode("ascii")) +
                       len(row["alias"].encode("ascii")) for row in names)
    need(complete > 128, "the entire native creation callback census includes its final boundary")
    return names, complete


def partial(adapter, namespace, observer, dtypes):
    native = namespace._native
    native.case(10000)
    first_plan = native._index
    names, complete = creation_metadata(namespace)
    plan = dict(first=first_plan, after=native._index)
    points = (1, 2, 17, 64, 128, complete)
    need(len(set(points)) == 6, "six distinct original-exception creation boundaries")
    rows = []
    class StopDuringCreation:
        def __init__(self, at, error):
            self.at, self.error, self.calls = at, error, 0
        def __call__(self, *args):
            self.calls += 1
            if self.calls == self.at:
                raise self.error
            return native(*args)
    for index, at in enumerate(points):
        native.case(10001 + index)
        first = native._index
        marker = RuntimeError("original layout/memory-format creation exception " + str(at))
        backend = StopDuringCreation(at, marker)
        retained = weakref.ref(backend)
        try:
            adapter.create(backend)
        except RuntimeError as error:
            need(error is marker and backend.calls == at,
                 "the exact original callback exception survives all partial C-API cleanup")
            actual = observer.exception_record(error, dtypes)
        else:
            raise ValueError("partial value creation failed to propagate its original exception")
        need(native._index - first == at - 1 and not native._closed,
             "only fully completed pre-refusal callbacks entered HIA")
        row = dict(index=index, fail_at_actual_callback=at,
            original_exception_identity_preserved=True, exception=actual,
            actual_completed_HIA_callbacks=at-1,
            trace_extent=dict(first=first, after=native._index))
        del backend, marker
        row["collections"] = gc_complete()
        need(retained() is None and not native._closed,
             "the failed private context/tuple/value graph released its callback owner")
        row["partial_backend_released"] = True
        rows.append(row)
    host = []
    for name, call in (("noncallable-backend", lambda: adapter.create(object())),
                       ("wrong-context", lambda: adapter.values(object())),
                       ("wrong-value-owner", lambda: adapter.owner(object()))):
        first = native._index
        try:
            call()
        except TypeError as error:
            host.append(dict(name=name, exception=observer.exception_record(error, dtypes)))
        else:
            raise ValueError("wrong ordinary host object was not refused")
        need(native._index == first, "host association refusals do not enter HIA")
    return dict(schema="heptatorch.public-layout-memory-format.partial-construction.v1",
        complete_actual_native_names=names, planning_trace=plan,
        complete_successful_creation_metadata_calls=complete, failures=rows, context_controls=host,
        complete_partial_failure_controls=6, complete_host_context_controls=3,
        actual_HIA_callbacks=sum(row["actual_completed_HIA_callbacks"] for row in rows),
        all_original_exception_identities_preserved=True, all_partial_backend_references_released=True,
        controls_are_host_C_API_infrastructure=True, controls_are_Torch_observations=False,
        original_dtype_partial_controls_replaced=False)


def open_namespace(directory, bridge, serialization, options):
    namespace = bridge.load(options["library"], adapter=options["adapter"],
        adapter_sha256=options["adapter_sha256"], sha256=options["sha256"],
        trace=directory / "value-calls.raw", close_report=directory / "value-close.json")
    serialization.attach(namespace, upstream_source=options["serialization_source"],
                         upstream_identity=options["serialization_source_identity"])
    return namespace


def close_record(directory):
    path = directory / "value-close.json"
    need(path.is_file(), "the actual backend wrote its full close receipt")
    row = json.loads(path.read_bytes())
    need(row["schema"] == "heptatorch.public-layout-memory-format.native-lifetime.v1"
         and row["status"] == "CLOSED_COMPLETE_REAL_NATIVE_VALUE_HANDLE"
         and row["actual_dlopen_calls"] == row["actual_dlclose_calls"] == 1
         and row["actual_dlsym_export_calls"] == 2
         and row["raw_values_modified"] is False,
         "one exact actual handle, two bound exports and no rewritten native words")
    return row


def retained_owner(mode, directory, bridge, serialization, options):
    directory.mkdir()
    before, lines = mapped(options["library"])
    need(not lines, "the prior static-type test left no actual HIA mapping")
    (directory / "maps-before.txt").write_bytes(before)
    namespace = open_namespace(directory, bridge, serialization, options)
    symbols = {name: bridge.ctypes.cast(function, bridge.ctypes.c_void_p).value
               for name, function in zip(bridge.VALUE_SYMBOLS, namespace._native._functions)}
    namespace._native.case(20000 + (
        "layout-instance", "memory-instance", "bound-memory-reducer", "layout-getter").index(mode))
    native_ref, context_ref = weakref.ref(namespace._native), weakref.ref(namespace)
    if mode == "layout-instance":
        owner = namespace._canonical_values[0][0]
    elif mode == "memory-instance":
        owner = namespace._canonical_values[1][0]
    elif mode == "bound-memory-reducer":
        owner = namespace._canonical_values[1][0].__reduce__
    else:
        need(mode == "layout-getter", "all strong retained-owner modes are explicit")
        owner = namespace.serialization._get_layout
    loaded, lines = mapped(options["library"])
    need(lines, "the actual HIA image is mapped for the live object graph")
    (directory / "maps-loaded.txt").write_bytes(loaded)
    del namespace
    first_collections = gc_complete()
    need(context_ref() is not None and native_ref() is not None and not native_ref()._closed
         and not (directory / "value-close.json").exists(),
         "a real retained instance/bound method/getter keeps its exact context/backend alive")
    def use():
        context = context_ref()
        first = context._native._index
        if mode == "layout-instance":
            need(owner is context._canonical_values[0][0], "retained layout is the original canonical object")
            result = dict(repr=repr(owner), canonical_identity=True)
        elif mode == "memory-instance":
            need(owner is context._canonical_values[1][0], "retained memory-format is the canonical object")
            result = dict(repr=repr(owner), reduction=owner.__reduce__(), canonical_identity=True)
        elif mode == "bound-memory-reducer":
            value = context._canonical_values[1][0]
            result = dict(reduction=owner(), repr=repr(value),
                          canonical_identity=owner.__self__ is value)
        else:
            value = context._canonical_values[0][0]
            text = str(value)
            result = dict(repr=text, canonical_identity=owner(text) is value,
                          per_context_getter=owner is context.serialization._get_layout)
        result["trace_extent"] = dict(first=first, after=context._native._index)
        need(result["canonical_identity"] is True and result["trace_extent"]["after"] > first,
             "retained-owner use made real post-GC HIA value calls")
        return result
    actual = use()
    del use
    kept, lines = mapped(options["library"])
    need(lines, "the complete retained-owner use kept its actual image loaded")
    (directory / "maps-retained-owner.txt").write_bytes(kept)
    del owner
    last_collections = gc_complete()
    need(context_ref() is None and native_ref() is None,
         "the entire context/backend graph is collected after its final real owner disappears")
    close = close_record(directory)
    after, lines = mapped(options["library"])
    need(not lines, "no actual HIA mapping remains after this complete graph is released")
    (directory / "maps-after.txt").write_bytes(after)
    result = dict(schema="heptatorch.public-layout-memory-format.retained-owner.v1",
        mode=mode, actual=actual, loaded_symbol_addresses=symbols,
        first_collections=first_collections, last_collections=last_collections,
        survives_namespace_drop_and_GC=True, complete_context_and_backend_released=True,
        native_close=close, controls_are_host_C_API_infrastructure=True,
        static_type_or_immortal_refcount_parity_qualified=False)
    (directory / "report.json").write_text(json.dumps(result, sort_keys=True,
        separators=(",", ":"), allow_nan=False)+"\n")
    return result


def backend_independent_owner(mode, directory, bridge, serialization, options):
    directory.mkdir()
    before, lines = mapped(options["library"])
    need(not lines, "fresh backend-independent static-type control")
    (directory / "maps-before.txt").write_bytes(before)
    namespace = open_namespace(directory, bridge, serialization, options)
    symbols = {name: bridge.ctypes.cast(function, bridge.ctypes.c_void_p).value
               for name, function in zip(bridge.VALUE_SYMBOLS, namespace._native._functions)}
    namespace._native.case(21000 + ("layout-type", "memory-type", "memory-descriptor").index(mode))
    native_ref, context_ref = weakref.ref(namespace._native), weakref.ref(namespace)
    if mode == "layout-type":
        owner = namespace.layout
    elif mode == "memory-type":
        owner = namespace.memory_format
    else:
        need(mode == "memory-descriptor", "three explicit backend-independent owner kinds")
        owner = vars(namespace.memory_format)["__reduce__"]
    loaded, lines = mapped(options["library"])
    need(lines, "actual image loaded for initial context")
    (directory / "maps-loaded.txt").write_bytes(loaded)
    del namespace
    collected = gc_complete()
    need(context_ref() is None and native_ref() is None,
         "a shared static type/unbound descriptor owns no particular private backend")
    close = close_record(directory)
    raw_before_use = (directory / "value-calls.raw").read_bytes()
    try:
        if mode == "memory-descriptor":
            owner(object())
        else:
            owner()
    except TypeError as error:
        actual_error = dict(type=dict(module=type(error).__module__, name=type(error).__name__),
                            message=str(error), repr=repr(error), args_repr=repr(error.args))
    else:
        raise ValueError("an uninstantiable static type or wrong descriptor receiver was accepted")
    need((directory / "value-calls.raw").read_bytes() == raw_before_use,
         "backend-independent type/descriptor use makes no call to a released native handle")
    after, lines = mapped(options["library"])
    need(not lines, "ordinary surviving static-type use needs no old native image")
    (directory / "maps-after.txt").write_bytes(after)
    result = dict(schema="heptatorch.public-layout-memory-format.backend-independent-owner.v1",
        mode=mode, loaded_symbol_addresses=symbols, collections=collected,
        complete_context_and_backend_released=True,
        type_or_descriptor_remains_usable=True, actual_host_exception=actual_error,
        native_close=close, controls_are_host_C_API_infrastructure=True,
        old_heap_dtype_lifetime_contract_relabelled=False)
    (directory / "report.json").write_text(json.dumps(result, sort_keys=True,
        separators=(",", ":"), allow_nan=False)+"\n")
    return result


def isolated_contexts(directory, bridge, serialization, options):
    directory.mkdir()
    first_directory, second_directory = directory / "first", directory / "second"
    first_directory.mkdir()
    second_directory.mkdir()
    before, lines = mapped(options["library"])
    need(not lines, "fresh two-context actual native lifetime")
    (directory / "maps-before.txt").write_bytes(before)
    first = open_namespace(first_directory, bridge, serialization, options)
    second = open_namespace(second_directory, bridge, serialization, options)
    symbols = {name: {symbol: bridge.ctypes.cast(function, bridge.ctypes.c_void_p).value
                     for symbol, function in zip(bridge.VALUE_SYMBOLS, namespace._native._functions)}
               for name, namespace in (("first", first), ("second", second))}
    loaded, lines = mapped(options["library"])
    need(lines, "both real context handles own the same actually mapped HIA image")
    (directory / "maps-loaded.txt").write_bytes(loaded)
    first._native.case(22000)
    second._native.case(22001)
    weak_first, weak_second = weakref.ref(first), weakref.ref(second)
    weak_native_first, weak_native_second = weakref.ref(first._native), weakref.ref(second._native)
    need(first.layout is second.layout and first.memory_format is second.memory_format
         and first is not second and first._native is not second._native,
         "shared static types contain no per-context backend state")
    need(first.serialization._get_layout is not second.serialization._get_layout
         and first.serialization._get_layout.cache is not second.serialization._get_layout.cache,
         "each actual context retains its independent complete original layout cache")
    need(all(left is not right for group_a, group_b in
             zip(first._canonical_values, second._canonical_values)
             for left, right in zip(group_a, group_b)),
         "all canonical objects are distinct across complete private contexts")
    def exercise():
        left, right = first._canonical_values[0][0], second._canonical_values[0][0]
        need(first._value_adapter.owner(left) is first
             and first._value_adapter.owner(right) is second
             and second._value_adapter.owner(left) is first,
             "the actual receiver, not an adapter/type global, selects its original owner")
        a0, b0 = first._native._index, second._native._index
        text_right = repr(right)
        need(first._native._index == a0 and second._native._index > b0,
             "a shared static repr slot calls only the receiver's own native backend")
        old_torch = sys.modules.get("torch")
        old_serialization = sys.modules.get("torch.serialization")
        with serialization.installed(first):
            need(sys.modules["torch"] is first and copy.copy(left) is left,
                 "the first public layout copy uses its actual canonical cache")
            with serialization.installed(second):
                need(sys.modules["torch"] is second and copy.copy(right) is right
                     and copy.copy(left) is left,
                     "nested registration and cross-context copy never substitute another canonical value")
            need(sys.modules["torch"] is first and copy.deepcopy(left) is left,
                 "leaving the nested scope restores the exact prior context")
        need(sys.modules.get("torch") is old_torch
             and sys.modules.get("torch.serialization") is old_serialization,
             "both public module slots are restored after nested ordinary copies")
        marker = RuntimeError("original private serialization scope exception")
        try:
            with serialization.installed(first):
                raise marker
        except RuntimeError as error:
            need(error is marker, "scope cleanup preserves the exact original exception")
        else:
            raise ValueError("the original scope exception was not propagated")
        need(sys.modules.get("torch") is old_torch
             and sys.modules.get("torch.serialization") is old_serialization,
             "every module/reducer entry is restored on the exceptional exit")
        return dict(shared_types=True, distinct_contexts=True, distinct_all_canonical_values=True,
            receiver_exact_owner=True, independent_caches=True, nested_scope_restored=True,
            original_scope_exception_identity_preserved=True, cross_context_copy_identity_preserved=True,
            first_trace_extent=dict(first=a0, after=first._native._index),
            second_trace_extent=dict(first=b0, after=second._native._index),
            actual_second_repr=text_right)
    actual = exercise()
    scope_custody = dict(first=list(first._serialization_scope_custody),
                         second=list(second._serialization_scope_custody))
    need(len(scope_custody["first"]) == 2 and len(scope_custody["second"]) == 1,
         "complete nested and exceptional three-module scope custody is retained")
    del exercise
    # Keeping this type must not keep the first instance graph. The second
    # context remains a real, independent owner of a second dlopen reference.
    held_type = first.layout
    del first
    first_collections = gc_complete()
    need(weak_first() is None and weak_native_first() is None
         and weak_second() is second and weak_native_second() is second._native
         and not second._native._closed and held_type is second.layout,
         "the first backend is released independently while the second actual context survives")
    first_close = close_record(first_directory)
    first_after, lines = mapped(options["library"])
    need(lines, "the second real native handle still owns the shared image mapping")
    (directory / "maps-after-first-close.txt").write_bytes(first_after)
    first_index = second._native._index
    after_other_close = repr(second._canonical_values[0][0])
    need(second._native._index > first_index,
         "the second context still makes actual calls after the other handle was closed")
    del held_type, second
    last_collections = gc_complete()
    need(weak_second() is None and weak_native_second() is None,
         "the final independent context/backend graph also fully collects")
    second_close = close_record(second_directory)
    after, lines = mapped(options["library"])
    need(not lines, "both real native handles have released the complete image")
    (directory / "maps-after.txt").write_bytes(after)
    result = dict(schema="heptatorch.public-layout-memory-format.context-isolation.v1",
        actual=actual, loaded_symbol_addresses=symbols,
        complete_serialization_scope_custody=scope_custody,
        first_collections=first_collections, last_collections=last_collections,
        complete_first_context_released_with_second_alive=True,
        complete_second_context_and_backend_released=True,
        actual_second_repr_after_first_close=after_other_close,
        native_closes=[first_close, second_close],
        actual_dlopen_calls=2, actual_dlclose_calls=2, actual_dlsym_export_calls=4,
        controls_are_host_C_API_infrastructure=True)
    (directory / "report.json").write_text(json.dumps(result, sort_keys=True,
        separators=(",", ":"), allow_nan=False)+"\n")
    return result


def lifetimes(directory, bridge, serialization, options):
    directory = Path(directory)
    directory.mkdir()
    retained = [retained_owner(mode, directory / mode, bridge, serialization, options)
                for mode in ("layout-instance", "memory-instance",
                             "bound-memory-reducer", "layout-getter")]
    independent = [backend_independent_owner(mode, directory / mode, bridge, serialization, options)
                   for mode in ("layout-type", "memory-type", "memory-descriptor")]
    isolation = isolated_contexts(directory / "two-contexts", bridge, serialization, options)
    return dict(schema="heptatorch.public-layout-memory-format.lifetime-controls.v1",
        retained_owner_modes=4, backend_independent_owner_modes=3, isolation_contexts=2,
        complete_retained_owner_records=retained, complete_independent_owner_records=independent,
        complete_isolation_record=isolation,
        actual_CPython_contexts=9, actual_dlopen_calls=9, actual_dlclose_calls=9,
        actual_dlsym_export_calls=18, controls_are_host_C_API_infrastructure=True,
        original_complete_dtype_lifetime_controls_replaced=False,
        every_actual_original_type_backend_relationship_retained=True,
        static_type_or_immortal_refcount_parity_qualified=False,
        pure_HIA_CPython_frontend_qualified=False)
