#!/usr/bin/env python3
"""Bind exact88f4 to the measured MOV32 compiler; preserve original source,65,header,machine and resource checks."""
from pathlib import Path
import argparse,ast,base64,hashlib,json,os,re,subprocess,sys,types,zlib
PREFIX="tools/current_runtime/compiler_mov32_native65_once_v1"
RELEASE="runtime/current88f4_release_v1"
COMMON={"bytes":11433,"sha256":"52d8453eb5a95aacf880661c06083802c32fe4c758ea7bc6f2ccdaf00ef9a099"}
p=Path(__file__).with_name("frozen")/"ORIGINAL_COMMON.py";raw=p.read_bytes()
if {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}!=COMMON:raise ValueError("whole original common input")
C=types.ModuleType("_mov32_whole_input_helpers");C.__file__=str(p);exec(compile(raw,str(p),"exec"),C.__dict__)
PARENT_PROFILE={"bytes":107174,"sha256":"378cee32b8536f1b519912b9fa0982aa7958dee7a55e96fa2507cfcebc7c97c0"}
NEW_PROFILE={"bytes":107174,"sha256":"49cf760a608045baf84f4b1550619c9d537a9b3145dda75cd063a55b9bde0da9"}
OLD_COMPILER={"bytes":729088,"sha256":"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"}
NEW_COMPILER={"bytes":716800,"sha256":"fba16d8bd2f605344ae2f2937fa9af35f7c176ecd0edcd4b7650f98999f9d26d"}
OLD_BUILDER={"bytes":18797,"sha256":"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c"}
NEW_BUILDER={"bytes":18797,"sha256":"6b9d620b5dae4ee5b7ba175018ed5086738dd3d0ee95c063b7e731033e885251"}
SOURCE={"bytes":15863089,"sha256":"88f4da161e3c179e31072d55d199d7c8fec517155cd20f66a85f43c6b8a0ba81"}
COUNTS={"functions":4540,"blocks":44496,"instructions":210296,"units_planned":64}
def binding_relation(parent,new,before,after):
 p=C.parse(parent);q=C.parse(new)
 C.need(C.enc(p["toolchain"]["compiler"])==C.enc(OLD_COMPILER) and C.enc(q["toolchain"]["compiler"])==C.enc(NEW_COMPILER),"exact old/new compiler")
 C.need(C.pin(before)==OLD_BUILDER and C.pin(after)==NEW_BUILDER,"entire fixed old/new builder")
 old=b'COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"\n'
 replacement=b'COMPILER = "fba16d8bd2f605344ae2f2937fa9af35f7c176ecd0edcd4b7650f98999f9d26d"\n'
 C.need(before.count(old)==after.count(replacement)==1 and before.replace(old,replacement,1)==after and after.replace(replacement,old,1)==before,"complete unique builder inverse")
 C.need(p["builder"]=={"path":"tools/current_runtime/build.py",**C.pin(before)}and q["builder"]=={"path":"tools/current_runtime/build.py",**C.pin(after)},"actual builder identities")
 p2=C.parse(C.enc(p));q2=C.parse(C.enc(q))
 del p2["toolchain"]["compiler"];del q2["toolchain"]["compiler"];del p2["builder"]["sha256"];del q2["builder"]["sha256"]
 C.need(C.enc(p2)==C.enc(q2),"whole type-sensitive profile outside the two compiler binding fields")
 for v in(p,q):
  C.need(v["original14_limits"]==C.CAPS and v["source_counts"]==COUNTS,"all14 limits and allsource population")
  C.need(v["original_tool_calls"]=={"compiler":64,"linker":1,"per_call_timeout_seconds":120}and v["original_supervised_gate"]=={"timeout_seconds":600,"memory_max_bytes":4294967296},"original65 and budget")
  C.need(v["runtime_qualified"]is False and v["full_pytorch_rewrite_complete"]is False and v["expected_native_sha256"]is None and v["source_origin_index"]is None,"no inherited qualification")
 return {"schema":"heptatorch.mov32.complete-compiler-binding-inverse.v1","parent_profile":C.pin(parent),"candidate_profile":C.pin(new),"before_profile_complete_utf8":parent.decode(),"after_profile_complete_utf8":new.decode(),"before_builder_complete_utf8":before.decode(),"after_builder_complete_utf8":after.decode(),"profile_allowed_fields":["toolchain.compiler","builder.sha256"],"compiler_literal_before":old.decode(),"compiler_literal_after":replacement.decode(),"complete_forward_and_inverse":True,"all110_sources_and_inspector_unchanged":True}
