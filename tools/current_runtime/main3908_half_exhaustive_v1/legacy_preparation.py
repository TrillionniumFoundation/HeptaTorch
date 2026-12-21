"""Build only the fixed861 predecessor for its unchanged historical refusal obligations."""
from pathlib import Path
import sys
import common as C

COMPILER="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER="761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e"
def admit(env,parent,directory):
    parent=Path(parent);directory=Path(directory);inputs=env["inputs"]
    parent_raw=inputs.bind(parent,C.PARENT858)
    source=inputs.bind(directory/"runtime.hepta",C.PREDECESSOR861)
    projections={}
    for family in ("tanh","sigmoid","exp"):
        original=C.module(env,env["producer"]/("tools/current_runtime/half_"+family)/"project.py",
                          "complete_half_original_predecessor_"+family)
        projections[family]=original.verify(parent_raw,source,old=True)
        C.need(projections[family]["functions"]==861 and projections[family]["source_sha256"]==C.PREDECESSOR861,
               "same complete historical861 original predecessor for all three refusal populations")
    original=C.module(env,env["producer"]/"tools/current_runtime/unified_cpu/qualify.py",
                      "complete_half_original_predecessor_build_admission")
    built,proof=original.admit_build(env["producer"],directory)
    C.need(built["source_sha256"]==C.PREDECESSOR861 and built["functions"]==861
           and len(built["units"])==16 and built["compiler_sha256"]==COMPILER and built["linker_sha256"]==LINKER
           and built["objects_reused"] is False and built["all_inputs_unchanged"] is True,
           "original16 predecessor build remains separate from current64")
    inputs.bind(directory/"heptatorch",built["native_sha256"])
    admitted_inputs={}
    for path,raw in proof.items():
        C.need(inputs.bind(path)==raw,"whole raw input returned by unchanged predecessor admission")
        admitted_inputs[str(Path(path).absolute())]=inputs.rows[str(Path(path).absolute())]
    return dict(schema="heptatorch.complete-half.original861-predecessor-admission.v1",
        source_sha256=C.PREDECESSOR861,native_sha256=built["native_sha256"],objects=16,
        complete_original_build=built,complete_original_admission_inputs=admitted_inputs,
        original_raw_input_bodies_retained_at_original_paths=True,complete_original_projections=projections,
        historical72_per_family=True,current_image_qualified=False)
def prepare(env,prepared,output,invoke):
    prepared=Path(prepared);output=Path(output)
    parent=prepared/"candidate/aggregate.hepta"
    compiler=prepared/"inputs/stack-module-compiler";linker=prepared/"inputs/generator-session-linker"
    for path,pin in ((parent,C.PARENT858),(compiler,COMPILER),(linker,LINKER)):
        env["inputs"].bind(path,pin)
    core=[str(Path(sys.executable).resolve(strict=True)),"-I","-S","-B"]
    project=env["producer"]/"tools/current_runtime/half_tanh/project.py"
    builder=env["producer"]/"tools/current_runtime/build.py"
    processes=[]
    processes.append(invoke("historical-predecessor-project",core+[str(project),"--parent-source",str(parent),
        "--predecessor","--output",str(output)],1800))
    processes.append(invoke("historical-predecessor-build",core+[str(builder),"--manifest",str(output/"source/manifest.json"),
        "--source-root",str(output/"source"),"--compiler",str(compiler),"--linker",str(linker),
        "--output",str(output/"native")],1800))
    proof=admit(env,parent,output/"native")
    C.save(output/"complete-predecessor-admission.json",proof)
    return dict(parent_source=str(parent),build=str(output/"native"),proof=proof,processes=processes,
        compilation_for_historical_refusals_only=True,current_image_rebuilt=False)
