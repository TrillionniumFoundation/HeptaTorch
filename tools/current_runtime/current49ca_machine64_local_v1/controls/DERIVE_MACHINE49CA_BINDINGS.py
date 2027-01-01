#!/usr/bin/env python3
"""Derive only the exact candidate bindings of the original local MACHINE64 adapter."""
import ast,hashlib,json,os,stat
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175")
OLD=ROOT/"owner/machine64-af72-v1"
OUT=ROOT/"owner/machine49ca21e7-local-v1"
PACKAGE=ROOT/"source/guarded-fixed-scalar-combination-v1/actual-v2/package"
NATIVE=ROOT/"source/native49ca21e7-guarded-fixed89-local-v1"
PINS={
 "RUN_MACHINE64_LOCAL.py":(15708,"f92364d38ad4cbf4d277f6ab3abaf175d032d120b86f1dea3d3fe5bfffa709ce"),
 "ENTRY.py":(11421,"a18fd45520cd432482180d9236bff82214a6dd0e1058d89ceeed8338ad681a20"),
 "ORIGINAL_MACHINE64_CONTROLLER.py":(42183,"d04bdb4f6f39e32752c8cbe6df2caf35a6e3ef8fa914cbc99e5d2bed636fcdd8"),
 "ORIGINAL_SUPERVISED65.py":(21943,"127968b9fe07b1fd3f9eca56881e6bb6018a789caa6df8d11bd1774fda656ee8"),
 "CHECK_COMPLETE_ORIGINAL_HEADER.py":(24974,"039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c")
}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def read(p,expected=None):
 a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),"ordinary fixed input")
 b=p.read_bytes();z=p.lstat();need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)and len(b)==a.st_size,"complete stable input")
 if expected:need((len(b),hashlib.sha256(b).hexdigest())==expected,"complete original source pin")
 return b
def put(n,b):
 p=OUT/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"complete write");f.flush();os.fsync(f.fileno())
 need(read(p)==b,"complete output reread");return {"path":str(p),**pin(b),"git_blob_sha":git(b)}
