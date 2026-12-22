#!/usr/bin/env python3
"""Native-independent partition geometry and ownership-failure controls."""

from pathlib import Path
import sys
import threading
import types
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bindings" / "python"))
import heptatorch as ht


class View:
    def __init__(self, parent, axis, start, length):
        self.parent, self.axis, self.start, self.length = parent, axis, start, length
        self.released = False

    def release(self):
        self.released = True
        self.parent.released.append(self)
        if self.parent.cleanup_fails:
            raise RuntimeError("injected cleanup failure")


class ObservedTensor(ht.Tensor):
    """Record native-view requests, without implementing tensor arithmetic."""

    def __init__(self, shape):
        self.shape_value = tuple(shape)
        self._session = types.SimpleNamespace(_gate=threading.RLock())
        self.calls, self.released = [], []
        self.fail_at = None
        self.cleanup_fails = False
        self.metadata_dtype = ht.int64
        self.index_values = None

    def metadata(self):
        return types.SimpleNamespace(shape=self.shape_value, dtype=self.metadata_dtype)

    def narrow(self, axis, start, length):
        if self.fail_at == len(self.calls):
            raise RuntimeError("injected allocation failure")
        result = View(self, axis, start, length)
        self.calls.append(result)
        return result

    def tolist(self):
        return self.index_values


def bounds(outputs):
    return [(view.axis, view.start, view.length) for view in outputs]


