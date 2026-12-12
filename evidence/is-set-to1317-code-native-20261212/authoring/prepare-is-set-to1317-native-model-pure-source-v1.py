#!/usr/bin/env python3
from pathlib import Path
import ast,hashlib,json,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");T=B/"HeptaTorch/tools/current_runtime";Q=T/"tensor_is_set_to_v1";O=B/"is-set-to1317-qualification-source-v1"
P=B/"continuation-inputs/is-set-to1317-qualification-source-v1-payload.json"
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
 if not x:raise AssertionError(m)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,h=None):
 b=p.read_bytes();need(p.is_file()and not p.is_symlink()and p.stat().st_nlink==1 and(h is None or sha(b)==h),"full source "+str(p));return b
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
def main():
 O.mkdir(parents=True,exist_ok=False)
 payload=json.loads(read(P,"aef26d6b7ce9213ee06702625ec9107ed95b5731f5dfe4f07b99582b6fcaec27"))
 oldpath=T/"tensor_is_contiguous_memory_format_qualification1313_v1/qualify.py";old=read(oldpath,"7cd0cf3b5286f79286c5fa770ee8daf691c67193f8266dd883aacc7f1526095d")
 derived=payload["qualify"].encode();before=old;edits=[]
 for x in payload["changes"]:
  a=x["before"].encode();b=x["after"].encode();need(before.count(a)==1,"unique full edit "+x["label"]);before=before.replace(a,b)
  edits.append(dict(label=x["label"],before_hex=a.hex(),after_hex=b.hex()))
 need(before==derived,"complete actual new source construction");inverse=derived
 for x in reversed(edits):
  a=bytes.fromhex(x["after_hex"]);b=bytes.fromhex(x["before_hex"]);need(inverse.count(a)==1,"unique reverse edit");inverse=inverse.replace(a,b)
 need(inverse==old,"entire original native/Replay framework inverse")
 files={"qualify.py":derived,"model.py":payload["model"].encode(),"source_controls.py":payload["controls"].encode(),"read_record.py":"#!/usr/bin/env python3\n\"\"\"Pure physical readback only: no mode flag can select an actual child.\"\"\"\nfrom pathlib import Path\nimport argparse,hashlib,json,sys\nHERE=Path(__file__).resolve().parent\ndef sha(b):return hashlib.sha256(b).hexdigest()\ndef main(a):\n raw=(HERE/\"input-contract.json\").read_bytes()\n if sha(raw)!=a.contract_sha256:raise AssertionError(\"complete pure contract\")\n contract=json.loads(raw)\n if sha(Path(__file__).read_bytes())!=contract[\"reader_sha256\"]:raise AssertionError(\"complete pure reader\")\n source=(HERE/\"qualify.py\").read_bytes()\n if sha(source)!=contract[\"qualifier_sha256\"]:raise AssertionError(\"complete producer/pure common code\")\n m=type(sys)(\"is_set_to_pure_only\");m.__file__=str(HERE/\"qualify.py\");sys.modules[m.__name__]=m\n exec(compile(source,m.__file__,\"exec\",dont_inherit=True,optimize=0),m.__dict__)\n a.mode=\"replay\";m.main(a)\nif __name__==\"__main__\":\n p=argparse.ArgumentParser();p.add_argument(\"--output\",type=lambda x:Path(x).resolve(),required=True);p.add_argument(\"--record\",type=lambda x:Path(x).resolve(),required=True);p.add_argument(\"--contract-sha256\",required=True)\n for name in (\"actual-terminal-sha256\",\"actual-output-sha256\",\"actual-job-id\"):p.add_argument(\"--\"+name,required=True)\n main(p.parse_args())\n".encode()}
 for name,b in files.items():ast.parse(b);compile(b,str(Q/name),"exec",dont_inherit=True,optimize=0);write(Q/name,b)
 derivation=dict(schema="complete-is-set-to-query-native-framework-derivation-v1",original_path=str(oldpath),original_sha256=sha(old),derived_path=str(Q/"qualify.py"),derived_sha256=sha(derived),edits=edits,complete_whole_original_inverse=True,
  inherited_unchanged=["read","terminal","wrapped_authority","API.owner","API.exchange","API.run","API.one","API.error","API.finish","initialize","final_counts"],original_Session_timeout_seconds=120,original_Live_Replay_complete_bytes_unchanged=True,
  semantic_changes="Independent dual-Tensor is_set_to reference and query; actual Owner pair decoder includes existing public multi-reference encoding and actualF64 tagged logical offsets. Before/after public readback plus all per-query complete Owner captures remain mandatory.",
  parent_qualification_transferred=False)
 dr=enc(derivation);write(Q/"framework-derivation.json",dr)
 pins={str(oldpath):sha(old),str(P):sha(P.read_bytes()),str(Q/"framework-derivation.json"):sha(dr)}
 for name,b in files.items():pins[str(Q/name)]=sha(b)
 for path,h in [(T/"empty_saved_view_lifetime/qualify.py","9f5996a4020a146b441ecdc4340f3c9b88ffca2bb3abca42f421cfed359496e7"),
 (T/"integrated_activation1083_metadata_v2/metadata_gate.py","88cefa285e56e20aae594888e6eba33ab0543939a3394e20e8f4f00bd6b000ac"),
 (T/"opt_in_integral_prod/qualify.py","63cccdb9af6dcd5d848850e0ba25c1160c3440d0c004bb0283edbd86c8e396b5"),
 (B/"HeptaTorch/tests/half_logical/native.py","9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f"),
 (B/"continuation-inputs/model-is-contiguous1304-fixed2730-v2.py","103c27d42911cf9f1da7bbe00d6bcb3ecc8be513d09780662c469849966f919c"),
 (T/"integrated_activation1177_gradfn_mode/phase_model.py","6c586a52a5897962bcdc1b8107e04bba3d2977cb4c62f58eb8044b337663a6b9"),
 (B/"continuation-inputs/run-is-set-to1317-own-cold-v1.py","0765af0cb76948ae51300910b217b1d339933d8892d88ace37bea00ac5fbe591")]:
  read(path,h);pins[str(path)]=h
 references=payload["references"]
 for ref in references:
  directory=Path(ref["directory"])
  for filename,key in (("actual-authority-raw-v1.json","authority_sha256"),("report.json","report_sha256"),("observations.jsonl","observations_sha256")):pins[str(directory/filename)]=sha(read(directory/filename,ref[key]))
  pins[ref["cases_module"]]=sha(read(Path(ref["cases_module"]),ref["cases_module_sha256"]))
  cp=Path(ref["cases_module"]).parent/"reference-contract.json";pins[str(cp)]=sha(read(cp,ref["contract_sha256"]))
 contract=dict(schema="heptatorch.is-set-to1317.native-query-qualification.v1",source_sha256="f7a9153ac3b0be12eae8c1b540a4ec02581ed69cbba4e7b66ccca32fd6c39a79",functions=1317,native_sha256="f474be55dfeb1bb8921eda82958713f9a4b6c1c20d7bf8f37f555f609dfa6e71",build_sha256="a01be4e4f363e06a54d8259d11795fb482412f5c5e76be1f5c1183d04dc5fe46",
  source_cases=4717,query_calls=18868,reference_parts=[4262,455],references=references,qualifier_sha256=sha(derived),model_sha256=sha(files["model.py"]),reader_sha256=sha(files["read_record.py"]),source_controls_sha256=sha(files["source_controls.py"]),framework_derivation_sha256=sha(dr),pinned_inputs=pins,
  original_session_timeout_seconds=120,outer_actual_timeout_seconds=7200,pure_replay_native_launch=False,parent_native_qualification_transferred=False,full_upstream_contract_qualified=False,
  successful_query_owner_comparison="all bytes/length/live, each actual transport pointer separately recorded with original metadata_v2 strict type",failed_query_owner_comparison="entire original Owner dictionary including pointer",
  exact_reference_all_fields=True,all_post_query_fields_decoded_from_actual_full_owner=True,public_metadata_type_logical_read_before_and_after_each_pair_query_group=True)
 raw=enc(contract);write(Q/"input-contract.json",raw)
 # Execute only source rejection controls, never a native or Torch entry.
 control=type(sys)("is_set_to_source_gate");control.__file__=str(Q/"source_controls.py");sys.modules[control.__name__]=control;exec(compile(files["source_controls.py"],control.__file__,"exec",dont_inherit=True,optimize=0),control.__dict__)
 class Args:pass
 args=Args();args.output=O/"controls";args.contract_sha256=sha(raw);control.main(args)
 report=dict(status="PASS_IS_SET_TO1317_NATIVE_MODEL_PURE_SOURCE_ONLY",source_sha256=contract["source_sha256"],functions=1317,cases=4717,query_calls=18868,qualifier_sha256=sha(derived),reader_sha256=sha(files["read_record.py"]),model_sha256=sha(files["model.py"]),contract_sha256=sha(raw),whole_original_framework_inverse=True,source_refusals=34,native_executed=False,Torch_executed=False)
 write(O/"report.json",enc(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
