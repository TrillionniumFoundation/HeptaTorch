"""Load the unchanged original full low-rank Memory class from its complete fixed source."""
import ast
import hashlib
from pathlib import Path
import struct

BASIS = Path(__file__).resolve().with_name("basis-half-native.py")
RAW = BASIS.read_bytes()
if hashlib.sha256(RAW).hexdigest() != "9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f":
    raise ValueError("complete original physical Owner reader source")

def require(value, message):
    if not value:
        raise ValueError(message)

tree = ast.parse(RAW, filename=str(BASIS))
selected = []
for node in tree.body:
    if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) and node.targets[0].id in ("BASE", "MASK"):
        selected.append(node)
    if isinstance(node, ast.ClassDef) and node.name == "Memory":
        selected.append(node)
require(len(selected) == 3, "exact original two constants and Memory class")
exec(compile(ast.Module(body=selected, type_ignores=[]), str(BASIS), "exec"), globals())
