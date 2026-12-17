"""Bind the complete original forward462 gate to current2019 and record its real softmax changes."""
import hashlib,importlib.util,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SOURCE="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
HISTORICAL="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
CORE={
 "backward": "80beee16c0eb06dc7192a93f74b599a18217fe477db9761bdcdfca29062880fb",
 "bind_alias": "62394d53ec998d34e4241bea1ec282b1cb090c8c6ad1a8ea9d4d9616e89283e5",
 "matmul": "da2199af69b58214d3443cb6e543b4dde68b8cf0114812d76306addd115a10eb",
 "matmul_forward_index": "d83b2925777411f43a61fad0944cd97a4335aff0f45595f49fd6d4f3951e3e30",
 "matmul_forward_point": "256f1ee6ad4478f11e293f0ce90f4e560c59a0e37182d491fe17a83212feb16c",
 "matmul_index": "9c6f85b421bc0441016bb346d2c8e2cc77bdff6a847529e260f20ba676c39082",
 "matmul_output_version": "e4106d2b66e0c5d305b77bce08b9eeddb7997f4cdf57522e632354085659ecd9",
 "matmul_point": "cbd553c8893660ae23691ccf7204b41436937d742c908c5966f100e36e3062e2",
 "record": "178aa96aa26e149fbb4b59a46791848c8d53bb53142b2f1b5a3b375c6008a86d"
}
CHANGED={
 "softmax": {
  "original_sha256": "41eacfba2272c25b0d3c5b94f6b0f87d91777a190fcafcfa6f8ed6081fdee748",
  "current_sha256": "836867f97f5203bded5adca7ccfef1592172be21def14ecd3f7b6cfb614096ae"
 },
 "softmax_forward_group": {
  "original_sha256": "dddbf2fdf515a37be46911324993c6cf9f370ae4c52c3fd0784d9f1e772ba3f8",
  "current_sha256": "06d35dea3d081593e8c7e9d5e2d07e86dc180b66fcb464ae4ef43a460c649da6"
 },
 "softmax_group": {
  "original_sha256": "7440b902983365e6d81c5cc161f0712a64dbfa2a0efabb2d3f037f4add864da0",
  "current_sha256": "b5d051996e6cef17254eae89ba6648993e056d2bea1e9bc240a5d06bb0444884"
 }
}
def need(ok,message):
 if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def module(path,name,bind,expected):
 raw=bind(path,expected);spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def closure(functions,roots):
 seen=set();pending=list(roots)
 while pending:
  name=pending.pop()
  if name in seen:continue
  need(name in functions,"complete defined HIA call target "+name)
  seen.add(name)
  targets=re.findall(rb'"function":"([^"]+)"',functions[name])
  need(len(targets)==sum(b"= call("in line for line in functions[name].splitlines()),"every HIA call has one exact named target "+name)
  for target in targets:
   pending.append(target.decode("ascii"))
 return {n:sha(functions[n])for n in sorted(seen)}
def restore(source,bind):
 bind(Path(__file__).resolve());need(sha(source)==SOURCE,"whole executing current2019 source")
 relation=module(ROOT/"tests/common2019_numeric485_v1/source_binding.py","forward462_complete_source_inverse",bind,"de76c028f838ac70f2d8068986f17cada9636e8c535c2dd0086a8b59cf6220cd")
 original,proof=relation.restore(source,bind)
 parser=module(ROOT/"tests/common2019_sum_f32_v1/source_binding.py","forward462_original_function_parser",bind,"650cd15ff37432c8ee317e89a5bcda22b9e3073fdbf1794a352833e76345da35")
 _,before=parser.functions(original,800);_,after=parser.functions(source,2019)
 need(sha(original)==HISTORICAL,"complete historical800 identity")
 for name,wanted in CORE.items():
  need(before[name]==after[name]and sha(after[name])==wanted,"whole unchanged original core body "+name)
 for name,row in CHANGED.items():
  need(before[name]!=after[name]and sha(before[name])==row["original_sha256"]and sha(after[name])==row["current_sha256"],"explicit changed complete softmax body "+name)
 roots=["matmul","softmax","back_softmax","back_softmax_group"]+sorted(n for n in before if "back"in n and "matmul"in n)
 need(len(roots)>4 and len(roots)==len(set(roots)),"complete explicit matmul and softmax forward/backward root set")
 previous=closure(before,roots);current=closure(after,roots)
 common=set(previous)&set(current)
 differences={n:dict(original_sha256=previous[n],current_sha256=current[n])for n in sorted(common)if previous[n]!=current[n]}
 return original,dict(schema="heptatorch.forward462.actual2019.source-relation.v1",
  source_sha256=SOURCE,restored_source_sha256=HISTORICAL,whole_current_to800=proof,
  unchanged_selected_core_bodies=CORE,changed_selected_softmax_core_bodies=CHANGED,selected_core_bodies_all_unchanged=False,
  execution_roots=roots,original_call_closure=previous,current_call_closure=current,
  changed_reachable_original_bodies=differences,newly_reachable_bodies={n:current[n]for n in sorted(set(current)-set(previous))},
  no_longer_reachable_bodies={n:previous[n]for n in sorted(set(previous)-set(current))},
  original_profile_ancestry_predicates_apply_to_restored800_source=True,
  original_current_runtime_numerical_and_gradient_equivalence_not_inferred=True,
  source_relation_only=True,native_executed=False,Torch_executed=False,runtime_qualification_transferred=False,
  complete_runtime_numerical_and_physical_observations_required=True)
