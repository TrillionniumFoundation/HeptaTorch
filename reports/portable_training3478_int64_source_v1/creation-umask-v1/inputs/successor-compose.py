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
OUT = HERE / "out"
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
AUDIT = {"process_attempts": 0, "network_attempts": 0}

def audit(event, args):
    if event in ("subprocess.Popen", "os.system", "os.posix_spawn", "os.posix_spawnp"):
        AUDIT["process_attempts"] += 1
        raise RuntimeError("source proof has no child execution")
    if event.startswith("socket."):
        AUDIT["network_attempts"] += 1
        raise RuntimeError("source proof has no network")
sys.addaudithook(audit)

def need(ok, message):
    if not ok:
        raise ValueError(message)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def write(name, raw):
    path = OUT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)
    need(path.read_bytes() == raw, "complete output readback " + name)
    return pin(raw)

def save(name, value):
    return write(name, (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode())

def functions(raw):
    need(raw.startswith(HEADER), "complete unchanged HIA header")
    result, offset = {}, len(HEADER)
    for match in re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n", raw, re.M | re.S):
        name = match[1].decode("ascii")
        need(match.start() == offset and name not in result, "complete unique contiguous functions")
        result[name] = match[0]
        offset = match.end()
    need(offset == len(raw) and HEADER + b"".join(result.values()) == raw, "complete source reconstruction")
    return result

def module(name, filename):
    path = HERE / filename
    raw = path.read_bytes()
    mod = types.ModuleType(name)
    mod.__file__ = str(path)
    sys.modules[name] = mod
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), mod.__dict__)
    return mod

def callees(body):
    return set(x.decode() for x in re.findall(rb'\{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}', body))

def closure(bodies, roots):
    seen, pending = set(), list(roots)
    while pending:
        name = pending.pop()
        if name in seen:
            continue
        need(name in bodies, "complete callee " + name)
        seen.add(name)
        pending.extend(callees(bodies[name]) - seen)
    return seen

def operation_names(body):
    return set(x.decode() for x in re.findall(rb"^  [^\n]* = ([A-Za-z0-9_.]+)\(", body, re.M))

def blocks(body):
    matches = list(re.finditer(rb"^block ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\)\n", body, re.M))
    result = {}
    for i, match in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(body) - len(b"end\n")
        result[match[1].decode()] = body[match.end():end]
    return result

def dominance(body):
    blockmap = blocks(body)
    start = re.match(rb"^fn [^\n]* entry\(([^)]+)\)\n", body)[1].decode()
    edges = {}
    for name, text in blockmap.items():
        line = text.splitlines()[-1]
        if line.startswith(b"  branch ") or line.startswith(b"  jump "):
            edges[name] = set(x.decode() for x in re.findall(rb"([A-Za-z_][A-Za-z0-9_]*)\(", line))
        else:
            need(line.startswith(b"  ret("), "one actual kernel terminator")
            edges[name] = set()
    reachable, queue = set(), [start]
    while queue:
        name = queue.pop()
        if name in reachable:
            continue
        need(name in blockmap, "complete CFG target")
        reachable.add(name)
        queue.extend(edges[name])
    predecessors = {name: {p for p in reachable if name in edges[p]} for name in reachable}
    dom = {name: ({start} if name == start else set(reachable)) for name in reachable}
    changed = True
    while changed:
        changed = False
        for name in sorted(reachable - {start}):
            need(predecessors[name], "reachable kernel predecessor")
            updated = {name} | set.intersection(*(dom[p] for p in predecessors[name]))
            if updated != dom[name]:
                dom[name] = updated
                changed = True
    return blockmap, edges, dom

def verify_inputs(package):
    found = {}
    for name, wanted in package["files"].items():
        path = HERE / name
        need(not path.is_symlink(), "regular immutable input " + name)
        actual = pin(path.read_bytes())
        need(actual == wanted, "complete immutable input " + name)
        found[name] = actual
    return found

