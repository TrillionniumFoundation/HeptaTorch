#!/usr/bin/env python3
import hashlib
from pathlib import Path
_COMMON=Path(__file__).with_name("COMMON.py")
_RAW=_COMMON.read_bytes()
assert len(_RAW)==13318 and hashlib.sha256(_RAW).hexdigest()=="60ea03a476d0d1625006a4470ba1618adaacc91c7dcac2ac75581ec04bf7a827"
exec(compile(_RAW,str(_COMMON),"exec",dont_inherit=True,optimize=0),globals())
_CAPSULE=Path(__file__).with_name("CAPSULES.py")
_CAPSULE_RAW=_CAPSULE.read_bytes()
assert len(_CAPSULE_RAW)==6089 and hashlib.sha256(_CAPSULE_RAW).hexdigest()=="4c8c21ce17eecb8d90db5a910923559a9778688320e2a6437a33b4c564112fb7"
exec(compile(_CAPSULE_RAW,str(_CAPSULE),"exec",dont_inherit=True,optimize=0),globals())
import base64,binascii,copy,io,struct,zipfile,zlib
NEW_CONTROLS=["COMMON.py","CAPSULES.py","RESTORE_INPUTS.py","BIND_RECOVERED.py","CHECK_SOURCE.py","PREPARE_STAGE.py","RUN_STAGE.py","LAUNCH_STAGE.py","CHECK_FINAL.py","CHECK_PREFLIGHT.py","EMIT_RESULT_LOG.py","HEADER_JOIN.py"]
def rejected(label,fn,rows):
 try:fn()
 except (ValueError,AssertionError,KeyError,TypeError,zlib.error,UnicodeError)as e:rows.append({"case":label,"rejected":True,"type":type(e).__name__});return
 raise ValueError("negative control accepted: "+label)
def helper_controls(a):
 rows=[];path=a.repo/PREFIX/"LAUNCH_STAGE.py";lm=module(read(path)[0],path,"_disp8_preflight_launcher")
 la=types.SimpleNamespace(**vars(a),stage="native",run_id="123456789",attempt="1")
 live={"returncode":0,"stderr":"","properties":{"Id":lm.unit_name(la)+".service","LoadState":"loaded","ActiveState":"active","SubState":"running","Description":lm.description(la),"InvocationID":"a"*32,"MainPID":"123","ControlGroup":"/system.slice/"+lm.unit_name(la)+".service","Type":"exec","User":str(os.getuid()),"Group":str(os.getgid()),"WorkingDirectory":str(a.repo),"MemoryAccounting":"yes","MemoryMax":"4294967296","RuntimeMaxUSec":"10min","TimeoutStopUSec":"5s","KillMode":"control-group","LimitCPU":"infinity","LimitCPUSoft":"infinity","Nice":"0","Result":"success"}}
 lm.validate_live(la,live);rows.append({"case":"synthetic exact service roles","accepted":True,"actual_service_observation":False})
 for key,value in (("Id","another.service"),("LoadState","not-found"),("ActiveState","inactive"),("Description","different"),("InvocationID","bad"),("MainPID","0"),("ControlGroup","/system.slice/another.service"),("Type","simple"),("User","99999"),("Group","99999"),("WorkingDirectory","/tmp"),("MemoryAccounting","no"),("MemoryMax","8589934592"),("RuntimeMaxUSec","601s"),("TimeoutStopUSec","6s"),("KillMode","process"),("LimitCPU","600"),("LimitCPUSoft","600"),("Nice","19")):
  q=copy.deepcopy(live);q["properties"][key]=value;rejected("wrong actual service "+key,lambda q=q:lm.validate_live(la,q),rows)
 q=copy.deepcopy(live);del q["properties"]["MemoryMax"];rejected("missing live property",lambda:lm.validate_live(la,q),rows)
 dead={"returncode":4,"stderr":"","properties":{"Id":lm.unit_name(la)+".service","LoadState":"not-found"}};need(lm.validate_dead(la,dead,live)=="observed-not-found-after-wait","explicit absent unit accepted")
 q=copy.deepcopy(dead);q["properties"]["MainPID"]="123";rejected("absent label cannot hide live PID",lambda:lm.validate_dead(la,q,live),rows)
 p=a.repo/PREFIX/"CHECK_FINAL.py";fm=module(read(p)[0],p,"_disp8_preflight_final")
 original=b'{"scope":"synthetic complete codec control"}\n';want=pin(original)
 for wbits in(15,31):
  c=zlib.compressobj(level=6,wbits=wbits);z=c.compress(original)+c.flush()
  decoded,body,_=fm.decode_complete(z,want,wbits,1,True);need(body==original and decoded["single_stream_EOF"],"whole strict codec positive")
  rows.append({"case":"complete synthetic compressed stream "+str(wbits),"accepted":True})
  for label,bad,expected in(("truncated",z[:-1],want),("trailing",z+b"x",want),("wrong checksum",z[:-1]+bytes([z[-1]^1]),want),("decoded bound",z,{**want,"bytes":len(original)-1}),("decoded SHA",z,{**want,"sha256":"0"*64})):
   rejected(label+" "+str(wbits),lambda bad=bad,expected=expected,wbits=wbits:fm.decode_complete(bad,expected,wbits,1,False),rows)
 rejected("duplicate JSON keys",lambda:parse(b'{"a":1,"a":2}'),rows)
 rejected("unsafe relative path",lambda:relative(a.root,"../escape"),rows)
 return rows

