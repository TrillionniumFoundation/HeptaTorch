import base64
import gzip
import hashlib
import json
from pathlib import Path
import re
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def save(name, value):
    (HERE / name).write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")

def load_file(name, expected):
    path = HERE / name
    raw = path.read_bytes()
    assert pin(raw) == expected, ("complete input", name)
    return raw

def module(name, path):
    raw = path.read_bytes()
    value = types.ModuleType(name)
    value.__file__ = str(path)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value

def functions(raw, count):
    header = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
    assert raw.startswith(header)
    offset = len(header)
    result = {}
    parts = [header]
    for match in re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n", raw, re.M | re.S):
        name = match[1].decode("ascii")
        assert match.start() == offset and name not in result
        result[name] = match[0]
        parts.append(match[0])
        offset = match.end()
    assert offset == len(raw) and len(result) == count and b"".join(parts) == raw
    return result

result = dict(schema="heptatorch.actual3335-publisher-independent-execution.r149.v1",
              status="RUNNING", native_executed=False, Torch_executed=False)
try:
    package_raw = (HERE / "package.json").read_bytes()
    package = json.loads(package_raw)
    before = {name: pin(load_file(name, expected)) for name, expected in package["files"].items()}
    index = json.loads((HERE / "source-index.json").read_bytes())
    chunks = []
    offset = 0
    for part in index["parts"]:
        assert part["ordinal"] == len(chunks) and part["offset"] == offset
        text = (HERE / ("part-" + str(part["ordinal"]).zfill(2) + ".base64")).read_bytes()
        data = base64.b64decode(text.strip(), validate=True)
        assert pin(data) == dict(bytes=part["bytes"], sha256=part["sha256"])
        chunks.append(data)
        offset += len(data)
    compressed = b"".join(chunks)
    assert pin(compressed) == index["gzip"]
    raw = gzip.decompress(compressed)
    assert pin(raw) == index["raw"]
    source = raw[:10930800]
    canonical = raw[10930800:13595017]
    assert pin(source) == dict(bytes=10930800, sha256="07a3ea8703cc5a7ae5b4f79a60678495544ff35cd607396d33a8f2fc12f4ebad")
    assert pin(canonical) == dict(bytes=2664217, sha256="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c")
    actual, old = functions(source, 3335), functions(canonical, 800)
    helper = module("_root_actual3335_publisher", HERE / "publisher_domain.py")
    basis = module("_root_original_command_basis", HERE / "command_routes_basis.py")
    proof = helper.proof(actual, old, basis, HERE)
    save("publisher-proof.json", proof)
    controls = []
    replacements = [
        ("detach-boundary", "rankndetach3227_candidate", b'{"value":5}', b'{"value":4}'),
        ("integer-rank-boundary", "int64mm_v2_publish", b'{"value":4}', b'{"value":3}'),
        ("float-rank-boundary", "ranknmm_restore_v1_publish", b'{"value":4}', b'{"value":3}'),
        ("selected-parent-boundary", "ranknmmad3128_selected", b'{"value":4}', b'{"value":3}'),
        ("readonly-error-side-effect", "f64ranknfill3219_readonly_rankn_previous_valid",
         b'  v26:u64 = const() {"value":0}\n',
         b'  v26:u64 = call(v21,v25) {"function":"terror"}\n'),
        ("original-error-identity", "rankn_previous_valid",
         b'  v25:u64 = const() {"value":1}\n', b'  v25:u64 = const() {"value":7}\n'),
    ]
    for name, function, before_text, after_text in replacements:
        assert before_text in actual[function] and before_text != after_text
        bad = dict(actual)
        bad[function] = bad[function].replace(before_text, after_text, 1)
        try:
            helper.proof(bad, old, basis, HERE)
        except ValueError as exc:
            controls.append(dict(name=name, function=function, rejected=True, reason=str(exc),
                                 original=pin(actual[function]), altered=pin(bad[function])))
        else:
            raise AssertionError("corruption control admitted: " + name)
    save("six-source-corruption-controls.json", controls)
    after = {name: pin((HERE / name).read_bytes()) for name in package["files"]}
    assert before == after and (HERE / "package.json").read_bytes() == package_raw
    result.update(status="PASS_COMPLETE_PUBLISHER_SOURCE_DOMAIN_AND_SIX_CORRUPTIONS",
                  source=pin(source), canonical=pin(canonical), complete_gzip=pin(compressed),
                  complete_decompressed_sources=pin(raw), entire_functions_reassembled=True,
                  complete_cases=proof["complete_cases"], complete_leaves=proof["complete_leaves"],
                  full_proof=pin((HERE / "publisher-proof.json").read_bytes()),
                  corruption_controls=pin((HERE / "six-source-corruption-controls.json").read_bytes()),
                  corruption_controls_rejected=len(controls), all_inputs_unchanged=True,
                  complete_inputs=before, full_original35_qualified=False)
except BaseException:
    result.update(status="FAIL_COMPLETE_PUBLISHER_SOURCE_DOMAIN_RETAINED",
                  traceback=traceback.format_exc())
    save("report.json", result)
    print(json.dumps(result, sort_keys=True), flush=True)
    raise
save("report.json", result)
print(json.dumps({key: result[key] for key in
                 ("status", "source", "canonical", "complete_cases", "complete_leaves",
                  "full_proof", "corruption_controls_rejected", "all_inputs_unchanged")}, sort_keys=True), flush=True)
