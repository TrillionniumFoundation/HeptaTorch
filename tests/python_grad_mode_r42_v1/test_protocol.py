"""Real request encoding and locking with a mocked exchange, not native execution."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import struct
import sys
import threading
import unittest
from unittest import mock
import weakref


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "bindings/python"))
import heptatorch as ht


class ObservedRLock:
    def __init__(self):
        self.lock = threading.RLock()
        self.state = threading.local()

    @property
    def depth(self):
        return getattr(self.state, "depth", 0)

    def __enter__(self):
        self.lock.acquire()
        self.state.depth = self.depth + 1
        return self

    def __exit__(self, kind, error, traceback):
        self.state.depth = self.depth - 1
        self.lock.release()


def first_record(body):
    return struct.unpack_from("<8Q", body, 32)


class GradientProtocolTests(unittest.TestCase):
    def setUp(self):
        previous = ht.is_grad_enabled()
        self.addCleanup(ht.set_grad_enabled, previous)
        ht.set_grad_enabled(True)
        self.reset_native()

    def reset_native(self):
        self.native = object.__new__(ht.NativeSession)
        self.native._lock = ObservedRLock()
        self.native._closed = False
        self.native._abort = mock.Mock(side_effect=self.abort)
        self.native.exchange = mock.Mock(side_effect=self.exchange)
        self.frames = []
        self.depths = []
        self.handler = None

    def abort(self):
        self.native._closed = True

    def default_responses(self, body, opcodes):
        record = first_record(body)
        value = record[1] if opcodes == (60130,) else 1
        return tuple(ht.Response(opcode, value, b"") for opcode in opcodes)

    def exchange(self, body, *, expected_opcodes):
        outer_depth = self.native._lock.depth
        with self.native._lock:
            opcodes = tuple(expected_opcodes)
            self.frames.append((body, opcodes))
            self.depths.append(outer_depth)
            if self.handler is not None:
                return self.handler(body, opcodes)
            return self.default_responses(body, opcodes)

    def opcodes(self):
        return [opcodes for body, opcodes in self.frames]

    def test_enabled_request_is_one_unchanged_frame(self):
        commands = [(53,)]
        self.assertEqual(self.native.request(commands), (ht.Response(53, 1, b""),))
        self.assertEqual(self.frames, [(ht.encode_packet(commands), (53,))])
        self.assertEqual(self.depths, [0])

    def test_disabled_request_preserves_payload_offsets_and_result_references(self):
        commands = [(97, 4, ht.Payload(b"literal bytes")), (91, ht.reference(1))]
        with ht.no_grad():
            result = self.native.request(commands)
            self.assertFalse(ht.is_grad_enabled())
        self.assertEqual(result, (ht.Response(97, 1, b""), ht.Response(91, 1, b"")))
        self.assertEqual(self.frames, [(ht.encode_packet([(60130, 0)]), (60130,)),
                                      (ht.encode_packet(commands), (97, 91)),
                                      (ht.encode_packet([(60130, 1)]), (60130,))])
        self.assertEqual(self.depths, [1, 1, 1])
        self.assertEqual(self.native._lock.depth, 0)

    def test_nested_no_grad_restores_native_mode_after_each_request(self):
        with ht.no_grad():
            self.native.command(53)
            with ht.no_grad():
                self.native.command(54)
        self.assertEqual(self.opcodes(), [(60130,), (53,), (60130,),
                                         (60130,), (54,), (60130,)])
        self.assertEqual([first_record(body)[1] for body, codes in self.frames if codes == (60130,)],
                         [0, 1, 0, 1])

    def test_invalid_encoding_emits_no_mode_control_frames(self):
        invalid = [[tuple([53] * 9)], [(1 << 65,)],
                   [(97, 4, ht.Payload(b"x" * ht.MAX_BODY_BYTES))],
                   [(96, 1, 2), (53,)]]
        with ht.no_grad():
            for commands in invalid:
                with self.subTest(commands=repr(commands)[:100]):
                    with self.assertRaises(ValueError):
                        self.native.request(commands)
        self.native.exchange.assert_not_called()

    def test_native_body_refusal_restores_mode_and_preserves_exception(self):
        error = ht.NativeError(7)
        def handler(body, opcodes):
            if opcodes == (53,):
                raise error
            return self.default_responses(body, opcodes)
        self.handler = handler
        with ht.no_grad():
            with self.assertRaises(ht.NativeError) as caught:
                self.native.command(53)
            self.assertIs(caught.exception, error)
            self.assertFalse(ht.is_grad_enabled())
        self.assertEqual(self.opcodes(), [(60130,), (53,), (60130,)])
        self.assertEqual(first_record(self.frames[-1][0])[1], 1)
        self.assertFalse(self.native.closed)
        self.native._abort.assert_not_called()

    def test_disable_refusal_attempts_restoration_without_sending_user_body(self):
        error = ht.NativeError(4)
        def handler(body, opcodes):
            if first_record(body)[:2] == (60130, 0):
                raise error
            return self.default_responses(body, opcodes)
        self.handler = handler
        with ht.no_grad():
            with self.assertRaises(ht.NativeError) as caught:
                self.native.command(53)
        self.assertIs(caught.exception, error)
        self.assertEqual(self.opcodes(), [(60130,), (60130,)])
        self.assertEqual([first_record(body)[1] for body, codes in self.frames], [0, 1])

    def test_bad_control_acknowledgement_aborts_without_retry(self):
        for phase in (0, 1):
            for invalid in ((), (ht.Response(60130, 1 - phase, b""),),
                            (ht.Response(60130, phase, b"unexpected"),),
                            (ht.Response(60130, phase, b""), ht.Response(60130, phase, b""))):
                with self.subTest(phase=phase, response=invalid):
                    self.reset_native()
                    def handler(body, opcodes):
                        if first_record(body)[:2] == (60130, phase):
                            return invalid
                        return self.default_responses(body, opcodes)
                    self.handler = handler
                    with ht.no_grad():
                        with self.assertRaisesRegex(ht.ProtocolError, "gradient-mode response"):
                            self.native.command(53)
                    self.native._abort.assert_called_once_with()
                    self.assertTrue(self.native.closed)
                    self.assertEqual(len(self.frames), 1 if phase == 0 else 3)

    def test_transport_abort_does_not_send_restoration_to_closed_session(self):
        error = ht.ProtocolError("incomplete native response")
        def handler(body, opcodes):
            if opcodes == (53,):
                self.native._abort()
                raise error
            return self.default_responses(body, opcodes)
        self.handler = handler
        with ht.no_grad():
            with self.assertRaises(ht.ProtocolError) as caught:
                self.native.command(53)
        self.assertIs(caught.exception, error)
        self.assertEqual(self.opcodes(), [(60130,), (53,)])
        self.assertTrue(self.native.closed)
        self.assertTrue(ht.is_grad_enabled())

    def test_outer_lock_excludes_enabled_thread_until_restoration(self):
        body_entered = threading.Event()
        release_body = threading.Event()
        enabled_started = threading.Event()
        def handler(body, opcodes):
            if opcodes == (53,):
                body_entered.set()
                if not release_body.wait(5):
                    raise TimeoutError("test did not release blocked exchange")
            return self.default_responses(body, opcodes)
        self.handler = handler
        def disabled_worker():
            with ht.no_grad():
                return self.native.command(53)
        def enabled_worker():
            enabled_started.set()
            return self.native.command(54)
        with ThreadPoolExecutor(max_workers=2) as executor:
            disabled = executor.submit(disabled_worker)
            try:
                self.assertTrue(body_entered.wait(5))
                enabled = executor.submit(enabled_worker)
                self.assertTrue(enabled_started.wait(5))
                self.assertFalse(enabled.done())
            finally:
                release_body.set()
            self.assertEqual(disabled.result(timeout=5), ht.Response(53, 1, b""))
            self.assertEqual(enabled.result(timeout=5), ht.Response(54, 1, b""))
        self.assertEqual(self.opcodes(), [(60130,), (53,), (60130,), (54,)])
        self.assertEqual(self.depths, [1, 1, 1, 0])

    def fill_target(self, dtype, requires_grad=False):
        session = object.__new__(ht.TensorSession)
        session.native = self.native
        session._gate = ObservedRLock()
        session._tensors = weakref.WeakValueDictionary()
        handle = (1 << 32) | (1 << 24) | 1
        target = session._wrap(ht.Response(97, handle, b""))
        metadata = ht.TensorMetadata((2,), (1,), 2, dtype, requires_grad, True,
                                     1, 1, 1, 0, 0, 2 * dtype.itemsize)
        return target, metadata

    def test_no_grad_fill_holds_tensor_gate_before_transport_lock(self):
        target, metadata = self.fill_target(ht.float64, True)
        observed = []
        def handler(body, opcodes):
            observed.append((target._session._gate.depth, self.native._lock.depth))
            return self.default_responses(body, opcodes)
        self.handler = handler
        with mock.patch.object(ht.Tensor, "metadata", return_value=metadata):
            with ht.no_grad():
                self.assertIs(target.fill_(9.), target)
        self.assertEqual(observed, [(1, 2), (1, 2), (1, 2)])
        self.assertEqual(first_record(self.frames[1][0])[:6],
                         (201, 1, 1, target._handle, int.from_bytes(struct.pack("<d", 9.), "little"), 1))
        self.assertEqual(target._session._gate.depth, 0)
        self.assertEqual(self.native._lock.depth, 0)

    def test_fill_legacy_ack_and_no_grad_ack_remain_distinct(self):
        for mode, expected_opcode in ((True, 163), (False, 201)):
            with self.subTest(enabled=mode):
                self.reset_native()
                target, metadata = self.fill_target(ht.float32)
                def handler(body, opcodes):
                    if opcodes == (163,):
                        return (ht.Response(163, target._handle, b""),)
                    return self.default_responses(body, opcodes)
                self.handler = handler
                with mock.patch.object(ht.Tensor, "metadata", return_value=metadata):
                    with ht.set_grad_enabled(mode):
                        self.assertIs(target.fill_(2.), target)
                body = self.frames[0 if mode else 1][0]
                self.assertEqual(first_record(body)[:4], (expected_opcode, 1, 1, target._handle))
        self.reset_native()
        target, metadata = self.fill_target(ht.float64, True)
        with mock.patch.object(ht.Tensor, "metadata", return_value=metadata):
            with self.assertRaisesRegex(RuntimeError, "requires_grad=False"):
                target.fill_(2.)
        self.native.exchange.assert_not_called()

    def test_bad_fill_ack_is_reported_after_native_mode_restoration(self):
        target, metadata = self.fill_target(ht.float64, True)
        def handler(body, opcodes):
            if opcodes == (201,):
                return (ht.Response(201, target._handle, b""),)
            return self.default_responses(body, opcodes)
        self.handler = handler
        with mock.patch.object(ht.Tensor, "metadata", return_value=metadata):
            with ht.no_grad():
                with self.assertRaisesRegex(ht.ProtocolError, "fill_ result"):
                    target.fill_(2.)
        self.assertEqual(self.opcodes(), [(60130,), (201,), (60130,)])
        self.assertEqual(first_record(self.frames[-1][0])[1], 1)


if __name__ == "__main__":
    unittest.main()
