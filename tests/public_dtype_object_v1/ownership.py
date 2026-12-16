"""Actual host-ownership controls for the documented CPython object adapter.

These are transport/lifetime controls, not native tensor observations or claims
about Torch's static or immortal objects. Every actual HIA word remains in the
ordinary object journal and is independently compared to the actual references.
"""
import gc
import json
from pathlib import Path
import weakref


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def gc_complete():
    need(gc.isenabled() and gc.get_debug() == 0, "ordinary enabled CPython cyclic collection")
    return [gc.collect() for _ in range(3)]


def partial(adapter, namespace, codec):
    native = namespace._native
    rows = namespace._argument_scope._ROWS
    complete = sum(2 + len(primary) + len(alias) for _, primary, alias, _ in rows)
    points = (1, 2, 17, 128, 256, complete)
    need(len(set(points)) == 6 and complete > 256, "six distinct actual metadata construction boundaries")
    result = []
    class StopDuringCreation:
        def __init__(self, at, error):
            self.at, self.error, self.calls = at, error, 0
        def __call__(self, *args):
            self.calls += 1
            if self.calls == self.at:
                raise self.error
            return native(*args)
    for index, at in enumerate(points):
        native.case(10000 + index)
        first = native._object_index
        marker = RuntimeError("original partial object construction exception " + str(at))
        backend = StopDuringCreation(at, marker)
        retained = weakref.ref(backend)
        try:
            adapter.create(backend)
        except RuntimeError as error:
            need(error is marker and backend.calls == at,
                 "the original backend exception object survives complete partial C-API cleanup")
            actual = codec.exception_record(error, ())
        else:
            raise ValueError("partial construction did not propagate its original exception")
        need(native._object_index - first == at - 1 and not native._closed,
             "only the callbacks completed before the actual refusal entered HIA")
        record = dict(index=index, fail_at_actual_callback=at, original_exception_identity_preserved=True,
            exception=actual, actual_completed_HIA_callbacks=at-1,
            trace_extent=dict(first=first, after=native._object_index))
        del backend, marker
        record["collections"] = gc_complete()
        need(retained() is None and not native._closed,
             "failed partial module/type/singleton graph releases its backend while the outer native owner survives")
        record["partial_backend_released"] = True
        result.append(record)
    errors = []
    for name, function in (("noncallable-backend", lambda: adapter.create(object())),
                           ("wrong-context", lambda: adapter.values(object()))):
        first = native._object_index
        try:
            function()
        except TypeError as error:
            errors.append(dict(name=name, exception=codec.exception_record(error, ())))
        else:
            raise ValueError("ordinary C-API context validation did not reject its wrong host object")
        need(native._object_index == first, "host context controls make no native dtype call")
    return dict(schema="heptatorch.public-dtype-object.partial-construction.v1",
        complete_successful_creation_metadata_calls=complete, failures=result, context_controls=errors,
        complete_partial_failure_controls=6, complete_host_context_controls=2,
        actual_HIA_callbacks=sum(row["actual_completed_HIA_callbacks"] for row in result),
        all_original_exception_identities_preserved=True, all_partial_backend_references_released=True,
        controls_are_host_C_API_infrastructure=True, controls_are_Torch_observations=False)


def mapped(library):
    raw = Path("/proc/self/maps").read_bytes()
    lines = [line for line in raw.decode("utf-8").splitlines()
             if str(library) in line]
    return raw, lines


