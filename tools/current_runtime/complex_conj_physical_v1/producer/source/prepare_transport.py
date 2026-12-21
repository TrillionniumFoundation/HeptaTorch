"""Only add ordinary conjugation transport to the frozen ten-file binding."""
import ast
import difflib
import hashlib
import json
from pathlib import Path
import shutil

W = Path(__file__).resolve().parents[1]
source = W / "frozen/bindings/python/heptatorch"
target = W / "transport-v1/bindings/python/heptatorch"
assert not target.exists()
shutil.copytree(source, target)
delta = W / "transport-v1/delta"
(delta / "before").mkdir(parents=True)
(delta / "after").mkdir()
addition = '''    def conj_physical(self):
        """Return an eager native conjugate; real and integral tensors are unchanged."""
        with self._session._gate:
            handle = self._session._handle(self)
            if self.dtype not in (complex64, complex128):
                return self
            return self._session._wrap(self._session.native.command(3, 60122, handle))

'''
before = (source / "_tensor.py").read_text()
assert hashlib.sha256(before.encode()).hexdigest() == "e0c0f968009f1a78e344d8a0a1f43ce4ed01a2f542a34eab9b5769d5cf2b8286"
needle = "    def _unary(self, operation):\n"
assert before.count(needle) == 1
after = before.replace(needle, addition + needle)
assert after.replace(addition, "", 1) == before
bt, at = ast.parse(before), ast.parse(after)
for old, new in zip(bt.body, at.body):
    if isinstance(new, ast.ClassDef) and new.name == "Tensor":
        assert sum(isinstance(x, ast.FunctionDef) and x.name == "conj_physical" for x in new.body) == 1
        new.body = [x for x in new.body if not (isinstance(x, ast.FunctionDef) and x.name == "conj_physical")]
assert ast.dump(bt, include_attributes=False) == ast.dump(at, include_attributes=False)
updates = {"_tensor.py": (before, after)}
before_init = (source / "__init__.py").read_text()
fragment = '\nfrom ._functional_complex import conj_physical\n__all__ += ["conj_physical"]\n'
updates["__init__.py"] = (before_init, before_init + fragment)
added = '''"""Ordinary native complex operations; Tensor arithmetic stays in HIA."""
from ._tensor import Tensor


def conj_physical(input):
    if not isinstance(input, Tensor):
        raise TypeError("conj_physical(): input must be a Tensor")
    return input.conj_physical()
'''
(target / "_functional_complex.py").write_text(added)
(delta / "_functional_complex.py").write_text(added)
rows = []
for name, (old, new) in updates.items():
    (delta / "before" / name).write_text(old)
    (delta / "after" / name).write_text(new)
    (target / name).write_text(new)
    (delta / (name + ".diff")).write_text("".join(difflib.unified_diff(old.splitlines(True), new.splitlines(True), fromfile="before/" + name, tofile="after/" + name)))
    rows.append(dict(path=name, before=dict(bytes=len(old.encode()), sha256=hashlib.sha256(old.encode()).hexdigest()),
                     after=dict(bytes=len(new.encode()), sha256=hashlib.sha256(new.encode()).hexdigest())))
for p in sorted(target.glob("*.py")):
    compile(p.read_text(), str(p), "exec")
    if p.name not in updates and p.name != "_functional_complex.py":
        assert p.read_bytes() == (source / p.name).read_bytes()
report = dict(schema="heptatorch.complex-conj-physical.transport-source.v1", status="PASS_COMPLETE_INVERSE",
              changed=rows, added=[dict(path="_functional_complex.py", bytes=len(added.encode()),
                                       sha256=hashlib.sha256(added.encode()).hexdigest())],
              original_methods_unchanged=True, numerical_work_in_python=False,
              opcode=3, kind=60122, noncomplex_returns_identical_object=True,
              out_supported=False, lazy_conj_supported=False,
              files={p.name:dict(bytes=p.stat().st_size, sha256=hashlib.sha256(p.read_bytes()).hexdigest())
                     for p in sorted(target.glob("*.py"))})
(W / "transport-v1/report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
print(json.dumps(dict(status=report["status"], files=len(report["files"]))))