def main():
 need(not OUT.exists(),"new machine49 source identity");OUT.mkdir(parents=True)
 originals={n:read(OLD/n,p)for n,p in PINS.items()}
 profile=read(PACKAGE/"PROFILE.json",(59849,"dce6cd78ec1ec60c42f266e17e725e1f8969026f0bbe24a499e0274180c65759"))
 report=read(NATIVE/"REPORT.json",(219931,"484e17a39456c4614172d9e622c48ceab13a15c9782125b8da026fa163a77986"))
 build=read(NATIVE/"cold/build.json",(108782,"08d24313e50ca01f7783ef011b3df02fdc7c2b2c38c11f182ee0ef650e9b0691"))
 need(json.loads(profile)["source_origin_index"]is None,"original absent historical origin remains absent")
 prior='EXPECTED_PROFILE = {"bytes":49864,"sha256":"3871b4cd0a56a82adc0a3cb28b6b18b34f9f1b5a6ad27976c026cd1efa09d46d"}'
 current='EXPECTED_PROFILE = '+json.dumps(pin(profile),separators=(",",":"))
 entry=originals["ENTRY.py"].decode();need(entry.count(prior)==1,"single original entry profile")
 newentry=entry.replace(prior,current);need(newentry.replace(current,prior)==entry,"complete entry inverse");ast.parse(newentry)
 put("ENTRY.py",newentry.encode())
 before=originals["RUN_MACHINE64_LOCAL.py"].decode()
 edits=[
 ('Whole af72 machine64','Whole 49ca21e7 machine64',1),
 ('PACKAGE=Path("/workspace/library-files/heptatorch-execution-cp175/precision/final96-on-c9a-complete113-v1/package")','PACKAGE=Path('+json.dumps(str(PACKAGE))+')',1),
 ('BUILD_ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/owner/nativeaf72-final96-local-v1")','BUILD_ROOT=Path('+json.dumps(str(NATIVE))+')',1),
 ('EXPECTED_COUNTS={"functions":4524,"blocks":44594,"instructions":210300,"external_calls":26682,"unit_count":64}','EXPECTED_COUNTS={"functions":4525,"blocks":44599,"instructions":210229,"external_calls":26683,"unit_count":64}',1),
 ('EXPECTED_ENTRY={"bytes":11421,"sha256":"a18fd45520cd432482180d9236bff82214a6dd0e1058d89ceeed8338ad681a20"}','EXPECTED_ENTRY='+json.dumps(pin(newentry.encode()),separators=(",",":")),1),
 ('EXPECTED_PROFILE={"bytes":49864,"sha256":"3871b4cd0a56a82adc0a3cb28b6b18b34f9f1b5a6ad27976c026cd1efa09d46d"}','EXPECTED_PROFILE='+json.dumps(pin(profile),separators=(",",":")),1),
 ('EXPECTED_REPORT={"bytes":215181,"sha256":"3f66069c1a77f08d32f9bcf503c04c682ed4c8363947e3fc2dec9389a87bdb62"}','EXPECTED_REPORT='+json.dumps(pin(report),separators=(",",":")),1),
 ('EXPECTED_BUILD={"bytes":107900,"sha256":"e51e3050c5fedea335079f78dd0b738b28ece0b69d34d0ca172486a30441b518"}','EXPECTED_BUILD='+json.dumps(pin(build),separators=(",",":")),1),
 ('EXPECTED_IMAGE={"bytes":16777216,"sha256":"1d232f655e46de3d7d2a8afdab57995b21e96069adc3abe4e80c3a596b615855"}','EXPECTED_IMAGE={"bytes":16777216,"sha256":"c6a7f14227e93a55800c13473d42ef5199ee671f938fc9865e7ed9298cfe167f"}',1),
 ('heptatorch.af72.local-machine64','heptatorch.49ca21e7.local-machine64',3),
 ('explicit_af72_complete113_entry','explicit_49ca21e7_complete113_entry',1),
 ('profile["source_counts"]=={"functions":4524,"blocks":44594,"instructions":210300,"units_planned":64}','profile["source_counts"]=={"functions":4525,"blocks":44599,"instructions":210229,"units_planned":64}',1),
 ('heptatorch.currentaf72-final96.new-local-original65-diagnostic.v1','heptatorch.current49ca21e7-guarded-fixed89.new-local-original65-diagnostic.v1',1),
 ('J["complete_core_bodies_matched"]==4524','J["complete_core_bodies_matched"]==4525',1)]
 after=before;trace=[]
 for a,b,count in edits:
  need(after.count(a)==count,"exact old occurrence: "+a);need(b not in after,"new candidate binding not preexisting")
  after=after.replace(a,b);trace.append({"before":a,"after":b,"count":count})
 inverse=after
 for x in reversed(trace):
  need(inverse.count(x["after"])==x["count"],"exact reverse occurrence");inverse=inverse.replace(x["after"],x["before"])
 need(inverse==before,"all original machine algorithms and limits preserved");ast.parse(after)
 rows=[put("RUN_MACHINE64_LOCAL.py",after.encode())]
 for name in ("ORIGINAL_MACHINE64_CONTROLLER.py","ORIGINAL_SUPERVISED65.py","CHECK_COMPLETE_ORIGINAL_HEADER.py"):rows.append(put(name,originals[name]))
 relation={"schema":"heptatorch.49ca21e7-local-machine64.complete-binding-inverses.v1","controller_before":pin(before.encode()),"controller_after":pin(after.encode()),"before_utf8":before,"after_utf8":after,"edits":trace,"complete_forward_inverse":True,"complete_reverse_inverse":True,"entry":{"before":pin(entry.encode()),"after":pin(newentry.encode()),"before_utf8":entry,"after_utf8":newentry,"edits":[{"before":prior,"after":current}],"complete_forward_inverse":True,"complete_reverse_inverse":True},"original_five_computational_blocks_and_all_helpers_unchanged":True,"original600_wall_4GiB_AS_nice19_and14caps_unchanged":True,"new_native65_started":False,"new_machine_started":False}
 rows.append(put("COMPLETE_CONTROLLER_RELATION.json",enc(relation)))
 rows.append(put("INPUT_PROFILE.json",profile))
 out={"status":"PASS_EXACT_BINDINGS_ONLY_MACHINE49CA_SOURCE_DERIVATION","files":rows,"original_inputs":[{"name":n,**pin(b),"git_blob_sha":git(b)}for n,b in originals.items()],"actual_native_build":pin(build),"actual_native_report":pin(report)}
 put("PREPARATION_REPORT.json",enc(out));print(json.dumps(out,sort_keys=True),flush=True)
if __name__=="__main__":main()
