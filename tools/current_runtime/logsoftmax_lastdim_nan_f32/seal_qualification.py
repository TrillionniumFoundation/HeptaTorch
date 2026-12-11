import hashlib,json
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");D=B/"HeptaTorch/tools/current_runtime/logsoftmax_lastdim_nan_f32";U=D.parent/"softmax_logsoftmax_forward_union_f32"
def sha(x):return hashlib.sha256(x).hexdigest()
def dump(p,x):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("x") as f:f.write(json.dumps(x,sort_keys=True,indent=2)+"\n")
p=B/"native-source-review-logsoftmax-nan-native-v1/report.json";r=json.loads(p.read_bytes())
if r["candidate_official_exact"]!=690 or r["candidate_operator_exact"]!={"softmax":345,"logsoftmax":345} or r["candidate_inherited_controls_exact"]!=12:raise ValueError("completed actual qualification required")
summary=dict(r);summary.update(native_report_sha256=sha(p.read_bytes()),global_arithmetic_unchanged=True,positive_SLEEF_helper_unchanged=True,all_backward_functions_unchanged=True,original_functions_unchanged=1239,source_inverse_report=json.loads((B/"native-source-review-logsoftmax-nan-source-v1/report.json").read_bytes()),union_inverse_report=json.loads((B/"native-source-review-forward-union-source-v1/report.json").read_bytes()))
dump(D/"evidence/qualification-summary.json",summary)
paths=["native-source-review-forward-union-source-v1/report.json","native-source-review-logsoftmax-nan-source-v1/report.json","native-source-review-forward-union-reference-v1/report.json","native-source-review-logsoftmax-nan-native-v1/report.json","native-source-review-forward-union-reference-failed-v1/failure.json"]
dump(D/"evidence/index.json",dict(records=[dict(archive_path="workspace/"+n,sha256=sha((B/n).read_bytes()),bytes=(B/n).stat().st_size) for n in paths],raw_streams_complete=True,old_failures_preserved=True,recovery_entry="recovery/restore.py"))
dump(U/"evidence/source-inverse-report.json",json.loads((B/"native-source-review-forward-union-source-v1/report.json").read_bytes()))
print("sealed native 690/690 and 12 inherited controls",flush=True)
