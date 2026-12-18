import hashlib
import importlib.util
import json
from pathlib import Path
import sys

def need(test, text):
    if not test:
        raise ValueError(text)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

payload = json.loads(sys.stdin.read())
need(set(payload) == {"config", "files"}, "exact payload")
config = payload["config"]
need(config["schema"] == "heptatorch.family-source-coverage-readonly.r152.v1", "exact scope")
need(set(config["files"]) == set(payload["files"]), "entire frozen code population")
root = Path(config["root"])
need(str(root) == "/data/heptatorch-family-source-coverage-r152-v1", "fresh exact scope root")
root.mkdir(exist_ok=False)
repository = root / "repository"
inputs = {}
for relative, expected in config["files"].items():
    path = Path(relative)
    need(not path.is_absolute() and ".." not in path.parts, "safe frozen source path")
    raw = payload["files"][relative].encode("utf-8")
    need(pin(raw) == expected, "whole staged code " + relative)
    destination = repository / relative
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("xb") as stream:
        stream.write(raw)
    need(destination.read_bytes() == raw, "whole staged code readback")
    inputs[str(destination)] = expected

def bind(path):
    path = Path(path)
    raw = path.read_bytes()
    value = pin(raw)
    need(inputs.setdefault(str(path), value) == value, "every repeated full binding identical")
    return raw

target = repository / "tools/current_runtime/resource_frame_domain_r151_v1/family_source.py"
spec = importlib.util.spec_from_file_location("actual_family_source_coverage", target)
module = importlib.util.module_from_spec(spec)
exec(compile(bind(target), str(target), "exec"), module.__dict__)
report = module.verify(repository, Path(config["build"]), bind)
need(report["status"] == "PASS_ORIGINAL_RESOURCE_FAMILY_TRACE_SOURCE_COVERAGE", "actual source coverage")
need(report["runtime_family_trace_required"] is True and
     report["no_intermediate_new_family_for_original_frames"] is False and
     report["static_global_indirect_address_proof_complete"] is False,
     "preserve explicit runtime proof requirement")
for path, expected in list(inputs.items()):
    need(pin(Path(path).read_bytes()) == expected, "all complete source/native inputs reread")
report["bootstrap_full_input_census"] = inputs
report["bootstrap_all_inputs_reread_equal"] = True
raw = (json.dumps(report, sort_keys=True, indent=2) + "\n").encode()
output = root / "report.json"
with output.open("xb") as stream:
    stream.write(raw)
need(output.read_bytes() == raw, "whole final report readback")
print(json.dumps(dict(status=report["status"], report=pin(raw), output=str(output),
                     entry_virtual_address=report["entry_virtual_address"],
                     return_virtual_address=report["return_virtual_address"],
                     runtime_family_trace_required=True, static_global_indirect_address_proof_complete=False)), flush=True)
