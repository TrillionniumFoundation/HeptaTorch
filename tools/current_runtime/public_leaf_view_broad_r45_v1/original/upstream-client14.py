import ast,copy,hashlib,json,sys,types,traceback
from pathlib import Path
q=json.load(sys.stdin)
def digest(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
C=Path(q["common"]["path"]);raw=C.read_bytes();assert digest(raw)=={k:q["common"][k]for k in("bytes","sha256")}
c=types.ModuleType("original2130_exact14_io");c.__file__=str(C);exec(compile(raw,str(C),"exec"),c.__dict__)
O=Path(q["output"]);c.need(not O.exists()and O.parent.is_dir(),"fresh exact14 component")
oldpkg=Path(q["basis_package"]);outer=c.parse(c.read(oldpkg/"INPUTS.json",q["basis_index"])[0]);ip=outer["original2130"];oldraw,_=c.read(oldpkg/"original2130/ORIGINAL2130_INPUTS.json",ip);old=c.parse(oldraw);idx=copy.deepcopy(old)
c.need(len(idx["modules"])==14 and idx["modules"]==q["modules"],"exact final14 identity already bound")
for name,pin in idx["modules"].items():c.read(Path(q["client"])/name,pin)
c.need({p.name for p in Path(q["client"]).iterdir()if p.is_file()}==set(idx["modules"]),"complete actual14 membership")
old_program,_=c.read(Path(q["old_driver_before"]["path"]),q["old_driver_before"]);original=old_program.decode();previous=original
for edit in idx["census_edits"]:
 if edit["file"]=="native-driver.py":c.need(previous.count(edit["old"])==1,"old unique census edit");previous=previous.replace(edit["old"],edit["new"],1)
c.need(digest(previous.encode())==idx["adapted_source"]["native-driver.py"],"existing whole driver pin")
a='set(modules)==f.MODULES,"fixed new products and complete13"'
b='set(modules)==f.MODULES|{"_functional_partition.py"},"fixed new products and complete14"'
c.need(previous.count(a)==1,"single exact original membership guard");current=previous.replace(a,b,1);c.need(current.count(b)==1 and current.replace(b,a,1)==previous,"complete driver single-edit inverse");ast.parse(current)
idx["census_edits"].append({"file":"native-driver.py","old":a,"new":b});idx["adapted_source"]["native-driver.py"]=digest(current.encode())
inv=copy.deepcopy(idx);inv["census_edits"].pop();inv["adapted_source"]["native-driver.py"]=old["adapted_source"]["native-driver.py"];c.need(c.encoded(inv)==oldraw,"whole original index inverse")
inverse=current
for edit in reversed(idx["census_edits"]):
 if edit["file"]=="native-driver.py":c.need(inverse.count(edit["new"])==1,"unique whole original driver inverse");inverse=inverse.replace(edit["new"],edit["old"],1)
c.need(inverse==original,"all census and member bindings reverse to full original driver")
assets={}
for name,pin in q["audited_source_inputs"].items():assets[name]=c.read(Path(pin["path"]),pin)[1]
O.mkdir(mode=0o700);P=O/"package";P.mkdir()
for name,pin in idx["files"].items():c.put(P/c.relative(name),c.read(oldpkg/"original2130"/c.relative(name),pin)[0])
newip=c.put(P/"ORIGINAL2130_INPUTS.json",c.encoded(idx))
c.put(O/"controller.py",q["source"].encode());c.put(O/"request.json",c.encoded(q))
c.put(O/"before.original-driver.py",old_program);c.put(O/"before.bound-driver.py",previous.encode());c.put(O/"after.bound-driver.py",current.encode());c.put(O/"before.ORIGINAL2130_INPUTS.json",oldraw)
derivation={"status":"PASS_COMPLETE_DRIVER_AND_INDEX_INVERSES","old_original_driver":digest(old_program),"previous_bound_driver":digest(previous.encode()),"current_bound_driver":digest(current.encode()),"single_member_guard_edit":{"before":a,"after":b},"all_previous_census_edits_retained":True,"whole_original_inverse":True,"whole_index_inverse":True,"all_original_assets_runners_observers_protocol_programs_unchanged":True,"audited_source_inputs":assets,"before_case_failure":q["prior_failure"],"native_client":q["client"],"modules":idx["modules"],"products":idx["products"]}
c.put(O/"DERIVATION.json",c.encoded(derivation));c.unchanged()
report={"status":"RUNNING","source_index":newip,"modules":idx["modules"],"products":idx["products"],"original_numerical_expectations_unchanged":True,"prior_failure_preserved":True}
try:
 phase=c.phase(O,"actual-original2130-and14",[sys.executable,"-I","-S","-B",P/"original2130.py","--evidence",q["evidence"],"--cold-report",q["cold"]["path"],"--cold-report-sha256",q["cold"]["sha256"],"--client",q["client"],"--output",O/"actual","--inputs-sha256",newip["sha256"],"--timeout","600"],1800)
 nr,np=c.read(O/"actual/report.json");r=c.parse(nr)
 c.need(r["status"]=="PASS_PUBLIC_ORIGINAL2130_AND14_ON_JOINT_V7"and r["original_numerical_cases"]==2130 and r["declared_protocol_cases"]==14 and r["native_sessions"]==2134 and r["numerical_fields"]==358756,"all original2130 and14 unchanged full comparisons")
 c.need(r["modules"]==idx["modules"],"same complete14 client")
 for key in("image","runtime","manifest"):c.need({k:r["products"][key][k]for k in("bytes","sha256")}==idx["products"][key],"same cumulative actual image")
 c.unchanged();report.update(status="PASS_ORIGINAL2130_AND14_EXACT_CLIENT14",phase=phase,native_report=np,cases=2130,protocol=14,sessions=2134,fields=358756,frames=r["native_frames"],commands=r["native_commands"],all_accepted_bytes_and_nine_fields_unchanged=True)
except BaseException as e:report.update(status="FAIL",error=str(e),traceback=traceback.format_exc())
rp=c.put(O/"REPORT.json",c.encoded(report));print(json.dumps({"status":report["status"],"report":rp}),flush=True)
raise SystemExit(0 if report["status"].startswith("PASS")else 2)
