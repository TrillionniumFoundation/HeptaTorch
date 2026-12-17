"""Unchanged complete F64 observer and physical transport, with every frame endpoint retained."""
import hashlib
import json
from pathlib import Path
import sys
import binding

ROOT, HERE = binding.ROOT, binding.HERE

def original(inputs):
    lock = json.loads((HERE / "source-lock.json").read_bytes())
    for relative, expected in lock["fixed_sources"].items():
        if relative.startswith(("tests/numeric_predicates/", "tests/half_logical/", "tests/differentiable_view_native_review/")):
            raw = inputs.bind(ROOT / relative, expected["sha256"])
            binding.need(len(raw) == expected["bytes"], "entire original observer input")
    sys.path.insert(0, str(ROOT / "tests"))
    from numeric_predicates import native
    for name, module in list(sys.modules.items()):
        if name.startswith(("numeric_predicates", "half_logical")) and getattr(module, "__file__", None):
            path = Path(module.__file__).resolve()
            binding.need(path.is_relative_to(ROOT / "tests"), "original F64 observer module root")
            relative = str(path.relative_to(ROOT))
            binding.need(relative in lock["fixed_sources"], "complete actual imported observer census")
            inputs.bind(path, lock["fixed_sources"][relative]["sha256"])
    return native

def classes(native):
    class EveryFrame:
        def exchange(self, request):
            before = self.owner()
            response = super().exchange(request)
            after = self.owner()
            self.endpoints.append(dict(request_sha256=hashlib.sha256(request).hexdigest(),
                response_sha256=hashlib.sha256(response).hexdigest(),
                before=dict(pointer=before["pointer"], length=before["length"], live=before["live"],
                            sha256=hashlib.sha256(before["bytes"]).hexdigest()),
                after=dict(pointer=after["pointer"], length=after["length"], live=after["live"],
                           sha256=hashlib.sha256(after["bytes"]).hexdigest())))
            return response
    class Live(EveryFrame, native.Live):
        def __init__(self, *args):
            super().__init__(*args); self.endpoints = []
        def finish(self):
            result = super().finish()
            binding.save(self.directory / "all-frame-endpoints.json", self.endpoints)
            return result
    class Replay(EveryFrame, native.Replay):
        def __init__(self, *args):
            super().__init__(*args); self.endpoints = []
        def finish(self):
            result = super().finish()
            expected = json.loads(self.bind(self.directory / "all-frame-endpoints.json"))
            binding.need(self.endpoints == expected and len(expected) == result["frames"],
                         "every original full Owner endpoint and complete frame consumed")
            return result
    return Live, Replay
