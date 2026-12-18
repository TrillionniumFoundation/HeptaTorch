"""Whole original dispatch and resource proofs for the fixed I64 successor.

The complete historical readers execute on their declared subjects. Current
routes execute the complete thirteen-domain proof; no historical body is
substituted for an actual dispatcher, validator, or audit.
"""
import ast
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
SOURCE = "0e4a67dba2cbf163ac71139f55416422391246b6e2251418c3321308bfdcd2ad"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"


def need(value, message):
    if not value:
        raise ValueError("complete original consumer domain: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


class Sources:
    def __init__(self, bind=None):
        self.parent = bind
        self.raw = {}
        self.identities = {}
        self.rows = {}
        lock = json.loads(self.read(HERE / "source-lock.json"))
        need(lock["schema"] == "heptatorch.complete-I64-original-consumer-source-lock.v1",
             "fixed whole consumer lock")
        need(lock["dispatch_files"] == 34 and lock["resource_text_files"] == 26
             and lock["resource_binary_files"] == 2,
             "all original dispatch and full resource sources")
        for name, expected in lock["files"].items():
            path = Path(name)
            need(not path.is_absolute() and ".." not in path.parts, "contained complete helper")
            need(pin(self.read(HERE / path, expected["sha256"])) == expected,
                 "whole helper size and digest: " + name)
        self.lock = lock

    def read(self, path, expected=None):
        path = Path(path)
        a = path.lstat()
        need(path.is_absolute() and path.resolve(strict=True) == path
             and stat.S_ISREG(a.st_mode) and a.st_nlink == 1,
             "ordinary actual physical input: " + str(path))
        raw = path.read_bytes()
        b = path.lstat()
        fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
        identity = tuple(getattr(a, field) for field in fields)
        need(identity == tuple(getattr(b, field) for field in fields) and len(raw) == a.st_size,
             "whole input stable during read")
        need(expected is None or sha(raw) == expected, "whole expected input hash")
        if self.parent is not None:
            need(self.parent(path, expected) == raw, "caller reads the same physical bytes")
        key = str(path)
        if key in self.raw:
            need(raw == self.raw[key] and identity == self.identities[key],
                 "whole input unchanged after first read")
        self.raw[key], self.identities[key] = raw, identity
        self.rows[key] = dict(**pin(raw), mode=stat.S_IMODE(a.st_mode))
        return raw

    def load(self, relative, role):
        path = HERE / relative
        expected = self.lock["files"][relative]
        raw = self.read(path, expected["sha256"])
        module = types.ModuleType(role)
        module.__file__ = str(path)
        sys.modules[role] = module
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
        need(self.read(path, expected["sha256"]) == raw, "entire imported helper unchanged")
        return module

    def finish(self):
        for path, raw in list(self.raw.items()):
            need(self.read(Path(path), sha(raw)) == raw, "all complete source inputs unchanged")
        return dict(self.rows)


def _whole_dispatch_inverses(sources):
    texts = {name:sources.raw[str(HERE / name)] for name in sources.lock["files"]
             if name.startswith("dispatch/")}
    records = []
    for name in sorted(texts):
        if not name.endswith("inverse.json"):
            continue
        journal = json.loads(texts[name])
        before_pin = journal.get("original", journal.get("previous"))
        after_pin = journal["derived"]
        before = {raw for key, raw in texts.items() if key.endswith(".py") and pin(raw) == before_pin}
        after = {raw for key, raw in texts.items() if key.endswith(".py") and pin(raw) == after_pin}
        need(len(before) == len(after) == 1, "both entire original derivation sources: " + name)
        prior, current = next(iter(before)), next(iter(after))
        forward = prior.decode()
        for edit in journal["edits"]:
            if "offset" in edit:
                at = edit["offset"]
                need(forward[at:at+len(edit["before"])] == edit["before"], "whole forward offset")
                forward = forward[:at] + edit["after"] + forward[at+len(edit["before"]):]
            else:
                count = edit.get("count", 1)
                need(forward.count(edit["before"]) == count, "whole original forward anchor")
                forward = forward.replace(edit["before"], edit["after"], count)
        need(forward.encode() == current, "all complete derived file bytes")
        inverse = current.decode()
        for edit in reversed(journal["edits"]):
            if "offset" in edit:
                at = edit["offset"]
                need(inverse[at:at+len(edit["after"])] == edit["after"], "whole inverse offset")
                inverse = inverse[:at] + edit["before"] + inverse[at+len(edit["after"]):]
            else:
                count = edit.get("count", 1)
                need(inverse.count(edit["after"]) == count, "whole original inverse anchor")
                inverse = inverse.replace(edit["after"], edit["before"], count)
        need(inverse.encode() == prior, "all complete original file bytes")
        records.append(dict(journal=name, original=before_pin, derived=after_pin,
                            whole_forward_roundtrip=True, whole_original_inverse=True))
    need(len(records) == 9, "all nine original dispatch derivation journals")
    current = ast.parse(texts["dispatch/command_dispatch.py"])
    previous = ast.parse(texts["dispatch/command_dispatch_r147.py"])
    names = ("retained_bodies", "command_prefixes", "command_family_suffix",
             "frame_family_induction", "entry_protocol", "lookup_domains", "command_argument_domain")
    def definitions(tree):
        return {node.name:ast.dump(node, include_attributes=False) for node in tree.body
                if isinstance(node, ast.FunctionDef)}
    new, old = definitions(current), definitions(previous)
    need(all(new[name] == old[name] for name in names), "all seven original predicate ASTs unchanged")
    return dict(whole_file_inverses=records, unchanged_original_predicate_ASTs=list(names))


def _dispatch(source, canonical, sources):
    need(type(source) is bytes and type(canonical) is bytes
         and pin(source) == dict(bytes=11118177, sha256=SOURCE)
         and pin(canonical) == dict(bytes=2664217, sha256=CANONICAL),
         "both complete current and canonical sources")
    complete_inverses = _whole_dispatch_inverses(sources)
    d = sources.load("dispatch/command_dispatch.py", "_I64_original_domain_dispatch")
    basis = sources.load("dispatch/command_routes_basis.py", "_I64_original_domain_basis")
    guard = sources.load("dispatch/bounded_guard.py", "_I64_original_domain_guard")
    publisher = sources.load("dispatch/publisher_adapter.py", "_I64_original_domain_publisher")
    actual, old = d.functions(source), d.functions(canonical)
    need(len(actual) == 3395 and len(old) == 800, "entire ordered function populations")
    primitives = ("getr", "getw", "object_address", "dptr", "so_uget", "tensor_dtype", "frame_valid")
    need(all(actual[name] == old[name] for name in primitives), "all original primitive bodies")
    result = {
        "all-original-primitive-bodies": {name:pin(actual[name]) for name in primitives},
        "retained-whole-body-inverses": publisher.prove(actual, old, basis),
        "actual-outer-command-prefixes": d.command_prefixes(actual, guard),
        "actual-family-tail": d.command_family_suffix(actual, guard, basis),
        "actual-frame-family-induction": d.frame_family_induction(actual, old, guard, basis),
        "actual-entry": d.entry_protocol(actual, old, basis),
        "actual-lookup-original-domain": d.lookup_domains(actual, old, guard),
        "actual-command-argument": d.actual_argument_domain(actual, old, basis),
        "original-predicate-delegations": basis.predicate_routes(actual),
        "original-to-command-delegations": basis.to_command_routes(actual["to_command"], old["to_command"]),
        "original-logical-dispatch": basis.logical_previous_route(actual, old),
        "original-owner-offset": basis.original_owner_offset_path(actual, old),
        "original-resource-binary": d.actual_resource_binary(actual, old, basis),
    }
    need(len(result) == 13, "all thirteen original source components")
    return actual, old, result, complete_inverses


def _route_result(source, canonical, group, actual, old, parts):
    unchanged = ("getr", "getw", "dptr", "so_uget", "tensor_dtype", "typed_command", "typed_fill")
    need(all(actual[name] == old[name] for name in unchanged), "unchanged actual original helper bodies")
    return dict(schema="heptatorch.canonical-current.actual-original-command-route.v1",
        domain=group, source_sha256=sha(source), functions=len(actual),
        canonical_source_sha256=sha(canonical), actual_entry_sha256=sha(actual["entry"]),
        actual_command_sha256=sha(actual["command"]), actual_to_command_sha256=sha(actual["to_command"]),
        actual_predicate_command_sha256=sha(actual["predicate_command"]),
        entry_guard=parts["actual-entry"],
        command_guard=dict(actual_prefixes=parts["actual-outer-command-prefixes"],
            family_suffix=parts["actual-family-tail"], all_frames=parts["actual-frame-family-induction"],
            complete_retained_bodies=parts["retained-whole-body-inverses"]),
        predicate_delegations=parts["original-predicate-delegations"],
        to_command_delegations=parts["original-to-command-delegations"],
        retained_logical_dispatch=parts["original-logical-dispatch"],
        unchanged_actual_helper_bodies={name:sha(actual[name]) for name in unchanged},
        actual_lookup_original_domains=parts["actual-lookup-original-domain"],
        actual_complete_argument_domain=parts["actual-command-argument"],
        complete_thirteen_original_components=parts,
        all_declared_guards_and_delegations_verified=True,
        historical_body_substituted_for_actual_body=False,
        original_numeric_resource_and_owner_recipes_must_execute=True,
        native_execution_performed=False, Torch_executed=False, runtime_qualification_transferred=False)


def prove_routes(source, canonical, group, bind=None):
    need(group in ("asstrided16", "resource7"), "unchanged original explicit route domain")
    sources = Sources(bind)
    actual, old, parts, inverses = _dispatch(source, canonical, sources)
    result = _route_result(source, canonical, group, actual, old, parts)
    result["complete_original_dispatch_derivations"] = inverses
    result["complete_domain_source_inputs"] = sources.finish()
    result["all_complete_domain_source_inputs_unchanged"] = True
    return result


def resource_original_domain(rt, bind, historical_reader):
    sources = Sources(bind)
    source = rt.actual_source(bind)
    canonical, inverse = rt.restore_canonical(source, bind)
    actual, old, parts, inverses = _dispatch(source, canonical, sources)
    historical_raw = rt.read(historical_reader, bind=bind)
    helper = types.ModuleType("_I64_whole_canonical_resource_paths")
    helper.__file__ = str(historical_reader)
    exec(compile(historical_raw, str(historical_reader), "exec", dont_inherit=True, optimize=0),
         helper.__dict__)
    historical = helper.prove(canonical, bind)
    audit = sources.load("resource/resource_audit_domain.py", "_I64_whole_original_resource_audit")
    template = sources.read(HERE / "resource/audit.hepta", audit.TEMPLATE_SHA)
    full_audit = audit.prove(actual, old, template)
    need(full_audit["audit_source_proof_complete"] is True
         and full_audit["actual_family_state_proof_separately_required"] is True,
         "entire original resource audit and explicit family obligation")
    route = _route_result(source, canonical, "resource7", actual, old, parts)
    route["complete_original_dispatch_derivations"] = inverses
    changed = ("command_argument", "dtype_audit", "to_command", "typed_command", "typed_fill")
    need(tuple(historical["changed_R4_obligations"]) == changed,
         "all five original R4 source obligations")
    obligations = {}
    for name in changed:
        prior = historical["obligations"][name]
        if name not in ("command_argument", "to_command"):
            need(actual[name] == old[name], "complete unchanged actual R4 wrapper: " + name)
        obligations[name] = dict(name=name, original_sha256=prior["original_sha256"],
            actual_sha256=sha(actual[name]), actual_bytes=len(actual[name]),
            conditional_dtype_domain=[0,1,2,3], canonical800_historical_obligation=prior,
            canonical800_body_sha256=sha(old[name]),
            relation="whole actual original-domain delegation with separately executed historical proof",
            actual_complete_argument_proof_key="actual_original_command_route.actual_complete_argument_domain",
            historical_body_substituted_for_actual_body=False)
    inputs = sources.finish()
    route["complete_domain_source_inputs"] = inputs
    route["all_complete_domain_source_inputs_unchanged"] = True
    return dict(schema="heptatorch.canonical-current.actual-resource7-source-paths.v1",
        source_sha256=sha(source), functions=len(actual),
        actual_current_source_inverse=inverse, canonical800_source_paths=historical,
        actual_original_command_route=route, actual_owner_offset_route=parts["original-owner-offset"],
        actual_binary_original_domain_route=parts["original-resource-binary"],
        actual_dtype_audit_original_domain=full_audit,
        changed_R4_obligations=list(changed), obligations=obligations,
        original_dtype_domain=[0,1,2,3], original_resource_requests_must_exclude_unary_opcode=3,
        original_numeric_or_resource_assertions_modified=False,
        historical_bodies_substituted_for_actual_bodies=False,
        actual_family_state_proof=parts["actual-frame-family-induction"],
        mandatory_every_successful_original_owner_domain_check=True,
        complete_domain_source_inputs=inputs, all_complete_domain_source_inputs_unchanged=True,
        native_executed=False, Torch_executed=False, runtime_qualification_transferred=False)
