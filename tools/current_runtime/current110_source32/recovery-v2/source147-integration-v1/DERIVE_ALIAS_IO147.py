#!/usr/bin/env python3
"""Preserve the full old IO reader and explicitly append the current147 file binding."""
import ast,hashlib,json
from pathlib import Path
ROOT=Path(__file__).parent
H="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"
R="/heptatorch/current110-source147-inputs-v1"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 old=(ROOT/"original-v2/stage/AI_SOURCE_IO.py").read_bytes();settings=(ROOT/"original-v2/stage/IO_BINDINGS.json").read_bytes()
 qb=json.loads((ROOT/"query147/materializer/EXPECTED_QUERY_ASSET_UNIT_BINDING.json").read_bytes())
 assets=qb["assets"];query=assets["query-page-cursor-v1/PAGE_CURSOR_QUERY_INTEGRATION.py"];ssa=assets["query-page-cursor-v1/inputs/PAGE_CURSOR_WHOLE_SSA_CONTROL.py"];groups=assets["query-page-cursor-v1/inputs/FP8_QUERY_INTEGRATION.original.py"]
 constants=dict(QUERY_PIN={k:query[k]for k in("bytes","sha256")},SSA_PIN={k:ssa[k]for k in("bytes","sha256")},
  QUERY_GROUPS_ROW=groups,CI147_INPUT_ROOT=H+"/r56-current110-source147-inputs-v1",
  CI147_PRIOR_IO_ROW=dict(path=R+"/PRIOR_AI_SOURCE_IO.py",**pin(old)),
  CI147_PRIOR_IO_SETTINGS_ROW=dict(path=R+"/PRIOR_IO_BINDINGS.json",**pin(settings)))
 addition=(ROOT/"ALIAS_IO147_ADDITION.py").read_bytes()
 code=old+b"\n"+("\n".join(k+"="+repr(v)for k,v in constants.items())+"\n").encode()+addition
 tree=ast.parse(old);klass=next(n for n in tree.body if isinstance(n,ast.ClassDef)and n.name=="AliasIO")
 method=next(n for n in klass.body if isinstance(n,ast.FunctionDef)and n.name=="verify_query_controller_derivation")
 # Keep every original edit replay and refusal, replacing only the two bare-runtime identities and exact current shape.
 source=" "+ast.get_source_segment(old.decode(),method)
 changes=[('v["current_runtime"]==matching["current_runtime"]','v["current_runtime"]==ident(matching["current_runtime"])'),
  ('v["previous_current_runtime"]==matching["original_runtime"]','v["previous_current_runtime"]==ident(matching["original_runtime"])'),
  ('parsed["blocks"] == 44356 and parsed["instructions"] == 211317','parsed["blocks"] == 44438 and parsed["instructions"] == 210404')]
 for a,b in changes:assert source.count(a)==1,(a,source.count(a));source=source.replace(a,b)
 code+=b"\n"+source.encode()+b"\n"
 ast.parse(code);compile(code,"AI_SOURCE_IO.py","exec");assert code[:len(old)]==old
 before_classes={n.name:n for n in ast.parse(old).body if isinstance(n,ast.ClassDef)}
 original_methods={n.name:ast.get_source_segment(old.decode(),n)for n in before_classes["AliasIO"].body if isinstance(n,ast.FunctionDef)}
 # The inherited location/read/query_path and every original QueryScope method retain complete original bodies.
 ns={};exec(compile(code,"AI_SOURCE_IO.py","exec"),ns)
 assert ns["AliasIO"].location is ns["CI147_OriginalAliasIO"].location and ns["AliasIO"].read is ns["CI147_OriginalAliasIO"].read
 assert ns["AliasIO"].query_path is ns["CI147_OriginalAliasIO"].query_path
 proof=dict(schema="heptatorch.current110.source147.complete-alias-io-extension.v1",
  before=dict(**pin(old),whole_utf8=old.decode()),after=dict(**pin(code),whole_utf8=code.decode()),
  edits=[dict(offset=len(old),before="",after=code[len(old):].decode(),whole_before=pin(old),whole_after=pin(code))],
  inherited_original_methods=list(original_methods),original_location_read_query_path_unchanged=True,entire_original_QueryScope_unchanged=True,
  original_ssa_expected_edits=3,original_ssa_case_VM_mutant_prefix_bytes=38652,explicit_new_context_required=True,
  original_source_algorithm_executed=False,full_SOURCE_admission=None)
 out=ROOT/"prepared";out.mkdir(exist_ok=True);(out/"AI_SOURCE_IO.py").write_bytes(code);(out/"AI_SOURCE_IO.py.whole_inverse.json").write_bytes(enc(proof))
 print(json.dumps(dict(controller=pin(code),original_method_count=len(original_methods)),sort_keys=True))
if __name__=="__main__":main()
