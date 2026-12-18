#!/usr/bin/env python3
"""Freeze the already captured MSE failure and the focused source-only review."""
from pathlib import Path
import gzip, hashlib, json, re, shutil, zlib

ROOT = Path("/tmp/heptatorch-mse3619-saved-capacity-review-v1")
ROOT.mkdir(exist_ok=False)
PUB = ROOT / "publication"
PUB.mkdir()
SOURCE = Path("/tmp/heptatorch-mse-gradient-hooks-v1/actual-source-v1/aggregate.hepta")
EDGE = Path("/tmp/heptatorch-mse3619-edge-caller-review-v1/publication-v1")
FAIL = Path("/tmp/heptatorch-mse3608-gradient-metadata-review-v1/publication-v1")
sha = lambda b: hashlib.sha256(b).hexdigest()
pin = lambda b: {"bytes": len(b), "sha256": sha(b)}
jbytes = lambda x: (json.dumps(x, sort_keys=True, indent=2) + "\n").encode()
before = SOURCE.read_bytes()
assert pin(before) == {"bytes":11677305,"sha256":"e2941f12d913f46fab22b872a1e0ff2c26e9d29a7cbe48828bfe820869f38195"}
old = (EDGE / "basis-mse3608_backward.hepta").read_bytes()
new = (EDGE / "mse3608_backward.hepta").read_bytes()
assert before.count(old) == 1
candidate = before.replace(old, new)
assert candidate.count(new) == 1 and candidate.replace(new, old) == before
assert pin(candidate) == {"bytes":11677336,"sha256":"6800cedbdb5d93d144b9348ee6f5aac45eb13916bdbd440997206bbd6fcb8a34"}
functions = {m.group(1).decode(): m.group(0) for m in re.finditer(rb"^fn ([^ (]+)[\s\S]*?^end\n", candidate, re.M)}
assert len(functions) == 3619

groups = {
 "new_mse_and_capacity": [
  "mse3602_tensor","mse3602_binary","mse3608_selected","mse3608_gradient_word",
  "mse3608_backward","mse3608_shape_count","mse3608_bindex",
  "mse3608_scalar_capacity","mse3608_capacity_descriptor","scalar_previous_typed_descriptor",
  "typed_descriptor","unifiedhalf2876_previous_typed_descriptor","f64ad_previous_typed_descriptor","alloc",
  "gradient_direct","mse3608_previous_gradient_direct",
  "incoming_describe","mse3608_previous_incoming_describe"],
 "record_saved_and_versions": [
  "record","view_previous_record","mixed_original_record","history_original_record","record_body",
  "history_route_new_edges","node_retain","node_release","saved_create","saved_release",
  "so_saved_check","graph_saved_check","release_backward_saved","dtype_original_release_backward_saved",
  "release_backward_saved_body","partial_check_node","classnll3410_previous_partial_check_node",
  "triangle60011_previous_partial_check_node","sd_previous_partial_check_node",
  "history_original_partial_check_node","history_preflight_saved","mark_graph",
  "f64ad_previous_backward_execute","dtype_original_backward_execute","partial_admit",
  "dtype_backward_admit","dtype_original_partial_admit"],
 "edge_and_incoming": [
  "gadd","incoming_gadd_first","incoming_gadd_second","incoming_gadd",
  "gradient_parent_count","gradient_parent_at","graph_parent_at","graph_edge_enabled",
  "gradient_prepare","gradient_apply","gradient_finish","incoming_merge_edge",
  "tanhshrink_previous_incoming_merge_edge","gradient_accumulate","incoming_adopt_gradient",
  "incoming_construct","dview_previous_incoming_construct","toggle_previous_incoming_construct",
  "incoming_address","incoming_bind","incoming_clear","incoming_obeys_contract",
  "native_incoming_preserve_prepare","classnll3410_previous_incoming_describe",
  "sd_previous_incoming_describe","scalar_previous_incoming_describe",
  "shape_previous_incoming_describe","dview_previous_incoming_describe",
  "toggle_previous_incoming_describe","view_previous_incoming_describe",
  "to_original_incoming_describe","negative_layout_previous_incoming_describe",
  "rsqrt_previous_incoming_describe","expm1_previous_incoming_describe"],
 "focused_release": [
  "valid","rankn_previous_valid","tget","tensor_row_release","graph_node_release",
  "dtype_original_graph_node_release","ranknmmad3128_previous_tensor_row_release",
  "typedclone2711_previous_tensor_row_release","f64ad_previous_tensor_row_release",
  "dtype_original_tensor_row_release","mixed_original_tensor_row_release",
  "view_previous_tensor_row_release","tb221_tensor_release","tb221_metadata",
  "retained_row_release_original","rankn_previous_retained_row_release_original",
  "retained_temporary_root","gradient_gc_enqueue","dtype_original_gradient_gc_enqueue",
  "retained_gc_enqueue_original","graph_collect_since","tb221_graph_node_release_ordered","graph_release_edge"]
}
names = sorted(set(n for group in groups.values() for n in group))
assert all(n in functions for n in names), sorted(set(names) - functions.keys())
capture = {
 "schema":"heptatorch.mse3619.complete-focused-source.v1",
 "source":pin(before), "candidate":pin(candidate),
 "source_only":True,
 "captured_and_reviewed_functions":len(names),
 "not_a_claim_of_complete_transitive_gc_closure":True,
 "groups":groups,
 "functions":{n:dict(pin(functions[n]),body=functions[n].decode()) for n in names}
}
storage=[]
def compressed(dst, raw):
    data=gzip.compress(raw,compresslevel=9,mtime=0)
    d=zlib.decompressobj(31); restored=d.decompress(data)+d.flush()
    assert d.eof and not d.unused_data and not d.unconsumed_tail and restored==raw
    json.loads(restored)
    (PUB/dst).parent.mkdir(parents=True,exist_ok=True)
    (PUB/dst).write_bytes(data)
    storage.append({"path":dst,"compressed":pin(data),"uncompressed":pin(raw),
      "single_gzip_member":True,"crc_eof_and_complete_json_verified":True})
    return pin(raw)

