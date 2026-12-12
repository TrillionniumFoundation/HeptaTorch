#!/usr/bin/env python3
from pathlib import Path
import ast,hashlib,json,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");T=B/"HeptaTorch/tools/current_runtime";OLD=T/"tensor_is_set_to_v1";Q=T/"tensor_is_set_to_size_boundary_v1";O=B/"is-set-to1317-size-reference-preparation-v1"
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
 if not x:raise AssertionError(m)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
def main():
 Q.mkdir(parents=True,exist_ok=False);O.mkdir(parents=True,exist_ok=False)
 raw=(OLD/"reference.py").read_bytes();need(sha(raw)=="5ed830148c9f74005ea6789fcae46787c8c3153d355fe347840c311f29183f5b","whole unchanged dualTensor observer")
 cases="\"\"\"Additional size-only comparisons; original4262 observations remain immutable.\"\"\"\nfrom pathlib import Path\nimport copy,hashlib,json,sys\nB=Path(\"/home/qq/heptatorch-work/20261210-96be4b2d\")\nOLD=B/\"HeptaTorch/tools/current_runtime/tensor_is_set_to_v1/cases.py\"\nPIN=\"726f20bf93972ac375cdbe5e7d9cd4a67a8e1b2df53302d6ecf04f03323075c0\"\ndef digest(value):return hashlib.sha256((json.dumps(value,sort_keys=True,separators=(\",\",\":\"))+\"\\n\").encode()).hexdigest()\ndef rows():\n raw=OLD.read_bytes()\n if hashlib.sha256(raw).hexdigest()!=PIN:raise AssertionError(\"complete original4262 case source\")\n m=type(sys)(\"is_set_to_size_original_cases\");m.__file__=str(OLD);sys.modules[m.__name__]=m\n exec(compile(raw,str(OLD),\"exec\",dont_inherit=True,optimize=0),m.__dict__)\n allrows=m.rows()\n if len(allrows)!=4262 or m.digest(allrows)!=\"987926ea86eb09a4b5a58860513745d9b8415cd76dd1c27d917402573a9ef38c\":raise AssertionError(\"entire old4262 fixed corpus\")\n g=m.geometry();out=[]\n for original in allrows:\n  if original[\"role\"]!=\"self\"or original[\"base_as_view\"]:continue\n  s=copy.deepcopy(original);s[\"index\"]=4262+len(out);s[\"family\"]=\"size-only/\"+s[\"family\"];s[\"role\"]=\"geometry_other\"\n  if s[\"other_shape\"]:s[\"other_shape\"][0]+=1\n  else:s[\"other_shape\"]=[1];s[\"other_strides\"]=[1]\n  def span(sh,st,off):return off+1+(0 if 0 in sh else sum((n-1)*v for n,v in zip(sh,st)))\n  count=max(span(s[\"shape\"],s[\"strides\"],s[\"offset\"]),span(s[\"other_shape\"],s[\"other_strides\"],s[\"other_offset\"]))+3\n  p=g.PATTERNS[s[\"dtype\"]];s[\"physical_hex\"]=b\"\".join(p[i%len(p)].to_bytes(s[\"width\"],\"little\")for i in range(count)).hex();s[\"other_physical_hex\"]=s[\"physical_hex\"]\n  out.append(s)\n if len(out)!=455:raise AssertionError(\"all65geometries and7 dtype/requires groups\")\n return out\n".encode();ast.parse(cases)
 write(Q/"reference.py",raw);write(Q/"cases.py",cases)
 for rel in ("geometry_source.py","upstream/TensorProperties.cpp","upstream/source-inventory.json"):write(Q/rel,(OLD/rel).read_bytes())
 m=type(sys)("is_set_to_size_preparation");m.__file__=str(Q/"cases.py");sys.modules[m.__name__]=m;exec(compile(cases,m.__file__,"exec",dont_inherit=True,optimize=0),m.__dict__);rows=m.rows()
 local={str(p.relative_to(Q)):sha(p.read_bytes())for p in sorted(Q.rglob("*"))if p.is_file()}
 contract=dict(schema="tensor-is-set-to-fixed-reference-v1",wire=146,cases=len(rows),query_calls=4*len(rows),cases_sha256=m.digest(rows),local_inputs=local,reference_scope="supplemental455 size-only comparisons; original4262 unchanged",original4262_cases_sha256="987926ea86eb09a4b5a58860513745d9b8415cd76dd1c27d917402573a9ef38c",no_candidate_executed=True,no_expected_booleans_from_candidate=True)
 cr=enc(contract);write(Q/"reference-contract.json",cr)
 rep=dict(status="PASS_SIZE_ONLY_INDEPENDENT_REFERENCE_SOURCE",cases=len(rows),query_calls=len(rows)*4,reference_sha256=sha(raw),cases_source_sha256=sha(cases),cases_sha256=m.digest(rows),reference_contract_sha256=sha(cr),original_observer_exact=True,original4262_unmodified=True,native_executed=False,Torch_executed=False)
 write(O/"report.json",enc(rep));print(json.dumps(rep,sort_keys=True),flush=True)
if __name__=="__main__":main()
