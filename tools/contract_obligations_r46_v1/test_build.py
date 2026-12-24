"""Regression tests for the static contract mapper; no tensor runtime is imported."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
import build as mapper

class SchemaTests(unittest.TestCase):
    def test_alias_transition_optional_list_and_out(self):
        s = mapper.parse_schema('scatter.out(Tensor(a! -> a|b) self, Tensor?[] values, *, int[2] dims=[1, 2], Tensor(b!) out) -> Tensor(b!)')
        self.assertEqual(s["overload"], "out")
        self.assertEqual(s["mutable_arguments"], ["self", "out"])
        self.assertEqual(s["out_arguments"], ["out"])
        self.assertEqual(s["arguments"][0]["alias_annotations"], ["a! -> a|b"])
        self.assertTrue(s["arguments"][1]["optional"])
        self.assertEqual(s["arguments"][1]["list_extents"], [""])
        self.assertEqual(s["arguments"][2]["default"], "[1, 2]")
        self.assertTrue(s["arguments"][3]["keyword_only"])
        self.assertEqual(s["returns"][0]["alias_annotations"], ["b!"])

    def test_quoted_delimiters_and_named_results(self):
        s = mapper.parse_schema('aten::test(Tensor x, str label="a=b,c", str quote="a\\\"b") -> (Tensor(a) first, Tensor? second)')
        self.assertEqual(s["operator"], "aten::test")
        self.assertEqual(s["arguments"][1]["default"], '"a=b,c"')
        self.assertEqual([r["name"] for r in s["returns"]], ["first", "second"])

    def test_original_leading_whitespace_is_parseable(self):
        s = mapper.parse_schema(" _safe_softmax(Tensor self, int dim, ScalarType? dtype=None) -> Tensor")
        self.assertEqual(s["operator"], "_safe_softmax")

    def test_empty_results_and_inplace(self):
        self.assertEqual(mapper.parse_schema("release_(Tensor(a!) self) -> ()")["returns"], [])
        self.assertTrue(mapper.parse_schema("release_(Tensor(a!) self) -> ()")["spelled_inplace"])
        self.assertFalse(mapper.parse_schema("__and__(Tensor self, Tensor other) -> Tensor")["spelled_inplace"])

    def test_rejects_malformed_or_ambiguous_schema(self):
        for value in ("f(Tensor x", "f(Tensor) -> Tensor", "f(Tensor x) Tensor",
                      "f(Tensor x, *, *, int y=1) -> Tensor",
                      "f(Tensor x, int[] y=[1, 2) -> Tensor"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                mapper.parse_schema(value)

class SourceTests(unittest.TestCase):
    def catalog(self, path, source):
        return mapper.client_catalog(path, source.encode())

    def resolve(self, target, clients):
        definitions = {}
        for c in clients.values(): definitions.update(c["definitions"])
        return mapper.resolve_export(target, clients, definitions)

    def test_reexport_chain_without_importing_client(self):
        clients = {
            "root": self.catalog("pkg/__init__.py", 'from .bridge import op\n__all__ = ["op"]\n'),
            "bridge": self.catalog("pkg/bridge.py", 'from .impl import actual as op\n'),
            "impl": self.catalog("pkg/impl.py", 'raise RuntimeError("must not run")\ndef actual(x):\n    return x\n')}
        self.assertEqual(self.resolve("pkg.op", clients), "pkg.impl.actual")

    def test_rebinding_never_uses_old_definition(self):
        for ending in ("op = 42\n", "if True:\n    op = other\n"):
            c = self.catalog("pkg/impl.py", "def op(x):\n    return x\n" + ending)
            self.assertIsNone(self.resolve("pkg.impl.op", {"impl": c}))

    def test_cycles_and_dynamic_exports_remain_unresolved(self):
        clients = {
            "a": self.catalog("pkg/a.py", "from .b import op\n"),
            "b": self.catalog("pkg/b.py", "from .a import op\n")}
        self.assertIsNone(self.resolve("pkg.a.op", clients))
        c = self.catalog("pkg/__init__.py", "__all__ = discover()\n")
        self.assertFalse(c["exports_fully_static"])

    def test_star_import_and_conditional_exports_are_conservative(self):
        c = self.catalog("pkg/a.py", "def op(x):\n    return x\nfrom unknown import *\n")
        self.assertIsNone(self.resolve("pkg.a.op", {"a": c}))
        c = self.catalog("pkg/a.py", "__all__ = [\"op\"]\nif enabled:\n    __all__ += [\"extra\"]\n")
        self.assertFalse(c["exports_fully_static"])
        c = self.catalog("pkg/a.py", "__all__ = [\"op\"]\n__all__ *= 2\n")
        self.assertFalse(c["exports_fully_static"])

    def test_nested_calls_are_not_attributed_to_parent(self):
        c = self.catalog("pkg/a.py", "def outer(x):\n    def child():\n        hidden(9)\n    return native.command(3, 12, x)\n")
        d = c["definitions"]["pkg.a.outer"]
        self.assertEqual([x["name"] for x in d["calls"]], ["native.command"])
        self.assertEqual(d["calls"][0]["arguments"], ["3", "12", "x"])

    def test_keyword_expansions_and_order_are_lossless(self):
        c = self.catalog("pkg/a.py", "def f(x):\n    return op(x, first=1, **left, last=2, **right)\n")
        call = c["definitions"]["pkg.a.f"]["calls"][0]
        self.assertEqual(call["keywords"], [
            {"name": "first", "expression": "1"},
            {"name": None, "expression": "left"},
            {"name": "last", "expression": "2"},
            {"name": None, "expression": "right"}])
        c = self.catalog("pkg/a.py", "def op(x):\n    return x\ndef other(x):\n    return x\nop += other\n")
        self.assertIsNone(self.resolve("pkg.a.op", {"a": c}))

    def test_void_call_is_preserved(self):
        code = b'fn run(x:u64) -> () effects(write) entry(b)\nblock b(x:u64)\n  call(x) {"function":"sink"}\n  ret()\nend\n'
        row = mapper.hia_catalog("a.hepta", code, "a")["a::run"]
        self.assertEqual(row["calls"], [{"name": "sink", "line": 3}])

    def test_complete_unit_and_owner_ambiguity(self):
        code = b'fn op(x:u64) -> (u64) effects(pure) entry(b)\nblock b(x:u64)\n  y:u64 = call(x) {"function":"helper"}\n  ret(y)\nend\n'
        a = mapper.hia_catalog("a.hepta", code, "a")
        b = mapper.hia_catalog("b.hepta", code, "b")
        self.assertEqual(list(a), ["a::op"])
        self.assertEqual(list(b), ["b::op"])
        self.assertEqual(a["a::op"]["calls"], [{"name": "helper", "line": 3}])
        with self.assertRaises(ValueError):
            mapper.hia_catalog("a.hepta", code[:-4], "a")

    def test_external_signatures_are_not_function_owners(self):
        external = b"fn imported(x:u64) -> (u64) effects(pure) external()\n"
        body = b"fn real(x:u64) -> (u64) effects(pure) entry(b)\nblock b(x:u64)\n  ret(x)\nend\n"
        rows = mapper.hia_catalog("unit.hepta", external + body, "unit")
        self.assertEqual(list(rows), ["unit::real"])
        self.assertEqual(rows["unit::real"]["first_line"], 2)

    def test_empty_registry_is_source_checked_not_executed(self):
        mapper.registry_is_empty(b"VERIFIERS = MappingProxyType({})\n")
        for source in (b"VERIFIERS = MappingProxyType({'x': witness})\n",
                       b"VERIFIERS = load_remote()\n",
                       b"VERIFIERS = MappingProxyType({})\nVERIFIERS = other\n"):
            with self.assertRaises(ValueError): mapper.registry_is_empty(source)

class PinTests(unittest.TestCase):
    def test_exact_bytes_digest_git_and_safe_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = b"frozen source\n"
            (root / "input.py").write_bytes(data)
            pin = mapper.identity(data)
            pin["git_blob_sha1"] = hashlib.sha1(b"blob 14\0" + data).hexdigest()
            self.assertEqual(mapper.read_bound(root, "input.py", pin), data)
            for wrong in ({**pin, "bytes": 1}, {**pin, "sha256": "0" * 64},
                          {**pin, "git_blob_sha1": "0" * 40}):
                with self.assertRaises(ValueError): mapper.read_bound(root, "input.py", wrong)
            for name in ("../input.py", str(root / "input.py")):
                with self.assertRaises(ValueError): mapper.read_bound(root, name, pin)
            (root / "link.py").symlink_to(root / "input.py")
            with self.assertRaises(ValueError): mapper.read_bound(root, "link.py", pin)

if __name__ == "__main__":
    unittest.main(verbosity=2)