class PartitionControls(unittest.TestCase):
    def test_frozen_boundary_examples(self):
        cases = [
            ("split", 10, 3, [(0, 3), (3, 3), (6, 3), (9, 1)]),
            ("split", 3, 8, [(0, 3)]),
            ("split", 0, 0, [(0, 0)]),
            ("split", 0, 5, [(0, 0)]),
            ("split", 5, [2, 0, 3, 0], [(0, 2), (2, 0), (2, 3), (5, 0)]),
            ("split", 0, [], []),
            ("split", 0, [0, 0], [(0, 0), (0, 0)]),
            ("chunk", 13, 6, [(0, 3), (3, 3), (6, 3), (9, 3), (12, 1)]),
            ("chunk", 3, 8, [(0, 1), (1, 1), (2, 1)]),
            ("chunk", 0, 3, [(0, 0), (0, 0), (0, 0)]),
            ("tensor_split", 13, 6, [(0, 3), (3, 2), (5, 2), (7, 2), (9, 2), (11, 2)]),
            ("tensor_split", 3, 5, [(0, 1), (1, 1), (2, 1), (3, 0), (3, 0)]),
            ("tensor_split", 0, 3, [(0, 0), (0, 0), (0, 0)]),
            ("tensor_split", 8, [2, 5], [(0, 2), (2, 3), (5, 3)]),
            ("tensor_split", 8, [-3, -1], [(0, 5), (5, 2), (7, 1)]),
            ("tensor_split", 8, [6, 2], [(0, 6), (6, 0), (2, 6)]),
            ("tensor_split", 8, [-99, 99], [(0, 0), (0, 8), (8, 0)]),
            ("tensor_split", 8, [], [(0, 8)]),
            ("tensor_split", 8, [3, 3, 3], [(0, 3), (3, 0), (3, 0), (3, 5)]),
            ("tensor_split", 8, [(1 << 63) - 1, -(1 << 63)],
             [(0, 8), (8, 0), (0, 8)]),
        ]
        for name, extent, argument, expected in cases:
            for shape, dim, axis in [((extent,), 0, 0), ((2, extent, 3), -2, 1)]:
                for functional in (False, True):
                    with self.subTest(name=name, shape=shape, argument=argument,
                                      functional=functional):
                        tensor = ObservedTensor(shape)
                        result = (getattr(ht, name)(tensor, argument, dim)
                                  if functional else getattr(tensor, name)(argument, dim))
                        self.assertIsInstance(result, tuple)
                        self.assertEqual(bounds(result), [(axis, start, length)
                                                          for start, length in expected])
                        self.assertEqual(len({id(view) for view in result}), len(result))
                        self.assertTrue(all(view.parent is tensor for view in result))

    def test_counts_coverage_and_balance(self):
        for extent in range(34):
            for count in range(1, 14):
                for name in ("split", "chunk", "tensor_split"):
                    with self.subTest(name=name, extent=extent, count=count):
                        outputs = getattr(ObservedTensor((extent,)), name)(count)
                        actual = [index for view in outputs
                                  for index in range(view.start, view.start + view.length)]
                        self.assertEqual(actual, list(range(extent)))
                        lengths = [view.length for view in outputs]
                        if name == "tensor_split":
                            self.assertEqual(len(outputs), count)
                            self.assertLessEqual(max(lengths) - min(lengths), 1)
                            self.assertEqual(lengths, sorted(lengths, reverse=True))
                        elif name == "chunk":
                            self.assertLessEqual(len(outputs), count)
                            if not extent:
                                self.assertEqual(len(outputs), count)
                            self.assertEqual(len(set(lengths[:-1])), 1 if len(lengths) > 1 else 0)
                        else:
                            self.assertEqual(lengths[:-1], [count] * (len(outputs) - 1))
                            self.assertLessEqual(lengths[-1], count)

    def test_slice_indices_use_independent_python_sequence_oracle(self):
        import itertools
        for extent in (0, 1, 4, 9):
            population = list(range(extent))
            choices = (-100, -5, -1, 0, 1, 3, 8, 100)
            for indices in itertools.product(choices, repeat=2):
                with self.subTest(extent=extent, indices=indices):
                    result = ObservedTensor((extent,)).tensor_split(indices)
                    boundaries = (0, *indices, extent)
                    expected = [population[start:end]
                                for start, end in zip(boundaries, boundaries[1:])]
                    actual = [population[view.start:view.start + view.length]
                              for view in result]
                    self.assertEqual(actual, expected)

    def test_invalid_arguments_publish_no_views(self):
        cases = [
            ("split", 4, -1, 0, RuntimeError),
            ("split", 4, 0, 0, RuntimeError),
            ("split", 4, [1, 2], 0, RuntimeError),
            ("split", 4, [5, -1], 0, RuntimeError),
            ("split", 4, [], 0, RuntimeError),
            ("split", 4, [2.0, 2], 0, TypeError),
            ("split", 4, 1 << 63, 0, RuntimeError),
            ("chunk", 4, 0, 0, RuntimeError),
            ("chunk", 4, -2, 0, RuntimeError),
            ("chunk", 4, 2.0, 0, TypeError),
            ("tensor_split", 4, 0, 0, RuntimeError),
            ("tensor_split", 4, -1, 0, RuntimeError),
            ("tensor_split", 4, [1 << 63], 0, RuntimeError),
            ("tensor_split", 4, [2.0], 0, TypeError),
        ]
        for name in ("split", "chunk", "tensor_split"):
            cases.extend([(name, 4, 2, 1, IndexError),
                          (name, 4, 2, -2, IndexError),
                          (name, 4, 2, True, TypeError)])
        for name, extent, argument, dim, error in cases:
            with self.subTest(name=name, argument=argument, dim=dim):
                tensor = ObservedTensor((extent,))
                with self.assertRaises(error):
                    getattr(tensor, name)(argument, dim)
                self.assertEqual(tensor.calls, [])
        for name in ("split", "chunk", "tensor_split"):
            with self.assertRaises(RuntimeError):
                getattr(ObservedTensor(()), name)(2)
            with self.assertRaises(TypeError):
                getattr(ht, name)([1, 2, 3], 2)

    def test_partial_construction_releases_reverse_order(self):
        for name in ("split", "chunk", "tensor_split"):
            for fail_at in range(4):
                with self.subTest(name=name, fail_at=fail_at):
                    tensor = ObservedTensor((16,))
                    tensor.fail_at = fail_at
                    with self.assertRaisesRegex(RuntimeError, "injected allocation"):
                        getattr(tensor, name)(4)
                    self.assertEqual(len(tensor.calls), fail_at)
                    self.assertEqual(tensor.released, tensor.calls[::-1])
                    self.assertTrue(all(view.released for view in tensor.calls))

    def test_cleanup_error_preserves_original_error(self):
        tensor = ObservedTensor((16,))
        tensor.fail_at, tensor.cleanup_fails = 3, True
        with self.assertRaisesRegex(RuntimeError, "injected allocation") as raised:
            tensor.chunk(4)
        self.assertEqual(len(raised.exception.__notes__), 3)
        self.assertEqual(tensor.released, tensor.calls[::-1])

    def test_native_tensor_indices_boundary(self):
        tensor = ObservedTensor((8,))
        indices = ObservedTensor((3,))
        indices.index_values = [6, 2, -1]
        self.assertEqual(bounds(tensor.tensor_split(indices)),
                         [(0, 0, 6), (0, 6, 0), (0, 2, 5), (0, 7, 1)])
        sections = ObservedTensor(())
        sections.index_values = 3
        self.assertEqual(bounds(tensor.tensor_split(sections)),
                         [(0, 0, 3), (0, 3, 3), (0, 6, 2)])
        for shape, dtype in [((1, 1), ht.int64), ((), ht.float32), ((1,), ht.bool)]:
            invalid = ObservedTensor(shape)
            invalid.metadata_dtype = dtype
            with self.assertRaises(RuntimeError):
                tensor.tensor_split(invalid)


if __name__ == "__main__":
    unittest.main(verbosity=2)
