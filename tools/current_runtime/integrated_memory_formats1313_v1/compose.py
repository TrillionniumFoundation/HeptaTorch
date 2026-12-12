#!/usr/bin/env python3
"""Compose exact memory-format kernels over an independently qualified typed-detach source."""
import argparse, hashlib, json, os, re, stat
from pathlib import Path

PARENT_SHA = "3b747a4575a14809a43025ceafa3b87330a9b60bd93ea316f493af0901cb9d79"
PARENT_FUNCTIONS = 1300
ALIAS = "memory_formats_previous_command"
BODY = re.compile(rb"^fn (\w+)\(.*?^end\n", re.M | re.S)

def need(ok, label):
    if not ok:
        raise ValueError(label)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def identity(st):
    return (st.st_dev, st.st_ino, st.st_mode, st.st_nlink, st.st_size, st.st_mtime_ns, st.st_ctime_ns)

def read(path, expected, captures):
    path = Path(path)
    a = path.lstat()
    raw = path.read_bytes()
    b = path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink == 1 and identity(a) == identity(b) and len(raw) == a.st_size, "stable whole regular single-link input " + str(path))
    need(type(expected) is str and sha(raw) == expected, "exact whole SHA256 " + str(path))
    prior = captures.get(str(path))
    if prior is not None:
        need(prior["sha256"] == expected and prior["bytes"] == len(raw), "same path has one identity")
    captures[str(path)] = {"path": str(path), "bytes": len(raw), "sha256": expected, "physical_mode": stat.S_IMODE(a.st_mode)}
    return raw

def bodies(raw):
    matches = list(BODY.finditer(raw))
    names = [m[1].decode("ascii") for m in matches]
    need(len(names) == len(set(names)), "unique complete function bodies")
    need(len(matches) == len(re.findall(rb"^fn ", raw, re.M)), "all declarations captured")
    return {m[1].decode("ascii"): m[0] for m in matches}

def replace_once(raw, old, new):
    need(raw.count(old) == 1, "one complete byte occurrence")
    return raw.replace(old, new, 1)

def rename(raw, before, after):
    prefix = ("fn " + before + "(").encode()
    need(raw.startswith(prefix), "complete declaration to rename")
    return ("fn " + after + "(").encode() + raw[len(prefix):]

def recover(candidate, parent, changed, added):
    old, new = bodies(parent), bodies(candidate)
    need(len(changed) == len(set(changed)) and len(added) == len(set(added)), "unique changed/added declarations")
    need(set(changed) <= set(old) and not (set(added) & set(old)), "declared body domains")
    need(set(new) == set(old) | set(added), "all declared candidate functions")
    need({n for n in old if old[n] != new[n]} == set(changed), "every undeclared original body is byte-identical")
    raw = candidate
    for name in added:
        raw = replace_once(raw, new[name], b"")
    for name in changed:
        raw = replace_once(raw, new[name], old[name])
    need(raw == parent, "entire original source byte inverse")
    return raw

def dispatch():
    return b"""fn command(v0:readbuf,v1:mutbuf,v2:mutbuf,v3:u64,v4:u64,v5:u64) -> (u64) effects(read,write,trap) entry(start)
block start(v0:readbuf,v1:mutbuf,v2:mutbuf,v3:u64,v4:u64,v5:u64)
  v6:u64 = call(v0,v3) {"function":"getr"}
  v7:u64 = const() {"value":143}
  v8:bool = compare.eq(v6,v7)
  branch v8 clone(v0,v1,v2,v3,v4) query_test(v0,v1,v2,v3,v4,v5,v6)
block clone(v9:readbuf,v10:mutbuf,v11:mutbuf,v12:u64,v13:u64)
  v14:u64 = call(v9,v10,v11,v12,v13) {"function":"native_memory_format_clone_command"}
  ret(v14)
block query_test(v15:readbuf,v16:mutbuf,v17:mutbuf,v18:u64,v19:u64,v20:u64,v21:u64)
  v22:u64 = const() {"value":144}
  v23:bool = compare.eq(v21,v22)
  branch v23 query(v15,v16,v17,v18,v19) contiguous_test(v15,v16,v17,v18,v19,v20,v21)
block query(v24:readbuf,v25:mutbuf,v26:mutbuf,v27:u64,v28:u64)
  v29:u64 = call(v24,v25,v26,v27,v28) {"function":"native_is_contiguous_command"}
  ret(v29)
block contiguous_test(v30:readbuf,v31:mutbuf,v32:mutbuf,v33:u64,v34:u64,v35:u64,v36:u64)
  v37:u64 = const() {"value":145}
  v38:bool = compare.eq(v36,v37)
  branch v38 contiguous(v30,v31,v32,v33,v34) previous(v30,v31,v32,v33,v34,v35)
block contiguous(v39:readbuf,v40:mutbuf,v41:mutbuf,v42:u64,v43:u64)
  v44:u64 = call(v39,v40,v41,v42,v43) {"function":"native_tensor_contiguous_command"}
  ret(v44)
block previous(v45:readbuf,v46:mutbuf,v47:mutbuf,v48:u64,v49:u64,v50:u64)
  v51:u64 = call(v45,v46,v47,v48,v49,v50) {"function":"memory_formats_previous_command"}
  ret(v51)
end
"""

