#!/usr/bin/env python3
import hashlib
from pathlib import Path
_COMMON=Path(__file__).with_name("COMMON.py")
_RAW=_COMMON.read_bytes()
assert len(_RAW)==11419 and hashlib.sha256(_RAW).hexdigest()=="53d536dcb0587f12de36d97033697b7c553fcccf56cb0d664c2f472c4104f566"
exec(compile(_RAW,str(_COMMON),"exec",dont_inherit=True,optimize=0),globals())

import base64,contextlib,io,runpy,zipfile
BOOTSTRAP_INPUTS=(
 "original-compiler-linker-source-v1/fixed-bootstrap/compiler",
 "original-compiler-linker-source-v1/fixed-bootstrap/bridge",
 "original-compiler-linker-source-v1/compiler-linker/source.hepta",
 "original-tool-linker-source-v1/tool-linker/source.hepta",
 "original-abi3-source-v1/compiler/source.hepta",
 "original-abi3-source-v1/compiler/functions.json",
 "fixed-heptatorch/tools/stack_budget/bootstrap.py",
 "fixed-heptatorch/tools/stack_budget/profile.json")
SOURCE_ROLES={"new_compiler_source":"derived-source-v1/compiler/source.hepta","new_frontend":"derived-source-v1/partition/frontend.hepta","new_backend":"derived-source-v1/partition/backend.hepta","compiler_source_report":"derived-source-v1/REPORT.json","compiler_proof_report":"independent-proof-v1/REPORT.json","compiler_proof":"independent-proof-v1/COMPLETE_PROOF.json"}
def invoke_reader(a,name,argv,log):
 p,b,_=role(a,name);before=list(sys.argv);stream=io.StringIO()
 try:
  sys.argv=[str(p),*argv]
  with contextlib.redirect_stdout(stream):runpy.run_path(str(p),run_name="__main__")
 finally:sys.argv=before
 row=put(a.root/log,stream.getvalue().encode());return row
def canonical_old_path(raw):
 p=clean(Path(raw));need(str(p)==raw,"canonical retained absolute input name")
 need(p.is_relative_to(CANONICAL_BASE)or p.is_relative_to(ORIGINAL_ARTIFACT),"exact original allowed root only")
 return p
