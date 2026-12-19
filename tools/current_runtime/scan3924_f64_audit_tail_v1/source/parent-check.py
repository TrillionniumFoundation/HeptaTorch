"""Apply every original whole-source, ABI, SSA and partition check to the complete scan successor."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,stat,sys
ROOT=Path("/tmp/HeptaTorch-scan3924-native-H-v2")
SOURCE=Path("/tmp/HeptaTorch-scanad3924-common-graph-H-v2")
PARENT=Path("/tmp/HeptaTorch-storage-growth3845-paired-native-H-v1/actual/source/aggregate.hepta")
CANONICAL=Path("/tmp/HeptaTorch-joint3838-public-entry-H-v2/actual/previous3837/parent/canonical800.hepta")
def need(x,m):
 if not x:raise ValueError(m)
def definition_key(unit,name):
 return(unit if unit in("rng03","owners")else"core",name)
def add_actual_definition(definitions,unit,name,body):
 key=definition_key(unit,name)
 need(key not in definitions,"one actual candidate definition")
 definitions[key]=body
 return key
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def mod(p,n):
 sp=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"checked isolated source gate")
 parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument("--partition",type=Path,required=True);parser.add_argument("--manifest-sha256",required=True);parser.add_argument("--external-calls",type=int,required=True);parser.add_argument("--output",type=Path,required=True);args=parser.parse_args()
 need(re.fullmatch(r"[0-9a-f]{64}",args.manifest_sha256)is not None and 0<=args.external_calls<=32768,"bounded exact candidate binding")
 partition=args.partition.resolve(strict=True);output=args.output.absolute();need(not output.exists()and not output.is_symlink(),"fresh independent source proof")
 package=ROOT/"projection-package";P=mod(package/"project.py","scan3920_original_projection");lock=P.check_package("9c05f88e47e526cd4e554b66efcd5b4ca88d85ab800fae14b8fe6c2910086b2f")
 D=mod(package/"basis-build-portable.py","scan3920_original_builder");C=mod(package/"basis-source-checker.py","scan3920_original_grammar");S=mod(package/"basis-ssa-slot-checker.py","scan3920_original_ssa");J=mod(package/"basis-joint-compose.py","scan3920_original_pure_joint")
 inputs={}
 def read(p,want=None):
  p=Path(p);raw=P.read(p)
  if want is not None:need(pin(raw)==want,"whole fixed input "+str(p))
  need(str(p)not in inputs or inputs[str(p)]==raw,"complete stable reread");inputs[str(p)]=raw;return raw
 full=read(SOURCE/"generated/aggregate.hepta",dict(bytes=12852747,sha256="e622bfcd33c68df0b267171cfff85cd134d3d3bd808f8c0880fd690184c46f69"))
 original=read(ROOT/"reachable/original-project/aggregate.hepta",dict(bytes=11704384,sha256="f5b761d10d7e1b0d932ebf389c154f7eb09fcf770a00456f8a815f33ec322b8a"))
 projected=read(ROOT/"reachable/aggregate.hepta",dict(bytes=11711768,sha256="c1419a962f49451cbe6ed3351fb139344ca159454fe7ec8b742c7969331b6424"))
 policy=json.loads(read(package/"policy.json"));pr=json.loads(read(ROOT/"reachable/report.json"))
 need(pr["status"]=="PASS_ORIGINAL_PROJECT_AND_EXPLICIT800_CLOSURE_SOURCE_ONLY"and len(pr["original_negative_controls"])==5 and len(pr["adapter_negative_controls"])==6,"whole original project controls")
 ref=json.loads(read(ROOT/"refined32/report.json"))
 need(ref["whole_original_capacity_report_reproduced"]and ref["whole_original_unit_sources_reproduced"]and ref["all_function_bytes_unchanged"]and ref["aggregate_bytes_unchanged"],"original capacity and whole refinement")
 math={n:J.checked_math(b,D,C,S)for n,b in[("full3924",full),("original3718",original),("retained3720",projected)]}
 need([math[n]["functions"]for n in("full3924","original3718","retained3720")]==[3924,3718,3720],"all complete function populations")
 need(all(v["highest_ssa_slot"]<=2047 for v in math.values()),"complete unchanged SSA2047")
 need(read(partition/"runtime.hepta")==projected,"actual compiler aggregate unchanged")
 manifest_raw=read(partition/"manifest.json");need(pin(manifest_raw)["sha256"]==args.manifest_sha256,"entire frozen candidate manifest")
 manifest=json.loads(manifest_raw);need(len(manifest["units"])==policy["budgets"]["units"]==31,"original31 boundary")
 _,_,checked=D.check_sources(manifest,partition,lambda p,expected=None:read(p))
 units=[];external=0
 for r in manifest["units"]:
  b=read(partition/r["path"]);need(pin(b)["sha256"]==r["sha256"],"whole compiler unit");parsed=D.parse_source(b,unit=True)
  for n,body in parsed["definitions"].items():C.check_function(n,body)
  slots=S.inspect_source(b,D,unit=True);highest=max(v["highest_ssa_slot"]for v in slots)
  need(highest<=2047 and parsed["instructions"]<=7000,"original SSA and conservative instruction budgets")
  calls=re.findall(rb' = call\([^)]*\) \{"function":"(\w+)"\}',b);need(len(calls)==b.count(b" = call("),"every actual call")
  outside=sum(n.decode()in parsed["imports"]for n in calls);external+=outside
  units.append(dict(name=r["name"],source=pin(b),highest_ssa_slot=highest,functions=parsed["functions"],instructions=parsed["instructions"],external_calls=outside,signatures=len(parsed["signatures"])))
 need(external==args.external_calls and external<=policy["budgets"]["global_external_calls"]==32768,"entire external relocation budget")
 old_root=ROOT/"original-partition";old_manifest=json.loads(read(old_root/"manifest.json"))
 need(len(old_manifest["units"])==32,"preserved whole original32 partition")
 _,_,old_checked=D.check_sources(old_manifest,old_root,lambda p,expected=None:read(p))
 candidate_definitions={}
 for row in manifest["units"]:
  for n,b in D.parse_source(read(partition/row["path"]),unit=True)["definitions"].items():
   add_actual_definition(candidate_definitions,row["name"],n,b)
 old_definitions={};inverse={}
 for row in old_manifest["units"]:
  raw=read(old_root/row["path"]);need(pin(raw)["sha256"]==row["sha256"],"whole fixed original unit")
  definitions=D.parse_source(raw,unit=True)["definitions"];recovered=raw
  for n,b in definitions.items():
   key=definition_key(row["name"],n)
   need(key not in old_definitions and key in candidate_definitions and candidate_definitions[key]==b,"whole original function and ownership")
   need(recovered.count(b)==1,"one whole original body occurrence");recovered=recovered.replace(b,candidate_definitions[key],1);old_definitions[key]=b
  need(recovered==raw,"whole original unit reconstructed from candidate bodies")
  inverse[row["name"]]=dict(source=pin(raw),functions=list(definitions),whole_original_unit_inverse=True)
 need(candidate_definitions==old_definitions,"identical complete original32 and final31 function populations")
 need({n:b for(scope,n),b in candidate_definitions.items()if scope=="core"}==D.parse_source(projected)["definitions"],"entire current projected core body map")
 for namespace in("rng03","owners"):
  candidates=[r for r in manifest["units"]if r["name"]==namespace];originals=[r for r in old_manifest["units"]if r["name"]==namespace]
  need(len(candidates)==len(originals)==1,"one whole unchanged auxiliary module")
  need(read(partition/candidates[0]["path"])==read(old_root/originals[0]["path"]),"whole original auxiliary module source")
 parent=read(PARENT,dict(bytes=12613081,sha256="096c0d2d0247ab85fbf26cbad40cb2cacf0320acede7d15dc7ea8207b6d188c6"));before=C.functions(parent);after=C.functions(full)
 ix=json.loads(read(SOURCE/"source/source-index.json",{'bytes': 1385, 'sha256': 'eee8668c71263bb4e8d4b24eae0a29191e91ec1e2e5daaa09b78a06eabf96943'}));source_files={n:read(SOURCE/"source"/n,w)for n,w in ix["files"].items()}
 authored={n:s.encode()for n,s in json.loads(source_files["functions.json"]).items()};proof=json.loads(source_files["derivation.json"]);hooks=proof["hooks"]
 math_original=read(Path("/tmp/HeptaTorch-cumsum63321-private-source-H-v1/generated/functions.hepta"),dict(bytes=61645,sha256="8acffd7fbfb36d776fe89aa83f53fe5adb27f7da38c965baa16ac152665ccc33"))
 need(math_original==source_files["math-before.hepta"],"entire original18 private math source")
 mathraw=source_files["math-after.hepta"];mi=json.loads(source_files["math-inverse.json"]);mb=C.functions(math_original);ma=C.functions(mathraw);name=mi["function"]
 need(name=="cumprodad3845_lane"and list(mb)==list(ma)and len(mb)==len(ma)==18,"complete original18 math census")
 need(pin(math_original)==mi["complete_functions_before"]and pin(mathraw)==mi["complete_functions_after"]and pin(mb[name])==mi["before"]and pin(ma[name])==mi["after"],"all complete math pins")
 old_call=mi["edit"]["old"].encode();new_call=mi["edit"]["new"].encode()
 need(mb[name].count(old_call)==ma[name].count(new_call)==mi["edit"]["occurrences"]==1,"single mathematical operand order")
 need(mb[name].replace(old_call,new_call,1)==ma[name]and ma[name].replace(new_call,old_call,1)==mb[name],"whole mathematical body inverse")
 need(math_original.count(mb[name])==mathraw.count(ma[name])==1 and math_original.replace(mb[name],ma[name],1)==mathraw and mathraw.replace(ma[name],mb[name],1)==math_original,"entire private math module inverse")
 need([n for n in mb if mb[n]!=ma[n]]==[name],"all17 other math functions unchanged")
 need(len(authored)==78 and len(hooks)==17 and set(authored)&set(before)==set(hooks),"whole78 and exact17 public hooks")
 composed=parent
 for n in hooks:
  need(composed.count(before[n])==1,"unique whole hook");composed=composed.replace(before[n],authored[n],1)
 suffix=mathraw+b"".join(b for n,b in authored.items()if n not in before);composed+=suffix;need(composed==full,"whole original-to-successor forward")
 recovered=full[:-len(suffix)]
 for n in reversed(hooks):
  need(recovered.count(authored[n])==1,"unique inverse hook");recovered=recovered.replace(authored[n],before[n],1)
 need(recovered==parent,"entire3845 original inverse")
 for r in proof["forks"]:
  b=authored[r["name"]];need(pin(b)["sha256"]==r["derived_sha256"]and pin(before[r["basis"]])["sha256"]==r["original_sha256"],"whole derived body pins")
  for a,c in reversed(r["edits"]):b=b.replace(c.encode(),a.encode())
  need(b==before[r["basis"]],"whole original body inverse")
 need(set(n for n in before if before[n]!=after[n])==set(hooks),"all other3828 originals unchanged")
 canonical=D.parse_source(read(CANONICAL,dict(bytes=2664217,sha256="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c")))["definitions"];actual=C.functions(projected)
 need(len(canonical)==800 and set(canonical)<=set(actual),"all800 original selected names retained")
 changed=[n for n in canonical if actual[n]!=before[n]];need(set(changed)==set(canonical)&set(hooks)and len(changed)==8,"all selected800 changes explicit with full inverses")
 need(J.AUDIT==dict(process_attempts=0,Torch_import_attempts=0),"original pure-source process/Torch audit")
 for p,b in inputs.items():need(P.read(Path(p))==b,"whole source input unchanged")
 need(P.check_package("9c05f88e47e526cd4e554b66efcd5b4ca88d85ab800fae14b8fe6c2910086b2f")==lock,"complete original package unchanged")
 report=dict(status="PASS_COMPLETE_ORIGINAL_SOURCE_GATES_SCAN3924_V2",source=pin(full),projected=pin(projected),units=units,unit_count=31,external_calls=external,whole_source_checks=math,original_source_check=checked,original_partition_check=old_checked,whole_original32_unit_inverse=inverse,module_namespaced_function_counts={scope:sum(key[0]==scope for key in candidate_definitions)for scope in("core","rng03","owners")},candidate_manifest=pin(manifest_raw),original_limits=D.LIMITS,source_lock=lock,complete3845_parent_inverse=True,complete_private_math_inverse=True,changed_private_math_functions=["cumprodad3845_lane"],complete_body_inverses=len(proof["forks"]),unchanged_parent_functions=3828,selected800_changed_functions=changed,selected800_unchanged=792,original800_selection_preserved=True,original32_partition_preserved=True,inputs={p:pin(b)for p,b in inputs.items()},compiler_executed=False,native_executed=False,numerical_qualification=False)
 with output.open("x")as f:f.write(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+"\n")
 print(json.dumps({k:report[k]for k in("status","source","unit_count","external_calls","complete_body_inverses","selected800_changed_functions")},sort_keys=True),flush=True)
if __name__=="__main__":main()
