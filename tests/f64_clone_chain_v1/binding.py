"""Full original cold reader specialized only for the exact clone-chain successor."""
import hashlib as _hashlib
from pathlib import Path as _Path

_ROOT = _Path(__file__).resolve().parents[2]
_ORIGINAL = _ROOT / "tests/f64_clone_autograd_smoke_v1/binding.py"
_ORIGINAL_SHA = "b1db8fec245232e136c06ba4e580bfcd383e4685c384412eb318489f80d79d9b"
_raw = _ORIGINAL.read_bytes()
if _hashlib.sha256(_raw).hexdigest() != _ORIGINAL_SHA:
    raise ValueError("entire fixed original complete cold reader")
_edits = [
    ('SOURCE = "cb57878da14f37444766117239eae46ac10da86df6b7b69d56c32af6f43cf6ee"',
     'SOURCE = "116b521a347bafadfec06b800b54023117ded0d8373d8aba1b4107321f762e32"', 1),
    ('PARENT = "5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026"',
     'PARENT = "e3495440def4f7572ba1fbe78a29e482f69744f6b90a44eb8089d0194dcbc538"', 1),
    ('tools/current_runtime/f64_clone_autograd_v1/compose.py',
     'tools/current_runtime/f64_clone_chain_v1/compose.py', 2),
    ('==2724', '==2733', 1),
    ('functions=2724', 'functions=2733', 1),
]
_text = _raw.decode()
for _a, _b, _count in _edits:
    if _text.count(_a) != _count or _b in _text:
        raise ValueError("one complete binding specialization")
    _text = _text.replace(_a, _b)
_inverse = _text
for _a, _b, _count in reversed(_edits):
    if _inverse.count(_b) != _count:
        raise ValueError("one complete binding inverse")
    _inverse = _inverse.replace(_b, _a)
if _inverse.encode() != _raw or _ORIGINAL.read_bytes() != _raw:
    raise ValueError("every original complete cold-reader byte restored")
BINDING_DERIVATION = dict(original_sha256=_ORIGINAL_SHA,
    effective_sha256=_hashlib.sha256(_text.encode()).hexdigest(),
    complete_original_file_inverse=True,
    all_original_native_artifact_process_and_source_predicates_preserved=True,
    edits=[dict(before=a,after=b,occurrences=n) for a,b,n in _edits])
exec(compile(_text,str(_ORIGINAL)+":clone-chain-source-binding","exec",dont_inherit=True,optimize=0),globals())
_original_source_paths = source_paths
_original_bind = bind


def source_paths():
    need(read(HERE/"model.py","e82f6894c4cafe61982f41f205fd256e96777ecceeadc910f6c9ed004e500b79")
         == read(ROOT/"tests/f64_clone_autograd_smoke_v1/model.py","e82f6894c4cafe61982f41f205fd256e96777ecceeadc910f6c9ed004e500b79"),
         "entire original 84-word and eight-table model, including all graph/gradient references")
    return sorted(set(_original_source_paths()) | {_ORIGINAL,HERE/"supervise.py",HERE/"execution-lock.json"})


def bind(binary,build_report,parent_source):
    result = _original_bind(binary,build_report,parent_source)
    fixed = json.loads(read(HERE/"execution-lock.json"))
    need(fixed["schema"] == "heptatorch.f64-clone-chain.execution-lock.v1"
         and fixed["observed_after_actual_complete_cold_build"] is True
         and result["source_sha256"] == fixed["source_sha256"]
         and result["native_sha256"] == fixed["native"]["sha256"]
         and identity(binary) == fixed["native"]
         and identity(build_report) == fixed["native_build_report"]
         and result["functions"] == fixed["functions"] == 2733
         and result["units"] == fixed["units"] and result["processes"] == fixed["processes"],
         "actual observed complete cold identities and full source/callee inverse")
    need(identity(Path(build_report).resolve().parent.parent/"build.json") == fixed["outer_build_report"],
         "complete originally captured cold outer receipt")
    result["complete_original_binding_inverse"] = BINDING_DERIVATION
    result["actual_execution_lock"] = fixed
    return result