def controller_controls(a):
 rows=[];old='VALUE = "old"\ndef main():\n need(value == 7, "complete predicate")\n source_gate_execution=57918\n';new=old.replace("source_gate_execution=57918",'source_gate_execution="new-actual-identity"')
 edits=[{"before":"source_gate_execution=57918","after":'source_gate_execution="new-actual-identity"',"count":1}]
 allow={"main":[[57918,"new-actual-identity"]]}
 result=verify_control("CREATE_RECOVERED_BINDING.py",old,new,edits,allow)
 need(result["entire_inverse_equal"]and result["only_named_identity_constants_in_functions_changed"],"one allowed whole binding identity change")
 rows.append({"case":"one exact approved input-identity literal","accepted":True,"actual_service_observation":False})
 def changed(before,after,name="CREATE_RECOVERED_BINDING.py",changes=allow):
  trial=new.replace(before,after);ee=edits+[{"before":before,"after":after,"count":1}]
  return verify_control(name,old,trial,ee,changes)
 rejected("changed predicate operator",lambda:changed("value == 7","value != 7"),rows)
 rejected("undeclared predicate constant",lambda:changed("value == 7","value == 8"),rows)
 rejected("changed call target",lambda:changed("need(value","other(value"),rows)
 rejected("extra complete function",lambda:verify_control("CREATE_RECOVERED_BINDING.py",old,new+"\ndef bypass():pass\n",edits+[{"before":"","after":"\ndef bypass():pass\n","count":1}],allow),rows)
 rejected("wrong function identity declaration",lambda:verify_control("CREATE_RECOVERED_BINDING.py",old,new,edits,{"main":[[57918,"different"]]}),rows)
 rejected("unapproved control identity editing",lambda:verify_control("RUN_NATIVE65.py",old,new,edits,allow),rows)
 rejected("missing declared identity change",lambda:verify_control("CREATE_RECOVERED_BINDING.py",old,new,edits,{}),rows)
 rejected("corrupt complete inverse",lambda:verify_control("CREATE_RECOVERED_BINDING.py",old,new,edits[:-1],allow),rows)
 # Derive the actual frozen binder in memory and check all its functions.
 old=role(a,"recovery_binder")[1].decode();ee=[];identity=str(RECOVERY/"controls/source-process-v1")
 newer=replace_exact(old,"source_gate_execution=57918","source_gate_execution="+repr(identity),ee)
 rr=verify_control("CREATE_RECOVERED_BINDING.py",old,newer,ee,{"main":[[57918,identity]]})
 rows.append({"case":"actual full348 binder complete forward/inverse","accepted":True,"before":rr["before"]["content"],"after":rr["after"]["content"]})
 # Change all seven fixed paired identity scalars, retaining every original predicate.
 old=role(a,"paired_reader")[1].decode();ee=[];newer=old
 pairs=[(297974,297975),("e3d560cbef9689d4e9931658a3e2527b37af445a2e93fefef43607f63c34a68c","1"*64),(167696,167697),("7ef57069642af0c58297ccb24ddcf611e46d77bf6a5672ccb19ed475dd6f1468","2"*64),(877,878),("6f3925d55917bd61c9f1bcf10602ac3f9d82ab99b093206ceb5078614642da84","3"*64),(4177576,4177577)]
 for index in(0,2,4):
  before='('+str(pairs[index][0])+',"'+pairs[index+1][0]+'")';after=repr((pairs[index][1],pairs[index+1][1]))
  newer=replace_exact(newer,before,after,ee)
 newer=replace_exact(newer,'comp["decoded"]["bytes"]==4177576','comp["decoded"]["bytes"]==4177577',ee)
 rr=verify_control("READ_COMPLETE_REL8_RELATION.py",old,newer,ee,{"bind_recovered_and_current_machine":[list(p)for p in pairs]})
 rows.append({"case":"actual complete paired controller identity-only scalar projection","accepted":True,"before":rr["before"]["content"],"after":rr["after"]["content"],"synthetic_identity_values_only":True})
 return rows
