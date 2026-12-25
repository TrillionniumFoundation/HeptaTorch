"""Finite CPython controls for the public I64 Heaviside call boundary.

Only these SOURCE controls use a command recorder. They do not compute tensor
results, execute HIA, import Torch, or grant numerical qualification.
"""
import struct
import sys
import threading
import weakref

EXPECTED_NAMES = [
    "original-method-and-function-absent",
    "function-positional", "function-keywords", "method-positional", "method-keyword",
    "function-input-nontensor", "function-values-nontensor", "method-values-nontensor",
    "function-out-not-exposed", "method-out-not-exposed",
    "different-session", "released-input", "released-values", "closed-session",
    "float-input-not-exposed", "float-values-not-exposed",
    "tracked-input-not-exposed", "tracked-values-not-exposed",
    "native-shape-error-preserved",
]


def run(A, importer, before14, after14, root):
    A.need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
           and sys.flags.isolated == 1 and sys.flags.no_site == 1
           and sys.flags.dont_write_bytecode == 1 and sys.flags.optimize == 0 and __debug__,
           "actual isolated CPython3.12 SOURCE controls")
    observations = []
    with importer.import_client(before14, root, "_heptatorch_heaviside_source_before") as original:
        A.need(not hasattr(original, "heaviside") and not hasattr(original.Tensor, "heaviside"),
               "original complete client has neither new public entry")
        observations.append(dict(name=EXPECTED_NAMES[0], status="PASS_ORIGINAL_COUNTEREXAMPLE"))
    with importer.import_client(after14, root, "_heptatorch_heaviside_source_after") as package:
        tensor_module = sys.modules[package.__name__ + "._tensor"]
        native_module = sys.modules[package.__name__ + "._native"]
        A.need(callable(package.heaviside) and callable(package.Tensor.heaviside)
               and package.__all__.count("heaviside") == 1,
               "one new public method and top-level export")
        handles = [(1 << 32) | (1 << 24) | slot for slot in (1, 2, 3)]
        metadata_calls = [(13, handles[0]), (96, handles[0], 6),
                          (13, handles[1]), (96, handles[1], 6)]
        operation = (150, 1, 7, handles[0], handles[1])

        class Recorder:
            def __init__(self):
                self.calls = []
                self.closed = False
                self.owner_session = None
                self.codes = {handles[0]: 2, handles[1]: 2}
                self.requires = {handles[0]: False, handles[1]: False}
                self.operation_error = None

            def command(self, opcode, *fields):
                A.need(self.owner_session._gate._is_owned(),
                       "original session gate held for every metadata/operation call")
                self.calls.append((opcode, *fields))
                if opcode == 13:
                    A.need(len(fields) == 1 and fields[0] in self.codes,
                           "declared complete metadata input")
                    handle = fields[0]
                    code = self.codes[handle]
                    width = package.DType(code).itemsize
                    # One scalar Tensor metadata response; no numerical result.
                    words = [0, 1, int(self.requires[handle]), 0, 0, 0, 0,
                             0, 0, 0, 0, 17 + handle, 29 + handle, 0, 0, width]
                    return native_module.Response(13, handle, struct.pack("<16Q", *words))
                if opcode == 96:
                    A.need(len(fields) == 2 and fields[0] in self.codes and fields[1] == 6,
                           "original physical dtype metadata query")
                    code = self.codes[fields[0]]
                    return native_module.Response(96, code, struct.pack(
                        "<5Q", code, package.DType(code).itemsize, 1, 1, 0))
                A.need((opcode, *fields) == operation,
                       "only the exact original opcode150/version1/action7 call")
                if self.operation_error is not None:
                    raise self.operation_error
                return native_module.Response(150, handles[2], b"")

        def pair():
            native = Recorder()
            session = package.TensorSession.__new__(package.TensorSession)
            session.native = native
            session._gate = threading.RLock()
            session._tensors = weakref.WeakValueDictionary()
            session._grad_nodes = weakref.WeakValueDictionary()
            session._requires_partial_backward = False
            native.owner_session = session
            left = session._wrap(native_module.Response(97, handles[0], b""))
            right = session._wrap(native_module.Response(97, handles[1], b""))
            return native, session, left, right

        def call(style, left, right):
            if style == "function-positional":
                return package.heaviside(left, right)
            if style == "function-keywords":
                return package.heaviside(input=left, values=right)
            if style == "method-positional":
                return left.heaviside(right)
            A.need(style == "method-keyword", "declared public SOURCE call form")
            return left.heaviside(values=right)

        for style in EXPECTED_NAMES[1:5]:
            native, session, left, right = pair()
            result = call(style, left, right)
            A.need(type(result) is package.Tensor and result._session is session
                   and result._rankn is True and result._released is False
                   and result._handle == handles[2] and result is not left and result is not right,
                   "original wrapping returns one same-session native Tensor")
            A.need(native.calls == metadata_calls + [operation],
                   "whole metadata calls then exact action7; no Python numerical route")
            encoded = native_module.encode_packet([operation])
            A.need(len(encoded) == 96 and struct.unpack_from("<8Q", encoded, 32)
                   == (150, 1, 7, handles[0], handles[1], 0, 0, 0),
                   "original encoder preserves full command fields and reserved zeros")
            observations.append(dict(name=style, status="PASS_ROUTING_ONLY",
                                     complete_calls=[list(row) for row in native.calls],
                                     complete_operation_body_hex=encoded.hex(),
                                     result_handle=str(result._handle), result_rankn=result._rankn))

        def refusal(name, expected_type, configure, operation_call, expected_calls, fragment=None):
            native, session, left, right = pair()
            configure(native, session, left, right)
            try:
                result = operation_call(native, session, left, right)
            except BaseException as error:
                A.need(type(error) is expected_type and
                       (fragment is None or fragment in str(error)),
                       "exact expected public SOURCE refusal: " + name)
                A.need(native.calls == expected_calls,
                       "entire observed call extent on refusal: " + name)
                observations.append(dict(name=name, status="PASS_REFUSAL",
                                         type=type(error).__name__, message=str(error),
                                         complete_calls=[list(row) for row in native.calls]))
            else:
                raise ValueError("public refusal missing: " + name + "; result=" + repr(result))

        def unchanged(*args):
            return None

        refusal("function-input-nontensor", TypeError, unchanged,
                lambda n, s, a, b: package.heaviside(0, b), [], "input must be a Tensor")
        refusal("function-values-nontensor", TypeError, unchanged,
                lambda n, s, a, b: package.heaviside(a, 0), [], "values must be a Tensor")
        refusal("method-values-nontensor", TypeError, unchanged,
                lambda n, s, a, b: a.heaviside(None), [], "values must be a Tensor")
        refusal("function-out-not-exposed", TypeError, unchanged,
                lambda n, s, a, b: package.heaviside(a, b, out=None), [], "out")
        refusal("method-out-not-exposed", TypeError, unchanged,
                lambda n, s, a, b: a.heaviside(b, out=a), [], "out")

        def different(n, s, a, b):
            b._session = pair()[1]
        refusal("different-session", ValueError, different,
                lambda n, s, a, b: a.heaviside(b), [],
                "all Tensor operands must belong to this TensorSession")
        refusal("released-input", package.ProtocolError,
                lambda n, s, a, b: setattr(a, "_released", True),
                lambda n, s, a, b: a.heaviside(b), [], "released")
        refusal("released-values", package.ProtocolError,
                lambda n, s, a, b: setattr(b, "_released", True),
                lambda n, s, a, b: package.heaviside(a, b), [], "released")
        refusal("closed-session", package.ProtocolError,
                lambda n, s, a, b: setattr(n, "closed", True),
                lambda n, s, a, b: a.heaviside(b), [], "released")
        refusal("float-input-not-exposed", NotImplementedError,
                lambda n, s, a, b: n.codes.__setitem__(a._handle, 0),
                lambda n, s, a, b: a.heaviside(b), metadata_calls,
                "untracked int64 Tensor operands")
        refusal("float-values-not-exposed", NotImplementedError,
                lambda n, s, a, b: n.codes.__setitem__(b._handle, 4),
                lambda n, s, a, b: package.heaviside(a, b), metadata_calls,
                "untracked int64 Tensor operands")
        refusal("tracked-input-not-exposed", NotImplementedError,
                lambda n, s, a, b: n.requires.__setitem__(a._handle, True),
                lambda n, s, a, b: a.heaviside(b), metadata_calls,
                "untracked int64 Tensor operands")
        refusal("tracked-values-not-exposed", NotImplementedError,
                lambda n, s, a, b: n.requires.__setitem__(b._handle, True),
                lambda n, s, a, b: package.heaviside(a, b), metadata_calls,
                "untracked int64 Tensor operands")
        native, session, left, right = pair()
        original_error = package.NativeError(2)
        native.operation_error = original_error
        try:
            package.heaviside(left, right)
        except BaseException as error:
            A.need(error is original_error and error.status == 2
                   and native.calls == metadata_calls + [operation],
                   "original native shape exception passes through unchanged")
            observations.append(dict(name="native-shape-error-preserved",
                status="PASS_ORIGINAL_ERROR_OBJECT", type=type(error).__name__,
                native_status=error.status, message=str(error),
                complete_calls=[list(row) for row in native.calls]))
        else:
            raise ValueError("native shape refusal was suppressed")
    A.need([row["name"] for row in observations] == EXPECTED_NAMES
           and len(observations) == 19, "complete finite19 public Heaviside SOURCE controls")
    return dict(schema="heptatorch.public-heaviside-i64.source-controls.v1",
                status="PASS_COMPLETE_PUBLIC_HEAVISIDE_SOURCE_ONLY", total=19,
                controls=observations, actual_CPython=True, source_only=True,
                command_recorder_used=True, numerical_computation_by_recorder=False,
                actual_Torch_executed=False, actual_HIA_executed=False,
                native_numeric_qualification=False, full_PyTorch_qualification=False)
