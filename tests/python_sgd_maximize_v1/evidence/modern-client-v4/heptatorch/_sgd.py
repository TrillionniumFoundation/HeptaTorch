"""Compose stateless SGD options into one native mutation transaction."""

from contextlib import contextmanager

from ._native import ProtocolError, reference


_LEGACY_SCALAR64_IMAGES = frozenset({
    "828fbac5e34f94d353310a9852c1b50faed88418490418dd65405f2f46fbdb65",
    "e854c00c855ce6136ebbd031c7e3119e864d55b76b3839b12978eea4272008a0",
})


def f64_step_opcode(session):
    capabilities = session.runtime_capabilities()
    if capabilities.get("f64_sgd_scalar64") is True:
        return 61130
    if not capabilities["advertised"] and session.native.identity["sha256"] in _LEGACY_SCALAR64_IMAGES:
        return 60130
    raise NotImplementedError(
        "F64 SGD requires the advertised f64_sgd_scalar64 capability "
        "or an explicitly recognized legacy scalar64 runtime")


def require_maximize_runtime(session, dtype_name):
    feature = "f64_sgd_scalar64" if dtype_name == "float64" else "f32_sgd_fused"
    capabilities = session.runtime_capabilities()
    missing = [name for name in ("owned_gradient_results", feature)
               if capabilities.get(name) is not True]
    if missing:
        raise NotImplementedError(
            "SGD(maximize=True) for " + dtype_name
            + " requires advertised native capabilities: " + ", ".join(missing))


def append_step(commands, tensor_results, parameter, gradient, update, maximize):
    if not maximize:
        commands.append(update)
        return

    # The eager optimizer negates the gradient before applying alpha=-lr.
    # Keep this ordering, including NaN signs and signed zero. Detaching the
    # temporary avoids recording a graph when the original gradient tracks AD.
    # Binding, update, restoration and both drops share the parameter update's
    # atomic frame; no temporary handle ever enters the Python tensor cache.
    start = len(commands)
    detached, negative = reference(start + 1), reference(start + 2)
    tensor_results.update((start, start + 1))
    commands.extend(((19, gradient), (3, 6, detached), (92, parameter, negative),
                     update, (92, parameter, gradient), (41, negative), (41, detached)))


def validate_results(rows, tensor_results):
    for index, row in enumerate(rows):
        if index in tensor_results:
            handle = row.value
            valid = (not row.payload and 0 < handle < 1 << 64 and handle >> 32
                     and (handle >> 24) & 255 == 1)
        else:
            valid = row.value == 1 and not row.payload
        if not valid:
            raise ProtocolError("native SGD transaction returned an invalid result")


@contextmanager
def gradient_leases(session):
    """Release owned cmd91 results if preflight or the update frame fails."""
    owned = session._gradient_query_is_owned()
    handles = []
    try:
        yield owned, handles
    finally:
        # Successful mutation frames drop these references and clear the list.
        # A rejected frame rolls all its drops back, so the preflight leases
        # still need releasing. Transport failures close the whole process.
        if handles and not session.closed:
            rows = session.native.request([(41, handle) for handle in handles])
            validate_results(rows, ())
