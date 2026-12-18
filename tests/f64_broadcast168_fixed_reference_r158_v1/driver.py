#!/usr/bin/env python3
"""Actual positive bounded broadcasting through the complete original observation function."""
import ast,hashlib,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
EDITS=[
 ('target=torch.add(left,right) if sample["operation"]=="add" else torch.mul(left,right)','target={"add":torch.add,"sub":torch.sub,"mul":torch.mul,"div":torch.div}[sample["operation"]](left,right)',1),
 ('{"add":"AddBackward0","mul":"MulBackward0"}','{"add":"AddBackward0","sub":"SubBackward0","mul":"MulBackward0","div":"DivBackward0"}',1),
 ('if action in ("backward_saved_error","backward_freed_error"):','if action in ("backward_saved_error","backward_freed_error","backward_after_unsaved_mutation","backward_without_saved"):',1)]
def verify():
 raw=(HERE/"basis-f64-reference.py").read_bytes()
 need(pin(raw)=={"bytes":9668,"sha256":"5b23a0ebb40d80ac8639bb73b55239b2684d5a18d474c0cbd51ba77c57af8f13"},"entire original96 reference source")
 tree=ast.parse(raw);node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="collect")
 original=ast.get_source_segment(raw.decode(),node);effective=original
 for before,after,count in EDITS:
  need(effective.count(before)==count,"whole original collector operation selection")
  effective=effective.replace(before,after)
 inverse=effective
 for before,after,count in reversed(EDITS):
  need(inverse.count(after)==count,"whole collector inverse cardinality");inverse=inverse.replace(after,before)
 need(inverse==original,"every original collector statement restored")
 scope={};exec(compile(effective,str(HERE/"basis-f64-reference.py")+":broadcast-operation-and-unsaved-action-routing","exec",dont_inherit=True,optimize=0),scope)
 proof=dict(whole_original_source=pin(raw),original_collect=pin(original.encode()),effective_collect=pin(effective.encode()),
  complete_original_collect_inverse=True,edits=[dict(before=a,after=b,count=n) for a,b,n in EDITS],
  original_values_Versions_layouts_and_lifetime_observers_unchanged=True,host_numeric_expected_values_computed=False)
 return scope["collect"],proof
COLLECT,DERIVATION=verify()
HELPER=load(HERE/"original-snapshot.py","broadcast168_unchanged_whole_snapshot")
PIN=load(HERE/"original-identity.py","broadcast168_unchanged_whole_identity_helpers")
CASES=load(HERE/"cases.py","broadcast168_literal_fixed_population")
def execute(torch,sample):
 need(sample["operation"] in ("add","sub","mul","div") and sample["operation_selector"]=={"add":1,"sub":2,"mul":3,"div":4}[sample["operation"]] and sample["scope"]=="positive_rank4_broadcast_distinct_leaf" and sample["requires_grad"] in ([True,False],[False,True],[True,True]) and not sample["shared_parent"] and CASES.broadcast_domain(sample["tensors"][0]["shape"],sample["tensors"][1]["shape"]),"entire newly declared positive bounded broadcast domain")
 return COLLECT(torch,PIN,HELPER,CASES,sample)
