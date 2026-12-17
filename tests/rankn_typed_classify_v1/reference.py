"""Fresh actual unary classifications; the complete prior collector restores."""
import hashlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/rankn_logical_not_v2/reference.py"
ORIGINAL_SHA256 = 'cb7578c529ce55e12abf8f446daa6b975ff73d0d4736a9f2e73d5f5ca8e69532'
DERIVED_SHA256 = 'e49a8fd297ff9b1e0aa02a3f5087fb036bc47ea7df040aa178e293766d2d99bd'
EDITS = (('EDITS = ((\'(\\\'observed["dtype"] == common_dtype\\\', \\\'observed["dtype"] == "torch.bool"\\\')\', \'(\\\'observed["dtype"] == common_dtype\\\', \\\'observed["dtype"] == "torch.bool"\\\'), (\\\'getattr(torch, operation)(tensors[0], tensors[1])\\\', \\\'getattr(torch, operation)(tensors[0])\\\')\', 1), ("\'heptatorch.rankn-mixed-compare.\'", "\'heptatorch.rankn-logical-not.\'", 1), ("(\'1029\', \'1125\')", \'(\\\'and len(rows) == fixed["cases"] == 1029\\\', \\\'and len(rows) == fixed["cases"] == 731\\\')\', 1), ("(\'2058\', \'6750\')", \'(\\\'and sum(len(row["actions"]) for row in rows) == fixed["calls"] == 2058\\\', \\\'and sum(len(row["actions"]) for row in rows) == fixed["calls"] == 731\\\')\', 1), (\'result = getattr(torch, operation)(tensors[0], tensors[1])\', \'result = getattr(torch, operation)(tensors[0])\', 1))', 'EDITS = ((\'(\\\'observed["dtype"] == common_dtype\\\', \\\'observed["dtype"] == "torch.bool"\\\')\', \'(\\\'observed["dtype"] == common_dtype\\\', \\\'observed["dtype"] == "torch.bool"\\\'), (\\\'getattr(torch, operation)(tensors[0], tensors[1])\\\', \\\'getattr(torch, operation)(tensors[0])\\\')\', 1), ("\'heptatorch.rankn-mixed-compare.\'", "\'heptatorch.rankn-typed-classify.\'", 1), ("(\'1029\', \'1125\')", \'(\\\'and len(rows) == fixed["cases"] == 1029\\\', \\\'and len(rows) == fixed["cases"] == 731\\\')\', 1), ("(\'2058\', \'6750\')", \'(\\\'and sum(len(row["actions"]) for row in rows) == fixed["calls"] == 2058\\\', \\\'and sum(len(row["actions"]) for row in rows) == fixed["calls"] == 2193\\\')\', 1), (\'result = getattr(torch, operation)(tensors[0], tensors[1])\', \'result = getattr(torch, operation)(tensors[0])\', 1))', 1), ("DERIVED_SHA256 = 'f3d821b891ddc52660d9fd61eaf28abc23001485f3687ed2a4d880d80a352269'", "DERIVED_SHA256 = 'c2076b3d0e0d1c633d86feaff8a2aa7089f1776ee0431e84f66dc5cd2eabeb9d'", 1), ('logical_not_complete_reference_py', 'typed_classify_complete_reference_py', 1))
raw = ORIGINAL.read_bytes()
if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA256:
    raise ValueError("complete frozen actual unary collector")
source = raw.decode()
for before, after, count in EDITS:
    if source.count(before) != count or after in source:
        raise ValueError("exact complete classification collector specialization")
    source = source.replace(before, after)
inverse = source
for before, after, count in reversed(EDITS):
    if inverse.count(after) != count:
        raise ValueError("exact complete collector inverse site")
    inverse = inverse.replace(after, before)
if inverse.encode() != raw or hashlib.sha256(source.encode()).hexdigest() != DERIVED_SHA256:
    raise ValueError("every original unary collector byte restores")
