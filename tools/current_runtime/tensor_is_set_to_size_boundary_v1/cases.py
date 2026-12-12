"""Additional size-only comparisons; original4262 observations remain immutable."""
from pathlib import Path
import copy,hashlib,json,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
OLD=B/"HeptaTorch/tools/current_runtime/tensor_is_set_to_v1/cases.py"
PIN="726f20bf93972ac375cdbe5e7d9cd4a67a8e1b2df53302d6ecf04f03323075c0"
def digest(value):return hashlib.sha256((json.dumps(value,sort_keys=True,separators=(",",":"))+"\n").encode()).hexdigest()
def rows():
 raw=OLD.read_bytes()
 if hashlib.sha256(raw).hexdigest()!=PIN:raise AssertionError("complete original4262 case source")
 m=type(sys)("is_set_to_size_original_cases");m.__file__=str(OLD);sys.modules[m.__name__]=m
 exec(compile(raw,str(OLD),"exec",dont_inherit=True,optimize=0),m.__dict__)
 allrows=m.rows()
 if len(allrows)!=4262 or m.digest(allrows)!="987926ea86eb09a4b5a58860513745d9b8415cd76dd1c27d917402573a9ef38c":raise AssertionError("entire old4262 fixed corpus")
 g=m.geometry();out=[]
 for original in allrows:
  if original["role"]!="self"or original["base_as_view"]:continue
  s=copy.deepcopy(original);s["index"]=4262+len(out);s["family"]="size-only/"+s["family"];s["role"]="geometry_other"
  if s["other_shape"]:s["other_shape"][0]+=1
  else:s["other_shape"]=[1];s["other_strides"]=[1]
  def span(sh,st,off):return off+1+(0 if 0 in sh else sum((n-1)*v for n,v in zip(sh,st)))
  count=max(span(s["shape"],s["strides"],s["offset"]),span(s["other_shape"],s["other_strides"],s["other_offset"]))+3
  p=g.PATTERNS[s["dtype"]];s["physical_hex"]=b"".join(p[i%len(p)].to_bytes(s["width"],"little")for i in range(count)).hex();s["other_physical_hex"]=s["physical_hex"]
  out.append(s)
 if len(out)!=455:raise AssertionError("all65geometries and7 dtype/requires groups")
 return out
