"""Opt-in real HIA tests; no mocked transport or PyTorch reference execution."""

import json
import os
from pathlib import Path
import struct
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "bindings/python"))
import heptatorch as ht


class NativeGradientTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.binary = os.environ.get("HEPTATORCH_GRAD_TEST_BINARY")
        if not cls.binary:
            raise unittest.SkipTest("set HEPTATORCH_GRAD_TEST_BINARY for real native execution")
        cls.identity = os.environ.get("HEPTATORCH_GRAD_TEST_SHA256")
        if not cls.identity:
            raise RuntimeError("HEPTATORCH_GRAD_TEST_SHA256 must bind the selected native image")

    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="heptatorch-grad-r42-")
        self.addCleanup(temporary.cleanup)
        self.trace = Path(temporary.name) / "trace"
        self.session = ht.TensorSession(self.binary, expected_sha256=self.identity,
                                        trace_directory=self.trace)
        self.addCleanup(self.session.close)

    def tearDown(self):
        self.assertTrue(self.session.audit())
        self.session.close()
        report = json.loads((self.trace / "transport.json").read_text())
        self.assertTrue(report["clean_eof"])
        self.assertTrue(report["process_stopped"])
        self.assertEqual(report["exit_code"], 0)
        self.assertEqual(report["cleanup_errors"], [])
        self.assertEqual(report["attempted_frames"], report["completed_frames"])
        self.assertEqual(report["binary_before"], report["binary_after"])

    def test_native_mutation_acknowledgements_are_one_without_payload(self):
        for dtype in (ht.float32, ht.float64):
            with self.subTest(dtype=dtype):
                target = self.session.tensor([1., 2.], dtype=dtype, requires_grad=True)
                gradient = self.session.tensor([3., 4.], dtype=dtype)
                commands = ((92, target._handle, gradient._handle),
                            (8, target._handle), (92, target._handle, 0),
                            (8, target._handle), (93, target._handle), (93, target._handle))
                for command in commands:
                    response = self.session.native.command(*command)
                    self.assertEqual(response, ht.Response(command[0], 1, b""))

    def test_none_clear_preserves_public_gradient_after_target_release(self):
        for dtype in (ht.float32, ht.float64):
            with self.subTest(dtype=dtype):
                target = self.session.tensor([1., 2.], dtype=dtype, requires_grad=True)
                gradient = self.session.tensor([9., 10.], dtype=dtype)
                target.grad = gradient
                observed = target.grad
                self.assertIs(observed, gradient)
                original = (observed.to_bytes(), observed.metadata())
                target.grad = None
                self.assertIsNone(target.grad)
                self.assertEqual((observed.to_bytes(), observed.metadata()), original)
                target.release()
                self.assertEqual((observed.to_bytes(), observed.metadata()), original)
                observed.release()

    def test_rankn_leaf_assignment_and_none_preserve_public_gradient(self):
        for dtype in (ht.float32, ht.float64):
            for rank in (5, 64):
                with self.subTest(dtype=dtype, rank=rank):
                    shape = (1,) * (rank - 1) + (2,)
                    target = self.session.from_bytes(struct.pack("<2" + dtype.format, 1., 2.),
                                                     shape, dtype=dtype, requires_grad=True)
                    raw = struct.pack("<2" + dtype.format, 3., 4.)
                    gradient = self.session.from_bytes(raw, shape, dtype=dtype)
                    metadata = gradient.metadata()
                    target.grad = gradient
                    self.assertIs(target.grad, gradient)
                    target.grad = None
                    self.assertIsNone(target.grad)
                    target.release()
                    self.assertEqual(gradient.to_bytes(), raw)
                    self.assertEqual(gradient.metadata(), metadata)
                    gradient.release()

    def test_zero_modes_and_leaf_retain_preserve_gradient_presence(self):
        for dtype in (ht.float32, ht.float64):
            with self.subTest(dtype=dtype):
                target = self.session.tensor([1., 2.], dtype=dtype, requires_grad=True)
                self.assertIsNone(target.grad)
                self.assertIsNone(target.zero_grad(set_to_none=False))
                self.assertIsNone(target.grad)
                self.assertIsNone(target.retain_grad())
                self.assertIsNone(target.retain_grad())
                self.assertFalse(target.retains_grad)
                gradient = self.session.tensor([9., 10.], dtype=dtype)
                target.grad = gradient
                self.assertIsNone(target.zero_grad(set_to_none=False))
                self.assertIs(target.grad, gradient)
                self.assertEqual(gradient.tolist(), [0., 0.])
                self.assertIsNone(target.zero_grad())
                self.assertIsNone(target.grad)
                self.assertEqual(gradient.tolist(), [0., 0.])

    def test_retain_nonleaf_gradient_and_clear(self):
        target = self.session.tensor([1., 2.], requires_grad=True)
        output = target + target
        self.assertIsNone(output.retain_grad())
        self.assertTrue(output.retains_grad)
        output.backward(self.session.ones((2,)))
        gradient = output.grad
        self.assertEqual(gradient.tolist(), [1., 1.])
        self.assertEqual(target.grad.tolist(), [2., 2.])
        output.grad = None
        self.assertIsNone(output.grad)
        self.assertTrue(output.retains_grad)
        self.assertEqual(gradient.tolist(), [1., 1.])

    def test_gradient_getter_republishes_after_public_gradient_release(self):
        target = self.session.tensor([1., 2.], requires_grad=True)
        gradient = self.session.tensor([3., 4.])
        target.grad = gradient
        old_handle = gradient._handle
        gradient.release()
        republished = target.grad
        self.assertNotEqual(republished._handle, old_handle)
        self.assertEqual(republished.tolist(), [3., 4.])
        target.grad = None
        target.release()
        self.assertEqual(republished.tolist(), [3., 4.])
        republished.release()

    def test_gradient_references_distinguish_handles_from_scalar_acknowledgements(self):
        target = self.session.tensor([1., 2.], requires_grad=True)
        gradient = self.session.tensor([3., 4.])
        rows = self.session.native.request([
            (92, target._handle, gradient._handle), (91, target._handle),
            (98, ht.reference(2), 0, 2)])
        self.assertEqual(rows[0], ht.Response(92, 1, b""))
        self.assertEqual(rows[1], ht.Response(91, gradient._handle, b""))
        self.assertEqual(rows[2].payload, struct.pack("<2f", 3., 4.))
        for commands in (
                [(92, target._handle, gradient._handle), (13, ht.reference(1))],
                [(92, target._handle, 0), (91, target._handle), (13, ht.reference(2))]):
            with self.subTest(commands=commands):
                with self.assertRaises(ht.NativeError) as caught:
                    self.session.native.request(commands)
                self.assertEqual(caught.exception.status, 1)
                self.assertIs(target.grad, gradient)
                self.assertEqual(gradient.tolist(), [3., 4.])

    def test_native_assignment_refusals_preserve_existing_binding(self):
        target = self.session.tensor([1., 2.], requires_grad=True)
        gradient = self.session.tensor([3., 4.])
        target.grad = gradient
        original = (gradient.to_bytes(), gradient.metadata(), target.metadata())
        candidates = (("shape", self.session.tensor([1.])),
                      ("dtype", self.session.tensor([1., 2.], dtype=ht.float64)),
                      ("self", target))
        for label, candidate in candidates:
            with self.subTest(refusal=label):
                before = self.session.native._attempted
                with self.assertRaises(ht.NativeError) as caught:
                    target.grad = candidate
                self.assertEqual(caught.exception.status, 2)
                self.assertEqual(self.session.native._attempted, before + 1)
                self.assertIs(target.grad, gradient)
                self.assertEqual((gradient.to_bytes(), gradient.metadata(), target.metadata()), original)

    def test_invalid_python_inputs_do_not_reach_native_transport(self):
        target = self.session.tensor([1., 2.], requires_grad=True)
        released = self.session.tensor([3., 4.])
        released.release()
        before = self.session.native._attempted
        for value in (False, 0, 0.0, "", [], {}, object(), ht.reference(1)):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    target.grad = value
        with self.assertRaises(ht.ProtocolError):
            target.grad = released
        for value in (None, 0, 1, "true"):
            with self.subTest(set_to_none=value):
                with self.assertRaises(TypeError):
                    target.zero_grad(set_to_none=value)
        self.assertEqual(self.session.native._attempted, before)
        self.assertIsNone(target.grad)


if __name__ == "__main__":
    unittest.main()