def surviving_owner(mode, directory, bridge, options, codec):
    """The local function returns no strong owner of its tested object graph."""
    directory.mkdir()
    library = options["library"]
    before, lines = mapped(library)
    need(not lines, "the prior object graph released every actual HIA mapping")
    (directory / "maps-before.txt").write_bytes(before)
    namespace = bridge.load(library, call_adapter=options["call_adapter"],
        call_adapter_sha256=options["call_adapter_sha256"],
        object_adapter=options["object_adapter"],
        object_adapter_sha256=options["object_adapter_sha256"], sha256=options["sha256"],
        trace=directory / "native-calls.raw", object_trace=directory / "object-calls.raw",
        close_report=directory / "native-close.json")
    namespace._native.case(20000 + ("instance", "type", "descriptor", "bound-method").index(mode))
    native_ref, context_ref = weakref.ref(namespace._native), weakref.ref(namespace)
    if mode == "instance":
        owner = namespace.float32
    elif mode == "type":
        owner = namespace.dtype
    elif mode == "descriptor":
        owner = vars(namespace.dtype)["itemsize"]
    else:
        need(mode == "bound-method", "all surviving-owner modes are explicit")
        owner = namespace.float32.to_real
    addresses = {name: bridge.ctypes.cast(function, bridge.ctypes.c_void_p).value
        for name, function in zip(tuple(namespace._argument_scope._SYMBOLS)+bridge.OBJECT_SYMBOLS,
            namespace._native._functions+namespace._native._object_functions)}
    loaded, lines = mapped(library)
    need(lines, "actual mapped HIA library while the new object graph is live")
    (directory / "maps-loaded.txt").write_bytes(loaded)
    del namespace
    first_collection = gc_complete()
    need(context_ref() is not None and native_ref() is not None
         and not native_ref()._closed and not (directory / "native-close.json").exists(),
         "a surviving instance, type, descriptor or bound method retains its module and native backend")
    def use():
        context = context_ref()
        dtype = context.float32
        if mode == "instance":
            need(owner is dtype, "the retained object remains the actual canonical singleton")
            observed = dict(repr=repr(owner), reduction=owner.__reduce__(),
                property=codec.returned(owner.itemsize, ()), conversion_identity=owner.to_real() is dtype)
        elif mode == "type":
            need(owner is context.dtype and type(dtype) is owner,
                 "the retained type owns its original context and canonical objects")
            observed = dict(property=codec.returned(vars(owner)["itemsize"].__get__(dtype, owner), ()),
                reduction=dtype.__reduce__(), conversion_identity=dtype.to_real() is dtype)
        elif mode == "descriptor":
            need(owner is vars(context.dtype)["itemsize"], "the retained descriptor still belongs to its original type")
            observed = dict(property=codec.returned(owner.__get__(dtype, context.dtype), ()),
                reduction=dtype.__reduce__(), conversion_identity=dtype.to_real() is dtype)
        else:
            observed = dict(conversion_identity=owner() is dtype, reduction=dtype.__reduce__(),
                property=codec.returned(dtype.itemsize, ()))
        need(observed["conversion_identity"] is True,
             "a conversion returns a new reference to the still-live canonical object")
        return observed
    actual = use()
    del use
    held, lines = mapped(library)
    need(lines and context_ref() is not None and native_ref() is not None,
         "retained-owner methods actually called the still-mapped HIA image after collection")
    (directory / "maps-retained-owner.txt").write_bytes(held)
    del owner
    last_collection = gc_complete()
    need(context_ref() is None and native_ref() is None,
         "after the last external owner disappears, the complete module/type/object/backend graph is collectable")
    close_path = directory / "native-close.json"
    need(close_path.is_file(), "actual finalizer wrote its complete ordinary close receipt")
    close = json.loads(close_path.read_bytes())
    need(close["status"] == "CLOSED_COMPLETE_REAL_NATIVE_DTYPE_HANDLE"
         and close["actual_dlopen_calls"] == close["actual_dlclose_calls"] == 1
         and close["actual_dlsym_export_calls"] == 7 and close["actual_native_calls"] == 0,
         "ordinary graph collection completed its exact one native handle lifetime")
    after, lines = mapped(library)
    need(not lines, "no real native mapping remains after all graph owners are released")
    (directory / "maps-after.txt").write_bytes(after)
    result = dict(schema="heptatorch.public-dtype-object.surviving-owner.v1",
        mode=mode, actual=actual, loaded_symbol_addresses=addresses,
        first_collections=first_collection, last_collections=last_collection,
        survived_namespace_reference_drop=True, survived_collection_with_external_owner=True,
        complete_context_and_backend_released=True, native_close=close,
        actual_native_value_calls_before_final_owner_release=True,
        controls_are_host_C_API_infrastructure=True,
        static_type_or_immortal_reference_count_parity_qualified=False)
    (directory / "report.json").write_text(json.dumps(result, sort_keys=True,
        separators=(",", ":"), allow_nan=False)+"\n")
    return result


def lifetimes(directory, bridge, options, codec):
    directory = Path(directory)
    directory.mkdir()
    rows = [surviving_owner(mode, directory / mode, bridge, options, codec)
            for mode in ("instance", "type", "descriptor", "bound-method")]
    return dict(schema="heptatorch.public-dtype-object.lifetime-controls.v1",
        actual_owner_modes=4, actual_dlopen_calls=4, actual_dlclose_calls=4,
        actual_dlsym_export_calls=28, every_complete_owner_record=rows,
        actual_GC_controls_executed=True, ordinary_CPython_ownership_scope=True,
        pure_HIA_CPython_frontend_qualified=False)
