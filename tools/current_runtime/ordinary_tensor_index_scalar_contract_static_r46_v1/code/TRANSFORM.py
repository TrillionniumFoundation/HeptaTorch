"""Exact one-method scalar-index insertion against canonical main."""
import ast
import hashlib

PARENT_GIT_BLOB = "24a81537b210e01c3975fc94791b54a430dfb9bb"
ANCHOR = b'    def __bool__(self):\n        return bool(self.item())\n'
ADDED = "    def __index__(self):\n        with self._session._gate:\n            metadata = self.metadata()\n            if metadata.dtype not in (int64, bool_dtype) or metadata.numel != 1:\n                raise TypeError(\n                    \"only integer tensors of a single element can be converted to an index\")\n            return int(self.item())\n\n".encode("utf-8")

def git_blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()

def transform(raw):
    if type(raw) is not bytes or git_blob(raw) != PARENT_GIT_BLOB:
        raise ValueError("scalar-index parent must be the complete canonical-main blob")
    tree = ast.parse(raw)
    tensor = [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "Tensor"]
    if len(tensor) != 1 or any(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == "__index__" for n in tensor[0].body):
        raise ValueError("unexpected Tensor class or pre-existing __index__")
    if raw.count(ANCHOR) != 1:
        raise ValueError("scalar-index insertion anchor is not unique")
    return raw.replace(ANCHOR, ADDED + ANCHOR, 1)