def complete_source_capsule_check(a,archive):
 i,_=existing(a.repo,False);manifest=parse(role(a,"release_manifest")[1])
 with zipfile.ZipFile(io.BytesIO(archive))as z:
  source_rows={r["path"][len("package/"):]:r for r in manifest["files"]if r["path"].startswith("package/")}
  need(len(source_rows)==113,"release contains entire original113")
  oldraw=z.read("package/PROFILE.json");same(short(pin(oldraw)),i["old_profile"],"whole exact original D7 profile")
  old=parse(oldraw);newraw=role(a,"new_profile")[1];new=parse(newraw);project=copy.deepcopy(new)
  project["toolchain"]["compiler"]=old["toolchain"]["compiler"];project["builder"]=old["builder"]
  same(project,old,"whole profile except the two explicit compiler identities")
  oldbuilder=z.read("package/"+old["builder"]["path"]);newbuilder=role(a,"new_builder")[1]
  before=b'COMPILER = "'+old["toolchain"]["compiler"]["sha256"].encode()+b'"\n';after=b'COMPILER = "'+COMPILER["sha256"].encode()+b'"\n'
  need(oldbuilder.count(before)==newbuilder.count(after)==1 and oldbuilder.replace(before,after)==newbuilder and newbuilder.replace(after,before)==oldbuilder,"whole active builder exact compiler identity inverse")
  allrows=dict(new["files"])
  for key in("builder","stack_inspector"):allrows[new[key]["path"]]=short(new[key])
  need(set(allrows)==set(source_rows)-{"PROFILE.json"}and len(allrows)==112,"exact old/new113 member population")
  for name,want in allrows.items():
   raw=newbuilder if name==new["builder"]["path"]else z.read("package/"+name)
   same(short(pin(raw)),short(want),"complete new113 physical input pin "+name)
  eraw=role(a,"new_entry")[1];tree=ast.parse(eraw);expected=[n for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="EXPECTED_PROFILE"for t in n.targets)]
  need(len(expected)==1 and ast.literal_eval(expected[0].value)==PROFILE,"entire new ENTRY binds complete PROFILE")
 return {"old_profile":pin(oldraw),"new_profile":pin(newraw),"new_builder":pin(newbuilder),"all113_complete":True,"all14_unchanged":True,"source_gate_executed":False}
def bootstrap_pin_check(a):
 i,_=existing(a.repo,False);raw=role(a,"bootstrap_runner")[1];tree=ast.parse(raw)
 nodes=[n for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="PINS"for t in n.targets)]
 need(len(nodes)==1,"complete original bootstrap PINS");fixed=ast.literal_eval(nodes[0].value)
 expected={str(relative(CANONICAL_BASE/"source/rel8-short-jump-v2",n)):role(a,r)[1]for r,n in i["bootstrap_canonical_roles"].items()}
 need({k for k in fixed if Path(k).is_absolute()}==set(expected)and len(expected)==12,"entire12 absolute compiler inputs")
 for name,body in expected.items():same(list(fixed[name]),[len(body),pin(body)["sha256"]],"actual complete compiler role")
 need(len(fixed)==20,"entire original8 plus new12 compiler roles")
 return {"all12_absolute_source_inputs":True,"all8_original_bootstrap_inputs":True,"original_controller":pin(raw),"native_started":False}
