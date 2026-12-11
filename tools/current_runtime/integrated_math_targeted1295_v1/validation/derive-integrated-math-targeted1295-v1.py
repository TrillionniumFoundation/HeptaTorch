#!/usr/bin/env python3
"""Compose exact math and retained targeted gradients with complete parent inverses."""
import hashlib, importlib.util, json, os, re, stat, sys, time, traceback
from pathlib import Path
CONFIG = json.loads("{\"base\":\"/home/qq/heptatorch-work/20261210-96be4b2d\",\"specs\":{\"canonical1233\":[\"softmin-protocol-canonical-source-v1/sealed/aggregate.hepta\",\"7c743e8df6d17fcf199548970967e9d0af1bf9a88d0cf5960efb170a9af923d9\",1233],\"logsoftmax1257\":[\"logsoftmax-private-nan1257-native-v2/full-native-build/runtime.hepta\",\"7b29179f6f56c95f7cc05a2090e3574ba12f927507cb4f1f9a9afc07871ff51e\",1257],\"retained1271\":[\"targeted-grad-retained-intermediate-draft-v1/source-v1/aggregate.hepta\",\"bb89b53f8ab6352a616a95e233c4c634f4368143cde8c56c736f314e4ba3069c\",1271]},\"math\":[\"back_softmax_group\",\"native_softmin_protocol_nograd_softmax\",\"softmax\",\"softmax_forward_group\",\"softmax_group\"],\"grad\":[\"command\",\"scalar_previous_incoming_mark_preserve_targets\",\"to_original_incoming_describe\",\"unary\"],\"aliases\":{\"command\":\"targeted_grad_previous_command\",\"unary\":\"negative_layout_previous_unary\",\"to_original_incoming_describe\":\"negative_layout_previous_incoming_describe\"},\"pins\":{\"BUILD\":\"66bc827b9c3450e32f8a7fa6ce3bfbd64d2dd1c4f63ac0c8ef22f5c004f4c07a\",\"ORIGINAL_BUILD\":\"9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d\",\"PARTITION\":\"72dfb4337b84d810e28d5fa664198200001783d860a230e027906890e20685d4\",\"ALPHA\":\"0ca374eb37a893313e7127d73d9934f47ad5e5b9ec648853bd59e1eac147bc80\",\"PROVIDER\":\"94315de3466c3b51801b507a8b44ec2758ea44402cdcf3ad1710e95db5a3af53\",\"OWNERS\":\"eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e\",\"STEP\":\"1dd757c7267dd9e88233a00ab4761592acfef568893175225bffd99682f89171\",\"RNG\":\"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865\"}}")
BASE = Path(CONFIG["base"])
TOOLS = BASE / "HeptaTorch/tools/current_runtime"
OUT = BASE / "integrated-math-targeted1295-draft-v1/source-v1"
TARGET = BASE / "targeted-grad-retained-intermediate-draft-v1/source-v1"
SPECS = {name: (BASE / path, pin, count) for name, (path, pin, count) in CONFIG["specs"].items()}
MATH, GRAD, ALIASES = set(CONFIG["math"]), set(CONFIG["grad"]), CONFIG["aliases"]
FUNCTION = re.compile(rb"(?ms)^fn ([^\s(]+)\([^\n]*\n.*?^end(?:\n|\Z)")
CALL = re.compile(rb'"function"\s*:\s*"([^"]+)"')
WATCH = {}
BUILD = CONFIG["pins"]["BUILD"]
ORIGINAL_BUILD = CONFIG["pins"]["ORIGINAL_BUILD"]
PARTITION = CONFIG["pins"]["PARTITION"]
ALPHA = CONFIG["pins"]["ALPHA"]
PROVIDER = CONFIG["pins"]["PROVIDER"]
OWNERS = CONFIG["pins"]["OWNERS"]
STEP = CONFIG["pins"]["STEP"]
RNG = CONFIG["pins"]["RNG"]

def sha(data):
    return hashlib.sha256(data).hexdigest()

def file_identity(info):
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)

