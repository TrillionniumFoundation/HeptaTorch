"""Check the actual namespace collector against complete current units."""
from pathlib import Path
import hashlib,importlib.util,json,stat,sys
HERE=Path(__file__).resolve().parent
ROOT=Path("/tmp/HeptaTorch-scan3924-native-H-v2")
PARTITION=Path("/tmp/HeptaTorch-scan3924-complete31-carry-H-v1/actual/partition")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def module(p,name):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"checked isolated interpreter")
 index_raw=(HERE/"source-index.json").read_bytes();index=json.loads(index_raw);inputs={}
 for n,w in index["files"].items():
  p=HERE/n;s=p.lstat();raw=p.read_bytes();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1 and pin(raw)==w,"whole ordinary control source "+n);inputs[n]=raw
  if n.endswith(".py"):compile(raw,str(p),"exec")
 need({p.name for p in HERE.iterdir()}==set(index["files"])|{"source-index.json"},"closed current namespace source package")
 basis=inputs["check-before.py"];derived=inputs["check.py"];proof=json.loads(inputs["checker-delta.json"])
 need(pin(basis)==proof["basis"]and pin(derived)==proof["derived"],"complete old/new checker pins");replay=basis
 for e in proof["edits"]:
  a=e["before"].encode();b=e["after"].encode();need(replay.count(a)==1,"one forward source edit");replay=replay.replace(a,b,1)
 need(replay==derived,"whole source forward")
 for e in reversed(proof["edits"]):
  a=e["before"].encode();b=e["after"].encode();need(replay.count(b)==1,"one inverse source edit");replay=replay.replace(b,a,1)
 need(replay==basis and(ROOT/"strict31-package/check.py").read_bytes()==basis,"whole actual failed-checker inverse")
 old_proof=(ROOT/"strict31-package/whole-inverse.json").read_bytes();need(old_proof==inputs["basis-template-inverse.json"],"whole original checker preparation preserved")
 parent=json.loads(old_proof);need(parent["whole_basis_inverse"]and parent["derived"]==pin(basis),"original strict31 whole source inverse")
 current=json.loads(inputs["whole-inverse.json"]);need(current["derived"]==pin(derived)and current["source"]==parent["source"]and current["projected"]==parent["projected"],"same complete native source/projection")
 parser_raw=(ROOT/"projection-package/basis-build-portable.py").read_bytes();need(pin(parser_raw)==dict(bytes=18770,sha256="46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71"),"original whole source parser")
 D=module(ROOT/"projection-package/basis-build-portable.py","scan3924_namespace_original_parser");M=module(HERE/"check.py","scan3924_namespace_actual_checker")
 manifest_raw=(PARTITION/"manifest.json").read_bytes();need(pin(manifest_raw)==dict(bytes=5570,sha256="89499f968c7d0d509df0757758f6fbbf17d25c06cf22fbde5e19d038f26b2fb5"),"complete actual31 manifest")
 manifest=json.loads(manifest_raw);definitions={};module_names={};core_units=[]
 need(len(manifest["units"])==31,"original31 unit limit")
 for row in manifest["units"]:
  raw=(PARTITION/row["path"]).read_bytes();need(pin(raw)["sha256"]==row["sha256"],"whole actual compiler unit")
  parsed=D.parse_source(raw,unit=True);module_names[row["name"]]=set(parsed["definitions"])
  if row["name"]not in("rng03","owners"):core_units.append(row["name"])
  for name,body in parsed["definitions"].items():M.add_actual_definition(definitions,row["name"],name,body)
 counts={scope:sum(key[0]==scope for key in definitions)for scope in("core","rng03","owners")}
 need(counts==dict(core=3720,rng03=18,owners=10)and len(definitions)==3748,"complete qualified actual population")
 core={n:b for(scope,n),b in definitions.items()if scope=="core"}
 projected=(ROOT/"reachable/aggregate.hepta").read_bytes();need(pin(projected)==current["projected"]and core==D.parse_source(projected)["definitions"],"entire current core body map")
 shared=sorted(set(core)&module_names["rng03"]);need(shared==["get4","getr","getw","put4","putw","read4"],"all actual private module overlaps")
 for name in shared:need(("core",name)in definitions and("rng03",name)in definitions,"both complete module bodies retained")
 owner=next(n for scope,n in definitions if scope=="owners")
 controls=[("same_core_body",core_units[0],"getw",core["getw"]),("different_core_unit_and_body",core_units[-1],"getw",core["getw"]+b"\n"),("duplicate_rng03","rng03","getw",definitions["rng03","getw"]),("duplicate_owners","owners",owner,definitions["owners",owner])]
 rejected=[]
 for label,unit,name,body in controls:
  before=definitions.copy()
  try:M.add_actual_definition(definitions,unit,name,body)
  except ValueError as e:need(str(e)=="one actual candidate definition","original duplicate rejection");rejected.append(label)
  else:raise ValueError("negative control admitted "+label)
  need(definitions==before,"negative control did not mutate collected definitions")
 need(len(rejected)==4 and(HERE/"source-index.json").read_bytes()==index_raw,"complete controls and stable source index")
 for n,raw in inputs.items():need((HERE/n).read_bytes()==raw,"entire control source remains unchanged")
 report=dict(status="PASS_ACTUAL_NAMESPACE_SOURCE_CONTROLS_ONLY",checker=pin(derived),whole_actual_failed_checker_inverse=True,whole_original_template_inverse=True,candidate_manifest=pin(manifest_raw),module_namespaced_function_counts=counts,total_qualified_functions=3748,legal_private_module_overlaps=shared,rejected_controls=rejected,all_current_core_bodies_unchanged=True,compiler_executed=False,native_executed=False,Torch_imported=False)
 with(HERE/"namespace-source-report.json").open("xb")as f:f.write((json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+"\n").encode())
 print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
