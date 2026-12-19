"""Verify full source inverses before the unchanged four AsStrided readers execute."""
from pathlib import Path
import ast,hashlib,json,stat,sys
HERE=Path(__file__).resolve().parent
REPOSITORY=Path("/tmp/HeptaTorch-original35-retain800-ai395-complete33-reference-physical-v3/candidate")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def definitions(raw):
 lines=raw.splitlines(keepends=True)
 return{n.name:b"".join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"checked isolated original interpreter")
 index_raw=(HERE/"source-index.json").read_bytes();index=json.loads(index_raw);contents={}
 paths={p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}
 need(paths==set(index["files"])|{"source-index.json"},"complete closed source file census")
 for n,w in index["files"].items():
  path=HERE/n;s=path.lstat();raw=path.read_bytes()
  need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not path.is_symlink()and pin(raw)==w,"whole regular source "+n)
  if n.endswith(".py"):compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
  contents[n]=raw
 proof=json.loads(contents["common-inverse.json"]);before=contents["basis/common.py"];after=contents["common.py"]
 need(pin(before)==proof["basis"]and pin(after)==proof["derived"]and pin(contents["header_domain.py"])==proof["helper"],"complete common and helper identities")
 need((REPOSITORY/"tests/current_runtime_asstrided/common.py").read_bytes()==before,"actual failed common source remains unchanged")
 reconstructed=before
 for e in proof["edits"]:
  a=e["before"].encode();b=e["after"].encode();need(reconstructed.count(a)==1,"one forward binding edit");reconstructed=reconstructed.replace(a,b,1)
 need(reconstructed==after,"whole original forward")
 for e in reversed(proof["edits"]):
  a=e["before"].encode();b=e["after"].encode();need(reconstructed.count(b)==1,"one reverse binding edit");reconstructed=reconstructed.replace(b,a,1)
 need(reconstructed==before,"whole original source inverse")
 a=definitions(before);b=definitions(after);need(a.keys()==b.keys()and[n for n in a if a[n]!=b[n]]==["admit"],"all original other helpers unchanged")
 for n in("worker.py","qualify.py","sources.json"):
  need(contents[n]==contents["basis/"+n]==(REPOSITORY/"tests/current_runtime_asstrided"/n).read_bytes(),"entire original worker/qualifier/reference pins unchanged")
 for n,path in(("header-api.py","tools/current_runtime/successor_admission/state_header_domain_v1/api.py"),("constructor.py","tools/current_runtime/successor_admission/constructor.py"),("observer.py","tests/current_runtime_original35/observer.py")):
  need(contents["basis/"+n]==(REPOSITORY/path).read_bytes(),"complete original header domain dependency")
 pins=json.loads(contents["sources.json"]);need(pins["suites"]==["copy4","reduction4","lanes2","branches6"]and pins["cases"]==dict(copy4=4,reduction4=4,lanes2=2,branches6=6),"all original16 cases retained")
 for n,raw in contents.items():need((HERE/n).read_bytes()==raw,"source bytes stable")
 need((HERE/"source-index.json").read_bytes()==index_raw,"whole index stable")
 report=dict(status="PASS_ASSTRIDED16_HEADER_BINDING_SOURCE_ONLY",common=pin(after),helper=pin(contents["header_domain.py"]),source_index=pin(index_raw),whole_original_common_inverse=True,changed_original_common_functions=["admit"],original_worker_and_full_qualifier_unchanged=True,original_source_pins_and_references_unchanged=True,all_original16_cases_retained=True,actual_header_alias_and_full_four_partitions_required=True,native_executed=False,Torch_executed=False,full_pytorch_rewrite_complete=False)
 with(HERE.parent/"source-check.json").open("xb")as f:f.write((json.dumps(report,indent=2,sort_keys=True)+"\n").encode())
 print(json.dumps(report,sort_keys=True),flush=True)
 return report
if __name__=="__main__":main()
