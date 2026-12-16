"""Bind exact logical2462, optionally followed by the explicit F64 profile."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRE_COPY2444 = "5936df74b21a29e85726f6a2dc774e98beca947a655d0da120904d985f77dd09"
COPY2455 = "b2b8a09c6c7bc492788425907b16a2a6b908717d3882a39351f68b256103ad3e"
LOGICAL2462 = "c30f09ad43576e5e899a2000c10a7767b627586c7f08576e11520fc663ca4f69"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    need(path.read_bytes() == raw, "whole binding dependency unchanged during import")
    return result


def logical_inverse(source, expected_parent):
    """Recover all parent bytes, checking the original literal specialization."""
    folder = ROOT / "tools/current_runtime/rankn_logical_reduce_v1"
    composer = load(folder / "compose.py", "copy_successor_logical_composer")
    derivation = load(folder / "derive.py", "copy_successor_logical_derivation")
    lock = json.loads(composer.read(folder / "source-lock.json"))
    current, before = composer.functions(source), composer.functions(expected_parent)
    pieces, names = [], []
    for filename, digest in lock["added_files"].items():
        raw = composer.read(folder / "added" / filename, digest)
        entries = composer.functions(raw)
        need(len(entries) == 1, "one entire fixed logical function")
        for name, body in entries.items():
            need(current.get(name) == body and name not in before, "exact additional logical body: " + name)
            names.append(name)
        pieces.append(raw)
    alias = current[composer.ALIAS]
    original_command = alias.replace(("fn " + composer.ALIAS + "(").encode(), b"fn command(", 1)
    need(original_command == before["command"], "complete prior copy dispatcher retained")
    extension = alias + b"".join(pieces)
    wrapper = composer.read(folder / "command.hepta", lock["command_sha256"])
    need(source.endswith(extension), "exact full logical extension suffix")
    prefix = source[:-len(extension)]
    need(prefix.count(wrapper) == 1 and current["command"] == wrapper,
         "one complete outer logical dispatcher")
    inverse = prefix.replace(wrapper, original_command, 1)
    need(inverse == expected_parent and sha(inverse) == COPY2455,
         "whole logical parent inverse equals exact recomposed copy2455")
    need(set(current) == set(before) | set(names) | {composer.ALIAS}, "complete logical function inventory")
    need([name for name in before if current[name] != before[name]] == ["command"],
         "only the original outer dispatcher changed")
    for name, digest in lock["dependencies"].items():
        need(sha(before[name]) == digest and current[name] == before[name],
             "fixed complete logical dependency: " + name)
    for name, body in derivation.specialize(before).items():
        need(current[name] == body, "whole original logical constructor specialization: " + name)
    return dict(source_sha256=sha(source), source_bytes=len(source), functions=len(current),
                parent_source_sha256=sha(inverse), parent_functions=len(before),
                added_functions=[composer.ALIAS, *names], changed_parent_functions=["command"],
                complete_parent_inverse=True, complete_command_alias_inverse=True,
                exact_constructor_specializations=True, fixed_dependency_count=len(lock["dependencies"]))


def admit_source(runtime, source_sha256, parent_source, parent_sha256):
    need(sha(runtime) == source_sha256, "exact explicitly selected complete successor source")
    need(parent_sha256 == PRE_COPY2444, "exact frozen complete parent before copy2455")
    copy = load(ROOT / "tools/current_runtime/rankn_to_copy_v1/compose.py", "copy_successor_original_composer")
    expected_copy, copy_admission = copy.compose(parent_source, parent_sha256)
    need(sha(expected_copy) == COPY2455 and copy_admission["functions"] == 2455,
         "whole original copy2455 freshly recomposed from exact arg2444")
    logical_source = runtime
    profile_admission = None
    if source_sha256 != LOGICAL2462:
        folder = ROOT / "tools/current_runtime/f64_trunc_profile_v1"
        profile = load(folder / "compose.py", "copy_successor_profile_composer")
        logical_source = profile.inverse(runtime, LOGICAL2462)
        current, inherited = profile.functions(runtime), profile.functions(logical_source)
        lock = json.loads(profile.read(folder / "source-lock.json"))
        need(set(current) == set(inherited) | set(profile.ALIASES.values()), "exact profile function additions")
        for name, body in inherited.items():
            if name in profile.ALIASES:
                alias = profile.ALIASES[name]
                need(current[alias] == profile.renamed(body, name, alias), "whole inherited profile scalar alias")
            else:
                need(current[name] == body, "every other complete inherited body unchanged: " + name)
        for name, digest in lock["dependencies"].items():
            need(sha(current[name]) == digest and current[name] == inherited[name],
                 "fixed unchanged complete profile dependency: " + name)
        profile_admission = dict(profile=profile.PROFILE, source_sha256=source_sha256,
            parent_source_sha256=LOGICAL2462, complete_parent_inverse=True,
            changed_functions=list(profile.ALIASES), retained_aliases=list(profile.ALIASES.values()),
            profile_is_exact_final_suffix=True)
    need(sha(logical_source) == LOGICAL2462, "exact complete logical2462 source after optional profile inverse")
    logical_admission = logical_inverse(logical_source, expected_copy)
    need(logical_admission["functions"] == 2462, "whole logical2462 function count")
    return dict(schema="heptatorch.rankn-to-copy-successor.source-admission.v1",
        source_sha256=source_sha256, source_bytes=len(runtime),
        functions=2462 + (2 if profile_admission is not None else 0),
        parent_source_sha256=parent_sha256, complete_parent_inverse=True,
        complete_command_alias_inverse=True, original_copy=copy_admission,
        logical_reduce=logical_admission, f64_trunc_profile=profile_admission,
        original_copy_numerical_functions_unchanged=True, runtime_qualified=False,
        inputs=dict(copy_admission["inputs"]))


class Binding:
    def __init__(self, derivation, producer_paths, verify_producers):
        self.derivation = derivation
        self.producer_paths = tuple(producer_paths)
        self.verify_producers = verify_producers

    def bind(self, report_path, binary, source_sha256, parent_source, parent_sha256):
        self.verify_producers()
        original = load(ROOT / "tests/rankn_join_promotion_v1/binding.py", "copy_successor_original_cold_binding")
        result = original.bind(report_path, binary, source_sha256)
        runtime_path = Path(report_path).resolve().parent / "runtime.hepta"
        runtime = original.read(runtime_path)
        admission = admit_source(runtime, source_sha256, parent_source, parent_sha256)
        need(admission["functions"] == result["functions"], "exact admitted and compiled function census")
        for path in self.producer_paths:
            raw = original.read(path)
            admission["inputs"][str(path)] = dict(bytes=len(raw), sha256=sha(raw))
        need(original.read(runtime_path) == runtime, "entire actual native source unchanged")
        self.verify_producers()
        result.update(parent_source_sha256=parent_sha256, source_admission=admission,
                      runner_derivation=self.derivation, qualification_transferred=False)
        return result
