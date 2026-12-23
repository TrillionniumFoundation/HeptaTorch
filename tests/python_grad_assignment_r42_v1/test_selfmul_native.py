"""Real rank-5/64 F64 self-multiply gradient tests against the live client.

Run with HEPTATORCH_GRAD_TEST_BINARY and HEPTATORCH_GRAD_TEST_SHA256 set.
Missing image configuration is an error. Native refusals are test failures,
not skips or expected failures. No paired frozen client or mock is loaded.
"""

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


VALUES = (2., -3., .5, 1.25, 4., -.25)
SQUARES = (4., 9., .25, 1.5625, 16., .0625)
FIRST_SEED = (.25, -.5, 1., 2., -2., 4.)
SECOND_SEED = (.5, -1., 2., 4., -4., 8.)
FIRST_LEAF_GRADIENT = (1., 3., 1., 5., -16., -2.)
ACCUMULATED_LEAF_GRADIENT = (3., 9., 3., 15., -48., -6.)


def packed(values):
    return struct.pack("<6d", *values)


def snapshot(tensor):
    return tensor.to_bytes(), tensor.metadata()


class NativeSelfMultiplyGradientTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.binary = os.environ.get("HEPTATORCH_GRAD_TEST_BINARY")
        cls.identity = os.environ.get("HEPTATORCH_GRAD_TEST_SHA256")
        if not cls.binary or not cls.identity:
            raise RuntimeError("set both HEPTATORCH_GRAD_TEST_BINARY and "
                               "HEPTATORCH_GRAD_TEST_SHA256 for real selfmul tests")
        if Path(ht.__file__).resolve() != (CLIENT / "__init__.py").resolve() \
                or Path(inspect.getfile(ht.Tensor)).resolve() != (CLIENT / "_tensor.py").resolve():
            raise RuntimeError("selfmul tests must use the repository live Python client")

    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="heptatorch-selfmul-grad-r42-")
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

    def graph(self, rank):
        shape = (1,) * (rank - 2) + (2, 3)
        leaf = self.session.from_bytes(packed(VALUES), shape, dtype=ht.float64,
                                       requires_grad=True)
        output = leaf * leaf
        self.assertEqual(output.shape, shape)
        self.assertIs(output.dtype, ht.float64)
        self.assertTrue(output.requires_grad)
        self.assertFalse(output.is_leaf)
        self.assertEqual(output.to_bytes(), packed(SQUARES))
        return leaf, output, shape

    def seed(self, shape, values):
        return self.session.from_bytes(packed(values), shape, dtype=ht.float64)

    def assert_gradient(self, gradient, shape, values):
        self.assertIsInstance(gradient, ht.Tensor)
        self.assertEqual(gradient.shape, shape)
        self.assertIs(gradient.dtype, ht.float64)
        self.assertEqual(gradient.to_bytes(), packed(values))
        return snapshot(gradient)

    def assert_retention(self, output, expected):
        before = self.session.native._attempted
        self.assertIs(output.retains_grad, expected)
        self.assertEqual(self.session.native._attempted, before + 1)

    def clear_twice(self, output, *, held=None, use_zero_grad=False):
        forward = snapshot(output)
        held_state = None if held is None else snapshot(held)
        for attempt in (1, 2):
            if use_zero_grad:
                self.assertIsNone(output.zero_grad(set_to_none=True))
            else:
                output.grad = None
            self.assertIsNone(output.grad, "gradient remains bound after reset " + str(attempt))
            self.assert_retention(output, True)
            self.assertEqual(snapshot(output), forward)
            if held is not None:
                self.assertEqual(snapshot(held), held_state)
            self.assertTrue(self.session.audit())

    def test_unretained_selfmul_retains_grad_is_false(self):
        for rank in (5, 64):
            with self.subTest(rank=rank):
                leaf, output, shape = self.graph(rank)
                self.assertIsNone(output.grad)
                self.assert_retention(output, False)
                output.grad = None
                self.assertIsNone(output.grad)
                self.assert_retention(output, False)
                self.assertIsNone(leaf.grad)

    def test_retained_selfmul_retains_grad_is_true(self):
        for rank in (5, 64):
            with self.subTest(rank=rank):
                leaf, output, shape = self.graph(rank)
                for attempt in (1, 2):
                    self.assertIsNone(output.retain_grad())
                    self.assert_retention(output, True)
                    self.assertIsNone(output.grad, "unexpected gradient after retain " + str(attempt))
                self.assertIsNone(leaf.grad)

    def test_none_reset_before_backward_preserves_retention(self):
        for rank in (5, 64):
            with self.subTest(rank=rank):
                leaf, output, shape = self.graph(rank)
                self.assertIsNone(output.retain_grad())
                incoming = self.seed(shape, FIRST_SEED)
                seed_state = snapshot(incoming)
                self.assertIsNone(output.grad)
                self.clear_twice(output)
                self.assertIsNone(leaf.grad)
                output.backward(incoming)
                self.assert_gradient(output.grad, shape, FIRST_SEED)
                self.assert_gradient(leaf.grad, shape, FIRST_LEAF_GRADIENT)
                self.assert_retention(output, True)
                self.assertEqual(snapshot(incoming), seed_state)

    def test_none_reset_after_backward_publishes_fresh_retained_gradient(self):
        for rank in (5, 64):
            with self.subTest(rank=rank):
                leaf, output, shape = self.graph(rank)
                self.assertIsNone(output.retain_grad())
                incoming = self.seed(shape, FIRST_SEED)
                seed_state = snapshot(incoming)
                output.backward(incoming, retain_graph=True)
                held_output, held_leaf = output.grad, leaf.grad
                held_state = self.assert_gradient(held_output, shape, FIRST_SEED)
                leaf_state = self.assert_gradient(held_leaf, shape, FIRST_LEAF_GRADIENT)
                self.clear_twice(output, held=held_output)
                self.assertEqual(snapshot(held_leaf), leaf_state)
                output.backward(self.seed(shape, SECOND_SEED))
                fresh = output.grad
                fresh_state = self.assert_gradient(fresh, shape, SECOND_SEED)
                self.assertIsNot(fresh, held_output)
                self.assertNotEqual(fresh_state[1].storage_id, held_state[1].storage_id)
                self.assertNotEqual(fresh_state[1].version_id, held_state[1].version_id)
                self.assertEqual(snapshot(held_output), held_state)
                self.assertIs(leaf.grad, held_leaf)
                self.assert_gradient(held_leaf, shape, ACCUMULATED_LEAF_GRADIENT)
                self.assert_retention(output, True)
                self.assertEqual(snapshot(incoming), seed_state)

    def test_none_reset_after_graph_release_preserves_held_gradient(self):
        for rank in (5, 64):
            with self.subTest(rank=rank):
                leaf, output, shape = self.graph(rank)
                self.assertIsNone(output.retain_grad())
                output.backward(self.seed(shape, FIRST_SEED))
                held_output, held_leaf = output.grad, leaf.grad
                held_state = self.assert_gradient(held_output, shape, FIRST_SEED)
                leaf_state = self.assert_gradient(held_leaf, shape, FIRST_LEAF_GRADIENT)
                self.clear_twice(output, held=held_output)
                self.assertEqual(snapshot(held_leaf), leaf_state)
                output.release()
                leaf.release()
                self.assertEqual(snapshot(held_output), held_state)
                self.assertEqual(snapshot(held_leaf), leaf_state)
                before = self.session.native._attempted
                with self.assertRaises(ht.ProtocolError):
                    output.retains_grad
                self.assertEqual(self.session.native._attempted, before)

    def test_none_reset_after_parent_release_preserves_private_graph(self):
        for rank in (5, 64):
            with self.subTest(rank=rank):
                leaf, output, shape = self.graph(rank)
                self.assertIsNone(output.retain_grad())
                output.backward(self.seed(shape, FIRST_SEED), retain_graph=True)
                held_output, held_leaf = output.grad, leaf.grad
                held_state = self.assert_gradient(held_output, shape, FIRST_SEED)
                leaf_state = self.assert_gradient(held_leaf, shape, FIRST_LEAF_GRADIENT)
                leaf.release()
                self.clear_twice(output, held=held_output)
                self.assertEqual(snapshot(held_leaf), leaf_state)
                output.backward(self.seed(shape, SECOND_SEED))
                self.assert_gradient(output.grad, shape, SECOND_SEED)
                self.assertIsNot(output.grad, held_output)
                self.assertEqual(snapshot(held_output), held_state)
                self.assert_gradient(held_leaf, shape, ACCUMULATED_LEAF_GRADIENT)
                self.assert_retention(output, True)

    def test_zero_grad_none_preserves_selfmul_retention(self):
        for rank in (5, 64):
            with self.subTest(rank=rank):
                leaf, output, shape = self.graph(rank)
                self.assertIsNone(output.retain_grad())
                output.backward(self.seed(shape, FIRST_SEED), retain_graph=True)
                held = output.grad
                held_state = self.assert_gradient(held, shape, FIRST_SEED)
                self.clear_twice(output, held=held, use_zero_grad=True)
                output.backward(self.seed(shape, SECOND_SEED))
                self.assert_gradient(output.grad, shape, SECOND_SEED)
                self.assertIsNot(output.grad, held)
                self.assertEqual(snapshot(held), held_state)
                self.assert_gradient(leaf.grad, shape, ACCUMULATED_LEAF_GRADIENT)
                self.assert_retention(output, True)

    def test_saved_version_mismatch_preserves_retention_and_leaf_gradient(self):
        for rank in (5, 64):
            with self.subTest(rank=rank):
                leaf, output, shape = self.graph(rank)
                self.assertIsNone(output.retain_grad())
                output.backward(self.seed(shape, FIRST_SEED), retain_graph=True)
                held_output, held_leaf = output.grad, leaf.grad
                held_state = self.assert_gradient(held_output, shape, FIRST_SEED)
                leaf_gradient_state = self.assert_gradient(held_leaf, shape, FIRST_LEAF_GRADIENT)
                old_version = leaf.metadata().version
                with ht.no_grad():
                    self.assertIs(leaf.fill_(9.), leaf)
                self.assertEqual(leaf.metadata().version, old_version + 1)
                self.assertEqual(leaf.to_bytes(), packed((9.,) * 6))
                forward_leaf, forward_output = snapshot(leaf), snapshot(output)
                self.assert_retention(output, True)
                self.clear_twice(output, held=held_output)
                self.assertIs(leaf.grad, held_leaf)
                self.assertEqual(snapshot(held_leaf), leaf_gradient_state)
                incoming = self.seed(shape, SECOND_SEED)
                seed_state = snapshot(incoming)
                with self.assertRaises(RuntimeError) as caught:
                    output.backward(incoming, retain_graph=True)
                native_error = caught.exception
                while not isinstance(native_error, ht.NativeError) and native_error.__context__ is not None:
                    native_error = native_error.__context__
                self.assertIsInstance(native_error, ht.NativeError)
                self.assertEqual(native_error.status, 6)
                self.assert_retention(output, True)
                self.assertIs(leaf.grad, held_leaf)
                self.assertEqual(snapshot(held_leaf), leaf_gradient_state)
                self.assertEqual(snapshot(held_output), held_state)
                self.assertEqual(snapshot(leaf), forward_leaf)
                self.assertEqual(snapshot(output), forward_output)
                self.assertEqual(snapshot(incoming), seed_state)
                fresh = output.grad
                fresh_state = self.assert_gradient(fresh, shape, SECOND_SEED)
                self.assertIsNot(fresh, held_output)
                self.assertNotEqual(fresh_state[1].storage_id, held_state[1].storage_id)
                self.assertNotEqual(fresh_state[1].version_id, held_state[1].version_id)
                self.clear_twice(output, held=fresh)
                self.assertEqual(snapshot(held_output), held_state)
                self.assertEqual(snapshot(held_leaf), leaf_gradient_state)


if __name__ == "__main__":
    unittest.main()