result = {"schema": "heptatorch.typed-overlap3478-int64-argument-source-admission.v1",
          "status": "FAIL_SOURCE_ADMISSION", "native_built": False, "native_executed": False,
          "Torch_executed": False, "default_runtime_promoted": False,
          "numerical_qualification_transferred": False, "full_pytorch_rewrite_complete": False}
try:
    package_raw = (HERE / "package.json").read_bytes()
    package = json.loads(package_raw)
    before = verify_inputs(package)
    change = json.loads((HERE / "derivation.json").read_bytes())
    compressed = b''.join((HERE / name).read_bytes() for name in package['base_gzip_parts'])
    need(pin(compressed) == package["base_gzip"], "complete parent gzip")
    base = gzip.decompress(compressed)
    need(pin(base) == change["base"], "complete fixed3478 parent source bytes")
    old = functions(base)
    target = change["function"]
    previous = (HERE / "before.hepta").read_bytes()
    replacement = (HERE / "argument.hepta").read_bytes()
    need(len(old) == 3478 and old[target] == previous and pin(previous) == change["before"]
         and pin(replacement) == change["after"], "entire original and replacement function")
    source_before, source_after = change["from"].encode(), change["to"].encode()
    need(previous.count(source_before) == 1 and replacement.count(source_after) == 1
         and previous.replace(source_before, source_after, 1) == replacement
         and replacement.replace(source_after, source_before, 1) == previous,
         "complete one-region forward and inverse")
    need(base.count(previous) == 1, "one original whole target")
    current_source = base.replace(previous, replacement, 1)
    current = functions(current_source)
    need(pin(current_source) == change["updated"] and len(current) == 3478
         and list(current) == list(old), "complete expected3478 new source and exact declaration order")
    need(current_source.count(replacement) == 1
         and current_source.replace(replacement, previous, 1) == base, "every parent byte recovered")
    need([name for name in old if old[name] != current[name]] == [target], "all3477 other whole bodies unchanged")
    need(pin(base) == {'bytes': 11522765, 'sha256': 'a7d96720b8d61387df347ca8c3508c64512d99fe0d51430f5ed802adddf595a1'},
         'the complete fixed3478 source is the new independent patch subject')
    S = module("_int64_fix_original_ssa", "basis-source-checker.py")
    A = module("_int64_fix_original_call_abi", "basis-call-checker.py")
    P = module("_int64_fix_original_dense_parser", "basis-dense-parser.py")
    V = module("_int64_fix_original_slots", "basis-ssa-slot-checker.py")
    provenance, highest = [], 0
    for name, body in current.items():
        S.check_function(name, body)
        top = V.highest_slot(body)
        need(top <= 2047, "unchanged original native SSA bound " + name)
        highest = max(highest, top)
        provenance.append({"function": name, "before": pin(old[name]), "after": pin(body),
                           "changed": body != old[name], "highest_ssa_slot": top})
    parsed = P.parse_source(current_source)
    need(parsed["definitions"] == current and not parsed["imports"] and not parsed["exports"],
         "whole strict original standalone source parser")
    external = A.check_calls({n: b.decode() for n, b in old.items()},
                             {n: b.decode() for n, b in current.items()})
    kernel_review = json.loads((HERE / "kernel-review.json").read_bytes())
    original_review_raw = (HERE / 'original-kernel-review.json').read_bytes()
    need(pin(original_review_raw) == {'bytes': 82862, 'sha256': '034fd07e61a10ceb96554ddd267e8d7f66a3c5d46efcb2f854f415b54ead5c29'}, 'whole original170 admission review retained')
    original_review = json.loads(original_review_raw)
    previous_rows = {row['name']: row for row in original_review['rows']}
    original_names = set(previous_rows)
    old_closure = closure(old, ['int64mm_v1_admit'])
    need(len(original_names) == 170 and len(old_closure) == 193 and not (original_names - old_closure), 'all170 prior callees plus every23 inherited overlap callee')
    need(sorted(old_closure - original_names) == ['interleaf2876_gcd', 'interleaf2876_geometry', 'interleaf2876_inverse', 'interleaf2876_previous_geometry', 'leaflayout2849_available', 'leafmap2912_domain', 'leafmap2912_geometry', 'leafmap2912_previous_geometry', 'leafov1_domain', 'leafov1_old_leaflayout2849_geometry', 'leafpure2925_difference', 'leafpure2925_radices', 'leafpure2925_unique', 'pentaleaf2904_geometry', 'pentaleaf2904_previous_geometry', 'pentaleaf2904_unique', 'quadleaf2895_geometry', 'quadleaf2895_pair_collision', 'quadleaf2895_previous_geometry', 'quadleaf2895_unique', 'trileaf2885_geometry', 'trileaf2885_previous_geometry', 'trileaf2885_unique'], 'entire closed existing23-callee extension')
    need(sorted(n for n in original_names if pin(old[n]) != previous_rows[n]['pin']) == ['leaflayout2849_dense', 'leaflayout2849_geometry'], 'exact two existing inherited geometry helpers')
    overlap_compressed = b''.join((HERE / name).read_bytes() for name in package['overlap_gzip_parts'])
    need(pin(overlap_compressed) == package['overlap_gzip'], 'whole original2962 source gzip')
    overlap_source = gzip.decompress(overlap_compressed)
    need(pin(overlap_source) == {'bytes': 9805106, 'sha256': '6cf67cb616a79cfd4d9909ec81f1f623a451654a676c117e9b0da93364fcdb24'}, 'whole independently bound original2962 source')
    overlap_bodies = functions(overlap_source)
    need(len(overlap_bodies) == 2962 and all(old[n] == overlap_bodies[n] for n in ['interleaf2876_gcd', 'interleaf2876_geometry', 'interleaf2876_inverse', 'interleaf2876_previous_geometry', 'leaflayout2849_available', 'leafmap2912_domain', 'leafmap2912_geometry', 'leafmap2912_previous_geometry', 'leafov1_domain', 'leafov1_old_leaflayout2849_geometry', 'leafpure2925_difference', 'leafpure2925_radices', 'leafpure2925_unique', 'pentaleaf2904_geometry', 'pentaleaf2904_previous_geometry', 'pentaleaf2904_unique', 'quadleaf2895_geometry', 'quadleaf2895_pair_collision', 'quadleaf2895_previous_geometry', 'quadleaf2895_unique', 'trileaf2885_geometry', 'trileaf2885_previous_geometry', 'trileaf2885_unique'] + ['leaflayout2849_dense', 'leaflayout2849_geometry']), 'all25 complete existing inherited source bodies')
    actual_closure = closure(current, ["int64mm_v1_admit"])
    need(len(actual_closure) == 193 == kernel_review["count"]
         and actual_closure == set(row["name"] for row in kernel_review["rows"]),
         "entire actual193-function kernel admission closure")
    for row in kernel_review["rows"]:
        name = row["name"]
        need(current[name] == old[name] and pin(current[name]) == row["pin"],
             "complete unchanged kernel admission callee " + name)
    kernel = current["int64mm_v1_tensor"]
    need(kernel == old["int64mm_v1_tensor"] and pin(kernel) == kernel_review["kernel"],
         "complete unchanged actual integer kernel")
    blockmap, edges, dom = dominance(kernel)
    allocation_blocks = {name for name, body in blockmap.items() if "alloc" in callees(body)}
    need(allocation_blocks == {"allocate"}, "one actual direct prelude allocation")
    prelude = {"start", "admit_left", "admit_right", "ranks", "dimensions", "extents"}
    need(prelude <= dom["allocate"], "both admissions, ranks, contraction and output rank dominate allocation")
    need("int64mm_v1_admit" in callees(blockmap["admit_left"])
         and "int64mm_v1_admit" in callees(blockmap["admit_right"]), "both actual admission calls")
    prelude_closure = closure(current, set().union(*(callees(blockmap[n]) for n in prelude)))
    need("alloc" not in prelude_closure, "no transitive allocation before checked first allocation")
    stores = [name for name in sorted(prelude_closure)
              if any(op.startswith("buffer.store") for op in operation_names(current[name]))]
    need(stores == ["putw"], "prelude only has existing error word primitive")
    putw_callers = sorted(name for name in prelude_closure if "putw" in callees(current[name]))
    need(putw_callers == ["terror"], "prelude writes only through actual existing terror")
    forbidden = {"buffer.try_new", "owner.drop", "owner.new", "memory.alloc"}
    need(not any(operation_names(current[name]) & forbidden for name in prelude_closure),
         "no hidden owner/allocation operation before admission")
    reader_closure = closure(current, ["dptr", "getw", "tensor_dtype"])
    need(all(current[n] == old[n] for n in reader_closure), "every added rank-reader body unchanged")
    need(not any(any(op.startswith("buffer.store") or op in forbidden
                     for op in operation_names(current[n])) for n in reader_closure)
         and "terror" not in reader_closure and "alloc" not in reader_closure,
         "complete actual rank-reader closure is read-only")
    gates = {"all_original_SSA_function_checks": 3478, "highest_SSA_slot": highest,
             "original_slot_limit": 2047, "original_complete_call_ABI_and_acyclic_DAG": external,
             "strict_original_parser": {key: parsed[key] for key in ("functions", "blocks", "instructions")},
             "actual_kernel": pin(kernel), "kernel_admission_closure": kernel_review["rows"],
             "kernel_allocation_dominators": sorted(dom["allocate"]),
             "kernel_prelude_closure": {n: pin(current[n]) for n in sorted(prelude_closure)},
             "kernel_prelude_stores": stores, "kernel_prelude_putw_callers": putw_callers,
             "unchanged_rank_reader_closure": {n: pin(current[n]) for n in sorted(reader_closure)}}
    gates_pin = save("source-gates.json", gates)
    provenance_pin = save("function-provenance.json", provenance)
    write("aggregate.hepta", current_source)
    gz = gzip.compress(current_source, compresslevel=9, mtime=0)
    need(gzip.decompress(gz) == current_source, "entire new source gzip inverse")
    encoded = base64.b64encode(gz) + b"\n"
    archive_pin = write("aggregate.hepta.gz.b64", encoded)
    need(verify_inputs(package) == before and (HERE / "package.json").read_bytes() == package_raw,
         "all complete input bytes remain unchanged")
    need(AUDIT == {"process_attempts": 0, "network_attempts": 0}, "no network or child process")
    result.update(status="PASS_TYPED_OVERLAP3478_INT64_ARGUMENT_SOURCE_AND_ORIGINAL_STATIC_GATES",
                  parent=pin(base), source=pin(current_source), functions=3478,
                  changed_function=target, unchanged_whole_function_bodies=3477,
                  whole_parent_inverse_exact=True, whole_edit_roundtrip_exact=True,
                  all3478_original_SSA_checks=True, original_call_ABI_and_DAG_checked=True,
                  original_dense_parser_checked=True, actual_highest_SSA_slot=highest,
                  source_gates=gates_pin, function_provenance=provenance_pin,
                  new_source_archive={"base64": archive_pin, "gzip": pin(gz), "source": pin(current_source)},
                  kernel_all193_admission_functions_unchanged=True,
                  actual_kernel_both_admissions_dominate_first_allocation=True,
                  kernel_prelude_has_only_original_error_word_writes=True,
                  inputs=before, package=pin(package_raw), all_inputs_unchanged=True, audit=AUDIT,
                  semantic_scope="Source/static gates only. Low-rank dtype2 dispatch defers full geometry to the unchanged kernel; mixed-invalid-operand error precedence intentionally returns to the kernel order. Full dispatch proof and new native regression remain required.")
except BaseException:
    result["error"] = traceback.format_exc()
save("source-admission.json", result)
print(json.dumps({key: result[key] for key in ("status", "source", "functions", "unchanged_whole_function_bodies", "error") if key in result}, sort_keys=True), flush=True)
raise SystemExit(int(result["status"] != "PASS_TYPED_OVERLAP3478_INT64_ARGUMENT_SOURCE_AND_ORIGINAL_STATIC_GATES"))
