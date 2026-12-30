"""Only explicit unit/path rebinding of the complete matching Query producer."""
import ast
import base64
import copy
import hashlib
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "query-rebind" / "prepared"
OUT = HERE / "prepared"
H = "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"
OLD = H + "/r54-matching-inspection-query-source-controls-v1"
NEW = H + "/r54-matching-inspection-query-source-controls-v2"
PREFIX_OLD = H + "/r54-matching-inspection-query-source-v1"
PREFIX_NEW = H + "/r54-matching-inspection-query-source-v2"
STAGE_OLD = "r54-matching-inspection-source-v1"
STAGE_NEW = "r54-matching-inspection-source-v2"
UNIT_OLD = "heptatorch-r47-c188-" + STAGE_OLD + "-followupv2.service"
UNIT_NEW = "heptatorch-r47-c188-" + STAGE_NEW + "-followupv2.service"

def need(value, message):
    if not value:
        raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def row(path, raw):
    return dict(path=path, **pin(raw))

def ident(value):
    return {key: value[key] for key in ("bytes", "sha256")}

def whole(raw):
    return dict(**pin(raw), whole_utf8=raw.decode())

def decoded(value):
    raw = value["utf8"].encode() if value["encoding"] == "utf-8" else base64.b64decode(value["data_base64"], validate=True)
    need(pin(raw) == ident(value), "entire original asset envelope")
    return raw

def write(name, raw):
    path = OUT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    need(path.read_bytes() == raw, "complete independent local output")
    return row(NEW + "/" + name, raw)

def replace(raw, before, after, label):
    need(before and before != after and raw.count(before) == 1, "unique exact edit: " + label)
    at = raw.index(before)
    new = raw[:at] + after + raw[at + len(before):]
    return new, dict(label=label, offset=at, before=before.decode(), after=after.decode(),
                     whole_before=pin(raw), whole_after=pin(new))

def replay(inverse, before=None, after=None):
    raw = inverse["before"]["whole_utf8"].encode()
    need(pin(raw) == ident(inverse["before"]) and (before is None or raw == before), "whole inverse before")
    original = raw
    for edit in inverse["edits"]:
        a, b, at = edit.get("before", edit.get("before_utf8")).encode(), edit.get("after", edit.get("after_utf8")).encode(), edit["offset"]
        need(pin(raw) == edit["whole_before"] and raw[at:at + len(a)] == a, "entire positioned forward input")
        raw = raw[:at] + b + raw[at + len(a):]
        need(pin(raw) == edit["whole_after"], "entire positioned forward output")
    need(pin(raw) == ident(inverse["after"]) and raw == inverse["after"]["whole_utf8"].encode()
         and (after is None or raw == after), "whole inverse after")
    for edit in reversed(inverse["edits"]):
        a, b, at = edit.get("before", edit.get("before_utf8")).encode(), edit.get("after", edit.get("after_utf8")).encode(), edit["offset"]
        need(pin(raw) == edit["whole_after"] and raw[at:at + len(b)] == b, "entire positioned reverse input")
        raw = raw[:at] + a + raw[at + len(b):]
        need(pin(raw) == edit["whole_before"], "entire positioned reverse output")
    need(raw == original, "every original source byte recovered")

def inverse(before, after, edits, schema):
    value = dict(schema=schema, before=whole(before), after=whole(after), edits=edits)
    replay(value, before, after)
    return value

def metadata_inverse(before, after):
    a, b = json.loads(before), json.loads(after)
    changes = []
    def walk(x, y, path):
        if type(x) is dict and type(y) is dict and set(x) == set(y):
            for k in sorted(x):
                walk(x[k], y[k], path + [k])
        elif type(x) is list and type(y) is list and len(x) == len(y):
            for i, (left, right) in enumerate(zip(x, y)):
                walk(left, right, path + [i])
        elif type(x) is not type(y) or x != y:
            changes.append(dict(path=path, before=x, after=y))
    walk(a, b, [])
    def apply(value, backwards=False):
        value = copy.deepcopy(value)
        for edit in reversed(changes) if backwards else changes:
            p = value
            for k in edit["path"][:-1]:
                p = p[k]
            k = edit["path"][-1]
            x, y = (edit["after"], edit["before"]) if backwards else (edit["before"], edit["after"])
            need(p[k] == x, "exact whole metadata leaf")
            p[k] = copy.deepcopy(y)
        return value
    need(enc(a) == before and enc(b) == after and enc(apply(a)) == after
         and enc(apply(b, True)) == before, "complete metadata byte forward and reverse")
    return dict(schema="r54.matching-inspection.query-v2.complete-metadata-inverse.v1", before=whole(before),
                after=whole(after), changes=changes, whole_forward_inverse_equal=True)