capture_pin=compressed("complete-reviewed-functions.json.gz",jbytes(capture))
(PUB/"basis-mse3608_backward.hepta").write_bytes(old)
(PUB/"mse3608_backward.hepta").write_bytes(new)
(PUB/"edge-caller-inverse.json").write_bytes((EDGE/"whole-inverse.json").read_bytes())
(PUB/"source_groups.json").write_bytes(jbytes(groups))

report = {
 "schema":"heptatorch.mse3619.saved-capacity-readonly-review.v1",
 "status":"FOCUSED_SOURCE_REVIEW_NO_ADDITIONAL_DEFINITE_BLOCKER",
 "source":pin(before),"candidate":pin(candidate),
 "qualification":{"source_reading":True,"complete_body_and_parent_inverse":True,
   "native":False,"compiler":False,"linker":False,"Torch":False,
   "reference_changed":False,"root_production_files_modified":False},
 "prior_patch":{"commit":"74fa87fc75bdeff3ac5e940314b1d6e88b3497c9",
   "manifest":"reports/mse3619_edge_caller_review_v1/publication-manifest.json",
   "change":"Only the two backward contribution calls select edge0 and edge1 explicitly."},
 "complete_reviewed_bodies":{"path":"complete-reviewed-functions.json.gz",
   "uncompressed":capture_pin,"functions":len(names)},
 "findings":[
  {"name":"Saved selection and no-grad leaf behavior",
   "conclusion":"For each new tag63280..63282, record_body selects both Saved slots using requires_left OR requires_right. The output-requires0 return precedes node retains and Saved creation. history_original_record then clears operation40 and parents48/56 for this no-grad output. A no-grad result therefore keeps the existing leaf metadata behavior.",
   "anchors":["record_body:b9,b10,b13,b17,b23,b42,b51","history_original_record:b6"]},
  {"name":"Two parents and same-parent identity",
   "conclusion":"Both nonzero parent slots receive their own node retain. Shared x==y still means two graph references and two Saved entries. The generic history layer increments AD leaf references per enabled edge, while no-grad edges remain graph references with the gradient flag disabled. The explicit caller patch preserves these two edge slots; it does not deduplicate the graph.",
   "anchors":["record_body","history_original_record","history_route_new_edges","gradient_parent_count","graph_edge_enabled","graph_release_edge"]},
  {"name":"Version validation precedes gradient mutation",
   "conclusion":"saved_create retains Storage then Version and records the actual version counter. so_saved_check compares that captured counter with the live Version; graph_saved_check maps a version conflict to terror6. The ordinary F32 full-backward path calls mark_graph/history_preflight_saved before ensure_backward_work, gradient allocation, scratch clearing or gradient application. The marked-node preflight visits both MSE Saved slots and rejects a freed graph via328. This does not claim byte-identical rollback of traversal marks or the state epoch.",
   "anchors":["saved_create","so_saved_check","graph_saved_check","history_original_partial_check_node","history_preflight_saved","mark_graph","dtype_original_backward_execute:b20,b22,b26,b34"]},
  {"name":"Saved release and collection order",
   "conclusion":"The unchanged release_backward_saved_body releases and clears each Saved280/288/296 and records freed328 when applicable. Each saved_release releases Version, Storage, its slot and hold in the original order. node_release decrements the graph reference and queues collection; it does not recursively destroy the parent midway through child cleanup. The reviewed ordered final release visits both edges and both Saved slots. Full runtime lifetime qualification is still pending.",
   "anchors":["release_backward_saved_body","saved_release","node_release","gradient_gc_enqueue","retained_gc_enqueue_original","tb221_graph_node_release_ordered"]},
  {"name":"No-grad parent after public release",
   "conclusion":"Under the original generic F32 policy a no-grad parent's public TensorView row can be released while incoming graph references remain. That alone does not destroy its descriptor: graph_collect_since calls graph_node_release only after public200 and incoming208 are zero. The live descriptor304 and Saved-held Storage/Version remain available. valid/rankn_previous_valid do not require owned240; tget checks valid, rank, logical bounds and actual live Storage extent. Therefore the F64-specific requirement to retain owned240 must not be imposed on this generic F32 path without an actual failure.",
   "anchors":["graph_collect_since:b6,b8,b9,b14,b32,b33","rankn_previous_retained_row_release_original","rankn_previous_valid","valid","tget","saved_create"]},
  {"name":"Real scalar allocation, logical geometry and scratch",
   "conclusion":"mse3608_scalar_capacity passes max(1,broadcast_numel)*4 to the private descriptor's data allocation only. The whole original constructor retains scalar rank0, logical numel1 and span4; the requires-grad scratch still allocates four bytes. alloc writes the real requested byte count into Storage metadata. The intervening public constructor wrappers do not add an F32 post-init step: their specialized changes apply to other dtypes. No public metadata or Version counter is fabricated or reset.",
   "anchors":["mse3608_scalar_capacity","mse3608_capacity_descriptor:b41,b44,b46","alloc","typed_descriptor","unifiedhalf2876_previous_typed_descriptor","f64ad_previous_typed_descriptor"],
   "capacity_source":"4588a034b56e34ddfe24e2d61bc7b201e5bd65f8"},
  {"name":"Owned first contribution and original layouts",
   "conclusion":"The complete old incoming_describe fallback clears work3808..3895, initializes the contiguous layout and returns unknown new tags as kind1. The new wrapper changes only the selected MSE case to kind2 and preserves dense parent strides under the original contract. In this fallback path alias3808 and mode3888 remain zero. The original construction path physically places noncontiguous values; first owned adoption installs the actual Storage/Version and does not reset Version. A later real contribution still uses the existing accumulator and may legitimately increment Version.",
   "anchors":["expm1_previous_incoming_describe:b0,b31","incoming_describe","incoming_obeys_contract","toggle_previous_incoming_construct","incoming_adopt_gradient","gradient_accumulate"]},
  {"name":"Disabled and broadcast edges",
   "conclusion":"Disabled edges keep a zero parent scratch entry; incoming_gadd returns without setting terror before reading parent scratch. For a true broadcast, the parent logical-index map remains in use and the non-direct path accumulates repeated output elements. Direct first writes are restricted by exact numel equality and the unchanged non-overlap predicate. Empty loops remain empty.",
   "anchors":["gradient_parent_at","gradient_prepare","incoming_gadd","gradient_direct","mse3608_bindex","mse3608_backward"]}
 ],
 "limits":[
  "All claims are source review or exact byte derivation, not numerical, OOM, retained-gradient or lifetime qualification.",
  "The complete selected function bodies are preserved. Every transitive dtype/family-specific graph-release selector and every allocator/hold primitive was not independently re-expanded.",
  "The original192 cases, exact numerical comparison, resources and failure records remain unchanged and must be run on the newly built candidate by Root.",
  "Shared-parent x==y and arbitrary aliasing must not inherit coverage from a matrix that did not execute them.",
  "The 282 original logical-word differences remain part of Root's numerical work; this review does not certify their repair.",
  "The review makes no new guarantee about unused scalar Storage tail bytes or arbitrary strides/rank>4."
 ]
}
(PUB/"report.json").write_bytes(jbytes(report))
(PUB/"README.md").write_text(
 "# MSE Saved, capacity and backward source review\n\n"
 "This package records a focused independent source review of the 3619-function "
 "candidate6800cedb. It preserves complete bodies and the two-line edge-caller inverse. "
 "It found no additional definite blocker in the reviewed path after that caller correction.\n\n"
 "No native, compiler, linker or Torch process was run. Root owns the actual new192 "
 "qualification. The original648 field failures are retained in the companion "
 "original-failure-analysis directory and are not reclassified as passes.\n",
 encoding="utf-8")

