#!/usr/bin/env python3
"""Recover the original ABI3 compiler-target linker source from complete fixed bridge authoring."""
from pathlib import Path,PurePosixPath
from types import FunctionType
import argparse,ast,hashlib,importlib.util,io,json,lzma,os,stat,sys,tarfile,time
sys.dont_write_bytecode=True
PINS={
 "controls/RECOVER_ORIGINAL_ABI3_COMPILER_SOURCE.py":(8947,"58b9cc2f545a7cbb2989acd67fe340df1c2932a79dbe1676e2cffc8d10fda48b"),
 "controls/FIXED_UPSTREAM36.json":(8491,"5c1fa8e7af297231c602c5580ece2dab87434812e002a456ac08aa5301d64871"),
 "fixed-heptatorch/tools/stack_budget/adapt.py":(19026,"34dd29a5304383d32f3626cbb058321689f3c263053c848000277ee6f7c480e4"),
 "fixed-heptatorch/tools/stack_budget/startup.py":(6007,"89e57b1da4b00e239a456595d88d7bd9a83cfad22ff4d2584a5ea584f3cb460a"),
 "fixed-heptatorch/tools/stack_budget/profile.json":(12361,"c09ea156d0c5f52c4e71ed2dd8d5457acb34339575b174fcb8ca993d633bbcd3"),
}
ARCHIVE=(292156,"9a8b8c92b1745ac5e27272cb711ff08f79595f79d37873e99c79764fd5014641")
def sha(b):return hashlib.sha256(b).hexdigest()
def module(path,raw,name):
 m=importlib.util.module_from_spec(importlib.util.spec_from_loader(name,loader=None));m.__file__=str(path)
 exec(compile(raw,str(path),"exec",dont_inherit=True),m.__dict__);return m
