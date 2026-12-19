"""Complete current3700 -> original3395 -> canonical800 textual ancestry.

This invokes the entire unchanged original3395 reader and preserves its 68
numerical body requirements. Textual ancestry grants no numerical qualification.
"""
import hashlib
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
POLICY_SHA = "b89da6dcad30d7457f97f202f9fb331b7662a4d4278c42af804e2a3cae77607d"

def need(ok, message):
    if not ok:
        raise ValueError("complete3700 source inverse: " + message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def verify(actual, bind):
    need(__debug__ and callable(bind), "original assertions and explicit physical binder")
    records = {}

    def bound(path, expected=None):
        path = Path(path)
        raw = bind(path, expected)
        need(type(raw) is bytes, "complete original binder bytes")
        need(expected is None or sha(raw) == expected, "complete source SHA256: " + str(path))
        record = dict(bytes=len(raw), sha256=sha(raw))
        need(str(path) not in records or records[str(path)] == record, "source changed after first binding")
        records[str(path)] = record
        return raw

    def module(path, row, name):
        raw = bound(path, row["sha256"])
        need(len(raw) == row["bytes"], "entire pinned source module")
        result = types.ModuleType(name)
        result.__file__ = str(path)
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
        return result, raw

    bound(Path(__file__).resolve())
    policy_raw = bound(HERE / "policy.json", POLICY_SHA)
    policy = json.loads(policy_raw)
    need(policy["schema"] == "heptatorch.original35.current3700.complete-textual-source-policy.v1"
         and policy["source"]["functions"] == 3700 and policy["parent3395"]["functions"] == 3395
         and policy["canonical800"]["functions"] == 800 and policy["original_numerical_bodies"] == 68,
         "complete frozen populations")
    need(type(actual) is bytes and len(actual) == policy["source"]["bytes"]
         and sha(actual) == policy["source"]["sha256"], "entire actual3700 source")
    basis_path = HERE / policy["basis"]["path"]
    original_reader, basis_raw = module(basis_path, policy["basis"], "unchanged_original3395_source_inverse")
    parent_path = Path(policy["parent3395"]["path"])
    parent = bound(parent_path, policy["parent3395"]["sha256"])
    need(len(parent) == policy["parent3395"]["bytes"], "entire original physical3395 parent")
    canonical, inherited = original_reader.verify(parent, bound)
    need(type(canonical) is bytes and len(canonical) == policy["canonical800"]["bytes"]
         and sha(canonical) == policy["canonical800"]["sha256"], "whole recovered canonical800")
    need(inherited["source_sha256"] == policy["parent3395"]["sha256"]
         and inherited["source_bytes"] == len(parent) and inherited["functions"] == 3395
         and inherited["canonical_source_sha256"] == policy["canonical800"]["sha256"]
         and inherited["canonical_functions"] == 800
         and inherited["whole_actual_to_original800_source_chain_verified"] is True
         and inherited["whole_forward_roundtrip_verified"] is True
         and inherited["all_68_original_numerical_bodies_byte_identical"] is True
         and inherited["numerical_qualification_transferred"] is False,
         "all original3395 full source reader predicates")
    parser_path = ROOT / policy["parser"]["path"]
    parser, parser_raw = module(parser_path, policy["parser"], "unchanged_complete_original_parser")
    header, current = parser.functions(actual, 3700)
    parent_header, previous = parser.functions(parent, 3395)
    canonical_header, old = parser.functions(canonical, 800)
    need(previous.keys() <= current.keys() and old.keys() <= previous.keys(),
         "all original function names retained")
    delta_raw = bound(ROOT / policy["delta"]["path"], policy["delta"]["sha256"])
    need(len(delta_raw) == policy["delta"]["bytes"], "complete original source delta")
    core = json.loads(delta_raw)["unchanged_numerical_core"]
    need(len(core) == 68 and all(current[n] == previous[n] == old[n]
         and sha(current[n]) == expected for n, expected in core.items()),
         "all 68 entire original numerical bodies remain byte identical")
    modified = {n: dict(before_bytes=len(previous[n]), before_sha256=sha(previous[n]),
                        after_bytes=len(current[n]), after_sha256=sha(current[n]))
                for n in previous if previous[n] != current[n]}
    added = {n: dict(bytes=len(body), sha256=sha(body)) for n, body in current.items() if n not in previous}
    need(len(added) == 305 and set(modified) <= previous.keys()
         and not (set(added) & previous.keys()), "whole disjoint actual3700 inventory")
    recovered = parent_header + b"".join(previous[n] if n in modified else current[n] for n in previous)
    forward = header + b"".join(current[n] if n in modified or n in added else previous[n] for n in current)
    need(recovered == parent and forward == actual, "complete parent inverse and entire candidate roundtrip")
    restored, repeated = original_reader.verify(recovered, bound)
    need(restored == canonical and repeated == inherited,
         "entire unchanged original3395 reader on the complete reconstructed parent")
    need(bound(parent_path, policy["parent3395"]["sha256"]) == parent
         and bound(basis_path, policy["basis"]["sha256"]) == basis_raw
         and bound(parser_path, policy["parser"]["sha256"]) == parser_raw
         and bound(HERE / "policy.json", POLICY_SHA) == policy_raw,
         "complete original parent and callback sources reread unchanged")
    proof = dict(
        schema="heptatorch.original35.complete3700-through3395-to800-source-inverse.v1",
        source_sha256=sha(actual), source_bytes=len(actual), functions=3700,
        canonical_source_sha256=sha(canonical), canonical_bytes=len(canonical), canonical_functions=800,
        complete_original3395_source_proof=inherited,
        actual_to_original3395=dict(
            source_sha256=sha(parent), source_bytes=len(parent), functions=3395,
            modified=modified, added=added, unchanged_functions=3395-len(modified),
            actual_header_sha256=sha(header), parent_header_sha256=sha(parent_header),
            actual_order_sha256=sha(parser.encoded(list(current))),
            parent_order_sha256=sha(parser.encoded(list(previous))),
            whole_parent_inverse=True, whole_forward_roundtrip_verified=True),
        all_68_original_numerical_bodies_byte_identical=True,
        whole_actual_to_original800_source_chain_verified=True,
        whole_forward_roundtrip_verified=True,
        source_inverse_is_textual_ancestry_not_automatic_behavior_equivalence=True,
        whole_current_source_and_cold_producer_admission_required_separately=True,
        same_image_f64_1124_1175_and_188_reference_and_11_provenance_still_required=True,
        original_206_221_2829_source_populations_still_required=True,
        original35_16365_and_original14_owner_gates_still_required=True,
        callback_inputs=records, compiler_executed=False, Torch_executed=False,
        native_execution_performed=False, process_memory_accessed=False,
        numerical_qualification_transferred=False, original35_numerically_qualified=False,
        original_fourteen_field_qualification=False, full_pytorch_rewrite_complete=False)
    return restored, proof