def read_pinned(path, expected):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        first = os.fstat(fd)
        if not stat.S_ISREG(first.st_mode):
            raise RuntimeError("nonregular source: " + str(path))
        with os.fdopen(fd, "rb", closefd=False) as stream:
            data = stream.read()
        last = os.fstat(fd)
        at_path = os.lstat(path)
        if file_identity(first) != file_identity(last) or file_identity(last) != file_identity(at_path):
            raise RuntimeError("source identity changed during whole read: " + str(path))
        if len(data) != first.st_size or sha(data) != expected:
            raise RuntimeError("whole source SHA256 mismatch: " + str(path))
        data.decode("utf-8")
        return data, {
            "path": str(path), "bytes": len(data), "sha256": expected,
            "mode": stat.S_IMODE(first.st_mode), "device": first.st_dev,
            "inode": first.st_ino, "link_count": first.st_nlink,
            "mtime_ns": str(first.st_mtime_ns), "ctime_ns": str(first.st_ctime_ns),
        }
    finally:
        os.close(fd)

def dissect(data, count):
    matches = list(FUNCTION.finditer(data))
    if len(matches) != count or len(re.findall(rb"(?m)^fn ", data)) != count:
        raise RuntimeError("complete function census mismatch")
    bodies, records, gaps = {}, [], []
    previous = 0
    for index, match in enumerate(matches):
        name = match.group(1).decode("utf-8")
        if name in bodies:
            raise RuntimeError("duplicate function " + name)
        body = match.group()
        bodies[name] = body
        gap = data[previous:match.start()]
        gaps.append(gap)
        records.append({
            "name": name, "index": index, "start": match.start(), "end": match.end(),
            "bytes": len(body), "sha256": sha(body),
            "lexical_callees": sorted({x.decode("utf-8") for x in CALL.findall(body)}),
            "preceding_gap_bytes": len(gap), "preceding_gap_sha256": sha(gap),
        })
        previous = match.end()
    gaps.append(data[previous:])
    rebuilt = b"".join(gaps[i] + bodies[records[i]["name"]] for i in range(len(records))) + gaps[-1]
    if rebuilt != data:
        raise RuntimeError("complete source reconstruction differs")
    by_name = {row["name"]: row for row in records}
    unresolved = sorted({callee for row in records for callee in row["lexical_callees"]} - set(bodies))
    return {
        "bodies": bodies, "records": records, "by_name": by_name,
        "outside_function_bytes": sum(len(x) for x in gaps),
        "outside_function_sha256": sha(b"".join(gaps)),
        "lexical_unresolved_callees": unresolved,
        "complete_source_byte_reconstruction_equal": True,
    }

def need(ok, message):
    if not ok:
        raise ValueError(message)

def bind(path, pin=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path and path.lstat().st_nlink == 1,
         "absolute regular single-link path " + str(path))
    if pin is None:
        pin = sha(path.read_bytes())
    raw, identity = read_pinned(path, pin)
    need(path not in WATCH or WATCH[path] == raw, "single input identity " + str(path))
    WATCH[path] = raw
    return raw

def module(path, pin, name):
    raw = bind(path, pin)
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), mod.__dict__)
    return mod

def emit(relative, raw):
    path = OUT / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    path.chmod(0o600)
    return {"path": str(path), "bytes": len(raw), "sha256": sha(raw), "mode": 384}