def main():
 started=time.monotonic();cpu=time.process_time();p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("--root",type=Path,required=True);p.add_argument("--bootstrap-capsule",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 root=a.root.resolve(strict=True);out=a.output.absolute();assert not out.exists();out.mkdir(parents=True)
 rr=(root/"controls/RECOVER_ORIGINAL_ABI3_COMPILER_SOURCE.py").read_bytes()
 assert (len(rr),sha(rr))==PINS["controls/RECOVER_ORIGINAL_ABI3_COMPILER_SOURCE.py"]
 R=module(root/"controls/RECOVER_ORIGINAL_ABI3_COMPILER_SOURCE.py",rr,"fixed_complete_physical_reader")
 bound={};raw={}
 for rel,want in PINS.items():raw[rel],bound[rel]=R.read(root/rel,want)
 own_raw,own=R.read(Path(__file__).resolve());archive,archive_pin=R.read(a.bootstrap_capsule.resolve(strict=True),ARCHIVE)
 dec=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=268435456)
 tarraw=dec.decompress(archive,max_length=4194304)
 assert dec.eof and not dec.unused_data and len(tarraw)<=4194304
 members={};census=[]
 with tarfile.open(fileobj=io.BytesIO(tarraw),mode="r:") as t:
  infos=t.getmembers();assert len(infos)==12
  for info in infos:
   n=PurePosixPath(info.name)
   assert n.as_posix()==info.name and not n.is_absolute() and ".." not in n.parts and "\\" not in info.name
   assert info.isfile() and info.name not in members
   f=t.extractfile(info);b=f.read();assert len(b)==info.size and f.read()==b""
   members[info.name]=b;census.append({"path":info.name,**R.pin(b),"mode":info.mode})
 manifest=json.loads(members["manifest.json"])
 assert set(manifest["files"])==set(members)-{"manifest.json"} and manifest["file_count"]==11
 for n,row in manifest["files"].items():
  b=members[n];assert (len(b),sha(b))==(row["bytes"],row["sha256"]),n
  assert next(x["mode"] for x in census if x["path"]==n)==row["mode"]
 assert (len(members["provenance/bridge-authoring.txt"]),sha(members["provenance/bridge-authoring.txt"]))==(51303,"56faa796108b722509d79ef0be1ecd24786ead34b059bc616b9b5a320e3589b0")
 assert sha(members["provenance/bridge-source.hepta"])=="fc5536d1b501484e88b1db4db3cad3ca56d239e10bb76ac8d0b3c6e16fe80272"
 inputs=out/"fixed-bootstrap";inputs.mkdir()
 for name in ["manifest.json","compiler","bridge","provenance/bridge-authoring.txt","provenance/bridge-source.hepta"]:
  path=inputs/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(members[name])
 index=json.loads(raw["controls/FIXED_UPSTREAM36.json"]);assert len(index["files"])==36
 for row in index["files"]:
  rel="fixed-upstream/"+row["path"];b,q=R.read(root/rel,(row["bytes"],row["sha256"]));assert q["git_blob_sha"]==row["git_blob_sha"];bound[rel]=q
 sys.path.insert(0,str(root/"fixed-upstream"))
 from tools import generate_hia_selfhost as compiler_generator
 from tools import generate_hia_elf_linker as linker_generator
 from tools import generate_hia_native_filter as filter_generator
 from hepta.hia_agent_assembly import render_assembly,assemble_program
 startup=module(root/"fixed-heptatorch/tools/stack_budget/startup.py",raw["fixed-heptatorch/tools/stack_budget/startup.py"],"original_guarded_filter_startup")
 expected=json.loads(raw["fixed-heptatorch/tools/stack_budget/profile.json"])["linkers"]["compiler"]
 prefix,hole,startup_facts,startup_authoring=startup.filter_prefix(filter_generator,8388608,2097152,1048576)
 assert sha(prefix)==expected["startup_prefix_sha256"] and sha(startup_authoring.encode())==expected["startup_authoring_sha256"]
 assert hole==478 and expected["call_holes"]==[["entry",hole,88]]
 text=members["provenance/bridge-authoring.txt"].decode();old=text
 nodes={n.name:n for n in ast.parse(text).body};assert len(nodes)==44
 old_header=ast.get_source_segment(text,nodes["headers"])
 header=["def headers(o:mutbuf, w:mutbuf) -> u64:"]
 for offset in range(0,len(prefix),8):
  part=prefix[offset:offset+8];header += [f'    write(o, {offset}, {int.from_bytes(part,"little")}, {len(part)})']
 header += ["    put(o, 96, get(w, 64))","    put(o, 104, get(w, 64))",f"    write(o, {hole}, get(w, 88) - {hole+4}, 4)","    return 0"]
 replacement="\n".join(header)
 assert text.count(old_header)==1;text=text.replace(old_header,replacement)
 old_magic=str(int.from_bytes(b"HIASTKL1","little"));new_magic=str(int.from_bytes(b"HIASTKC1","little"))
 assert text.count(old_magic)==1;text=text.replace(old_magic,new_magic)
 precheck={"candidate_authoring":R.pin(text.encode()),"expected_authoring_sha256":expected["authoring_sha256"],
           "startup_prefix":R.pin(prefix),"startup_authoring":R.pin(startup_authoring.encode())}
 R.write_json(out/"PRECHECK.json",precheck)
 assert sha(text.encode())==expected["authoring_sha256"],precheck
 original_adapter=raw["fixed-heptatorch/tools/stack_budget/adapt.py"].decode()
 selected=next(n for n in ast.parse(original_adapter).body if isinstance(n,ast.FunctionDef) and n.name=="linker_document")
 exact_helper=ast.get_source_segment(original_adapter,selected)
 env={"__builtins__":__builtins__,"ast":ast,"compiler_generator":compiler_generator,"linker_generator":linker_generator}
 exec(compile(exact_helper,str(root/"fixed-heptatorch/tools/stack_budget/adapt.py")+"::linker_document","exec"),env)
 old_doc,old_names=env["linker_document"](old,"stack_budget_linker")
 old_hia=render_assembly(old_doc).encode();first,rest=old_hia.split(b"\n",1)
 assert first+b"\nexports(f0)\n"+rest==members["provenance/bridge-source.hepta"]
 doc,names=env["linker_document"](text,"stack_budget_linker");hia=render_assembly(doc).encode()
 assert sha(hia)==expected["source_sha256"] and names==old_names
 assert assemble_program(hia).as_dict()==doc
 count={"functions":len(doc["functions"]),"blocks":sum(len(f["blocks"]) for f in doc["functions"]),
        "instructions":sum(len(b["ops"]) for f in doc["functions"] for b in f["blocks"]),
        "source_bytes":len(hia),"maximum_block_parameters":max(len(b["params"]) for f in doc["functions"] for b in f["blocks"])}
 assert count==expected["structure"]
 new_nodes={n.name:n for n in ast.parse(text).body};assert list(nodes)==list(new_nodes)
 changed=[n for n in nodes if ast.get_source_segment(old,nodes[n])!=ast.get_source_segment(text,new_nodes[n])]
 assert changed==["link","headers"],changed
 inverse=text.replace(new_magic,old_magic).replace(replacement,old_header)
 assert inverse==old
 target=out/"compiler-linker";target.mkdir()
 (target/"authoring.txt").write_text(text);(target/"source.hepta").write_bytes(hia)
 (target/"functions.json").write_text(json.dumps(names,indent=2)+"\n")
 (target/"startup-prefix.bin").write_bytes(prefix);(target/"startup-authoring.txt").write_text(startup_authoring)
 relation={"schema":"heptatorch.original.compiler-target-linker.complete-source-recovery.v1",
           "complete_bridge_authoring":old,"complete_original_compiler_target_authoring":text,
           "complete_original_compiler_target_HIA":hia.decode(),"changed_functions":changed,
           "exact_header_replacement":{"old":old_header,"new":replacement},"exact_magic_replacement":{"old":old_magic,"new":new_magic},
           "whole_inverse_to_bridge_equal":True,"whole_original_profile_source_and_authoring_equal":True,
           "whole42_other_functions_byte_identical":True,"original_linker_document_helper":exact_helper,"expected":expected,
           "old_bridge_as_authored_reconstructed_exactly_including_exports":True,"target_workspace_bytes":2097152,
           "this_is_original_tool_recovery_not_a_limit_increase":True,"native_executed":False}
 rp=R.write_json(out/"COMPLETE_SOURCE_RELATION.json",relation)
 for rel,row in bound.items():_,current=R.read(root/rel);assert current==row
 _,current=R.read(a.bootstrap_capsule.resolve());assert current==archive_pin
 _,current=R.read(Path(__file__).resolve());assert current==own
 up=(root/"fixed-upstream").resolve();loaded={}
 for m in tuple(sys.modules.values()):
  name=getattr(m,"__file__",None)
  if name:
   path=Path(name).resolve()
   if path.is_relative_to(up):
    rel="fixed-upstream/"+path.relative_to(up).as_posix();_,row=R.read(path);assert row==bound[rel];loaded[rel]=row
 outputs={}
 for path in sorted(out.rglob("*")):
  if path.is_file():_,q=R.read(path);outputs[path.relative_to(out).as_posix()]=q
 report={"schema":"heptatorch.original.compiler-target-linker.source-only.v1","status":"PASS","controller":own,"inputs_before_after":bound,
         "complete_bootstrap_archive":archive_pin,"complete_archive_members":census,"strict_single_XZ_EOF":True,"loaded_upstream":loaded,
         "outputs":outputs,"complete_source_relation":rp,"source":R.pin(hia),"authoring":R.pin(text.encode()),"structure":count,
         "native_executed":False,"new_compiler_qualified":False,"whole_pytorch_rewrite_complete":False,
         "elapsed_seconds":time.monotonic()-started,"process_CPU_seconds":time.process_time()-cpu}
 report_pin=R.write_json(out/"REPORT.json",report);print(json.dumps({"status":"PASS","report":report_pin,"original_compiler_linker_source":R.pin(hia)},sort_keys=True))
if __name__=="__main__":main()
