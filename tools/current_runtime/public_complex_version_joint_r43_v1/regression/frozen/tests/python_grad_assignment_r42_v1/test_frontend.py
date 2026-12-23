"""Stdlib protocol tests with a mocked transport, not native execution."""

from pathlib import Path
import sys
import threading
import unittest
from unittest import mock
import weakref


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "bindings/python"))
import heptatorch as ht


def mock_session():
    session = object.__new__(ht.TensorSession)
    session.native = mock.Mock(spec=ht.NativeSession, closed=False)
    session._gate = threading.RLock()
    session._tensors = weakref.WeakValueDictionary()
    return session


def public_tensor(session, slot=1, *, rankn=False):
    handle = (1 << 32) | (1 << 24) | slot
    return session._wrap(ht.Response(97, handle, b""), rankn=rankn)


class GradientFrontendTests(unittest.TestCase):
    def setUp(self):
        self.session = mock_session()
        self.target = public_tensor(self.session)
        self.gradient = public_tensor(self.session, 2)

    def assert_single_command(self, *command):
        self.session.native.command.assert_called_once_with(*command)
        self.session.native.request.assert_not_called()

    def mutations(self):
        return (
            ("assign", 92, lambda: setattr(self.target, "grad", self.gradient)),
            ("clear", 92, lambda: setattr(self.target, "grad", None)),
            ("zero-none", 92, self.target.zero_grad),
            ("zero-values", 8, lambda: self.target.zero_grad(set_to_none=False)),
            ("retain", 93, self.target.retain_grad),
        )

    def test_assignment_sends_existing_public_handle_once(self):
        self.session.native.command.return_value = ht.Response(92, 1, b"")
        self.target.grad = self.gradient
        self.assert_single_command(92, self.target._handle, self.gradient._handle)
        self.assertFalse(self.gradient._released)

    def test_none_assignment_does_not_query_metadata_or_release_wrappers(self):
        for rankn in (False, True):
            with self.subTest(rankn=rankn):
                self.target._rankn = rankn
                self.session.native.reset_mock()
                self.session.native.command.return_value = ht.Response(92, 1, b"")
                self.target.grad = None
                self.assert_single_command(92, self.target._handle, 0)
                self.assertFalse(self.gradient._released)
                self.assertIs(self.session._tensors[self.gradient._handle], self.gradient)

    def test_invalid_gradient_objects_are_rejected_before_transport(self):
        for value in (False, 0, 0.0, "", [], {}, object(), ht.reference(1), self.gradient._handle):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    self.target.grad = value
        self.session.native.command.assert_not_called()
        self.session.native.request.assert_not_called()

    def test_cross_session_gradient_is_rejected_even_when_handles_match(self):
        peer = mock_session()
        foreign = public_tensor(peer, 2)
        self.assertEqual(foreign._handle, self.gradient._handle)
        with self.assertRaises(ValueError):
            self.target.grad = foreign
        self.session.native.command.assert_not_called()
        peer.native.command.assert_not_called()

    def test_released_gradient_is_rejected_before_transport(self):
        self.gradient._released = True
        with self.assertRaises(ht.ProtocolError):
            self.target.grad = self.gradient
        self.session.native.command.assert_not_called()

    def test_released_target_or_closed_session_rejects_all_gradient_operations(self):
        for released, closed in ((True, False), (False, True)):
            self.target._released = released
            self.session.native.closed = closed
            operations = [(name, action) for name, opcode, action in self.mutations()]
            operations += [("get", lambda: self.target.grad),
                           ("retains", lambda: self.target.retains_grad)]
            for name, action in operations:
                with self.subTest(released=released, closed=closed, operation=name):
                    with self.assertRaises(ht.ProtocolError):
                        action()
            self.session.native.command.assert_not_called()
            self.session.native.request.assert_not_called()

    def test_successful_mutations_return_none(self):
        for name, opcode, action in self.mutations():
            with self.subTest(operation=name):
                self.session.native.reset_mock()
                self.session.native.command.return_value = ht.Response(opcode, 1, b"")
                self.assertIsNone(action())
                self.session.native.command.assert_called_once()
                self.session.native.request.assert_not_called()

    def test_assignment_rejects_invalid_success_acknowledgements(self):
        for value in (self.gradient, None):
            for result, payload in ((0, b""), (2, b""), (self.gradient._handle, b""),
                                    (ht.reference(1), b""), (1, b"unexpected")):
                with self.subTest(gradient=value, result=result, payload=payload):
                    self.session.native.reset_mock()
                    self.session.native.command.return_value = ht.Response(92, result, payload)
                    with self.assertRaises(ht.ProtocolError):
                        self.target.grad = value
                    expected = 0 if value is None else value._handle
                    self.assert_single_command(92, self.target._handle, expected)
                    self.assertFalse(self.target._released)
                    self.assertFalse(self.gradient._released)

    def test_zero_grad_rejects_invalid_success_acknowledgements(self):
        for set_to_none in (False, True):
            opcode = 92 if set_to_none else 8
            for result, payload in ((0, b""), (2, b""), (1, b"unexpected")):
                with self.subTest(set_to_none=set_to_none, result=result, payload=payload):
                    self.session.native.reset_mock()
                    self.session.native.command.return_value = ht.Response(opcode, result, payload)
                    with self.assertRaises(ht.ProtocolError):
                        self.target.zero_grad(set_to_none=set_to_none)
                    command = (92, self.target._handle, 0) if set_to_none else (8, self.target._handle)
                    self.assert_single_command(*command)

    def test_retain_grad_rejects_invalid_success_acknowledgements(self):
        for result, payload in ((0, b""), (2, b""), (self.target._handle, b""), (1, b"unexpected")):
            with self.subTest(result=result, payload=payload):
                self.session.native.reset_mock()
                self.session.native.command.return_value = ht.Response(93, result, payload)
                with self.assertRaises(ht.ProtocolError):
                    self.target.retain_grad()
                self.assert_single_command(93, self.target._handle)

    def test_zero_grad_uses_the_existing_opcodes(self):
        for set_to_none in (False, True):
            with self.subTest(set_to_none=set_to_none):
                self.session.native.reset_mock()
                opcode = 92 if set_to_none else 8
                self.session.native.command.return_value = ht.Response(opcode, 1, b"")
                self.assertIsNone(self.target.zero_grad(set_to_none=set_to_none))
                command = (92, self.target._handle, 0) if set_to_none else (8, self.target._handle)
                self.assert_single_command(*command)

    def test_zero_grad_flag_requires_bool_before_transport(self):
        for value in (None, 0, 1, 0.0, "", [], {}, object(), self.gradient):
            with self.subTest(value=value):
                with self.assertRaisesRegex(TypeError, "set_to_none must be bool"):
                    self.target.zero_grad(set_to_none=value)
        self.session.native.command.assert_not_called()
        self.session.native.request.assert_not_called()

    def test_retain_grad_has_no_frontend_leaf_or_dtype_gate(self):
        self.target._rankn = True
        self.session.native.command.return_value = ht.Response(93, 1, b"")
        self.assertIsNone(self.target.retain_grad())
        self.assert_single_command(93, self.target._handle)

    def test_native_status_errors_propagate_unchanged_without_retry(self):
        for name, opcode, action in self.mutations():
            for status in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 100):
                with self.subTest(operation=name, status=status):
                    error = ht.NativeError(status)
                    self.session.native.reset_mock()
                    self.session.native.command.side_effect = error
                    with self.assertRaises(ht.NativeError) as caught:
                        action()
                    self.assertIs(caught.exception, error)
                    self.assertEqual(caught.exception.status, status)
                    self.session.native.command.assert_called_once()
                    self.session.native.request.assert_not_called()
                    self.assertFalse(self.target._released)
                    self.assertFalse(self.gradient._released)

    def test_gradient_getter_accepts_only_empty_zero_as_none(self):
        self.session.native.command.return_value = ht.Response(91, 0, b"")
        self.assertIsNone(self.target.grad)
        self.assert_single_command(91, self.target._handle)
        for result, payload in ((0, b"unexpected"), (1, b""), (ht.reference(1), b""),
                                (self.gradient._handle, b"unexpected")):
            with self.subTest(result=result, payload=payload):
                self.session.native.command.return_value = ht.Response(91, result, payload)
                with self.assertRaises(ht.ProtocolError):
                    self.target.grad

    def test_gradient_getter_reuses_public_wrapper_and_propagates_rankn(self):
        self.target._rankn = True
        self.session.native.command.side_effect = [
            ht.Response(91, self.gradient._handle, b""), ht.Response(147, 1, b"")]
        self.assertIs(self.target.grad, self.gradient)
        self.assertTrue(self.gradient._rankn)
        self.assertFalse(self.gradient._released)
        self.assertEqual(self.session.native.command.call_args_list, [
            mock.call(91, self.target._handle), mock.call(147, 1, 5, self.gradient._handle)])
        self.session.native.request.assert_not_called()

    def test_gradient_getter_balances_cached_legacy_reference(self):
        self.session.native.command.side_effect = [
            ht.Response(91, self.gradient._handle, b""), ht.Response(41, 1, b"")]
        self.assertIs(self.target.grad, self.gradient)
        self.assertFalse(self.gradient._rankn)
        self.assertFalse(self.gradient._released)
        self.assertEqual(self.session.native.command.call_args_list, [
            mock.call(91, self.target._handle), mock.call(41, self.gradient._handle)])
        self.session.native.request.assert_not_called()

    def test_gradient_getter_keeps_first_owned_reference(self):
        for slot, rankn in ((3, False), (4, True)):
            with self.subTest(rankn=rankn):
                self.target._rankn = rankn
                handle = (1 << 32) | (1 << 24) | slot
                self.session.native.reset_mock()
                self.session.native.command.return_value = ht.Response(91, handle, b"")
                result = self.target.grad
                self.assertEqual(result._handle, handle)
                self.assertEqual(result._rankn, rankn)
                self.assertFalse(result._released)
                self.assertIs(self.session._tensors[handle], result)
                self.assert_single_command(91, self.target._handle)

    def test_cached_gradient_getter_rejects_invalid_reference_release_ack(self):
        self.target._rankn = True
        for result, payload in ((0, b""), (2, b""), (1, b"unexpected")):
            with self.subTest(result=result, payload=payload):
                self.session.native.reset_mock()
                self.session.native.command.side_effect = [
                    ht.Response(91, self.gradient._handle, b""),
                    ht.Response(147, result, payload)]
                with self.assertRaises(ht.ProtocolError):
                    self.target.grad
                self.assertFalse(self.gradient._released)
                self.assertEqual(self.session.native.command.call_args_list, [
                    mock.call(91, self.target._handle),
                    mock.call(147, 1, 5, self.gradient._handle)])
                self.session.native.request.assert_not_called()

    def test_gradient_getter_rejects_republication_of_released_handle(self):
        self.gradient._released = True
        self.session.native.command.return_value = ht.Response(91, self.gradient._handle, b"")
        with self.assertRaises(ht.ProtocolError):
            self.target.grad
        self.assert_single_command(91, self.target._handle)

    def test_retains_grad_validates_boolean_response(self):
        for value in (0, 1):
            self.session.native.command.return_value = ht.Response(94, value, b"")
            self.assertIs(self.target.retains_grad, bool(value))
        for value, payload in ((2, b""), (0, b"unexpected"), (1, b"unexpected")):
            with self.subTest(value=value, payload=payload):
                self.session.native.command.return_value = ht.Response(94, value, payload)
                with self.assertRaises(ht.ProtocolError):
                    self.target.retains_grad


if __name__ == "__main__":
    unittest.main()