def save(relative, value):
    return emit(relative, (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode())

def once(raw, before, after):
    need(before != after and raw.count(before) == 1, "single complete-body replacement")
    return raw.replace(before, after, 1)

def restore(raw, recipe):
    data = dissect(raw, 1295)["bodies"]
    original = {x["name"]: x["original_body"].encode() for x in recipe["overrides"]}
    restored = recipe["header"].encode() + b"".join(original.get(n, data[n]) for n in recipe["function_order"])
    need(len(restored) == recipe["bytes"] and sha(restored) == recipe["sha256"],
         "whole parent inverse " + recipe["name"])
    return restored

def main():
    started = time.monotonic()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize and sys.version_info[:2] == (3, 12), "original isolated CPython3.12")
    OUT.mkdir(parents=True, exist_ok=False)
    controller = bind(Path(__file__).resolve())
    build = module(TARGET / "build.py", BUILD, "math_targeted1295_original_owners_build")
    original = module(TOOLS / "build.py", ORIGINAL_BUILD, "math_targeted1295_original_global_build")
    need(build.LIMITS == original.LIMITS and build.COMPILER == original.COMPILER
         and build.LINKER == original.LINKER and build.INSPECTOR == original.INSPECTOR,
         "all original compiler, linker, resource and stack limits")
    need(build.SUPPORT["owners"] == OWNERS and build.SUPPORT["rng03"] == RNG, "exact support identities")
    raw_sources, parsed, parts, headers = {}, {}, {}, {}
    for label, (path, pin, count) in SPECS.items():
        raw_sources[label] = bind(path, pin)
        parsed[label] = build.parse_source(raw_sources[label])
        parts[label] = dissect(raw_sources[label], count)
        need(parts[label]["bodies"] == parsed[label]["definitions"] and parsed[label]["functions"] == count,
             "original parser and independent complete-body boundaries " + label)
        headers[label] = raw_sources[label][:raw_sources[label].index(b"\n") + 1]
        need(headers[label] + b"".join(parts[label]["bodies"].values()) == raw_sources[label],
             "every top-level byte represented " + label)
    common, math, target = [parts[n]["bodies"] for n in ("canonical1233", "logsoftmax1257", "retained1271")]
    need(set(common) == set(math) & set(target), "complete common1233 function set")
    math_added, target_added = set(math) - set(common), set(target) - set(common)
    need(len(math_added) == 24 and len(target_added) == 38 and not math_added & target_added,
         "complete24 math and38 targeted additions")
    left = {n for n in common if math[n] != common[n] and target[n] == common[n]}
    right = {n for n in common if target[n] != common[n] and math[n] == common[n]}
    agreed = {n for n in common if math[n] == target[n] and math[n] != common[n]}
    conflicts = {n for n in common if math[n] != common[n] and target[n] != common[n] and math[n] != target[n]}
    need(left == MATH and right == GRAD and not conflicts, "nine complete disjoint three-way choices")
    need({n for n in common if math[n] != target[n]} == MATH | GRAD, "exact shared-body differences")
    for name in common:
        need(parsed["logsoftmax1257"]["signatures"][name] == parsed["retained1271"]["signatures"][name]
             == parsed["canonical1233"]["signatures"][name], "original common ABI/effects " + name)
    alias_checks = []
    for name, alias in ALIASES.items():
        before, after = b"fn " + name.encode() + b"(", b"fn " + alias.encode() + b"("
        need(math[name].startswith(before), "whole alias declaration")
        expected = math[name].replace(before, after, 1)
        need(expected == target[alias], "complete prior alias remains mathematical parent " + name)
        alias_checks.append({"function": name, "alias": alias, "bytes": len(expected),
                             "sha256": sha(expected), "only_declaration_name_changed": True})
    marker = "scalar_previous_incoming_mark_preserve_targets"
    old_marker = b'  v63:bool = bool.or(rsqrt_preserve_previous,rsqrt_preserve_selected)\n'
    new_marker = (b'  negative_preserve_previous:bool = bool.or(rsqrt_preserve_previous,rsqrt_preserve_selected)\n'
                  b'  negative_preserve_graph:u64 = const() {"value":6}\n'
                  b'  negative_preserve_selected:bool = compare.eq(v61,negative_preserve_graph)\n'
                  b'  v63:bool = bool.or(negative_preserve_previous,negative_preserve_selected)\n')
    need(once(math[marker], old_marker, new_marker) == target[marker], "whole graph6 union keeps82/83")
    candidate = raw_sources["retained1271"]
    changed = []
    for name in sorted(MATH):
        candidate = once(candidate, target[name], math[name])
        changed.append({"name": name, "before": emit("before/" + name + ".hepta", target[name]),
                        "after": emit("after/" + name + ".hepta", math[name]),
                        "selected_parent": "logsoftmax1257"})
    math_order = [n for n in math if n in math_added]
    suffix = b"".join(math[n] for n in math_order)
    candidate += suffix
    merged = dissect(candidate, 1295)["bodies"]
    actual = build.parse_source(candidate)
    need(actual["definitions"] == merged and actual["functions"] == 1295
         and set(merged) == set(math) | set(target), "original complete1295 parser/union")
    need({n for n in target if merged[n] != target[n]} == MATH, "exact five target-parent replacements")
    need(all(merged[n] == math[n] for n in MATH | math_added), "all mathematical parent bodies retained")
    need(all(merged[n] == target[n] for n in GRAD | target_added), "all targeted/Neg/retained bodies retained")
    shared = {n for n in common if math[n] == target[n]}
    need(len(shared) == 1224 and all(merged[n] == math[n] for n in shared), "all1224 common bodies unchanged")
    direct_inverse = candidate[:-len(suffix)]
    for name in reversed(sorted(MATH)):
        direct_inverse = once(direct_inverse, math[name], target[name])
    need(direct_inverse == raw_sources["retained1271"], "entire target byte inverse including header")
    source_sha = sha(candidate)
    aggregate = emit("aggregate.hepta", candidate)
    added = [{"name": n, "selected_parent": "logsoftmax1257", **emit("added/" + n + ".hepta", math[n])}
             for n in math_order]
    recipes = []
    for label in SPECS:
        parent = parts[label]["bodies"]
        recipe = {"name": label, "source_path": str(SPECS[label][0]),
                  "sha256": SPECS[label][1], "bytes": len(raw_sources[label]),
                  "header": headers[label].decode(), "function_order": list(parent),
                  "overrides": [{"name": n, "original_body": parent[n].decode(),
                                 "original_sha256": sha(parent[n]), "candidate_sha256": sha(merged[n])}
                                for n in parent if parent[n] != merged[n]]}
        restored = restore(candidate, recipe)
        need(restored == raw_sources[label], "complete physical parent reconstruction " + label)
        emit("restored-parents/" + label + ".hepta", restored)
        recipes.append(recipe)
    provenance = [{"name": n, "bytes": len(body), "sha256": sha(body),
                   "selected_parent": "both" if n in shared else
                      ("logsoftmax1257" if n in MATH | math_added else "retained1271")}
                  for n, body in merged.items()]
    proof = {"schema": "heptatorch.math-targeted1295.complete-three-way-source-composition.v1",
             "source_sha256": source_sha, "source_bytes": len(candidate), "functions": 1295,
             "base_parent": "retained1271", "mathematical_parent": "logsoftmax1257",
             "common_parent": "canonical1233", "parents": recipes,
             "changed_complete_functions": changed, "added_complete_functions": added,
             "agreed_common_changes": sorted(agreed), "unresolved_conflicts": [],
             "all1224_shared_bodies_unchanged": True, "whole_parent_byte_inverses": True,
             "all_three_physical_parent_restorations_equal": True,
             "alias_checks": alias_checks, "graph6_82_83_union_preserved": True,
             "function_provenance": provenance, "native_qualification_transferred": False}
    proof_info = save("whole-parent-inverses.json", proof)
    owners = bind(TARGET / "owners.hepta", OWNERS)
    step = bind(TARGET / "step_impl.hepta", STEP)
    rng = bind(TOOLS / "source/units/rng03.hepta", RNG)
    emit("owners.hepta", owners)
    emit("step_impl.hepta", step)
    emit("build.py", bind(TARGET / "build.py", BUILD))
    emit("partition.py", bind(TOOLS / "partition.py", PARTITION))
    emit("derive_source.py", controller)
    alpha = module(TOOLS / "integrated_activation1119_ssa/alpha.py", ALPHA, "math_targeted1295_original_alpha")
    provider = module(TOOLS / "integrated_activation1119_ssa/project.py", PROVIDER, "math_targeted1295_original_signatures")
    support = {}
    sigs = provider.signatures(merged, support)
    for path, contents in support.items():
        need(bind(path, sha(contents)) == contents, "complete original signature support")
    for _, support_raw in (("owners", owners), ("rng03", rng)):
        support_parsed = build.parse_source(support_raw, unit=True)
        for name, (params, results, effects) in support_parsed["signatures"].items():
            expected = (tuple(x.decode() for x in params), tuple(x.decode() for x in results))
            need(name not in sigs or sigs[name] == expected, "original actual support ABI " + name)
    audits = []
    for name, complete in merged.items():
        alpha.audit(complete, sigs, True)
        function = alpha.parse(complete, sigs)
        maximum = max(len(block["parameters"]) for block in function["blocks"])
        need(maximum <= build.LIMITS["parameters"] == 16, "original16 block parameter bound")
        audits.append({"name": name, "bytes": len(complete), "sha256": sha(complete),
                       "blocks": len(function["blocks"]), "maximum_block_parameters": maximum})
    save("all-function-ssa.json", audits)
    partition = module(TOOLS / "partition.py", PARTITION, "math_targeted1295_original_partition")
    need(partition.build.LIMITS == build.LIMITS, "unchanged original partition limits")
    partition.build = build
    units = partition.partition(candidate, rng, owners, "math_targeted1295")
    need(3 <= len(units) <= build.LIMITS["objects"], "original complete unit count ceiling")
    manifest = {"schema": "heptatorch.complete-runtime-source.v1",
                "name": "integrated-math-targeted1295-source-v1",
                "runtime": {"path": "runtime.hepta", "sha256": source_sha,
                            **{k: actual[k] for k in ("functions", "blocks", "instructions")}},
                "units": []}
    emit("partition/runtime.hepta", candidate)
    for name, contents in units:
        relative = "units/" + name + ".hepta"
        emit("partition/" + relative, contents)
        manifest["units"].append({"name": name, "path": relative, "sha256": sha(contents)})
    save("partition/manifest.json", manifest)
    checked_runtime, checked_units, summary = build.check_sources(manifest, OUT / "partition", bind)
    need(checked_runtime == candidate and len(checked_units) == len(units), "original whole partition admission")
    bind(BASE / "common-math-targeted-complete-function-diff-v1/report.json",
         "fd3d27a23b66aeec2d8310139405f99573a0076c9e990fdac48165d62671451d")
    bind(BASE / "native-math-targeted-conflict-review-v1/report.json",
         "4b077e0a261ffd53c184db22e6ca0c9b02e4ea876cac105b8002feccbd1db948")
    for path, contents in list(WATCH.items()):
        need(bind(path, sha(contents)) == contents, "all source and validator inputs unchanged")
    inventory = save("input-inventory.json", {str(p): {"bytes": len(raw), "sha256": sha(raw)} for p, raw in WATCH.items()})
    report = {"status": "PASS_MATH_TARGETED1295_COMPLETE_COMPOSITION_PARSER_SSA_PARTITIONS_ONLY",
              "source_sha256": source_sha, "source_bytes": len(candidate), "functions": 1295,
              "blocks": actual["blocks"], "instructions": actual["instructions"],
              "physical_units": len(units), "original_limits": build.LIMITS,
              "math_parent_sha256": SPECS["logsoftmax1257"][1],
              "target_parent_sha256": SPECS["retained1271"][1],
              "common_parent_sha256": SPECS["canonical1233"][1],
              "whole_two_parent_and_common_byte_inverses": True,
              "shared_identical_complete_functions": 1224,
              "shared_math_complete_functions": sorted(MATH),
              "shared_target_complete_functions": sorted(GRAD),
              "math_added_functions": math_order, "target_added_functions": sorted(target_added),
              "all_parent_ABI_and_effects_preserved": True, "alias_checks": alias_checks,
              "owners_sha256": OWNERS, "step_impl_sha256": STEP, "build_sha256": BUILD,
              "partition_sha256": PARTITION, "complete_unchanged_support": True,
              "all_inputs_unchanged": True, "source": aggregate, "proof": proof_info,
              "input_inventory": inventory, "partition_summary": summary,
              "seconds": time.monotonic() - started,
              "original_sources_modified": False, "reference_executed": False,
              "interpreter_executed": False, "compiler_executed": False, "native_executed": False,
              "whole800_source_seal": False, "parent_native_results_transferred": False,
              "full_pytorch_rewrite_complete": False}
    save("report.json", report)
    print(json.dumps({k: report[k] for k in ("status", "source_sha256", "functions", "blocks", "physical_units",
                     "whole_two_parent_and_common_byte_inverses", "compiler_executed", "native_executed")},
                     sort_keys=True), flush=True)

if __name__ == "__main__":
    try:
        main()
    except BaseException:
        if OUT.exists() and not (OUT / "failure.json").exists():
            save("failure.json", {"status": "FAIL", "traceback": traceback.format_exc(),
                                  "original_sources_modified": False, "native_executed": False})
        raise
