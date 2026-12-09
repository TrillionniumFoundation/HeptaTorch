#!/usr/bin/env python3
"""Read both newly executed C8 cold builds with the complete frozen21-object reader."""
import ast
import hashlib
import json
from pathlib import Path
import types
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
ADMISSION=ROOT/"tools/current_runtime/canonical972_admission"
RUNTIME_SHA="7763070f7f0992e4fec0af6095b0378d51141aeacebe8d5230fd40ec3589b6fa"
SOURCE="4abdf7a55b1d9d29c07a1ce3551772b704a7136bc6f66eabf03200aaf502e464"
IMAGE="ef542783cd5532b0aebb13c6ccad29549a9f4ed9185df34fa8a5fabd9cf4e7a5"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,message):
 if not value:raise ValueError(message)
def run(first,second,output):
 raw=(ADMISSION/"runtime.py").read_bytes();need(sha(raw)==RUNTIME_SHA,"exact frozen actual972 reader")
 rt=types.ModuleType("extensions972_actual_build_runtime");rt.__file__=str(ADMISSION/"runtime.py")
 exec(compile(raw,rt.__file__,"exec",dont_inherit=True,optimize=0),rt.__dict__)
 inputs=rt.Inputs();inputs.bind(Path(__file__).resolve());inputs.bind(ADMISSION/"runtime.py",RUNTIME_SHA)
 contract=rt.configuration(inputs.bind);profile=rt.profile(inputs.bind)
 golden=Path(profile["build_directory"])
 previous,proof=rt.bind_actual_build(golden,inputs)
 reader_path=ADMISSION/"qualification.py"
 reader_raw=inputs.bind(reader_path,contract["derived_qualification_sha256"])
 # The manifest spelling is admitted from the exact frozen source, not guessed.
 module_tree=ast.parse(reader_raw)
 nodes=[n for n in module_tree.body if isinstance(n,ast.Assign)
        and any(isinstance(t,ast.Name) and t.id=="PROFILE_PATH" for t in n.targets)]
 need(len(nodes)==1,"one original manifest-role assignment")
 old_line=ast.get_source_segment(reader_raw.decode(),nodes[0])
 new_line="PROFILE_PATH = _extension_actual_manifest"
 need(reader_raw.count(old_line.encode())==1 and new_line.encode() not in reader_raw,"one manifest-role metadata substitution")
 adapted=reader_raw.replace(old_line.encode(),new_line.encode(),1)
 need(adapted.replace(new_line.encode(),old_line.encode(),1)==reader_raw,"complete original21-object reader inverse")
 def definitions(raw):
  return {n.name:ast.get_source_segment(raw.decode(),n) for n in ast.parse(raw).body
          if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 need(definitions(adapted)==definitions(reader_raw),"every complete original reader function unchanged")
 base_manifest=json.loads(inputs.bind(Path(profile["source_manifest"])))
 expected_manifest=json.loads(json.dumps(base_manifest))
 for unit in expected_manifest["units"]:unit["expected_object_sha256"]=profile["object_sha256"][unit["name"]]
 expected_manifest["expected_native_sha256"]=IMAGE
 evidence=Path(output).parent/"two-cold-reader";evidence.mkdir()
 executed_path=evidence/"qualification.py";executed_path.write_bytes(adapted);inputs.bind(executed_path,sha(adapted))
 manifest_role_proof=dict(original_sha256=sha(reader_raw),adapted_sha256=sha(adapted),
  before=old_line,after=new_line,whole_file_inverse_exact=True,all_function_bodies_byte_identical=True,
  original_source_ELF_object_and_every_process_predicate_unchanged=True)
 (evidence/"derivation.json").write_text(json.dumps(manifest_role_proof,sort_keys=True,indent=2)+"\n")
 inputs.bind(evidence/"derivation.json")
 first,second=Path(first).resolve(strict=True),Path(second).resolve(strict=True)
 need(len({first,second,golden})==3 and not first.is_relative_to(second) and not second.is_relative_to(first),
      "two new independent cold output directories")
 builds=[];digests=[]
 for directory in (first,second):
  raw=inputs.bind(directory/"build.json");digest=sha(raw)
  record=json.loads(raw)
  matches=[Path(p) for p,row in record["inputs"].items()
           if Path(p).name=="manifest.json" and row["sha256"]==record["manifest_sha256"]]
  need(len(matches)==1,"one actual source manifest bound by this cold build")
  actual_manifest=matches[0];manifest_raw=inputs.bind(actual_manifest,record["manifest_sha256"])
  need(json.loads(manifest_raw)==(base_manifest if directory==first else expected_manifest),
       "first canonical partition or second partition with all exact expected source/object/ELF pins")
  reader=types.ModuleType("extensions972_actual_cold_reader")
  reader.__dict__.update(__file__=str(reader_path),_extension_actual_manifest=actual_manifest)
  exec(compile(adapted,str(executed_path),"exec",dont_inherit=True,optimize=0),reader.__dict__)
  built=reader.admit_build(directory,inputs.bind,digest)
  need(built==json.loads(raw) and built["status"]=="PASS_NATIVE_BUILD_ONLY"
       and built["source_sha256"]==SOURCE and built["native_sha256"]==IMAGE
       and built["functions"]==built["complete_core_bodies_matched"]==972
       and built["units_planned"]==len(built["units"])==21 and len(built["processes"])==22
       and built["objects_reused"] is False and built["all_inputs_unchanged"] is True,
       "complete actual972/21/22 independent compilation receipts")
  need(built["units"]==previous["units"],"every compilation unit agrees with the frozen canonical972 profile")
  builds.append(built);digests.append(digest)
 paths=["runtime.hepta","heptatorch"]
 for unit in previous["units"]:paths.extend((unit["name"]+".hepta",unit["name"]+".o"))
 need(len(paths)==len(set(paths))==44,"all aggregate/ELF/unit source/object entities")
 compared=[]
 for name in paths:
  a,b,g=(directory/name for directory in (first,second,golden))
  ra,rb,rg=inputs.bind(a),inputs.bind(b),inputs.bind(g)
  need(ra==rb==rg,"complete bytes equal for every actual entity: "+name)
  need(len({(p.stat().st_dev,p.stat().st_ino) for p in (a,b,g)})==3,"three distinct physical files: "+name)
  compared.append(dict(name=name,bytes=len(ra),sha256=sha(ra),independent_file_identity=True,complete_bytes_equal=True))
 need(inputs.recheck(),"all physical build, source, object, native tool and process inputs remain unchanged")
 report=dict(schema="heptatorch.canonical972.extensions-two-cold.v1",
  status="PASS_TWO_FRESH_EXTENSION_COLD_BUILDS",source_sha256=SOURCE,native_sha256=IMAGE,
  functions=972,units=21,native_tool_processes=44,first_build_sha256=digests[0],second_build_sha256=digests[1],
  first_directory=str(first),second_directory=str(second),frozen_profile_directory=str(golden),
  original_complete_reader_derivation=proof,manifest_role_derivation=manifest_role_proof,
  full_byte_comparisons=compared,inputs=inputs.records,
  all_inputs_unchanged=True,objects_reused=False,numerical_qualification_transferred=False,
  native_runtime_executed_by_this_reader=False,Torch_executed=False,compiler_executed_by_this_reader=False)
 with Path(output).open("x") as stream:stream.write(json.dumps(report,sort_keys=True,indent=2)+"\n")
 return report
