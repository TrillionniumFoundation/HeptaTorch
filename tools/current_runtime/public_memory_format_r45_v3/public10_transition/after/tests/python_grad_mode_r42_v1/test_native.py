"""Opt-in live-client gradient-mode tests using actual HIA processes, without mocks."""

from concurrent.futures import ThreadPoolExecutor
import inspect
import json
import os
from pathlib import Path
import struct
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
CLIENT = ROOT / "bindings/python/heptatorch"
sys.path.insert(0, str(CLIENT.parent))
import heptatorch as ht


class NativeGradientModeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.binary = os.environ.get("HEPTATORCH_GRAD_TEST_BINARY")
        if not cls.binary:
            raise unittest.SkipTest("set HEPTATORCH_GRAD_TEST_BINARY for real gradient-mode execution")
        cls.identity = os.environ.get("HEPTATORCH_GRAD_TEST_SHA256")
        if not cls.identity:
            raise RuntimeError("HEPTATORCH_GRAD_TEST_SHA256 must bind the actual HIA image")
        if Path(ht.__file__).resolve() != (CLIENT / "__init__.py").resolve() \
                or Path(inspect.getfile(ht.Tensor)).resolve() != (CLIENT / "_tensor.py").resolve():
            raise RuntimeError("gradient-mode tests require the repository live client")

    def setUp(self):
        previous = ht.is_grad_enabled()
        self.addCleanup(ht.set_grad_enabled, previous)
        ht.set_grad_enabled(True)
        temporary = tempfile.TemporaryDirectory(prefix="heptatorch-grad-mode-r42-")
        self.addCleanup(temporary.cleanup)
        self.trace = Path(temporary.name) / "trace"
        self.session = ht.TensorSession(self.binary, expected_sha256=self.identity,
                                        trace_directory=self.trace)
        self.addCleanup(self.session.close)

    def tearDown(self):
        self.assertTrue(ht.is_grad_enabled())
        self.assertTrue(self.session.audit())
        self.session.close()
        report = json.loads((self.trace / "transport.json").read_text())
        self.assertTrue(report["clean_eof"])
        self.assertTrue(report["process_stopped"])
        self.assertEqual(report["exit_code"], 0)
        self.assertEqual(report["cleanup_errors"], [])
        self.assertEqual(report["attempted_frames"], report["completed_frames"])
        self.assertEqual(report["binary_before"], report["binary_after"])

    def request_bodies(self):
        raw = (self.trace / "requests.frames.bin").read_bytes()
        bodies, offset = [], 0
        while offset < len(raw):
            magic, length = struct.unpack_from("<8sQ", raw, offset)
            self.assertEqual(magic, b"HTOWNR01")
            offset += 16
            body = raw[offset:offset + length]
            self.assertEqual(len(body), length)
            bodies.append(body)
            offset += length
        self.assertEqual(offset, len(raw))
        return bodies

    def test_f32_f64_graph_mode_is_disabled_and_reenabled(self):
        for dtype in (ht.float32, ht.float64):
            with self.subTest(dtype=dtype):
                leaf = self.session.tensor([2., 3.], dtype=dtype, requires_grad=True)
                with ht.no_grad():
                    disabled = leaf.clone()
                    self.assertFalse(disabled.requires_grad)
                    self.assertTrue(disabled.is_leaf)
                    with ht.enable_grad():
                        nested_enabled = leaf.clone()
                        self.assertTrue(nested_enabled.requires_grad)
                    disabled_again = leaf.clone()
                    self.assertFalse(disabled_again.requires_grad)
                    self.assertTrue(leaf.requires_grad)
                enabled = leaf.clone()
                self.assertTrue(enabled.requires_grad)
                self.assertFalse(enabled.is_leaf)
                self.assertIsNone(leaf.grad)
                enabled.backward(self.session.tensor([1., 2.], dtype=dtype))
                self.assertEqual(leaf.grad.tolist(), [1., 2.])
                self.assertEqual(disabled.tolist(), [2., 3.])

    def test_requires_grad_factories_are_exempt_from_no_grad(self):
        for dtype in (ht.float32, ht.float64):
            with self.subTest(dtype=dtype):
                with ht.no_grad():
                    plain = self.session.tensor([1., 2.], dtype=dtype)
                    explicit = self.session.tensor([1., 2.], dtype=dtype, requires_grad=True)
                    imported = self.session.from_bytes(struct.pack("<2" + dtype.format, 1., 2.),
                                                       (2,), dtype=dtype, requires_grad=True)
                    filled = self.session.full((2,), 1., dtype=dtype, requires_grad=True)
                    self.assertFalse(plain.requires_grad)
                    for created in (explicit, imported, filled):
                        self.assertTrue(created.requires_grad)
                        self.assertTrue(created.is_leaf)
                    self.assertFalse(explicit.clone().requires_grad)
                self.assertTrue(explicit.clone().requires_grad)

    def test_native_refusal_restores_mode_with_complete_control_frames(self):
        leaf = self.session.tensor([1., 2.], requires_grad=True)
        before = len(self.request_bodies())
        with ht.no_grad():
            with self.assertRaises(ht.NativeError) as caught:
                self.session.native.command(91, 0)
            self.assertEqual(caught.exception.status, 1)
            self.assertFalse(ht.is_grad_enabled())
        bodies = self.request_bodies()[before:]
        self.assertEqual(bodies, [ht.encode_packet([(60130, 0)]),
                                  ht.encode_packet([(91, 0)]),
                                  ht.encode_packet([(60130, 1)])])
        self.assertFalse(self.session.closed)
        self.assertTrue((leaf + leaf).requires_grad)

    def test_no_grad_fill_causes_real_saved_version_refusal(self):
        for dtype, shape in ((ht.float32, (2,)), (ht.float64, (1, 1, 1, 1, 2))):
            with self.subTest(dtype=dtype, shape=shape):
                leaf = self.session.from_bytes(struct.pack("<2" + dtype.format, 2., 3.),
                                               shape, dtype=dtype, requires_grad=True)
                output = leaf * leaf
                output.retain_grad()
                seed = self.session.ones(shape, dtype=dtype)
                output.backward(seed, retain_graph=True)
                held_leaf = leaf.grad
                gradient_before = (held_leaf.to_bytes(), held_leaf.metadata())
                version = leaf.metadata().version
                with ht.no_grad():
                    self.assertIs(leaf.fill_(9.), leaf)
                    self.assertTrue(leaf.requires_grad)
                self.assertEqual(leaf.to_bytes(), struct.pack("<2" + dtype.format, 9., 9.))
                self.assertEqual(leaf.metadata().version, version + 1)
                with self.assertRaises(RuntimeError) as caught:
                    output.backward(seed, retain_graph=True)
                self.assertIs(type(caught.exception), RuntimeError)
                self.assertIs(type(caught.exception.__context__), ht.NativeError)
                self.assertEqual(caught.exception.__context__.status, 6)
                self.assertEqual(str(caught.exception), str(caught.exception.__context__))
                self.assertIsNone(caught.exception.__cause__)
                self.assertTrue(caught.exception.__suppress_context__)
                self.assertIs(leaf.grad, held_leaf)
                self.assertEqual((held_leaf.to_bytes(), held_leaf.metadata()), gradient_before)
                probe = self.session.tensor([1., 2.], dtype=dtype, requires_grad=True)
                self.assertTrue(probe.clone().requires_grad)

    def test_high_rank_f64_tracked_fill_preserves_tracking_and_storage(self):
        for rank in (5, 64):
            with self.subTest(rank=rank):
                shape = (1,) * (rank - 1) + (2,)
                leaf = self.session.from_bytes(struct.pack("<2d", 2., 3.), shape,
                                               dtype=ht.float64, requires_grad=True)
                before = leaf.metadata()
                with ht.no_grad():
                    self.assertIs(leaf.fill_(9.), leaf)
                after = leaf.metadata()
                self.assertEqual(after.shape, before.shape)
                self.assertEqual(after.strides, before.strides)
                self.assertEqual(after.storage_id, before.storage_id)
                self.assertEqual(after.version_id, before.version_id)
                self.assertEqual(after.version, before.version + 1)
                self.assertTrue(after.requires_grad)
                self.assertTrue(after.is_leaf)
                self.assertEqual(leaf.to_bytes(), struct.pack("<2d", 9., 9.))

    def test_fill_routes_preserve_legacy_and_no_grad_dtype_behavior(self):
        cases = ((ht.float32, 2., 9.), (ht.float64, 2., 9.),
                 (ht.int64, 2, -9), (ht.bool, True, False),
                 (ht.complex64, 1. + 2.j, -3. + 4.j),
                 (ht.complex128, 1. + 2.j, -3. + 4.j))
        for dtype, first, second in cases:
            with self.subTest(dtype=dtype):
                target = self.session.tensor([0, 0], dtype=dtype)
                version = target.metadata().version
                self.assertIs(target.fill_(first), target)
                self.assertEqual(target.tolist(), [first, first])
                with ht.no_grad():
                    self.assertIs(target.fill_(second), target)
                self.assertEqual(target.tolist(), [second, second])
                self.assertEqual(target.metadata().version, version + 2)

    def test_transport_constructor_installs_a_reentrant_lock(self):
        lock = self.session.native._lock
        self.assertTrue(lock.acquire(blocking=False))
        try:
            acquired_again = lock.acquire(blocking=False)
            try:
                self.assertTrue(acquired_again)
            finally:
                if acquired_again:
                    lock.release()
        finally:
            lock.release()

    def test_threads_share_one_native_session_without_mode_leak(self):
        leaf = self.session.tensor([2., 3.], requires_grad=True)
        def worker(enabled):
            self.assertTrue(ht.is_grad_enabled())
            with ht.set_grad_enabled(enabled):
                output = leaf + leaf
                observed = output.requires_grad
                self.assertEqual(output.tolist(), [4., 6.])
                output.release()
            return observed, ht.is_grad_enabled()
        modes = [False, True] * 6
        with ThreadPoolExecutor(max_workers=4) as executor:
            actual = list(executor.map(worker, modes))
        self.assertEqual(actual, [(mode, True) for mode in modes])
        self.assertTrue(ht.is_grad_enabled())
        self.assertTrue((leaf + leaf).requires_grad)

    def test_rankn_factory_keeps_payload_and_requires_grad_result_reference(self):
        shape = (1, 1, 1, 1, 2)
        raw = struct.pack("<2d", 1.25, -2.5)
        before = len(self.request_bodies())
        with ht.no_grad():
            leaf = self.session.from_bytes(raw, shape, dtype=ht.float64, requires_grad=True)
        bodies = self.request_bodies()[before:]
        self.assertEqual(len(bodies), 3)
        self.assertEqual(bodies[0], ht.encode_packet([(60130, 0)]))
        self.assertEqual(bodies[-1], ht.encode_packet([(60130, 1)]))
        magic, count, length, version = struct.unpack_from("<8s3Q", bodies[1])
        self.assertEqual((magic, count, length, version), (b"HTORCH03", 2, len(bodies[1]), 0))
        first = struct.unpack_from("<8Q", bodies[1], 32)
        second = struct.unpack_from("<8Q", bodies[1], 96)
        self.assertEqual(first[:3], (147, 1, 1))
        self.assertEqual(second[:3], (90, ht.reference(1), 1))
        self.assertEqual(bodies[1][first[5]:first[5] + first[6]], raw)
        self.assertTrue(leaf.requires_grad)
        self.assertEqual(leaf.shape, shape)
        self.assertEqual(leaf.to_bytes(), raw)

    def test_local_invalid_inputs_do_not_send_mode_or_data_frames(self):
        target = self.session.tensor([1., 2.], requires_grad=True)
        before = self.session.native._attempted
        with ht.no_grad():
            with self.assertRaises(TypeError):
                target.fill_(object())
            with self.assertRaises(TypeError):
                self.session.tensor([1.], requires_grad=1)
            with self.assertRaises(ValueError):
                self.session.tensor([[1.], [1., 2.]])
            self.assertFalse(ht.is_grad_enabled())
        self.assertEqual(self.session.native._attempted, before)
        self.assertEqual(target.tolist(), [1., 2.])


if __name__ == "__main__":
    unittest.main()