def module(raw, path):
    ast.parse(raw)
    m = types.ModuleType("_query_v2_prepare")
    m.__file__ = path
    exec(compile(raw, path, "exec"), m.__dict__)
    return m

def main():
    need(not OUT.exists(), "fresh independent preparation directory")
    OUT.mkdir()
    old_asset_raw = (PRIOR / "QUERY_ASSETS.json").read_bytes()
    old_extra_raw = (PRIOR / "QUERY_ANCILLARY.json").read_bytes()
    assets, extra = json.loads(old_asset_raw), json.loads(old_extra_raw)
    files = {f["name"]: decoded(f) for f in assets["files"]}
    ancillary = {f["name"]: decoded(f) for f in extra["files"]}
    need(len(files) == 22 and sum(map(len, files.values())) == 592107 and len(ancillary) == 5,
         "complete original22 plus5 ancillary population")
    old_files = dict(files)
    changed_rows, source_inverses, source_edits = {}, {}, {}
    for label, suffix, count in (("INTEGRATION", "PAGE_CURSOR_QUERY_INTEGRATION.py", 24),
                                 ("TASK", "PAGE_CURSOR_QUERY_GROUP_TASK.py", 10)):
        name = "query-page-cursor-v1/" + suffix
        before = files[name]
        after, edit = replace(before, UNIT_OLD.encode(), UNIT_NEW.encode(), "only explicit SOURCE v2 unit")
        need(len(after) == len(before), "same-length unit identity replacement")
        files[name] = after
        direct = inverse(before, after, [edit], "r54.matching-inspection.query-v2.one-unit-whole-inverse.v1")
        source_inverses["V2_" + label + "_WHOLE_INVERSE.json"] = enc(direct)
        for prefix in ("WHOLE_", "MATCHING_"):
            filename = prefix + label + ("_INVERSE.json" if prefix == "WHOLE_" else "_WHOLE_INVERSE.json")
            prior_raw = (PRIOR / filename).read_bytes()
            current = json.loads(prior_raw)
            replay(current, after=before)
            if prefix == "WHOLE_":
                need(len(current["edits"]) == count, "exact original cumulative population")
            current["after"] = whole(after); current["edits"].append(edit)
            replay(current, after=after)
            source_inverses[filename] = enc(current)
        source_edits[label] = edit
    source_inverses["WHOLE_MODEL_INVERSE.json"] = ancillary["WHOLE_MODEL_INVERSE.json"]
    replay(json.loads(source_inverses["WHOLE_MODEL_INVERSE.json"]),
           after=files["query-page-cursor-v1/inputs/PAGE_CURSOR_WHOLE_SSA_CONTROL.py"])
    rows = {name: row(NEW + "/" + name, raw) for name, raw in files.items()}
    all_values = dict(files)
    all_values.update({name: source_inverses[name] for name in ("WHOLE_INTEGRATION_INVERSE.json", "WHOLE_TASK_INVERSE.json", "WHOLE_MODEL_INVERSE.json")})
    all_values["PRIOR_QUERY_ASSET_UNIT_BINDING.json"] = ancillary["PRIOR_QUERY_ASSET_UNIT_BINDING.json"]
    remap = {OLD + "/" + name: row(NEW + "/" + name, raw) for name, raw in all_values.items()}
    old_rows = {f["path"]: dict(path=f["path"], **ident(f)) for f in assets["files"] + extra["files"]}
    def rebind(value):
        if type(value) is dict:
            if set(value) == {"path", "bytes", "sha256"} and value["path"] in remap:
                need(value == old_rows[value["path"]], "full old row matches exact original artifact")
                return copy.deepcopy(remap[value["path"]])
            return {k: rebind(v) for k, v in value.items()}
        if type(value) is list:
            return [rebind(v) for v in value]
        if type(value) is str:
            return value.replace(OLD, NEW)
        return value
    old_packet_raw = (PRIOR / "PAGE_CURSOR_QUERY_INPUTS.json").read_bytes()
    packet = rebind(json.loads(old_packet_raw)); packet.update(stage_name=STAGE_NEW, unit=UNIT_NEW)
    packet_raw = enc(packet); packet_row = row(NEW + "/PAGE_CURSOR_QUERY_INPUTS.json", packet_raw)
    all_values["PAGE_CURSOR_QUERY_INPUTS.json"] = packet_raw
    remap[OLD + "/PAGE_CURSOR_QUERY_INPUTS.json"] = packet_row
    old_binding_raw = (PRIOR / "QUERY_ASSET_UNIT_BINDING.json").read_bytes()
    binding = rebind(json.loads(old_binding_raw)); binding.update(stage_name=STAGE_NEW, unit=UNIT_NEW)
    binding_raw = enc(binding); binding_row = row(NEW + "/QUERY_ASSET_UNIT_BINDING.json", binding_raw)
    for name, raw in all_values.items():
        write(name, raw)
    for name, raw in source_inverses.items():
        if name not in all_values:
            write(name, raw)
    write("QUERY_ASSET_UNIT_BINDING.json", binding_raw)
    new_assets, new_extra = copy.deepcopy(assets), copy.deepcopy(extra)
    for bundle in (new_assets, new_extra):
        bundle["output"] = NEW
        for f in bundle["files"]:
            raw = all_values[f["name"]]
            f.update(path=NEW + "/" + f["name"], **pin(raw))
            if f["encoding"] == "utf-8":
                f["utf8"] = raw.decode()
            else:
                f["data_base64"] = base64.b64encode(raw).decode()
    asset_raw, extra_raw = enc(new_assets), enc(new_extra)
    write("QUERY_ASSETS.json", asset_raw); write("QUERY_ANCILLARY.json", extra_raw)
    for label, before, after in (("PACKET", old_packet_raw, packet_raw), ("BINDING", old_binding_raw, binding_raw)):
        write(label + "_WHOLE_METADATA_INVERSE.json", enc(metadata_inverse(before, after)))
    old_contract_raw = (PRIOR / "PRODUCER_CONTRACT.json").read_bytes()
    old_contract = json.loads(old_contract_raw)
    # Contract-only rows include the binding itself, outside the27-file bundle.
    old_rows[OLD + "/QUERY_ASSET_UNIT_BINDING.json"] = row(OLD + "/QUERY_ASSET_UNIT_BINDING.json", old_binding_raw)
    remap[OLD + "/QUERY_ASSET_UNIT_BINDING.json"] = binding_row
    contract = rebind(old_contract)
    contract.update(stage_name=STAGE_NEW, unit=UNIT_NEW, prepared_only=True, actual_materialization=None)
    contract["all26_total_bytes"] = sum(r["bytes"] for r in contract["all26_control_rows"])
    need(contract["asset_total_bytes"] == sum(map(len, files.values())) == 592107
         and len(contract["all26_control_rows"]) == 26
         and len({r["path"] for r in contract["all26_control_rows"]}) == 26,
         "unchanged22 bytes and complete26 new control rows")
    need(contract["endpoint_read_rows"] == old_contract["endpoint_read_rows"]
         and len(contract["endpoint_read_rows"]) == 231
         and contract["endpoint_metadata_rows"] == old_contract["endpoint_metadata_rows"]
         and contract["current_endpoint"] == old_contract["current_endpoint"]
         and contract["matching_source_lineage"] == old_contract["matching_source_lineage"],
         "entire231 endpoint reads and all current110 lineage identities unchanged")
    contract_raw = enc(contract)
    write("PRODUCER_CONTRACT.json", contract_raw)
    write("CONTRACT_WHOLE_METADATA_INVERSE.json", enc(metadata_inverse(old_contract_raw, contract_raw)))
    readset_old = (PRIOR / "COMPLETE_READ_SET.json").read_bytes()
    readset = rebind(json.loads(readset_old)); readset_raw = enc(readset)
    write("COMPLETE_READ_SET.json", readset_raw)
    write("READSET_WHOLE_METADATA_INVERSE.json", enc(metadata_inverse(readset_old, readset_raw)))
    write("SOURCE_PRESERVATION.original.json", (PRIOR / "SOURCE_PRESERVATION.json").read_bytes())
    before_materializer = (PRIOR / "MATERIALIZE.py").read_bytes()
    materializer = before_materializer; materializer_edits = []
    def med(a, b, label):
        nonlocal materializer
        materializer, e = replace(materializer, a, b, label); materializer_edits.append(e)
    med(b'("WHOLE_INTEGRATION_INVERSE.json",24)', b'("WHOLE_INTEGRATION_INVERSE.json",25)', "all25 integration edits")
    med(b'("WHOLE_TASK_INVERSE.json",10)', b'("WHOLE_TASK_INVERSE.json",11)', "all11 task edits")
    old_guard = ("packet[\"stage_name\"]==" + repr(STAGE_OLD) + "and packet[\"unit\"]==I.K[\"unit\"]==" + repr(UNIT_OLD)).encode()
    new_guard = ("packet[\"stage_name\"]==" + repr(STAGE_NEW) + "and packet[\"unit\"]==I.K[\"unit\"]==" + repr(UNIT_NEW)).encode()
    med(old_guard, new_guard, "exact v2 stage and unchanged supervisor suffix")
    med(("pin(enc(manifest))==" + repr(pin(old_binding_raw))).encode(),
        ("pin(enc(manifest))==" + repr(pin(binding_raw))).encode(), "full new binding expected bytes")
    direct = inverse(before_materializer, materializer, materializer_edits,
        "r54.matching-inspection.query-v2.materializer-direct-whole-inverse.v1")
    write("V2_MATERIALIZER_DIRECT_INVERSE.json", enc(direct))
    for name in ("MATERIALIZER_DIRECT_INVERSE.json", "MATERIALIZER_WHOLE_INVERSE.json"):
        original = json.loads((PRIOR / name).read_bytes()); replay(original, after=before_materializer)
        original["after"] = whole(materializer); original["edits"].extend(materializer_edits)
        replay(original, after=materializer); write(name, enc(original))
    write("MATERIALIZE.py", materializer)
    old_request_raw = (PRIOR / "REQUEST.json").read_bytes()
    request = json.loads(old_request_raw); request["output"] = NEW
    for key, name, raw in (("controller", "MATERIALIZE.py", materializer),
                           ("asset_bundle", "ASSETS.json", asset_raw), ("ancillary_bundle", "ANCILLARY.json", extra_raw)):
        request[key] = row(PREFIX_NEW + "." + name, raw)
    request_raw = enc(request); write("REQUEST.json", request_raw)
    write("REQUEST_WHOLE_METADATA_INVERSE.json", enc(metadata_inverse(old_request_raw, request_raw)))
    old_launch_raw = (PRIOR / "LAUNCH.json").read_bytes(); launch = json.loads(old_launch_raw)
    launch["args"][3] = request["controller"]["path"]
    launch["args"][5] = PREFIX_NEW + ".REQUEST.json"
    launch["args"][7] = pin(request_raw)["sha256"]
    launch["idempotency_key"] = "r54-matching-inspection-query-source-materialization-v2"
    launch_raw = enc(launch); write("LAUNCH.json", launch_raw)
    write("LAUNCH_WHOLE_METADATA_INVERSE.json", enc(metadata_inverse(old_launch_raw, launch_raw)))
    M = module(materializer, request["controller"]["path"])
    for name, raw in source_inverses.items():
        M.full_inverse(json.loads(raw))
    env = dict(M.__dict__)
    env.update(q=request, seen={}, bind=lambda r: {request["asset_bundle"]["path"]: asset_raw,
                                                 request["ancillary_bundle"]["path"]: extra_raw}[r["path"]])
    begin = materializer.index(b' asset=parse(bind(q["asset_bundle"]))')
    end = materializer.index(b' out.mkdir()', begin)
    prewrite = materializer[begin:end]
    pure = b'def exact_prewrite():\n' + prewrite + b' return locals()\n'
    exec(compile(pure, "MATERIALIZE.py#exact-prewrite", "exec"), env)
    checked = env["exact_prewrite"]()
    original_python = [f["name"] for f in assets["files"] + extra["files"] if f["path"].endswith(".py")]
    need(checked["values"] == all_values and [r["name"] for r in checked["ast_rows"]] == original_python
         and len(original_python) == 8, "exact producer prewrite population and all original8 Python AST")
    # Run the real17-role asset reader and exact binding constructor on memory
    # rows, preserving the complete materializer expressions without writes.
    env.update(checked)
    written = {name: row(NEW + "/" + name, raw) for name, raw in all_values.items()}
    env["written"] = written
    def asset_read(path, expected=None):
        rel = str(Path(path).relative_to(NEW)); raw = all_values[rel]
        if expected is not None:
            need(pin(raw) == ident(expected), "whole existing asset expected bytes")
        return raw
    # Map only the frozen H self-file for this local pure check.  Actual H
    # path stability remains the unchanged materializer's responsibility.
    class FixturePath:
        def __init__(self, value):
            self.value = str(value)
        def resolve(self):
            return self
        def __eq__(self, other):
            return isinstance(other, FixturePath) and self.value == other.value
        def read_bytes(self):
            return asset_read(self.value)
    checked["I"].Path = FixturePath
    actual_assets = checked["I"].assets(checked["page"], asset_read)
    need(len(actual_assets) == 17, "complete original17 asset reader roles")
    left = materializer.index(b' manifest=dict(schema=')
    right = materializer.index(b' manifest_row=put(', left)
    construct = materializer[left:right]
    exec(compile(b'def exact_binding():\n' + construct + b' return manifest\n', "MATERIALIZE.py#exact-binding", "exec"), env)
    actual_binding = env["exact_binding"]()
    need(enc(actual_binding) == binding_raw, "whole actual binding constructor equals expected original bytes")
    preserved = {}
    for name in old_files:
        if files[name] != old_files[name]:
            need(files[name].replace(UNIT_NEW.encode(), UNIT_OLD.encode(), 1) == old_files[name],
                 "only one whole unit change in each derived executable")
        else:
            preserved[name] = pin(files[name])
    need(len(preserved) == 20 and all_values["WHOLE_MODEL_INVERSE.json"] == ancillary["WHOLE_MODEL_INVERSE.json"],
         "all20 other complete assets and model inverse byte-identical")
    review = dict(schema="r54.matching-inspection.query-v2.complete-local-check.v1",
                  status="PASS_EXACT_UNIT_PATH_BINDING_AND_COMPLETE_PREWRITE_ONLY", stage_name=STAGE_NEW, unit=UNIT_NEW,
                  prior_assets=pin(old_asset_raw), current_assets=pin(asset_raw), prior_ancillary=pin(old_extra_raw), current_ancillary=pin(extra_raw),
                  integration_edits=1, task_edits=1, cumulative_integration_edits=25, cumulative_task_edits=11, model_edits=3,
                  materializer_new_edits=4, unchanged_complete_assets=preserved, full27_payloads=True,
                  asset_count=22, asset_bytes=592107, final_read_count=26, final_read_bytes=contract["all26_total_bytes"],
                  endpoint_complete_read_count=231, all_endpoint_read_rows_unchanged=True,
                  complete_original17_asset_roles_checked=True, self_file_path_explicitly_mapped_in_local_fixture=True,
                  H_path_stability_actually_checked=False, complete_binding_constructed=pin(binding_raw),
                  Python_AST_count=len(checked["ast_rows"]), original_four_groups_retained=True, original67_SSA_retained=True,
                  original65535_descriptor_scan_retained=True, original256_page_tails_retained=True,
                  original12_factory_and6_binding_negatives_retained=True,
                  source_resource=packet["resource"], materialization_resource=request["resource"],
                  outer_timeout_seconds=launch["timeout_seconds"], outer_memory_max_bytes=launch["memory_max_bytes"],
                  H_processes_started=0, H_files_written=0, SOURCE_executed=False, model_executed=False, native_executed=False,
                  full_SOURCE_admission=None)
    write("LOCAL_COMPLETE_CHECK.json", enc(review))
    install = dict(schema="r54.matching-inspection.query-v2.exact-four-control-delivery.v1", H_created=False,
                   create_only=True, files=[dict(name=local, **r, whole_utf8=raw.decode()) for local, r, raw in [
                       ("MATERIALIZE.py", request["controller"], materializer), ("QUERY_ASSETS.json", request["asset_bundle"], asset_raw),
                       ("QUERY_ANCILLARY.json", request["ancillary_bundle"], extra_raw),
                       ("REQUEST.json", row(PREFIX_NEW + ".REQUEST.json", request_raw), request_raw)]], launch=launch)
    write("EXACT_MATERIALIZATION_DELIVERY.json", enc(install))
    print(json.dumps({key: review[key] for key in ("status", "asset_bytes", "final_read_bytes", "Python_AST_count", "endpoint_complete_read_count")}, sort_keys=True))

if __name__ == "__main__":
    main()
