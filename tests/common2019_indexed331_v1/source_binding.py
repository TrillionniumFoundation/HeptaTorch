"""Bind original indexed_f32 331 to actual2019 and its complete historical source inverse."""
import hashlib,importlib.util
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SOURCE="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
NUMERIC_HELPER_SHA="de76c028f838ac70f2d8068986f17cada9636e8c535c2dd0086a8b59cf6220cd"
CORE={
 "backward": "80beee16c0eb06dc7192a93f74b599a18217fe477db9761bdcdfca29062880fb",
 "bind_alias": "62394d53ec998d34e4241bea1ec282b1cb090c8c6ad1a8ea9d4d9616e89283e5",
 "gather": "0bdad2fe4e38f9a98d58e165c913acb313b05f77a3b170853b156cac79706319",
 "indexed_add": "5a55022e738b62c805db8702aa31cd47b79c911d318dea235af4a452fc835e3d",
 "indexed_add_forward_inputs": "53d8e8f8f2c46da36acd9f408491a681a665cf356b1622be4a7960d57b362c79",
 "indexed_add_forward_location": "8b30b70dacca94cbfab4c085c281783c692371e76768dd1482a933933a81d5cb",
 "indexed_gather_forward_source": "ad58e35a69de71e4d68727ef12fd30e245aa2f4455058421171c4e8b22676ce4"
}
def need(ok,message):
 if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def module(path,name,bind,expected):
 raw=bind(path,expected);spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def restore(source,bind):
 bind(Path(__file__).resolve())
 need(sha(source)==SOURCE,"whole executing current2019 source")
 relation=module(ROOT/"tests/common2019_numeric485_v1/source_binding.py","indexed331_complete_numeric_source_inverse",bind,NUMERIC_HELPER_SHA)
 original,proof=relation.restore(source,bind)
 parser=module(ROOT/"tests/common2019_sum_f32_v1/source_binding.py","indexed331_original_function_parser",bind,"650cd15ff37432c8ee317e89a5bcda22b9e3073fdbf1794a352833e76345da35")
 _,before=parser.functions(original,800);_,after=parser.functions(source,2019)
 need(sha(original)=="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c","whole restored historical800 identity")
 for name,wanted in CORE.items():
  need(before[name]==after[name]and sha(after[name])==wanted,"whole original indexed F32 core body "+name)
 return original,dict(schema="heptatorch.indexed331.actual2019.source-relation.v1",
  source_sha256=SOURCE,restored_source_sha256=sha(original),whole_current_to800=proof,
  unchanged_original_core_function_bodies=CORE,original_indexed_opcodes=dict(gather=31,scatter_add=36,index_add=37),
  source_relation_only=True,native_executed=False,runtime_qualification_transferred=False,
  complete_runtime_numerical_and_physical_observations_required=True)
