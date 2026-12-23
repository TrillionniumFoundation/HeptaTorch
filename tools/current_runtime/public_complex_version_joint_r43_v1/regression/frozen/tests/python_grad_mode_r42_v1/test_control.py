"""Stdlib control-state tests; these do not execute a native Tensor runtime."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
import threading
import unittest


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "bindings/python"))
import heptatorch as ht


class GradientControlTests(unittest.TestCase):
    def setUp(self):
        previous = ht.is_grad_enabled()
        self.addCleanup(ht.set_grad_enabled, previous)
        ht.set_grad_enabled(True)

    def test_exports_preserve_partition_features(self):
        for name in ("no_grad", "enable_grad", "set_grad_enabled", "is_grad_enabled",
                     "split", "chunk", "tensor_split"):
            self.assertIn(name, ht.__all__)
            self.assertTrue(callable(getattr(ht, name)))

    def test_nested_modes_restore_each_enclosing_state(self):
        self.assertTrue(ht.is_grad_enabled())
        with ht.no_grad():
            self.assertFalse(ht.is_grad_enabled())
            with ht.no_grad():
                self.assertFalse(ht.is_grad_enabled())
                with ht.enable_grad():
                    self.assertTrue(ht.is_grad_enabled())
                self.assertFalse(ht.is_grad_enabled())
            self.assertFalse(ht.is_grad_enabled())
        self.assertTrue(ht.is_grad_enabled())

    def test_exception_restores_mode_without_suppressing_error(self):
        error = ValueError("body refused")
        with self.assertRaises(ValueError) as caught:
            with ht.no_grad():
                with ht.enable_grad():
                    raise error
        self.assertIs(caught.exception, error)
        self.assertTrue(ht.is_grad_enabled())

    def test_set_grad_enabled_function_and_context_semantics(self):
        change = ht.set_grad_enabled(False)
        self.assertFalse(ht.is_grad_enabled())
        with change:
            self.assertFalse(ht.is_grad_enabled())
            with ht.set_grad_enabled(True):
                self.assertTrue(ht.is_grad_enabled())
            self.assertFalse(ht.is_grad_enabled())
        self.assertTrue(ht.is_grad_enabled())
        self.assertIn("mode=False", repr(change))

    def test_invalid_modes_leave_state_unchanged(self):
        for initial in (False, True):
            ht.set_grad_enabled(initial)
            for value in (None, 0, 1, "false", [], object()):
                with self.subTest(initial=initial, value=value):
                    with self.assertRaisesRegex(TypeError, "gradient mode must be bool"):
                        ht.set_grad_enabled(value)
                    self.assertIs(ht.is_grad_enabled(), initial)

    def test_bare_and_parenthesized_decorators_preserve_caller_mode(self):
        for decorator, enabled in ((ht.no_grad, False), (ht.no_grad(), False),
                                   (ht.enable_grad, True), (ht.enable_grad(), True)):
            with self.subTest(decorator=decorator):
                def operation(value):
                    return value, ht.is_grad_enabled()
                wrapped = decorator(operation)
                self.assertEqual(wrapped.__name__, operation.__name__)
                self.assertIs(wrapped.__wrapped__, operation)
                for outer in (False, True):
                    with ht.set_grad_enabled(outer):
                        self.assertEqual(wrapped(17), (17, enabled))
                        self.assertIs(ht.is_grad_enabled(), outer)

    def test_set_mode_decorator_does_not_change_definition_time_state(self):
        @ht.set_grad_enabled(False)
        def operation():
            return ht.is_grad_enabled()
        self.assertTrue(ht.is_grad_enabled())
        self.assertFalse(operation())
        self.assertTrue(ht.is_grad_enabled())

    def test_recursive_decorator_clones_preserve_nested_enable(self):
        @ht.no_grad()
        def operation(depth):
            self.assertFalse(ht.is_grad_enabled())
            with ht.enable_grad():
                if depth:
                    operation(depth - 1)
                self.assertTrue(ht.is_grad_enabled())
            self.assertFalse(ht.is_grad_enabled())
        operation(4)
        self.assertTrue(ht.is_grad_enabled())

    def test_generator_send_throw_and_return_restore_caller_state(self):
        observed = []
        @ht.no_grad()
        def operation():
            try:
                received = yield ht.is_grad_enabled()
                observed.append((received, ht.is_grad_enabled()))
                try:
                    yield ht.is_grad_enabled()
                except ValueError:
                    observed.append(("throw", ht.is_grad_enabled()))
                return 29
            finally:
                observed.append(("finally", ht.is_grad_enabled()))
        iterator = operation()
        self.assertTrue(ht.is_grad_enabled())
        self.assertFalse(next(iterator))
        self.assertTrue(ht.is_grad_enabled())
        self.assertFalse(iterator.send("sent"))
        self.assertTrue(ht.is_grad_enabled())
        with self.assertRaises(StopIteration) as stopped:
            iterator.throw(ValueError("injected"))
        self.assertEqual(stopped.exception.value, 29)
        self.assertEqual(observed, [("sent", False), ("throw", False), ("finally", False)])
        self.assertTrue(ht.is_grad_enabled())

    def test_generator_close_runs_finally_in_its_decorated_mode(self):
        observed = []
        @ht.no_grad
        def operation():
            try:
                yield ht.is_grad_enabled()
            finally:
                observed.append(ht.is_grad_enabled())
        iterator = operation()
        self.assertFalse(next(iterator))
        iterator.close()
        self.assertEqual(observed, [False])
        self.assertTrue(ht.is_grad_enabled())

    def test_class_decorator_warns_and_controls_constructor_only(self):
        class Constructed:
            def __init__(self):
                self.mode = ht.is_grad_enabled()
        with self.assertWarns(FutureWarning):
            decorated = ht.no_grad()(Constructed)
        self.assertFalse(decorated().mode)
        self.assertTrue(ht.is_grad_enabled())

    def test_mode_is_thread_local_with_shared_decorator(self):
        barrier = threading.Barrier(3, timeout=5)
        @ht.no_grad()
        def disabled():
            barrier.wait()
            return ht.is_grad_enabled()
        def worker():
            before = ht.is_grad_enabled()
            inside = disabled()
            return before, inside, ht.is_grad_enabled()
        with ht.no_grad():
            with ThreadPoolExecutor(max_workers=2) as executor:
                futures = [executor.submit(worker) for ordinal in range(2)]
                barrier.wait()
                self.assertFalse(ht.is_grad_enabled())
                self.assertEqual([future.result(timeout=5) for future in futures],
                                 [(True, False, True), (True, False, True)])
        self.assertTrue(ht.is_grad_enabled())


if __name__ == "__main__":
    unittest.main()
