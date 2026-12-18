"""Execute the entire original record domain plus the explicit actual wrapper."""
import gzip
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent


def need(value, message):
    if not value:
        raise ValueError("record successor execution: " + message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def module(name, filename):
    raw = (HERE / filename).read_bytes()
    value = types.ModuleType(name)
    value.__file__ = str(HERE / filename)
    sys.modules[name] = value
    exec(compile(raw, value.__file__, "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def changed(body, old, new):
    need(body.count(old) == 1, "one complete semantic mutation site")
    return body.replace(old, new, 1)


def main():
    request_raw = (HERE / "request.json").read_bytes()
    request = json.loads(request_raw)
    before = {name: pin((HERE / name).read_bytes()) for name in request["inputs"]}
    need(before == request["inputs"], "all entire frozen input identities")
    domain = module("actual3397_original_record_domain", "resource_record_domain.py")
    source = (HERE / "actual3397.hepta").read_bytes()
    canonical = (HERE / "canonical800.hepta").read_bytes()
    inverse = json.loads((HERE / "source-inverse.json").read_bytes())
    prior = (HERE / "basis-resource_record_domain.py").read_bytes()
    derived = (HERE / "resource_record_domain.py").read_bytes()
    append = (HERE / "append.py").read_bytes()
    need(derived == prior + append and pin(prior) == inverse["original"]
         and pin(derived) == inverse["derived"] and pin(append) == inverse["append"],
         "complete original Python source prefix and exact append inverse")
    proof = domain.prove(source, canonical, (HERE / "source-obligations.json").read_bytes(),
                         {name: (HERE / ("owner-" + name + ".py")).read_bytes() for name in ("r3", "r4")})
    need(proof["status"] == "PASS_COMPLETE_SOURCE_DOMAIN_ONLY"
         and set(proof["obligations"]) == {"so_audit_records", "typed_descriptor"}
         and proof["original_obligations"] == 37, "complete original record and constructor source contract")
    helper = module("typed_descriptor_actual3397_successor", "typed_descriptor_successor.py")
    actual = domain.functions(source)
    guard = domain.guard()
    outer, inner = actual["typed_descriptor"], actual[helper.OUTER_ALIAS]
    legacy_call = b'  v20:u64 = call(legacy_s,legacy_rank,legacy_shape,legacy_requires,legacy_own,legacy_dtype) {"function":"unifiedhalf2876_previous_typed_descriptor"}\n'
    mutations = [
        ("admit-original-dtype1", "typed_descriptor", b'{"value":5}', b'{"value":1}'),
        ("admit-original-dtype3", "typed_descriptor", b'{"value":6}', b'{"value":3}'),
        ("permute-original-rank-shape", "typed_descriptor", legacy_call,
         legacy_call.replace(b"legacy_rank,legacy_shape", b"legacy_shape,legacy_rank")),
        ("discard-original-return", "typed_descriptor", b"  ret(v20)\n", b"  ret(legacy_rank)\n"),
        ("duplicate-effectful-constructor", "typed_descriptor", legacy_call,
         legacy_call.replace(b"v20:u64", b"v24:u64") + legacy_call),
        ("extra-error-side-effect", "typed_descriptor", legacy_call,
         b'  v24:u64 = const() {"value":7}\n  v25:u64 = call(legacy_s,v24) {"function":"terror"}\n' + legacy_call),
        ("discard-retained-return", helper.OUTER_ALIAS, b"  ret(v17)\n", b"  ret(legacy_rank)\n"),
        ("change-original-requires-argument", helper.OUTER_ALIAS,
         b'  v17:u64 = call(legacy_s,legacy_rank,legacy_shape,legacy_requires,legacy_own,legacy_dtype) {"function":"f64ad_previous_typed_descriptor"}\n',
         b'  v17:u64 = call(legacy_s,legacy_rank,legacy_shape,legacy_own,legacy_own,legacy_dtype) {"function":"f64ad_previous_typed_descriptor"}\n'),
    ]
    controls = []
    for label, function, old, new in mutations:
        candidate = dict(actual)
        candidate[function] = changed(candidate[function], old, new)
        try:
            helper.semantic_paths(candidate, guard)
        except ValueError as error:
            controls.append(dict(name=label, function=function, rejected=True,
                                 mutation_body=pin(candidate[function]), error=str(error)))
        else:
            raise ValueError("semantic corruption unexpectedly accepted: " + label)
    need(len(controls) == 8 and all(row["rejected"] for row in controls), "all eight semantic controls")
    need({name: pin((HERE / name).read_bytes()) for name in request["inputs"]} == before
         and (HERE / "request.json").read_bytes() == request_raw, "all full inputs unchanged after complete proof")
    proof_raw = (json.dumps(proof, sort_keys=True, indent=2) + "\n").encode()
    (HERE / "complete-proof.json").write_bytes(proof_raw)
    compressed = gzip.compress(proof_raw, mtime=0)
    (HERE / "complete-proof.json.gz").write_bytes(compressed)
    controls_raw = (json.dumps(dict(semantic_controls=controls, count=8), sort_keys=True, indent=2) + "\n").encode()
    (HERE / "controls.json").write_bytes(controls_raw)
    typed = proof["complete_constructor_proof"]
    report = dict(schema="heptatorch.original-resource-record-actual3397.execution.r152.v1",
        status="PASS_ENTIRE_ORIGINAL_RECORD_DOMAIN_WITH_ACTUAL_TYPED_WRAPPER",
        source_sha256=proof["source_sha256"], canonical_source_sha256=proof["canonical_source_sha256"],
        original_obligations=37, admitted_relations=sorted(proof["obligations"]),
        original_requires_partitions=len(typed["retained_original_constructor_proof"]["complete_partitions"]),
        actual_complete_wrapper_partitions=len(typed["complete_partitions"]),
        semantic_controls_rejected=8, complete_proof=pin(proof_raw), gzip=pin(compressed),
        controls=pin(controls_raw), source_inverse=inverse, inputs_before=before, inputs_after=before,
        actual_tensor_native_executed=False, Torch_executed=False, family_invariance_proved=False,
        original7_qualified=False, original35_qualified=False,
        original_numeric_or_Owner_assertions_modified=False)
    (HERE / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "original_obligations", "original_requires_partitions",
        "actual_complete_wrapper_partitions", "semantic_controls_rejected", "complete_proof")}, sort_keys=True))


if __name__ == "__main__":
    main()