def write_new(root, relative, raw, records):
    rel = Path(relative)
    need(not rel.is_absolute() and ".." not in rel.parts and str(rel) == relative, "normalized output path")
    target = root / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("xb") as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    target.chmod(0o644)
    a = target.lstat()
    need(target.read_bytes() == raw and stat.S_ISREG(a.st_mode) and a.st_nlink == 1, "complete written bytes")
    records.append({"path": relative, "bytes": len(raw), "sha256": sha(raw), "mode": "100644"})

def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()

def compose_from_config(config, captured):
    base_spec = config["original_parent"]
    need(base_spec["sha256"] == PARENT_SHA, "fixed original 1300 parent")
    original = read(base_spec["path"], PARENT_SHA, captured)
    original_functions = bodies(original)
    need(len(original_functions) == PARENT_FUNCTIONS, "complete original1300 functions")
    typed_spec = config["typed_detach"]
    typed = read(typed_spec["path"], typed_spec["sha256"], captured)
    typed_functions = bodies(typed)
    need("command" not in typed_spec["changed"], "typed detach cannot silently replace dispatch")
    recover(typed, original, typed_spec["changed"], typed_spec["added"])
    need(typed_functions["command"] == original_functions["command"], "whole original dispatcher retained by typed prerequisite")
    need(config["layout_components"] and [x["opcode"] for x in config["layout_components"]] == [143,144,145], "exact three wire entries in fixed order")
    pieces, component_proofs, all_additions = [], [], []
    component_candidates = []
    for spec in config["layout_components"]:
        raw = read(spec["path"], spec["sha256"], captured)
        fs = bodies(raw)
        need(spec["changed"] == ["command"], "layout changes exactly original dispatcher")
        recover(raw, original, spec["changed"], spec["added"])
        fallback = spec["previous_command"]
        need(fallback in spec["added"], "original dispatcher alias explicitly present")
        need(fs[fallback] == rename(original_functions["command"], "command", fallback), "entire original dispatcher alias")
        names = [n for n in spec["added"] if n != fallback]
        need(names and spec["entry_function"] in names, "complete declared layout kernels")
        need(not (set(names) & (set(typed_functions) | set(all_additions) | {ALIAS})), "all layout function names disjoint")
        for name in names:
            pieces.append((spec["opcode"], name, fs[name]))
            all_additions.append(name)
        component_candidates.append((spec, raw))
        component_proofs.append({"opcode":spec["opcode"],"source_sha256":sha(raw),"functions":len(fs),"whole_original_parent_inverse":True,"preserved_kernel_functions":names,"previous_command_reconstructed_exactly":True,"native_qualification_transferred":False})
    need(ALIAS not in typed_functions and ALIAS not in all_additions, "new combined fallback name")
    dispatch_raw = dispatch()
    need(set(bodies(dispatch_raw)) == {"command"}, "one complete combined dispatch")
    combined = replace_once(typed, typed_functions["command"], dispatch_raw)
    combined += b"".join(raw for _,_,raw in pieces)
    fallback_raw = rename(typed_functions["command"], "command", ALIAS)
    combined += fallback_raw
    added = all_additions + [ALIAS]
    recovered_typed = recover(combined, typed, ["command"], added)
    recovered_original = recover(recovered_typed, original, typed_spec["changed"], typed_spec["added"])
    need(recovered_original == original, "composed full original1300 inverse")
    final_functions = bodies(combined)
    need(len(final_functions) == len(typed_functions) + len(added), "exact combined function count")
    for _,name,raw in pieces:
        need(final_functions[name] == raw, "whole independently reviewed kernel bytes")
    roundtrips = []
    for spec, expected in component_candidates:
        old = bodies(expected)
        reconstructed = replace_once(recovered_original, original_functions["command"], old["command"])
        reconstructed += b"".join(old[n] for n in old if n in spec["added"])
        need(reconstructed == expected, "entire independent candidate reconstruction " + str(spec["opcode"]))
        roundtrips.append({"opcode":spec["opcode"],"bytes":len(reconstructed),"sha256":sha(reconstructed),"exact":True})
    for row in list(captured.values()):
        read(row["path"], row["sha256"], captured)
    return {
        "original": original,
        "typed": typed,
        "typed_functions": typed_functions,
        "original_functions": original_functions,
        "pieces": pieces,
        "dispatch_raw": dispatch_raw,
        "fallback_raw": fallback_raw,
        "added": added,
        "roundtrips": roundtrips,
        "component_proofs": component_proofs,
        "typed_spec": typed_spec,
        "final_functions": final_functions,
        "combined": combined,
    }

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True)
    p.add_argument("--expected-config-sha256", required=True)
    p.add_argument("--expected-self-sha256", required=True)
    p.add_argument("--output", required=True)
    a = p.parse_args()
    captured = {}
    own = read(Path(__file__).resolve(), a.expected_self_sha256, captured)
    config_raw = read(a.config, a.expected_config_sha256, captured)
    config = json.loads(config_raw)
    need(config["schema"] == "heptatorch.memory-formats-composition-inputs.v1", "fixed composition config schema")
    need(config["full_rewrite_complete"] is False and config["native_qualification_transferred"] is False, "no inherited qualification")
    result = compose_from_config(config, captured)
    original = result["original"]
    typed = result["typed"]
    typed_functions = result["typed_functions"]
    original_functions = result["original_functions"]
    pieces = result["pieces"]
    dispatch_raw = result["dispatch_raw"]
    fallback_raw = result["fallback_raw"]
    added = result["added"]
    roundtrips = result["roundtrips"]
    component_proofs = result["component_proofs"]
    typed_spec = result["typed_spec"]
    final_functions = result["final_functions"]
    combined = result["combined"]
    output = Path(a.output)
    output.mkdir(parents=True, exist_ok=False)
    records = []
    write_new(output, "aggregate.hepta", combined, records)
    write_new(output, "after/command.hepta", dispatch_raw, records)
    write_new(output, "before/command.hepta", typed_functions["command"], records)
    write_new(output, "added/" + ALIAS + ".hepta", fallback_raw, records)
    for opcode,name,raw in pieces:
        write_new(output, "added/" + name + ".hepta", raw, records)
    for name in typed_spec["changed"]:
        write_new(output, "typed-detach/before/" + name + ".hepta", original_functions[name], records)
        write_new(output, "typed-detach/after/" + name + ".hepta", typed_functions[name], records)
    for name in typed_spec["added"]:
        write_new(output, "typed-detach/added/" + name + ".hepta", typed_functions[name], records)
    write_new(output, "composition-inputs.json", config_raw, records)
    write_new(output, "compose.py", own, records)
    template_spec = config["project_template"]
    template = read(template_spec["path"], template_spec["sha256"], captured).decode("utf-8")
    substitutions = {
        "__CANDIDATE_SHA256__": sha(combined),
        "__RECIPE_SHA256__": sha(own),
        "__CONFIG_SHA256__": sha(config_raw),
        "__LOCAL_PATHS__": repr(sorted([r["path"] for r in records] + ["project.py"]))
    }
    for key, value in substitutions.items():
        need(template.count(key) == 1, "one exact project template placeholder " + key)
        template = template.replace(key, value)
    project_raw = template.encode("utf-8")
    write_new(output, "project.py", project_raw, records)
    contract = {
        "schema":"heptatorch.combined-memory-formats.source-contract.v1",
        "source_sha256":sha(combined),"functions":len(final_functions),
        "recipe_sha256":sha(own),"config_sha256":sha(config_raw),
        "local_inputs":{r["path"]:r["sha256"] for r in records},
        "source_inputs":list(captured.values()),
        "native_executed":False,"native_qualification_transferred":False,"full_rewrite_complete":False
    }
    write_new(output, "source-contract.json", encoded(contract), records)
    for row in list(captured.values()):
        read(row["path"], row["sha256"], captured)
    report = {
        "schema":"heptatorch.memory-formats-composition-source.v1",
        "status":"PASS_EXACT_SOURCE_COMPOSITION_NO_COMPILER_OR_NATIVE_CREDIT",
        "source_sha256":sha(combined),"source_bytes":len(combined),"functions":len(final_functions),
        "original_parent_source_sha256":sha(original),"typed_parent_source_sha256":sha(typed),
        "whole_typed_parent_byte_inverse":True,"whole_original1300_byte_inverse":True,
        "independent_candidates_reconstructed":roundtrips,"components":component_proofs,
        "original_changed":sorted(set(typed_spec["changed"]) | {"command"}),
        "added":typed_spec["added"] + added,"all_other_original_bodies_byte_identical":True,
        "dispatch_opcodes":[143,144,145],"fallback":ALIAS,
        "all_kernel_complete_bytes_preserved":True,"all_inputs_reread_unchanged":True,
        "inputs":list(captured.values()),"outputs":records,
        "SSA_or_compiler_verified":False,"native_executed":False,"native_qualification_transferred":False,
        "full_rewrite_complete":False,"canonical_default800_changed":False
    }
    report_raw = encoded(report)
    write_new(output, "report.json", report_raw, records)
    print(json.dumps({"status":report["status"],"functions":len(final_functions),"source_sha256":sha(combined),"report_sha256":sha(report_raw),"native_executed":False},sort_keys=True),flush=True)

if __name__ == "__main__":
    main()
