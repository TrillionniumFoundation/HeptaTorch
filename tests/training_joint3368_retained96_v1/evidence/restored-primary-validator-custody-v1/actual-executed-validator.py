#!/usr/bin/env python3
"""Read every byte of the immutable retained96 reports after Primary replacement."""
import argparse, base64, gzip, hashlib, json
from pathlib import Path
P = Path(__file__).resolve().parent
R = P / "repository/tests/training_joint3368_retained96_v1/evidence"
EXPECT = {
 "native": (902919, "ac4e50d2be072ef63d3099e37cd2ef8c69f252dd690bb76a7548b02e46c14273", 43075129, "d0d2b4a44d405ec255e550c177591a9df37ddaebac64a5f71b5fe61daabe21fa", "complete-native-transport-recovery-v2"),
 "pure": (902939, "16c18f3c2554b63419cd2dcac60c8a17ae8f3a1ff4d9ed7bd2f7ed7ba1998af8", 43075146, "4019d80a1c636111c33149cc3fb72e098b8e1b8cb0d77818b33e17fe2d4f4ddc", "complete-pure-transport-v1"),
}
COUNTS = {"cases":96,"sessions":96,"failed_cases":0,"frames":15320,"owner_reads":42208,"mapping_reads":2992,"prefix_rollbacks":1464,"actual_backward_calls":160,"actual_forward_calls":112,"actual_sgd_calls":80,"actual_zero_none_calls":32,"actual_zero_inplace_calls":32,"actual_optimizer_constructor_rejections":16,"genuine_Saved_errors":16}
FLAGS = ("all16_consumer_Saved_refusals_observed","all_SGD_gradient_zero_and_Version_interactions_observed","all_Saved_retain_and_lifetime_fields_observed","all_frames_and_Owner_bytes_preserved","original_Model84words8tables_unchanged","source_reference_and_cold_inputs_unchanged","no_broader_rank_layout_or_resource_contract_qualification_claimed")
def pin(b):
 return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def load(mode, assemble=False):
 size, sha, rawsize, rawsha, subdir = EXPECT[mode]
 path = R/subdir/("complete-"+mode+"-report.json.gz")
 if assemble:
  parts = sorted(P.glob(mode+"-base64-*.txt"))
  assert len(parts)==5, (mode,len(parts))
  text="".join(x.read_text(encoding="ascii").strip() for x in parts)
  packed=base64.b64decode(text,validate=True)
  assert base64.b64encode(packed).decode()==text
  assert len(packed)==size and hashlib.sha256(packed).hexdigest()==sha
  path.write_bytes(packed)
 packed=path.read_bytes()
 assert len(packed)==size and hashlib.sha256(packed).hexdigest()==sha
 raw=gzip.decompress(packed)
 assert len(raw)==rawsize and hashlib.sha256(raw).hexdigest()==rawsha
 d=json.loads(raw)
 for k,v in COUNTS.items():
  assert type(d[k]) is int and d[k]==v,(mode,k,d[k])
 for k in FLAGS:
  assert d[k] is True,(mode,k)
 assert d["Torch_executed_here"] is False
 assert d["full_pytorch_rewrite_complete"] is False
 assert d["optimizer_parameter"]=="retained-target"
 assert d["native_sha256"]=="8449ca1e3e3ca64421f2ebfd42144b67d492fc068cc732d4af6fa67c52d418ee"
 assert d["source_sha256"]=="5652f9c16954f41c17ab67f0b2a9aad674cdfcb8208a502ba92c596c87a7169c"
 assert len(d["source_files"])==658 and len(d["results"])==96
 assert all(row["result"]["status"]=="PASS_F64_RETAINED_OPTIMIZER_INTERACTION_CASE" for row in d["results"])
 if mode=="native":
  assert d["mode"]=="native" and d["native_executed_here"] is True
  assert d["status"]=="PASS_96_NATIVE_F64_RETAINED_OPTIMIZER_INTERACTIONS"
 else:
  assert d["mode"]=="replay" and d["native_executed_here"] is False
  assert d["status"]=="PASS_96_NATIVE_F64_RETAINED_OPTIMIZER_INTERACTIONS_FULL_RAW_REPLAY"
 assert path.read_bytes()==packed
 return d,{"path":str(path.relative_to(P/"repository")),"gzip":pin(packed),"decompressed":pin(raw)}
def main():
 ap=argparse.ArgumentParser();ap.add_argument("mode",choices=EXPECT);a=ap.parse_args()
 d, proof=load(a.mode,assemble=True)
 r={"schema":"heptatorch.retained96.complete-primary-readback-after-environment-replacement.v1","status":"PASS_COMPLETE_GZIP_AND_RAW_JSON_ALL96_ROWS","mode":a.mode,"artifact":proof,"counts":COUNTS,"source_files":len(d["source_files"]),"all96_rows_PASS":True,"all_original_flags_true":True,"native_sha256":d["native_sha256"],"source_sha256":d["source_sha256"],"whole_file_reread_equal":True,"primary_local_decompression_performed":True,"previous_primary_filesystem_lost":True,"original_numeric_processes_rerun":False,"new_workspace":str(P),"full_pytorch_rewrite_complete":False,"validator":pin(Path(__file__).read_bytes())}
 if a.mode=="pure":
  native,np=load("native")
  ignored={"mode","native_executed_here","schema","status"}
  assert set(native)==set(d)
  assert native["results"]==d["results"]
  assert {k:v for k,v in native.items() if k not in ignored}=={k:v for k,v in d.items() if k not in ignored}
  r.update({"status":"PASS_COMPLETE_PURE_ARCHIVE_AND_WHOLE_NATIVE_EQUALITY","native_artifact":np,"all96_results_equal":True,"entire_JSON_keysets_equal":True,"every_other_field_equal":True,"only_original_metadata_ignored":sorted(ignored)})
 out=R/EXPECT[a.mode][4]/"primary-whole-readback-restored-v1.json"
 out.write_text(json.dumps(r,indent=2,sort_keys=True)+"\n")
 print(json.dumps(r,sort_keys=True))
if __name__=="__main__":main()

