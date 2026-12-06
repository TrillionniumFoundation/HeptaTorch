"""Native F32 gradient TensorIterator dimension order and coalescing helpers."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def utility():
    path = HERE.parent / "opt_in_unary_strided/project.py"
    spec = importlib.util.spec_from_file_location("gradient_layout_source", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def apply_extension(parent):
    source = utility()
    contract = json.loads((HERE / "source-contract.json").read_bytes())
    for name, digest in contract["dependencies_sha256"].items():
        if sha(source.body(parent, name)) != digest:
            raise ValueError("gradient layout dependency differs: " + name)
    result = parent
    for filename, digest in contract["native_sources_sha256"].items():
        raw = (HERE / filename).read_bytes()
        if sha(raw) != digest:
            raise ValueError("gradient layout native source differs: " + filename)
        for name, body in source.bodies(raw).items():
            if name in source.bodies(result):
                if source.body(result, name) != body:
                    raise ValueError("incompatible native gradient layout function: " + name)
            else:
                result += body
    return result
