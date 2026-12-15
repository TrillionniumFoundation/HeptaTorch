"""Read-only whole source relation for original typed index_select866."""
import hashlib,importlib.util,json,re,sys
from pathlib import Path
root=Path("/home/qian-qi/heptatorch-1b03-index866-source-audit-v1");root.mkdir(exist_ok=False)
repo=Path("/home/qian-qi/heptatorch-1b03-signbit97-current2019-src-v1/repository")
def read(p,expected=None):
 b=Path(p).read_bytes();assert expected is None or hashlib.sha256(b).hexdigest()==expected;return b
def module(path,name,expected):
 raw=read(path,expected);spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);exec(compile(raw,str(path),"exec"),m.__dict__);return m
def dump(name,v):(root/name).write_text(json.dumps(v,sort_keys=True,indent=2)+"\n")
numeric_path=repo/"tests/common2019_numeric485_v1/source_binding.py"
numeric=module(numeric_path,"index866_original_route_relation",hashlib.sha256(read(numeric_path)).hexdigest())
sum_path=repo/"tests/common2019_sum_f32_v1/source_binding.py"
parser=module(sum_path,"index866_complete_function_relation","650cd15ff37432c8ee317e89a5bcda22b9e3073fdbf1794a352833e76345da35")
source=read(Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native/runtime.hepta"),"0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6")
restored,proof=numeric.restore(source,read);_,before=parser.functions(restored,800);_,after=parser.functions(source,2019)
changed=[name for name in before if before[name]!=after.get(name)]
selected={}
for name in("entry","index_select","typed_index_select","typed_index_select_previous","typed_index_select_offset","so_tensor_live","bind_alias","to_command","backward","gather","indexed_add"):
 if name in before:
  selected[name]=dict(unchanged=before[name]==after[name],before_sha256=hashlib.sha256(before[name]).hexdigest(),after_sha256=hashlib.sha256(after[name]).hexdigest())
  if before[name]!=after[name]:
   (root/(name+"-original.hepta")).write_bytes(before[name]);(root/(name+"-actual.hepta")).write_bytes(after[name])
dump("original-relation.json",proof)
report=dict(status="READ_COMPLETE_SOURCE_RELATION_NOT_RUNTIME",original_functions=800,current_functions=2019,changed_original_functions=changed,selected=selected,native_executed=False)
dump("report.json",report);(root/"audit.py").write_text(sys.argv[1]);print(json.dumps(report,sort_keys=True))
