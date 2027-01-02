#!/usr/bin/env python3
import hashlib
from pathlib import Path
_COMMON=Path(__file__).with_name("COMMON.py")
_RAW=_COMMON.read_bytes()
assert len(_RAW)==11419 and hashlib.sha256(_RAW).hexdigest()=="3f467f1926ae802b4dd9ee14a884a1c5a27eeb017a39b3f72638652082cee76f"
exec(compile(_RAW,str(_COMMON),"exec",dont_inherit=True,optimize=0),globals())
import base64,binascii,copy,io,struct,zipfile,zlib
NEW_CONTROLS=("COMMON.py","RESTORE_INPUTS.py","CHECK_SOURCE.py","PREPARE_STAGE.py","RUN_STAGE.py","LAUNCH_STAGE.py","CHECK_FINAL.py","CHECK_PREFLIGHT.py","EMIT_RESULT_LOG.py","HEADER_JOIN.py")
def rejected(label,fn,rows):
 try:fn()
 except (ValueError,AssertionError,KeyError,TypeError,zlib.error,UnicodeError)as e:rows.append({"case":label,"rejected":True,"type":type(e).__name__});return
 raise ValueError("negative control accepted: "+label)
def audit_capsule(a,key):
 i,by=existing(a.repo,False);t=parse(role(a,key+"_transport")[1]);mraw=role(a,key+"_manifest")[1];m=parse(mraw)
 parts=t["parts"];expected_count=123 if key=="e157"else 43;need(len(parts)==expected_count,"all fixed capsule parts")
 joined=bytearray();position=0;observed=[]
 for index,row in enumerate(parts):
  p,b,r=role(a,key+"_part:"+str(index));j=parse(b)
  if key=="e157":
   need(row["index"]==j["index"]==index and row["offset"]==j["offset"]==position,"e157 original part sequence")
   same(short(pin(b)),row["encoded"],"entire encoded e157 part");need(pin(b)["git_blob_sha"]==row["encoded_git_blob_sha"],"entire encoded e157 Git")
   want=row["decoded"];same(j["decoded"],want,"same raw e157 chunk identity")
  else:
   need(row["ordinal"]==j["ordinal"]==index and row["offset"]==j["offset"]==position,"old bootstrap original part sequence")
   same(short(pin(b)),short(row),"entire encoded bootstrap part");same(j["archive"],t["archive"],"same whole bootstrap archive")
   want=row["raw"];same(j["raw"],want,"same raw bootstrap chunk identity")
  body=base64.b64decode(j["base64"],validate=True);need(base64.b64encode(body).decode()==j["base64"],"canonical entire part base64")
  same(pin(body),want,"whole original compressed part");joined.extend(body);position+=len(body);observed.append(pin(b))
 same(pin(joined),t["archive"],"entire compressed original archive");same(short(pin(joined)),i["capsules"][key]["archive"],"frozen complete input archive")
 expected={r["name"]:r for r in m["files"]}if key=="e157"else m["files"]
 need(len(expected)==(383 if key=="e157"else 180),"all original fixed capsule members")
 metadata={"MANIFEST.json":pin(mraw)}
 if key=="e157":metadata["COMPLETE_INPUT_BINDINGS.json"]=pin(role(a,"e157_bindings")[1])
 allrows={**expected,**metadata};need(len(allrows)==i["capsules"][key]["members"],"entire original ZIP population")
 raw=bytes(joined);del joined;results=[];selected={};last=0;total=0
 with zipfile.ZipFile(io.BytesIO(raw))as z:
  infos=z.infolist();need(len(infos)==len(allrows)and len({x.filename for x in infos})==len(infos)and set(x.filename for x in infos)==set(allrows),"all and only complete ZIP members")
  for zi in infos:
   name=zi.filename;relative(Path("/"),name);need(not zi.is_dir()and zi.compress_type in(0,8)and not zi.flag_bits&(1|8),"ordinary original ZIP member")
   need(zi.header_offset==last,"whole contiguous local ZIP records")
   h=struct.unpack_from("<I5H3I2H",raw,last);need(h[0]==0x04034b50 and h[2]==zi.flag_bits and h[3]==zi.compress_type and h[6]==zi.CRC and h[7]==zi.compress_size and h[8]==zi.file_size,"entire local ZIP header")
   start=last+30;nb=raw[start:start+h[9]];need(nb.decode("utf-8"if zi.flag_bits&2048 else"cp437")==name,"whole ZIP member name")
   data_start=start+h[9]+h[10];packed=raw[data_start:data_start+zi.compress_size];need(len(packed)==zi.compress_size,"whole raw deflate body")
   if zi.compress_type==8:
    dz=zlib.decompressobj(-15);body=dz.decompress(packed,zi.file_size+1);body+=dz.flush();need(dz.eof and not dz.unused_data and not dz.unconsumed_tail,"raw deflate exact EOF")
   else:body=packed
   need(len(body)==zi.file_size and binascii.crc32(body)&0xffffffff==zi.CRC,"whole decoded ZIP CRC/size")
   want=allrows[name];same(pin(body),{k:want[k]for k in("bytes","sha256","git_blob_sha")},"whole original ZIP SHA and Git")
   mode=stat.S_IMODE(zi.external_attr>>16)
   if name in expected:
    expected_mode=want["mode"]if key=="e157"else 0o400;need(mode==expected_mode,"exact original archive storage mode; original source mode remains separately frozen")
   results.append({"name":name,**pin(body),"mode":mode});total+=len(body);last=data_start+zi.compress_size
   if name=="MANIFEST.json":need(body==mraw,"entire original manifest bytes")
   if key=="e157"and name in expected and want["original_path"]in(str(OLD_PACKAGE/"PROFILE.json"),str(OLD_PACKAGE/"tools/current_runtime/build.py")):selected[want["original_path"]]=body
  need(last==z.start_dir and total==i["capsules"][key]["decoded_bytes"]and not z.comment and raw[-22:-18]==b"PK\x05\x06","complete original ZIP local/central/EOF census")
 if key=="e157":
  paths={r["original_path"]:r for r in m["files"]};need(len(paths)==383,"unique complete original absolute roles")
  for p in paths:need(Path(p).is_relative_to(CANONICAL_BASE)or Path(p).is_relative_to(ORIGINAL_ARTIFACT),"exact original closed physical roots")
  profile=parse(selected[str(OLD_PACKAGE/"PROFILE.json")]);new=parse(role(a,"new_profile")[1]);projected=copy.deepcopy(new);projected["toolchain"]["compiler"]=profile["toolchain"]["compiler"];projected["builder"]=profile["builder"];same(projected,profile,"entire PROFILE only original two binding fields")
  body=selected[str(OLD_PACKAGE/"tools/current_runtime/build.py")];replacement=role(a,"new_builder")[1]
  need(body.count(b"fba16d8bd2f605344ae2f2937fa9af35f7c176ecd0edcd4b7650f98999f9d26d")==1 and body.replace(b"fba16d8bd2f605344ae2f2937fa9af35f7c176ecd0edcd4b7650f98999f9d26d",COMPILER["sha256"].encode())==replacement,"whole original builder one fixed compiler replacement")
  files=dict(profile["files"])
  for rolekey in("builder","stack_inspector"):files[profile[rolekey]["path"]]=short(profile[rolekey])
  need(len(files)==112,"complete original112 plus PROFILE")
  for name,want in files.items():same(short(paths[str(OLD_PACKAGE/name)]),short(want),"all exact old package members present")
 else:
  restore=module(read(a.repo/PREFIX/"RESTORE_INPUTS.py")[0],a.repo/PREFIX/"RESTORE_INPUTS.py","_disp8_preflight_restore")
  need(len(restore.BOOTSTRAP_INPUTS)==8 and set(restore.BOOTSTRAP_INPUTS)<=set(expected),"all original8 bootstrap source/tool dependencies")
 return {"archive":pin(raw),"all_parts":observed,"all_members":results,"decoded_bytes":total,"all_CRC_SHA_Git_RAW_DEFLATE_EOF":True,"old_execution_replayed":False}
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
def main():
 a=args();bounded(60,90,536870912);begin=time.monotonic();cpu=time.process_time();m,mh=checkout(a);out=a.root/"preflight";out.mkdir(parents=True,exist_ok=False)
 syntax=[]
 for name in NEW_CONTROLS:
  b=read(a.repo/PREFIX/name)[0];ast.parse(b);compile(b,str(a.repo/PREFIX/name),"exec",dont_inherit=True,optimize=0);syntax.append({"name":name,**pin(b)})
 for name in("bootstrap_runner","native_runner","machine_adapter","machine_controller","original_supervisor","header_checker","bounded_source_runner","paired_reader","e157_restore","bootstrap_reader"):
  p,b,_=role(a,name);ast.parse(b);compile(b,str(p),"exec",dont_inherit=True,optimize=0)
 fixed_audits=[audit_capsule(a,k)for k in("e157","bootstrap")];tests=helper_controls(a);recheck()
 report={"schema":"heptatorch.disp8-e157.formal-ci.complete-preflight.v1","status":"PASS_COMPLETE_FIXED_INPUT_CAPSULES_AND_CONTROL_PREFLIGHT","head":a.head,"manifest":mh,"checkout_files":len(m["files"]),"all197_existing_fixed_inputs":True,"all_new_controller_syntax":syntax,"all_original_capsules_complete":fixed_audits,"synthetic_helper_controls":tests,"old_native_or_model_replayed":False,"new_native_started":False,"actual_systemd_service_observed":False,"actual_full_source_gate_run":False,"CPU_seconds":time.process_time()-cpu,"elapsed_seconds":time.monotonic()-begin}
 need(report["CPU_seconds"]<=60 and report["elapsed_seconds"]<=90,"whole original preflight60CPU90wall512MiB")
 rr=put(out/"REPORT.json",report);signal.alarm(0);print(json.dumps({"status":report["status"],"report":short(rr)},sort_keys=True))
if __name__=="__main__":main()