def original_native_closure(a,archive):
 with zipfile.ZipFile(io.BytesIO(archive))as z:
  native=parse(z.read("originals/REPORT.json"));build=parse(z.read("originals/cold/build.json"))
  release=parse(role(a,"release_manifest")[1]);release_rows={r["path"]:r for r in release["files"]}
  inputs=native["whole_inputs_before"];need(type(inputs)is dict and len(inputs)==116 and all(k==v["path"]for k,v in inputs.items()),"original complete116 physical input roles")
  profiles=[k for k in inputs if k.endswith("/PROFILE.json")];need(len(profiles)==1,"one complete old profile role");oldroot=str(Path(profiles[0]).parent)+"/"
  rows=[]
  for name,want in inputs.items():
   if name.startswith(oldroot):
    mapped="package/"+name[len(oldroot):];need(mapped in release_rows,"entire original package role supplied by fixed release")
    actual=release_rows[mapped];source_role="release:"+mapped
   elif name==str(HISTORICAL_BASE/"native-controls-v1/RUN_NATIVE65.v1.py"):
    actual=pin(role(a,"old_native_controller")[1]);source_role="old_native_controller"
   else:
    need(name in{str(CANONICAL_BASE/"owner/optimizer-scheduler-v1/compact-native-v3/toolchain"/x)for x in("stack-module-compiler","stack-linker-session")},"only original exact tool roles outside113/controller")
    member="cold/toolchain/"+Path(name).name;actual=pin(z.read("originals/"+member));source_role="native:"+member
   same({k:actual[k]for k in("bytes","sha256","git_blob_sha")},{k:want[k]for k in("bytes","sha256","git_blob_sha")},"whole original116 input supplied by explicit complete fixed body")
   rows.append({"original_path":name,"source_role":source_role,"content":{k:actual[k]for k in("bytes","sha256","git_blob_sha")}})
  need(len(build["inputs"])==70 and all(k in inputs for k in build["inputs"]),"all70 original builder inputs belong to complete116 closure")
  for k,want in build["inputs"].items():same(short(want),short(inputs[k]),"complete original70 input join")
 return {"all116_roles_supplied":True,"all70_builder_inputs_joined":True,"original_controller_executed":False,"rows":rows}

def main():
 a=args();bounded(60,90,536870912);begin=time.monotonic();cpu=time.process_time();m,mh=checkout(a);out=a.root/"preflight";out.mkdir(parents=True,exist_ok=False)
 syntax=[]
 for name in NEW_CONTROLS:
  b=read(a.repo/PREFIX/name)[0];ast.parse(b);compile(b,str(a.repo/PREFIX/name),"exec",dont_inherit=True,optimize=0);syntax.append({"name":name,**pin(b)})
 for name in("bootstrap_runner","native_runner","machine_adapter","machine_controller","original_supervisor","header_checker","bounded_source_runner","paired_reader","native_restore","bootstrap_reader","recovery_binder","machine_supervisor","old_native_controller"):
  p,b,_=role(a,name);ast.parse(b);compile(b,str(p),"exec",dont_inherit=True,optimize=0)
 fixed_audits=[];sourcecheck=None;nativeclosure=None
 for key in KEYS:
  raw,manifest,audit=capsule(a,key);fixed_audits.append(audit)
  if key=="release":sourcecheck=complete_source_capsule_check(a,raw)
  if key=="native":nativeclosure=original_native_closure(a,raw)
  del raw
 tests=helper_controls(a)+controller_controls(a);bootstrapcheck=bootstrap_pin_check(a);recheck()
 report={"schema":"heptatorch.rel8-exact-D7.formal-ci.complete-preflight.v1","status":"PASS_COMPLETE_FIXED_INPUT_CAPSULES_AND_CONTROL_PREFLIGHT","head":a.head,"manifest":mh,"checkout_files":len(m["files"]),"all224_fixed_inputs":True,"complete_original116_input_closure":nativeclosure,"all_new_controller_syntax":syntax,"all_original_capsules_complete":fixed_audits,"complete113_projection":sourcecheck,"complete_bootstrap_inputs":bootstrapcheck,"synthetic_helper_controls":tests,"old_native_or_model_replayed":False,"new_native_started":False,"actual_systemd_service_observed":False,"actual_full_source_gate_run":False,"CPU_seconds":time.process_time()-cpu,"elapsed_seconds":time.monotonic()-begin}
 need(report["CPU_seconds"]<=60 and report["elapsed_seconds"]<=90,"whole original preflight60CPU90wall512MiB")
 rr=put(out/"REPORT.json",report);signal.alarm(0);print(json.dumps({"status":report["status"],"report":short(rr)},sort_keys=True))
if __name__=="__main__":main()
