"""Exact existing genuine environment inputs, checked before and after new calls."""
import hashlib
import json
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
EXPECTED = {'schema': 'r54.logical-not.fixed-genuine-environment-inputs.v1', 'python': {'bytes': 31062600, 'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-reference-environment-v3/prefix/bin/python3.12', 'sha256': '4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d'}, 'wheel': {'bytes': 209530490, 'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-reference-environment-v3/archives/torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl', 'sha256': '0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3'}, 'pip_install': {'bytes': 158892, 'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-reference-environment-v3/fresh-pip-install.json', 'sha256': 'a421befe11b9021fab813e9b668f3796abcafbb193bce1809f45419b209bdd96'}, 'actual_environment_report': {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-reference-environment-v3/REPORT.json', 'bytes': 9288, 'sha256': '9cd02547a0d98e5be077d4d05b1efee93b7f47caf462dcc981ef7da234e48962'}, 'actual_environment_job': '1a2c6478f1a-49c7-20008', 'reference_qualification': None, 'native_qualification': None}
EXPECTED_FILE = {'bytes': 1374, 'sha256': 'e4eaa637ea0e3ee4eec7cae73332bb9ab47f0c39ad456e890c6d62572fbc4229'}
def need(ok, message):
    if not ok:
        raise ValueError(message)
def before(installation):
    raw = (HERE / "REFERENCE_ENVIRONMENT.json").read_bytes()
    need(dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()) == EXPECTED_FILE,
         "complete exact declared environment input bytes")
    value = json.loads(raw)
    need(value == EXPECTED and value["reference_qualification"] is None and value["native_qualification"] is None,
         "only genuine environment identity, without numerical qualification")
    need(Path(sys.executable).resolve(strict=True) == Path(value["python"]["path"]), "actual interpreter is the fixed fresh prefix")
    physical = {}
    for key in ("python", "wheel", "pip_install"):
        wanted = value[key]
        row, _ = installation.stable(Path(wanted["path"]))
        need({k: row[k] for k in ("path", "bytes", "sha256")} == wanted, "whole exact physical environment input: " + key)
        physical[key] = row
    return dict(inputs=value, physical=physical, source_bytes=raw)
def after(state, installation):
    current = before(installation)
    need(current == state, "all complete environment inputs and physical identities unchanged across new numerical calls")
    return dict(status="PASS_FIXED_ENVIRONMENT_INPUTS_BEFORE_AFTER", inputs=state["inputs"], physical=state["physical"],
                complete_full_before_after_equal=True, previous_numerical_qualification_inherited=False)
