"""Whole original producer with exact complete inverse and fixed unary specialization."""
import hashlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / 'tests/rankn_mixed_compare_v1/reference.py'
ORIGINAL_SHA256 = '264dd66689b1e1939d9c3abbde251477ac5cd6f905e21001b7f5c1c1793fcc38'
DERIVED_SHA256 = 'f3d821b891ddc52660d9fd61eaf28abc23001485f3687ed2a4d880d80a352269'
EDITS = (('(\'observed["dtype"] == common_dtype\', \'observed["dtype"] == "torch.bool"\')', '(\'observed["dtype"] == common_dtype\', \'observed["dtype"] == "torch.bool"\'), (\'getattr(torch, operation)(tensors[0], tensors[1])\', \'getattr(torch, operation)(tensors[0])\')', 1), ("'heptatorch.rankn-mixed-compare.'", "'heptatorch.rankn-logical-not.'", 1), ("('1029', '1125')", '(\'and len(rows) == fixed["cases"] == 1029\', \'and len(rows) == fixed["cases"] == 731\')', 1), ("('2058', '6750')", '(\'and sum(len(row["actions"]) for row in rows) == fixed["calls"] == 2058\', \'and sum(len(row["actions"]) for row in rows) == fixed["calls"] == 731\')', 1), ('result = getattr(torch, operation)(tensors[0], tensors[1])', 'result = getattr(torch, operation)(tensors[0])', 1))
raw = ORIGINAL.read_bytes()
if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA256:
    raise ValueError("complete original producer identity")
source = raw.decode()
for before, after, count in EDITS:
    if source.count(before) != count or after in source:
        raise ValueError("exact unary specialization site")
    source = source.replace(before, after)
inverse = source
for before, after, count in reversed(EDITS):
    if inverse.count(after) != count:
        raise ValueError("exact unary inverse site")
    inverse = inverse.replace(after, before)
if inverse.encode() != raw or hashlib.sha256(source.encode()).hexdigest() != DERIVED_SHA256:
    raise ValueError("every byte of the entire original producer restores")
scope = dict(__name__="logical_not_complete_reference_py", __file__=str(Path(__file__).resolve()))
exec(compile(source, str(HERE / 'derived-reference.py'), "exec"), scope)
DERIVATION = dict(original_path='tests/rankn_mixed_compare_v1/reference.py', original_sha256=ORIGINAL_SHA256, derived_sha256=DERIVED_SHA256,
                  complete_original_inverse=True, inherited=scope.get("DERIVATION"),
                  edits=[dict(before=a, after=b, occurrences=n) for a,b,n in EDITS])
collect = scope['collect']
main = scope['main']

# Physical installation checks surround the unmodified complete original operator loop.
import ast
_core = scope["source"]
_node = next(n for n in ast.parse(_core).body if isinstance(n, ast.FunctionDef) and n.name == "main")
_original_main = "".join(_core.splitlines(keepends=True)[_node.lineno - 1:_node.end_lineno])
if hashlib.sha256(_original_main.encode()).hexdigest() != '747d43ff863f7b98a775ecffdaa683b427484f22ad1353cf3c787fc33621fa1b':
    raise ValueError("whole original logical_not main")
INSTALLATION_EDITS = [('        before = pin.loaded_members(torch, members)\n', '        before = pin.loaded_members(torch, members)\n        installation = module(HERE / "installation.py", "logical_not_complete_installation")\n        environment = module(HERE / "environment.py", "logical_not_exact_environment")\n        environment_state = environment.before(installation)\n        installation_state = installation.begin(ROOT, args.output, torch, Path(environment_state["inputs"]["wheel"]["path"]), Path(environment_state["inputs"]["pip_install"]["path"]))\n'), ('        after = pin.loaded_members(torch, members)\n', '        after = pin.loaded_members(torch, members)\n        installation_proof = installation.finish(installation_state, torch)\n        environment_proof = environment.after(environment_state, installation)\n'), ('            full_wheel_and_installation_custody=False, native_executed=False, torch_executed=True,\n', '            full_wheel_and_installation_custody=False, native_executed=False, torch_executed=True,\n            complete_immutable_installation=installation_proof, genuine_environment_inputs=environment_proof,\n')]
_installation_main = _original_main
for old, new in INSTALLATION_EDITS:
    if _installation_main.count(old) != 1:
        raise ValueError("one exact additive installation site")
    _installation_main = _installation_main.replace(old, new)
_inverse = _installation_main
for old, new in reversed(INSTALLATION_EDITS):
    if _inverse.count(new) != 1:
        raise ValueError("one exact original inverse site")
    _inverse = _inverse.replace(new, old)
if _inverse != _original_main or hashlib.sha256(_installation_main.encode()).hexdigest() != '7eb60f973af50ac3a9138327a9a7b74a880062f14175009a51408cac9f6ac67a':
    raise ValueError("complete original main restores")
_globals = main.__globals__
_collect, _collect_noad = _globals["collect"], _globals["collect_noad"]
exec(compile(_installation_main, str(HERE / "derived-complete-installation-main.py"), "exec"), _globals)
if _globals["collect"] is not _collect or _globals["collect_noad"] is not _collect_noad:
    raise ValueError("all original numerical collection functions remain identical")
main = _globals["main"]
DERIVATION["complete_installation_main"] = dict(before_sha256=hashlib.sha256(_original_main.encode()).hexdigest(),
    after_sha256=hashlib.sha256(_installation_main.encode()).hexdigest(), complete_original_inverse=True,
    original_operator_functions_unchanged=True, edits=INSTALLATION_EDITS)

if __name__ == "__main__":
    main()