def formal_contents(a,package,formal,data):
 code={}
 for name in("ENTRY.py","SUPERVISED65.py","MACHINE64.py","CI.template.py","CHECK_COMPLETE_ORIGINAL_HEADER.py"):
  b=data[PREFIX+"/frozen/"+name]
  if name=="CI.template.py":
   original=b
   for placeholder,value in((b"__MOV32_PACKAGE_ROOT__",package),(b"__MOV32_FORMAL_ROOT__",formal)):
    C.need(re.fullmatch(r"[/A-Za-z0-9_.-]+",str(value))is not None and placeholder in b,"safe new physical literal")
    b=b.replace(placeholder,str(value).encode())
   C.need(b.replace(str(package).encode(),b"__MOV32_PACKAGE_ROOT__").replace(str(formal).encode(),b"__MOV32_FORMAL_ROOT__")==original,"whole portable path inverse")
   name="CI.py"
  ast.parse(b);code[name]=b
 return code
def inputs(a):
 C.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated standard Python")
 a.repo=C.clean(a.repo);a.root=C.clean(a.root)
 C.need(a.repo!=a.root and a.repo not in a.root.parents and a.root not in a.repo.parents,"isolated output root")
 actual=subprocess.check_output(["/usr/bin/git","-C",str(a.repo),"rev-parse","HEAD"],timeout=10,env={"PATH":"/usr/bin:/bin"}).decode().strip()
 C.need(actual==a.head and re.fullmatch("[0-9a-f]{40}",a.head)is not None,"actual exact checkout head")
 raw,mr=C.committed(a.repo,a.head,PREFIX+"/CONTROL_INPUTS.json",{"bytes":a.manifest_bytes,"sha256":a.manifest_sha256});m=C.parse(raw)
 C.need(m["schema"]=="heptatorch.mov32.actions.complete-inputs.v1"and m["original14_limits"]==C.CAPS,"fixed complete input inventory")
 rows={};data={}
 for r in m["files"]:
  n=r["path"];C.need(n not in rows,"unique input");b,row=C.committed(a.repo,a.head,n,r);rows[n]=row;data[n]=b
 C.need(data[PREFIX+"/MOV32_CI.py"]==Path(__file__).read_bytes(),"entire executing controller")
 release=C.parse(data[RELEASE+"/MANIFEST.json"])
 C.need(set(m["source_release_parts"])=={RELEASE+"/"+r["path"]for r in release["parts"]},"whole release parts population")
 return m,data,rows,mr
