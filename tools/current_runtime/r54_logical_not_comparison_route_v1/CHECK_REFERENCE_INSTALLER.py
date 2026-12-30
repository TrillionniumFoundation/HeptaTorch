"""Run the exact pure prewrite verifier against whole files and repinned negatives."""
import ast
import base64
import copy
import hashlib
import json
import sys
import time
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
P = HERE / "installer-v1"


def pin(b):
    return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest())


def enc(v):
    return (json.dumps(v, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def main():
    started = time.monotonic()
    source = (P / "INSTALL.py").read_text()
    parsed = ast.parse(source)
    retained = [n for n in parsed.body if isinstance(n, (ast.Import, ast.ImportFrom, ast.FunctionDef))]
    scope = {"__name__": "local_complete_prewriting_controls"}
    exec(compile(ast.Module(body=retained, type_ignores=[]), "<exact-installed-functions>", "exec"), scope)
    fixed = json.loads((P / "FIXED.json").read_bytes())
    q = json.loads((P / "BUNDLE.json").read_bytes())
    inline = {r["name"]: r["whole_utf8"].encode() for r in q["files"]}
    manifest_path = HERE / "original/pytorch-official-wheel-members.json"
    manifest = manifest_path.read_bytes()
    remote_name = "repository/compatibility/pytorch-official-wheel-members.json"
    copied = {remote_name: manifest}
    scope["reads"] = []
    local_row = dict(path=str(manifest_path), **pin(manifest))
    assert scope["read"](local_row) == manifest
    before = copy.deepcopy(scope["reads"])
    full, syntax = scope["verify_payload"](q, inline, copied, fixed)
    assert len(full) == 92 and len(syntax) == 71
    assert scope["read"](local_row) == manifest
    assert scope["reads"][0] == scope["reads"][1]
    results = []

    def negative(label, mutate):
        qq, ff, ii, cc = copy.deepcopy(q), copy.deepcopy(fixed), dict(inline), dict(copied)
        mutate(qq, ff, ii, cc)
        try:
            scope["verify_payload"](qq, ii, cc, ff)
        except (ValueError, AssertionError, KeyError, TypeError) as error:
            results.append(dict(case=label, rejected=True, exception=type(error).__name__, message=str(error)))
        else:
            raise AssertionError((label, "must be rejected by exact production prewrite verifier"))

    def change_json(ii, name, change):
        value = json.loads(ii[name]);change(value);ii[name] = enc(value)

    negative("missing_entire_source_file", lambda qq, ff, ii, cc: ii.pop("repository/tests/rankn_logical_not_v2/native.py"))
    negative("extra_undeclared_member", lambda qq, ff, ii, cc: ii.update({"unexpected.py": b"pass\n"}))
    negative("missing_official_manifest", lambda qq, ff, ii, cc: cc.clear())
    negative("full_manifest_byte_mutation", lambda qq, ff, ii, cc: cc.update({remote_name: manifest[:-1] + b" "}))
    negative("original_reader_changed", lambda qq, ff, ii, cc: ii.update({"repository/tests/rankn_logical_not_v2/run.py": ii["repository/tests/rankn_logical_not_v2/run.py"] + b"\n"}))
    negative("inverse_intermediate_offset", lambda qq, ff, ii, cc: change_json(ii, "COMPLETE_SOURCE_RELATIONS.json", lambda x: x["original731_complete_main_installation_hooks"]["steps"][0].update(offset=0)))

    def original_omission(qq, ff, ii, cc):
        change_json(ii, "ORIGINAL731_FIXED_INPUT.json", lambda x: x.pop())
        ff["original731"] = pin(ii["ORIGINAL731_FIXED_INPUT.json"])
    negative("repinned_original731_omission", original_omission)

    def original_reorder(qq, ff, ii, cc):
        value = json.loads(ii["ORIGINAL731_FIXED_INPUT.json"])
        value[0], value[1] = value[1], value[0]
        ii["ORIGINAL731_FIXED_INPUT.json"] = enc(value)
        ff["original731"] = pin(ii["ORIGINAL731_FIXED_INPUT.json"])
    negative("repinned_original731_order", original_reorder)
    negative("additional244_second_slot_changed", lambda qq, ff, ii, cc: change_json(ii, "ADDITIONAL244_PROJECTED_INPUT.json", lambda x: x[0]["tensors"][1].update(offset=3)))
    negative("additional244_case_omitted", lambda qq, ff, ii, cc: change_json(ii, "ADDITIONAL244_PROJECTED_INPUT.json", lambda x: x.pop()))
    negative("reference_request_wrong_calls", lambda qq, ff, ii, cc: change_json(ii, "REFERENCE_REQUESTS.unbound.json", lambda x: x["roles"][0].update(calls=2193)))
    negative("reference_request_lowered_cap", lambda qq, ff, ii, cc: change_json(ii, "REFERENCE_REQUESTS.unbound.json", lambda x: x["roles"][1].update(original_output_cap_bytes=16777216)))
    negative("synthetic_ready_reference", lambda qq, ff, ii, cc: change_json(ii, "REFERENCE_REQUESTS.unbound.json", lambda x: x["roles"][0].update(ready=True)))
    negative("synthetic_reference_qualification", lambda qq, ff, ii, cc: change_json(ii, "SOURCE_PREPARATION_REPORT.json", lambda x: x.update(actual_reference_qualification=True)))
    negative("wrong_fixed_environment_path", lambda qq, ff, ii, cc: ff["environment"]["python"].update(path="/wrong/python"))
    negative("prior_native_claim", lambda qq, ff, ii, cc: qq.update(native_executed=True))

    # Exercise the exact production bounded decoder, including end-of-stream
    # boundaries after repinning only the enclosing compressed transport.
    decoder_source = source[source.index("t=parse(transport_raw)\n"):source.index("q=parse(bundle);files={}\n")]
    original_transport = json.loads((P / "TRANSPORT.json").read_bytes())
    compressed = base64.b64decode(original_transport["base64"], validate=True)
    test = dict(scope, FIXED=fixed, transport_raw=enc(original_transport))
    exec(compile(decoder_source, "<exact-production-decompressor>", "exec"), test)
    assert test["bundle"] == (P / "BUNDLE.json").read_bytes()
    extent = []
    for label, packed in (("trailing_bytes", compressed + b"extra"), ("second_zlib_stream", compressed + zlib.compress(b"{}")),
                          ("truncated_stream", compressed[:-1]), ("expanded_extent", zlib.compress((P / "BUNDLE.json").read_bytes() + b"x"))):
        ff = copy.deepcopy(fixed)
        transport = copy.deepcopy(original_transport)
        transport.update(compressed=pin(packed), base64=base64.b64encode(packed).decode())
        ff["compressed"] = pin(packed)
        ss = dict(scope, FIXED=ff, transport_raw=enc(transport))
        try:
            exec(compile(decoder_source, "<exact-production-decompressor>", "exec"), ss)
        except (ValueError, zlib.error) as error:
            extent.append(dict(case=label, rejected=True, exception=type(error).__name__, message=str(error)))
        else:
            raise AssertionError(label)
    assert len(results) == 16 and len(extent) == 4
    relation = json.loads((P / "INSTALLER_WHOLE_INVERSE.json").read_bytes())
    work = relation["before"]["whole_utf8"]
    for step in relation["steps"]:
        at, old, new = step["offset"], step["removed"], step["inserted"]
        assert pin(work.encode()) == step["before"] and work[at:at + len(old)] == old
        work = work[:at] + new + work[at + len(old):]
        assert pin(work.encode()) == step["after"]
    assert work == source == relation["after"]["whole_utf8"]
    for step in reversed(relation["steps"]):
        at, old, new = step["offset"], step["removed"], step["inserted"]
        assert work[at:at + len(new)] == new
        work = work[:at] + old + work[at + len(new):]
    assert work == (P / "ORIGINAL_INSTALL.py").read_text()
    launch = json.loads((P / "INSTALL_LAUNCH.json").read_bytes())
    assert launch["args"] == ["-I", "-S", "-B", "-c", source]
    assert launch["stdin"].encode() == (P / "TRANSPORT.json").read_bytes()
    inverse = json.loads((P / "INSTALL_LAUNCH_WHOLE_INVERSE.json").read_bytes())
    prior = json.loads(inverse["before"]["whole_utf8"])
    assert {k for k in launch if launch[k] != prior[k]} == {"args", "stdin", "idempotency_key"}
    for row in inverse["changed_fields"]:
        assert launch[row["name"]] == row["after"]
        launch[row["name"]] = row["before"]
    assert enc(launch) == inverse["before"]["whole_utf8"].encode()
    result = dict(status="PASS_LOCAL_EXACT_REFERENCE_INSTALLER_PREWRITE_CONTROLS", complete_production_payload_positive=1,
                  complete_payload_files=92, Python_AST=71, dependency_repinned_rejections=results,
                  bounded_stream_positive=1, bounded_stream_rejections=extent, source_inverse_steps=len(relation["steps"]),
                  whole_launch_changed_fields=3, local_physical_manifest_reads=scope["reads"],
                  all_numerical_sources_preserved=True, local_elapsed_seconds=time.monotonic() - started,
                  H_executed=False, Torch_executed=False, native_executed=False, actual_reference_qualification=None)
    (HERE / "LOCAL_INSTALLER_CHECKS.json").write_bytes(enc(result))
    print(json.dumps(dict(status=result["status"], positive=2, rejected=len(results) + len(extent), files=92, Python_AST=71,
                         report=pin(enc(result))), sort_keys=True))


if __name__ == "__main__":
    main()