scope = dict(__name__="typed_classify_actual_reference_core", __file__=str(Path(__file__).resolve()))
exec(compile(source, str(HERE / "derived-reference.py"), "exec"), scope)
DERIVATION = dict(original_path="tests/rankn_logical_not_v2/reference.py", original_sha256=ORIGINAL_SHA256,
                  derived_sha256=DERIVED_SHA256, complete_original_inverse=True,
                  original_snapshot_and_graph_identity_predicates_unchanged=True,
                  actual_operator_calls_per_input=3, actual_calls_required=2193,
                  inherited=scope["DERIVATION"],
                  edits=[dict(before=a, after=b, occurrences=n) for a,b,n in EDITS])
collect = scope["collect"]
main = scope["main"]

# Add physical installation reads around the unchanged actual operator loop.
# The entire original main, including its existing loaded-member checks and
# honest full-custody limitation, must restore byte for byte.
import ast
_core = scope["scope"]["source"]
_node = next(node for node in ast.parse(_core).body
             if isinstance(node, ast.FunctionDef) and node.name == "main")
_original_main = "".join(_core.splitlines(keepends=True)[_node.lineno-1:_node.end_lineno])
if hashlib.sha256(_original_main.encode()).hexdigest() != "a4c81bb0baa38ef794381f445116d444662f0f6d156c55b918b2b09a55d210eb":
    raise ValueError("complete actual classification main before installation checks")
INSTALLATION_EDITS = (
    ('    parser.add_argument("--output", type=Path, required=True)\n',
     '    parser.add_argument("--output", type=Path, required=True)\n'
     '    parser.add_argument("--wheel", type=Path, default=ROOT.parent / "reference-wheels/torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl")\n'
     '    parser.add_argument("--pip-install", type=Path, default=ROOT.parent / "torch-reference-install.json")\n'),
    ('        before = pin.loaded_members(torch, members)\n',
     '        before = pin.loaded_members(torch, members)\n'
     '        installation = module(HERE / "installation.py", "typed_classify_full_installation")\n'
     '        installation_state = installation.begin(ROOT, args.output, torch, args.wheel, args.pip_install)\n'),
    ('        after = pin.loaded_members(torch, members)\n',
     '        after = pin.loaded_members(torch, members)\n'
     '        installation_proof = installation.finish(installation_state, torch)\n'),
    ('            full_wheel_and_installation_custody=False, native_executed=False, torch_executed=True,\n',
     '            full_wheel_and_installation_custody=False, native_executed=False, torch_executed=True,\n'
     '            complete_immutable_installation=installation_proof,\n'),
)
_installation_main = _original_main
for before, after in INSTALLATION_EDITS:
    if _installation_main.count(before) != 1 or after in _installation_main:
        raise ValueError("exact installation-only main hook")
    _installation_main = _installation_main.replace(before, after)
_inverse_main = _installation_main
for before, after in reversed(INSTALLATION_EDITS):
    if _inverse_main.count(after) != 1:
        raise ValueError("exact installation-only inverse hook")
    _inverse_main = _inverse_main.replace(after, before)
if _inverse_main != _original_main:
    raise ValueError("entire original reference main must restore")
_globals = main.__globals__
_original_collect = _globals["collect"]
_original_collect_noad = _globals["collect_noad"]
exec(compile(_installation_main, str(HERE / "derived-installation-main.py"), "exec"), _globals)
if _globals["collect"] is not _original_collect or _globals["collect_noad"] is not _original_collect_noad:
    raise ValueError("all actual unary operator and graph collection functions unchanged")
main = _globals["main"]
DERIVATION["installation_main"] = dict(
    original_sha256=hashlib.sha256(_original_main.encode()).hexdigest(),
    derived_sha256=hashlib.sha256(_installation_main.encode()).hexdigest(),
    complete_original_inverse=True, complete_original_operator_functions_unchanged=True,
    edits=[dict(before=before, after=after, occurrences=1) for before, after in INSTALLATION_EDITS])
if __name__ == "__main__":
    main()
