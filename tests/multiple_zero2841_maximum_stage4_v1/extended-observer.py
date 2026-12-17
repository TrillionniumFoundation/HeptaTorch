"""Use the exact qualified rank-N tensor reader without weakening the inline reader."""
import ast
import hashlib
import itertools
import math
from pathlib import Path
import struct
import types

HERE=Path(__file__).resolve().parent
BASIS_SHA="ab65b385b3d1e78ebbabac49744ff551f6a94f885e3017310c9c727e8189f1fc"
BODY_SHA="a152effc6ae560367c393faf2b70f65029fcb0a4b8fd4265fea5d0a9055efd5b"


def need(value,message):
    if not value:raise AssertionError(message)


def extend(original,decoder):
    source=(HERE/"basis-multizero96.py").read_bytes()
    need(hashlib.sha256(source).hexdigest()==BASIS_SHA,"whole original qualified multizero96 source")
    module=ast.parse(source)
    native=next(x for x in module.body if isinstance(x,ast.FunctionDef) and x.name=="native")
    tensor_node=next(x for x in native.body if isinstance(x,ast.FunctionDef) and x.name=="tensor")
    body=b"".join(source.splitlines(keepends=True)[tensor_node.lineno-1:tensor_node.end_lineno])
    need(body==(HERE/"original-rankN-tensor-body.py").read_bytes()
         and hashlib.sha256(body).hexdigest()==BODY_SHA,"every original rank-N tensor reader byte")
    factory=b"def make_tensor(decoder):\n"+body+b"    return tensor\n"
    namespace=dict(need=original.need,itertools=itertools,math=math,struct=struct)
    exec(compile(factory,str(HERE/"basis-multizero96.py")+":whole_tensor","exec",
                 dont_inherit=True,optimize=0),namespace)
    rankn=namespace["make_tensor"](decoder)
    def tensor(memory,token):
        row=memory.row(1,token);node=memory.node(row[6])
        if node[0]<=4:
            return original.tensor(memory,token)
        return rankn(memory,token)
    return types.SimpleNamespace(tensor=tensor,released=original.released)