def prepare(a,m,data,watched,mr):
 out=a.root/"preparation";C.need(not out.exists(),"new preparation identity");out.mkdir(parents=True)
 wrapper=a.repo/PREFIX/"frozen/RUN_BOUNDED_SOURCE_PROCESS.py"
 argv=[sys.executable,"-I","-S","-B",str(wrapper),"--cpu","60","--wall","90","--as-bytes","536870912","--output",str(out/"installation-process"),"--",sys.executable,"-I","-S","-B",str(a.repo/RELEASE/"INSTALL.py"),"--output",str(out/"installed")]
 with(out/"wrapper.stdout").open("xb")as so,(out/"wrapper.stderr").open("xb")as se:
  process=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=so,stderr=se,timeout=100,env={"PATH":"/usr/bin:/bin","LC_ALL":"C"})
 C.need(process.returncode==0 and not C.read(out/"wrapper.stderr")[0],"whole original installer wrapper exit")
 terminal=C.parse(C.read(out/"installation-process/TERMINAL.json")[0])
 C.need(terminal["exit_code"]==0 and terminal["actual_resources_pass"]is True and terminal["wait_returned"]is True and terminal["stdout_EOF"]is True and terminal["stderr_EOF"]is True and terminal["total_child_CPU_seconds"]<=60 and terminal["elapsed_seconds"]<=90,"actual original installer resource and EOF gates")
 for role in("stdout","stderr"):C.read(out/"installation-process"/role,terminal[role])
 release=C.parse(data[RELEASE+"/MANIFEST.json"]);C.need(release["file_count"]==130 and release["source_file_count"]==113,"complete release population")
 for row in release["files"]:C.read(out/"installed"/row["path"],row)
 parent=out/"installed/package";parent_raw,parent_row=C.read(parent/"PROFILE.json",PARENT_PROFILE);p=C.parse(parent_raw)
 before,br=C.read(parent/p["builder"]["path"],OLD_BUILDER);after=data[PREFIX+"/frozen/MOV32_BUILD.py"];candidate=data[PREFIX+"/frozen/MOV32_PROFILE.json"]
 C.need(C.pin(candidate)==NEW_PROFILE,"complete new profile");relation=binding_relation(parent_raw,candidate,before,after)
 wanted={**p["files"],p["builder"]["path"]:p["builder"],p["stack_inspector"]["path"]:p["stack_inspector"]}
 C.need(len(wanted)==112 and {f.relative_to(parent).as_posix()for f in parent.rglob("*")if f.is_file()}==set(wanted)|{"PROFILE.json"},"exact parent113 membership")
 package=out/"package";package.mkdir();parent_rows={};new_rows={}
 for name,expected in wanted.items():
  C.need(not Path(name).is_absolute()and ".."not in Path(name).parts,"contained source member")
  body,row=C.read(parent/name,expected);parent_rows[name]=row
  new_rows[name]=C.put(package/name,after if name==p["builder"]["path"]else body)
 new_rows["PROFILE.json"]=C.put(package/"PROFILE.json",candidate)
 C.need(sum(new_rows[n]["sha256"]!=parent_rows[n]["sha256"]for n in wanted)==1,"all111 other bodies unchanged")
 C.read(package/"source82/tools/current_runtime/source/runtime.hepta",SOURCE)
 relation_row=C.dump(out/"COMPLETE_PROFILE_BUILDER_RELATION.json",relation)
 carrier_raw=data[PREFIX+"/frozen/COMPLETE_NATIVE_COMPILER.json"];carrier=C.parse(carrier_raw)
 C.need(carrier["schema"]=="heptatorch.complete-native-gzip-base64.v1"and carrier["original"]==NEW_COMPILER,"complete fixed measured producer")
 compressed=base64.b64decode(carrier["gzip_base64"],validate=True)
 C.need(base64.b64encode(compressed).decode()==carrier["gzip_base64"]and C.pin(compressed)==carrier["gzip"],"complete canonical gzip carrier")
 d=zlib.decompressobj(31);compiler=d.decompress(compressed,NEW_COMPILER["bytes"]+1);compiler+=d.flush()
 C.need(d.eof and not d.unused_data and not d.unconsumed_tail and C.pin(compiler)==NEW_COMPILER,"strict gzip CRC32 ISIZE single EOF and complete compiler")
 original=C.parse(data[PREFIX+"/frozen/NATIVE17_REPORT.json"])
 C.need(original["status"]=="PASS_NATIVE_MOV32_BOOTSTRAP_COMPONENT"and original["actual_native_processes"]==len(original["processes"])==17 and C.ident(original["new_compiler"])==NEW_COMPILER and original["self_hosted_generation1_equals_generation2"]is True,"entire actual retained producer identity")
 cp=out/"compiler/mov32-module-compiler";C.put(cp,compiler);cp.chmod(0o700);compiler_row=C.read(cp,NEW_COMPILER)[1]
 formal=out/"formal";code=formal_contents(a,package,formal,data);formal.mkdir()
 controls={name:C.put(formal/name,b)for name,b in code.items()}
 E,entry_row=C.module("_exact_new_mov32_entry",formal/"ENTRY.py",controls["ENTRY.py"]);context=E.load(package);source_result=E.check(context)
 C.need(source_result["status"]=="PASS_COMPLETE110_SOURCE_ONLY"and source_result["source"]["complete_core_bodies_matched"]==4540 and all(source_result["source"][k]==v for k,v in COUNTS.items()),"complete original source gate and exact population")
 for row in[*parent_rows.values(),*new_rows.values(),*watched.values(),parent_row,br]:C.same(row)
 result={"schema":"heptatorch.mov32.explicit88f4-preparation.v1","status":"PASS_COMPLETE113_COMPILER_BINDING_ONLY","head":a.head,"input_manifest":mr,"package":str(package),"parent_package":str(parent),"parent_profile":parent_row,"profile":new_rows["PROFILE.json"],"all_parent112":parent_rows,"all_new113":new_rows,"compiler":compiler_row,"compiler_carrier":C.pin(carrier_raw),"retained_native17_report":C.pin(data[PREFIX+"/frozen/NATIVE17_REPORT.json"]),"complete_profile_builder_relation":relation_row,"formal_controls":controls,"source_check":source_result,"actual_original_installer_terminal":terminal,"original14_limits":C.CAPS,"new_original65_started":False,"new_native_executed":False,"aggregate_cgroup_qualification":False,"runtime_qualified":False,"full_SOURCE_admission":None,"full_pytorch_rewrite_complete":False}
 row=C.dump(out/"REPORT.json",result);print(json.dumps({"status":result["status"],"report":row,"profile":new_rows["PROFILE.json"],"compiler":compiler_row},sort_keys=True),flush=True)
