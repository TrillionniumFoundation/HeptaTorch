"""Exercise exact pre-write guards on complete frozen Query v2 bundle bytes."""
import ast
import copy
import hashlib
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
P = HERE / "prepared"

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def main():
    raw = (P / "MATERIALIZE.py").read_bytes()
    M = types.ModuleType("_query_v2_exact_prewrite")
    M.__file__ = "MATERIALIZE.py"
    ast.parse(raw)
    exec(compile(raw, "MATERIALIZE.py", "exec"), M.__dict__)
    request = json.loads((P / "REQUEST.json").read_bytes())
    original_asset = json.loads((P / "QUERY_ASSETS.json").read_bytes())
    original_extra = json.loads((P / "QUERY_ANCILLARY.json").read_bytes())
    left = raw.index(b' asset=parse(bind(q["asset_bundle"]))')
    right = raw.index(b' out.mkdir()', left)
    function = b'def exact_prewrite():\n' + raw[left:right] + b' return locals()\n'
    def run(asset, extra):
        values = {request["asset_bundle"]["path"]: enc(asset), request["ancillary_bundle"]["path"]: enc(extra)}
        env = dict(M.__dict__, q=request, seen={}, bind=lambda row: values[row["path"]])
        exec(compile(function, "MATERIALIZE.py#unchanged-complete-prewrite", "exec"), env)
        return env["exact_prewrite"]()
    positive = run(original_asset, original_extra)
    assert len(positive["values"]) == 27 and len(positive["ast_rows"]) == 8
    controls = []
    def reject(name, change, message):
        asset, extra = copy.deepcopy(original_asset), copy.deepcopy(original_extra)
        change(asset, extra)
        try:
            run(asset, extra)
        except AssertionError as error:
            assert str(error) == message, (name, str(error))
            controls.append(dict(name=name, rejected=True, exact_message=str(error),
                                 full_mutant_asset=pin(enc(asset)), full_mutant_ancillary=pin(enc(extra))))
        else:
            raise AssertionError("accepted " + name)
    def packet_change(extra, fn):
        r = next(r for r in extra["files"] if r["name"] == "PAGE_CURSOR_QUERY_INPUTS.json")
        value = json.loads(r["utf8"]); fn(value); b = enc(value)
        r.update(utf8=b.decode(), **pin(b))
    reject("old v1 unit in new packet", lambda a,e: packet_change(e, lambda p: p.update(unit=p["unit"].replace("source-v2", "source-v1"))),
           "exact original supervisor unit rule")
    reject("old v1 stage in new packet", lambda a,e: packet_change(e, lambda p: p.update(stage_name=p["stage_name"].replace("source-v2", "source-v1"))),
           "exact original supervisor unit rule")
    reject("one of original22 removed", lambda a,e: a["files"].pop(), "exact target and full assets")
    reject("current source endpoint substituted", lambda a,e: packet_change(e, lambda p: p["current_endpoint"]["source_index"].update(sha256="0" * 64)),
           "exact canonical current endpoint")
    result = dict(schema="r54.matching-inspection.query-v2.exact-prewrite-refusals.v1",
                  status="PASS_COMPLETE_PREWRITE_AND4_BOUND_INPUT_REFUSALS_ONLY",
                  materializer=pin(raw), complete_positive27_files=True, full_positive8_AST=True,
                  controls=controls, passed=len(controls),
                  original_function_body=pin(function), body_executes_no_model_or_task=True,
                  writes_performed=0, H_processes_started=0, SOURCE_executed=False, model_executed=False,
                  full_SOURCE_admission=None)
    out=P/"LOCAL_REFUSALS.json"
    with out.open("xb") as stream:
        stream.write(enc(result))
    assert out.read_bytes()==enc(result)
    print(json.dumps({key:result[key]for key in ("status","passed","writes_performed")},sort_keys=True))

if __name__=="__main__":
    main()
