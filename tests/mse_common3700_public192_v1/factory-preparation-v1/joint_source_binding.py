#!/usr/bin/env python3
"""Bind the complete joint source to its real cold source request and physical ancestors."""
import hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE={"bytes":11900763,"sha256":"e9f1ce5fedf32ec56eedc73687686afeffeee02e78b4f614f9e4d48665b8cb03"}
PARENT={"bytes":11877133,"sha256":"24e1539a478c9a4c5409392c2e0bd775bb5532cb352d20193488f7ff9d4d3de3"}
PARENT_PROOF={"bytes":691935,"sha256":"4e1273fadb2758b5023cec62378ab0fa5caa5b75563dca0c1211787df14c8870"}
COLD_MANIFEST={"bytes":2580,"sha256":"8eaacf34b84e081edfb1dde43e460a38c2fd91fa19597ca8f4bb7152415030d2"}
JOINT_ADMISSION={"bytes":16239,"sha256":"3c3e3bfc9ec5b9005ec2e48a21b8ef29a7342b0dafa9fcd12117931d02b700a3"}
ADAM_ADMISSION={"bytes":8903,"sha256":"e52d0b0e2734d0b193b64af51625bfd9716063392a93ce187631c0777f90113c"}
SOURCE_FLAGS=("--parent","--basis-package","--actual-parent","--adam-package","--mse-package","--output")
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value
def admit(build,capture,*,source_proof=None):
 build=Path(build);coldroot=build.parent/"package"
 need(build.is_absolute() and build.resolve()==build,"explicit complete actual cold root")
 cmraw=capture(coldroot/"native-source-manifest.json",COLD_MANIFEST);manifest=json.loads(cmraw)
 need(manifest["source"]==SOURCE and manifest["functions"]==3700 and manifest["source_input_count"]==5,"whole fixed joint cold source manifest")
 expected={**manifest["files"],"native-source-manifest.json":COLD_MANIFEST}
 paths=list(coldroot.rglob("*"))
 need(len(expected)==16 and all(not p.is_symlink() for p in paths) and
      {p.relative_to(coldroot).as_posix() for p in paths if p.is_file()}==set(expected),"entire closed16 cold source package")
 for name,wanted in expected.items():
  rel=Path(name);need(not rel.is_absolute() and ".." not in rel.parts and rel.as_posix()==name,"ordinary complete cold member")
  capture(coldroot/rel,wanted);need(stat.S_IMODE((coldroot/rel).stat().st_mode)==0o644,"unchanged frozen0644 source mode")
 for local,remote,wanted in (("joint_source_admission.py","source_admission.py",JOINT_ADMISSION),
                             ("basis-adam-source-admission.py","basis-adam-source-admission.py",ADAM_ADMISSION)):
  need(capture(HERE/local,wanted)==capture(coldroot/remote,wanted),"whole observer source reader equals actual cold reader")
 request=json.loads(capture(build/"build/processes/source/request.json"))
 argv=request["argv"]
 need(type(argv) is list and len(argv)==17 and all(type(x) is str for x in argv) and
      argv[1:4]==["-I","-S","-B"] and Path(argv[0]).resolve()==Path(sys.executable).resolve() and
      argv[4]==str(coldroot/"source-package/compose.py") and tuple(argv[5::2])==SOURCE_FLAGS and
      request["cwd"]==str(build/"build") and request["timeout_seconds"]==1200,"whole unchanged actual source phase request")
 arguments={name:Path(value) for name,value in zip(argv[5::2],argv[6::2])}
 need(all(p.is_absolute() and p.resolve()==p for p in arguments.values()) and arguments["--output"]==build/"build/source",
      "all six canonical physical source arguments")
 source=build/"build/source";raw=capture(source/"source-admission.json",source_proof);document=json.loads(raw)
 need(encoded(document)==raw and document["source"]==SOURCE,"entire canonical joint source proof")
 helper=load(HERE/"joint_source_admission.py","mse192_joint3700_complete_admission")
 original,physical=helper.admit(source,coldroot/"source-package",arguments["--basis-package"],
      arguments["--adam-package"],arguments["--mse-package"],capture,
      saved_parent=arguments["--parent"],actual_parent=arguments["--actual-parent"])
 need(physical["status"]=="PASS_COMPLETE_PHYSICAL3700_AND_UNCHANGED_PARENT_ADMISSION" and
      physical["source"]==SOURCE and physical["source_proof"]==pin(raw) and
      physical["source_population_counts"]=={"focused":5,"basis_native":364,"Adam":12,"MSE":25} and
      physical["all_package_directories_closed"] and physical["all_frozen_source_modes_0644"] and
      physical["all_full_inputs_reread"] and physical["original3675_builder_gate_still_required"] and
      not physical["new_native_built"] and not physical["numerical_qualification_transferred"],
      "complete physical joint and unchanged ancestor source admission")
 parent=document["complete_Adam_source_proof"]["complete_original_common3692_source_proof"]
 need(pin(encoded(parent))==PARENT_PROOF and parent["source"]==PARENT and parent["functions"]==3692 and
      document["complete_original_parent_proof_identity"]==PARENT_PROOF,"whole original common691935-byte proof retained")
 need(original["source"]==helper.COMMON and original["functions"]==3675 and
      physical["complete_original_Adam_and_parent_admission"]["complete_original_source_admission"]["all353_inputs_reread"],
      "entire original3675 result and all353 current ancestor inputs")
 return document,parent,physical,arguments["--basis-package"]