def launch(a,m,data,watched,mr):
 C.need(a.stage in("source","toolchain","native","machine")and re.fullmatch("[0-9]+-1",a.suffix)is not None and a.unit=="heptatorch-current110-"+a.stage+"-"+a.suffix,"one exact stage service and first attempt")
 prep=a.root/"preparation";raw,rr=C.read(prep/"REPORT.json");q=C.parse(raw)
 C.need(q["status"]=="PASS_COMPLETE113_COMPILER_BINDING_ONLY"and q["head"]==a.head and q["new_original65_started"]is False and q["runtime_qualified"]is False and q["full_SOURCE_admission"]is None,"same real complete preparation")
 package=prep/"package";formal=prep/"formal";C.need(q["package"]==str(package),"one package identity")
 C.read(package/"PROFILE.json",NEW_PROFILE)
 code=formal_contents(a,package,formal,data)
 for name,b in code.items():
  C.same(q["formal_controls"][name]);C.need(C.read(formal/name)[0]==b,"whole actual derived formal control")
 for row in(q["compiler"],q["profile"],q["complete_profile_builder_relation"]):C.same(row)
 ci=a.repo/PREFIX/"frozen/ORIGINAL_CI.py"if a.stage=="toolchain"else formal/"CI.py"
 argv=[sys.executable,"-I","-S","-B",str(ci),a.stage,"--unit",a.unit,"--repo",str(a.repo),"--head",a.head,"--output",str(a.root/a.stage)]
 compiler_binding=None
 if a.stage=="native":
  traw,trow=C.read(a.root/"toolchain/REPORT.json");tr=C.parse(traw)
  C.need(tr["stage"]=="toolchain"and tr["head"]==a.head and tr["status"]=="PASS_NEW_EXACT_TOOLCHAIN_BUILD"and tr["all_watched_inputs_unchanged"]is True,"same new original four-process linker stage")
  C.need(tr["limits"]["aggregate_memory_max_bytes"]==4294967296 and tr["limits"]["runtime_max_seconds"]==600 and tr["limits"]["nice"]==19 and tr["process"]["exit_code"]==0 and tr["process"]["stdout_EOF"]is True and tr["process"]["stderr_EOF"]is True and tr["process"]["all_child_processes_terminated"]is True,"actual original linker resources and complete termination")
  tools=a.root/"toolchain/build";C.read(tools/"inputs/stack-module-compiler",OLD_COMPILER)
  C.read(tools/"candidate-linker",C.parse(data[PREFIX+"/frozen/MOV32_PROFILE.json"])["toolchain"]["linker"])
  compiler=C.read(Path(q["compiler"]["path"]),NEW_COMPILER)[0]
  cp=tools/"inputs/mov32-module-compiler";C.put(cp,compiler);cp.chmod(0o700);cr=C.read(cp,NEW_COMPILER)[1]
  compiler_binding={"actual_new_compiler":cr,"retained_native17_report":q["retained_native17_report"],"actual_original_linker_stage":trow,"all_original_tool_files_unchanged":True}
  sp=q["formal_controls"]["SUPERVISED65.py"]
  argv+=["--toolchain",str(tools),"--supervisor",sp["path"],"--supervisor-bytes",str(sp["bytes"]),"--supervisor-sha256",sp["sha256"]]
 elif a.stage=="machine":argv+=["--native-report",str(a.root/"native/result/REPORT.json")]
 C.same(rr)
 for row in watched.values():C.same(row)
 C.dump(prep/"launches"/(a.stage+".json"),{"schema":"heptatorch.mov32.original-stage-complete-launch.v1","head":a.head,"stage":a.stage,"unit":a.unit,"actual_same_service_PID":os.getpid(),"argv":argv,"preparation":rr,"compiler_binding":compiler_binding,"original14_limits":C.CAPS,"original_whole_stage_seconds":600,"original_per_tool_seconds":120,"original_memory_max_bytes":4294967296,"exec_replaces_launcher":True,"qualification_inherited":False})
 os.execv(sys.executable,argv)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("stage",choices=("checkout","prepare","source","toolchain","native","machine"))
 for n in("repo","root"):p.add_argument("--"+n,type=Path,required=True)
 p.add_argument("--head",required=True);p.add_argument("--manifest-bytes",type=int,required=True);p.add_argument("--manifest-sha256",required=True);p.add_argument("--unit");p.add_argument("--suffix")
 a=p.parse_args();m,data,watched,mr=inputs(a)
 if a.stage=="checkout":
  out=a.root/"checkout";C.need(not out.exists(),"unique checkout result");out.mkdir(parents=True);checked=[]
  for n,b in data.items():
   if n.endswith(".py"):ast.parse(b,filename=n);compile(b,n,"exec",dont_inherit=True,optimize=0);checked.append(n)
  for row in watched.values():C.same(row)
  row=C.dump(out/"REPORT.json",{"schema":"heptatorch.mov32.checkout.v1","status":"PASS_COMPLETE_COMMITTED_CHECKOUT","head":a.head,"manifest":mr,"all_inputs":watched,"AST_compiled":checked,"native_executed":False})
  print(json.dumps({"status":"PASS_COMPLETE_COMMITTED_CHECKOUT","report":row},sort_keys=True),flush=True)
 elif a.stage=="prepare":prepare(a,m,data,watched,mr)
 else:launch(a,m,data,watched,mr)
if __name__=="__main__":main()