def main():
 a=args();bounded(60,90,536870912);start=time.monotonic();cpu=time.process_time()
 need(not CANONICAL_BASE.exists()and not ORIGINAL_ARTIFACT.exists(),"fresh CI old-side reconstruction roots; never replace local historical entities")
 _,mh=checkout(a);i,_=existing(a.repo,False)
 restore=a.root/"restore";restore.mkdir(parents=True,exist_ok=False)
 epath=role(a,"e157_transport")[0].parent
 old_stdout=invoke_reader(a,"e157_restore",["--transport",str(epath),"--output",str(restore/"e157")],"restore-e157.stdout")
 original_report=parse(read(restore/"e157/REPORT.json")[0])
 need(original_report["status"]=="PASS_ALL123_PARTS_AND385_MEMBERS_COMPLETE_INVERSE"and original_report["all_CRC_SHA256_GitSHA_DEFLATE_EOF_original_modes"]is True,"whole independent fixed e157 inverse")
 mr=role(a,"e157_manifest")[1];manifest=parse(mr)
 need(manifest["file_count"]==len(manifest["files"])==383,"all original e157 bodies")
 destinations={};canonical=[]
 for row in manifest["files"]:
  target=canonical_old_path(row["original_path"]);need(str(target)not in destinations,"one retained absolute body role")
  src=relative(restore/"e157/restored",row["name"]);b,_=read(src,row)
  need(stat.S_IMODE(src.stat().st_mode)==row["mode"],"complete original restored mode")
  destinations[str(target)]=row
  q=put(target,b,row["mode"]);canonical.append({"original_member":row["name"],"original_path_label":row["original_path"],"new_entity":q,"old_physical_identity_inherited":False})
 bpath=role(a,"bootstrap_transport")[0].parent
 bootstrap_stdout=invoke_reader(a,"bootstrap_reader",["--transport",str(bpath),"--output",str(restore/"bootstrap-audit")],"restore-bootstrap.stdout")
 br=parse(read(restore/"bootstrap-audit/REPORT.json")[0]);need(br["status"]=="PASS"and br["original_actual_native_processes"]==17 and br["native_executed_during_readback"]is False,"complete fixed old bootstrap audit")
 t=parse(role(a,"bootstrap_transport")[1]);m=parse(role(a,"bootstrap_manifest")[1]);archive=restore/"BOOTSTRAP_ORIGINALS.zip"
 position=0
 with archive.open("xb")as stream:
  for ordinal,row in enumerate(t["parts"]):
   b,_=read(relative(bpath,row["name"]),row);part=parse(b)
   need(row["ordinal"]==ordinal and row["offset"]==position and part["ordinal"]==ordinal and part["offset"]==position,"fixed part ordinal and offset")
   x=base64.b64decode(part["base64"],validate=True);need(base64.b64encode(x).decode()==part["base64"],"canonical whole base64")
   same(short(pin(x)),short(row["raw"]),"entire fixed compressed part");same(part["archive"],t["archive"],"same fixed archive")
   need(stream.write(x)==len(x),"whole joined archive");position+=len(x)
 read(archive,i["capsules"]["bootstrap"]["archive"])
 selected=[]
 with zipfile.ZipFile(archive)as z:
  need(len(z.infolist())==181,"all bootstrap ZIP members")
  for name in BOOTSTRAP_INPUTS:
   want=m["files"][name];data=z.read(name);same(pin(data),{k:want[k]for k in("bytes","sha256","git_blob_sha")},"exact old bootstrap input")
   mode=stat.S_IMODE(want["nine_fields"]["st_mode"]);p=put(relative(a.root/"bootstrap-inputs",name),data,mode)
   selected.append({"member":name,"input":p})
 bootstrap_canonical=[]
 for key,name in SOURCE_ROLES.items():
  original=role(a,key)[1]
  staged=put(relative(a.root/"compiler-source",name),original)
  target=relative(CANONICAL_BASE/"source/frame-disp8-compiler-v1",name)
  canonical_source=put(target,original)
  bootstrap_canonical.append({"role":key,"name":name,"staged":staged,"canonical":canonical_source,"new_physical_entity":True,"old_physical_identity_inherited":False})
 oldraw,_=read(OLD_PACKAGE/"PROFILE.json",{"bytes":38681,"sha256":"7cfec40d8195a44bb20b4e6ce79153356b0dfc19cbc7ca2415f43fd4e1973ae8"});oldprofile=parse(oldraw)
 newraw=role(a,"new_profile")[1];newprofile=parse(newraw)
 projected=parse(newraw);projected["toolchain"]["compiler"]=oldprofile["toolchain"]["compiler"];projected["builder"]=oldprofile["builder"];same(projected,oldprofile,"entire PROFILE only two fixed compiler/builder fields")
 oldbuilder,_=read(OLD_PACKAGE/oldprofile["builder"]["path"],oldprofile["builder"]);newbuilder=role(a,"new_builder")[1]
 need(oldbuilder.count(b"fba16d8bd2f605344ae2f2937fa9af35f7c176ecd0edcd4b7650f98999f9d26d")==1 and oldbuilder.replace(b"fba16d8bd2f605344ae2f2937fa9af35f7c176ecd0edcd4b7650f98999f9d26d",b"4472d348bd698a5c5a498344f00c371fb8e886b14a99876fbd9aac43fa94d337")==newbuilder,"entire active builder exact one compiler identity inverse")
 allrows=dict(oldprofile["files"])
 for key in("builder","stack_inspector"):
  r=oldprofile[key];need(r["path"]not in allrows,"unique complete helper");allrows[r["path"]]=short(r)
 need(len(allrows)==112,"complete old112 bodies plus PROFILE")
 sourcefiles=[]
 for name,w in sorted(allrows.items()):
  data=read(OLD_PACKAGE/name,w)[0]
  if name==newprofile["builder"]["path"]:data=newbuilder
  sourcefiles.append(put(relative(a.root/"source/package",name),data))
 sourcefiles.append(put(a.root/"source/package/PROFILE.json",newraw));put(a.root/"source/ENTRY.py",role(a,"new_entry")[1])
 entry,context,_=package(a)
 for row in canonical:read(Path(row["new_entity"]["path"]),row["new_entity"])
 entry.recheck(context);recheck()
 r={"schema":"heptatorch.disp8-e157.formal-ci.complete-input-restoration.v1","status":"PASS_COMPLETE_ORIGINAL_INPUTS_AND_EXACT_NEW113","head":a.head,"manifest":mh,"original_e157_inverse_report":pin(read(restore/"e157/REPORT.json")[0]),"original_bootstrap_reader_report":pin(read(restore/"bootstrap-audit/REPORT.json")[0]),"original_reader_streams":[old_stdout,bootstrap_stdout],"all383_original_canonical_bodies":canonical,"old_physical_identity_inherited":False,"old_reports_bytes_unmodified":True,"bootstrap8_inputs":selected,"bootstrap6_canonical_source_bindings":bootstrap_canonical,"source113":sourcefiles,"new_profile":pin(newraw),"source":SOURCE,"all14_limits":LIMITS,"native_or_model_executed":False,"old_execution_replayed":False,"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start}
 need(r["CPU_seconds"]<=60 and r["wall_seconds"]<=90,"original complete restoration budget")
 q=put(restore/"REPORT.json",r);signal.alarm(0);print(json.dumps({"status":r["status"],"report":short(q)},sort_keys=True))
if __name__=="__main__":main()