# Preserve the complete earlier report without silently rewriting its historical findings.
FAIL_DST=PUB/"original-failure-analysis"
FAIL_DST.mkdir()
large={"complete-current-functions.json","complete-reviewed-new-functions.json",
       "difference-classification.json","original-pure-report.json"}
for p in sorted(FAIL.rglob("*")):
    if not p.is_file():continue
    relative=p.relative_to(FAIL).as_posix();raw=p.read_bytes()
    if relative in large:
        compressed("original-failure-analysis/"+relative+".gz",raw)
    else:
        q=FAIL_DST/relative;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(raw)
(FAIL_DST/"README.md").write_text(
 "# Original648 differences and the first source diagnosis\n\n"
 "The report and verifier here were prepared before the final explicit-edge caller package. "
 "They are preserved verbatim, including the original FAIL and all648 fields. "
 "The old warning to replace genericgadd is now addressed by immutable74fa87fc. "
 "All four largeJSON files are complete, losslessly compressed; storage-map.json "
 "records raw length/SHA and CRC/EOF checks. No values or populations were changed.\n",
 encoding="utf-8")
(PUB/"storage-map.json").write_bytes(jbytes({"schema":"heptatorch.complete-json-gzip.v1","files":storage}))
after=SOURCE.read_bytes()
assert before==after
validation={
 "schema":"heptatorch.mse3619.source-review-custody.v1","status":"PASS",
 "source_before":pin(before),"source_after":pin(after),"source_readonly":True,
 "candidate":pin(candidate),"whole_parent_inverse":True,"functions":3619,
 "complete_reviewed_functions":len(names),
 "all_capture_bodies_match_actual_candidate":all(functions[n].decode()==capture["functions"][n]["body"] for n in names),
 "complete_original_failure":{
  **pin((FAIL/"original-pure-report.json").read_bytes()),"differences":648,"status_preserved":"FAIL"},
 "gzip_files":len(storage),"all_gzip_complete_crc_eof_and_json":True,
 "compiler":False,"linker":False,"native":False,"Torch":False
}
(PUB/"validation.json").write_bytes(jbytes(validation))
shutil.copyfile(__file__,PUB/"prepare_review.py")
print(json.dumps({"status":"PASS","publication":str(PUB),"files":sum(p.is_file() for p in PUB.rglob("*")),
 "candidate":pin(candidate),"reviewed_functions":len(names),"gzip_files":len(storage),
 "report":pin((PUB/"report.json").read_bytes()),"validation":pin((PUB/"validation.json").read_bytes())},sort_keys=True))

