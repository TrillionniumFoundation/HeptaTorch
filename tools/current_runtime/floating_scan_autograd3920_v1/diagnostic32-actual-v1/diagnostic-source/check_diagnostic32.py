"""Apply every original whole-source, ABI, SSA and partition check to the complete scan successor."""
from pathlib import Path
import hashlib,importlib.util,json,re,stat,sys
ROOT=Path("/tmp/HeptaTorch-scan3920-native-H-v1")
SOURCE=Path("/tmp/HeptaTorch-scanad3920-common-graph-H-v1")
PARENT=Path("/tmp/HeptaTorch-storage-growth3845-paired-native-H-v1/actual/source/aggregate.hepta")
CANONICAL=Path("/tmp/HeptaTorch-joint3838-public-entry-H-v2/actual/previous3837/parent/canonical800.hepta")
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def mod(p,n):
 sp=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"checked isolated source gate")
 package=ROOT/"projection-package";P=mod(package/"project.py","scan3920_original_projection");lock=P.check_package("851f2a67693c196af283caa72d8afdd0d96ad17e2c937d75c9dd7ae6b806e9b6")
 D=mod(package/"basis-build-portable.py","scan3920_original_builder");C=mod(package/"basis-source-checker.py","scan3920_original_grammar");S=mod(package/"basis-ssa-slot-checker.py","scan3920_original_ssa");J=mod(package/"basis-joint-compose.py","scan3920_original_pure_joint")
 inputs={}
 def read(p,want=None):
  p=Path(p);raw=P.read(p)
  if want is not None:need(pin(raw)==want,"whole fixed input "+str(p))
  need(str(p)not in inputs or inputs[str(p)]==raw,"complete stable reread");inputs[str(p)]=raw;return raw
 full=read(SOURCE/"generated/aggregate.hepta",dict(bytes=12840896,sha256="ad05696fb4ec1e0f7908d2d8a9eb7c8f62d7a8c353a3b96df90000f8cc2c2588"))
 original=read(ROOT/"reachable/original-project/aggregate.hepta",dict(bytes=11692533,sha256="a58c579f19b48bb9df4e4492c54ce3f018e174e8bf873c9bf27588de52a76984"))
 projected=read(ROOT/"reachable/aggregate.hepta",dict(bytes=11699917,sha256="73f9fc8fab5c74dad2ba6f11bfe2fb26a2cb56d43a367d9d8195b765b5f86045"))
 policy=json.loads(read(package/"policy.json"));pr=json.loads(read(ROOT/"reachable/report.json"))
 need(pr["status"]=="PASS_ORIGINAL_PROJECT_AND_EXPLICIT800_CLOSURE_SOURCE_ONLY"and len(pr["original_negative_controls"])==5 and len(pr["adapter_negative_controls"])==6,"whole original project controls")
 rr=json.loads(read(ROOT/"repaired31/report.json"));ref=json.loads(read(ROOT/"refined32/report.json"))
 need(rr["units"]==32 and rr["status"]=="SOURCE_VALID_TARGET_31_NOT_MET" and rr["functions"]==3716 and rr["all_current_aggregate_and_function_bytes_unchanged"]and all(v["whole_original_unit_inverse"]for v in rr["whole_input_unit_inverse"].values()),"complete repacked source and inverses")
 need(ref["whole_original_capacity_report_reproduced"]and ref["whole_original_unit_sources_reproduced"]and ref["all_function_bytes_unchanged"]and ref["aggregate_bytes_unchanged"],"original capacity and whole refinement")
 math={n:J.checked_math(b,D,C,S)for n,b in[("full3920",full),("original3714",original),("retained3716",projected)]}
 need([math[n]["functions"]for n in("full3920","original3714","retained3716")]==[3920,3714,3716],"all complete function populations")
 need(all(v["highest_ssa_slot"]<=2047 for v in math.values()),"complete unchanged SSA2047")
 partition=ROOT/"repaired31";need(read(partition/"runtime.hepta")==projected,"actual compiler aggregate unchanged")
 manifest=json.loads(read(partition/"manifest.json"));need(len(manifest["units"])==32 and policy["budgets"]["units"]==31,"diagnostic32 with public31 boundary still open")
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
 need(external==rr["external_calls"]and external<=policy["budgets"]["global_external_calls"]==32768,"entire external relocation budget")
 parent=read(PARENT,dict(bytes=12613081,sha256="096c0d2d0247ab85fbf26cbad40cb2cacf0320acede7d15dc7ea8207b6d188c6"));before=C.functions(parent);after=C.functions(full)
 ix=json.loads(read(SOURCE/"source/source-index.json"));source_files={n:read(SOURCE/"source"/n,w)for n,w in ix["files"].items()}
 authored={n:s.encode()for n,s in json.loads(source_files["functions.json"]).items()};proof=json.loads(source_files["derivation.json"]);hooks=proof["hooks"]
 mathraw=read(Path("/tmp/HeptaTorch-cumsum63321-private-source-H-v1/generated/functions.hepta"),dict(bytes=61645,sha256="8acffd7fbfb36d776fe89aa83f53fe5adb27f7da38c965baa16ac152665ccc33"))
 need(len(authored)==72 and len(hooks)==15 and set(authored)&set(before)==set(hooks),"whole72 and exact15 public hooks")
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
 need(set(n for n in before if before[n]!=after[n])==set(hooks),"all other3830 originals unchanged")
 canonical=D.parse_source(read(CANONICAL,dict(bytes=2664217,sha256="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c")))["definitions"];actual=C.functions(projected)
 need(len(canonical)==800 and set(canonical)<=set(actual),"all800 original selected names retained")
 changed=[n for n in canonical if actual[n]!=before[n]];need(set(changed)==set(canonical)&set(hooks)and len(changed)==8,"all selected800 changes explicit with full inverses")
 need(J.AUDIT==dict(process_attempts=0,Torch_import_attempts=0),"original pure-source process/Torch audit")
 for p,b in inputs.items():need(P.read(Path(p))==b,"whole source input unchanged")
 need(P.check_package("851f2a67693c196af283caa72d8afdd0d96ad17e2c937d75c9dd7ae6b806e9b6")==lock,"complete original package unchanged")
 report=dict(status="PASS_DIAGNOSTIC32_SOURCE_WITH_PUBLIC31_GATE_OPEN",public31_gate_passed=False,source=pin(full),projected=pin(projected),units=units,unit_count=32,external_calls=external,whole_source_checks=math,original_source_check=checked,original_limits=D.LIMITS,source_lock=lock,complete3845_parent_inverse=True,complete_body_inverses=len(proof["forks"]),unchanged_parent_functions=3830,selected800_changed_functions=changed,selected800_unchanged=792,original800_selection_preserved=True,original32_partition_preserved=True,inputs={p:pin(b)for p,b in inputs.items()},compiler_executed=False,native_executed=False,numerical_qualification=False)
 with(ROOT/"diagnostic32-complete-source.json").open("x")as f:f.write(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+"\n")
 print(json.dumps({k:report[k]for k in("status","source","unit_count","external_calls","complete_body_inverses","selected800_changed_functions")},sort_keys=True),flush=True)
if __name__=="__main__":main()
