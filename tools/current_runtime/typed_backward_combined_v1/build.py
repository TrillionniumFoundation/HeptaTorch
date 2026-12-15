#!/usr/bin/env python3
"""Cold-build the exact combined2043 source with both complete input-image bindings."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import subprocess
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE_SHA = "d2dcab4179fcd712bcffe687687920227e40cc482f738e9a5e70043dc639518b"
COMPOSER_SHA = "1247aef5243e4be49f7fa555c3c4f1052fd90cdcda177424a49e9d52ccbe753b"
UPSTREAM_SHA = "79601f09d129fd3330c46ff1b8ed0750f2fb25539873387a69a0d430a86a15e0"
ARTIFACT_SHA = "780c5256e33b4755d4c39007a0c36618b8e3663af3e25f369fe93d87c657d378"
FUNCTIONS = 2043
UNITS = 37
PREFIX = "hiatbackcombined220"
READERS = {
    "parent2019": ("tests/typed_view_vjp_combined_v1/build_binding.py",
        "14a5f6d453f120ab366374f6b85bc3260b6b262e289767cf5e25c23dbd7150d5"),
    "backward2012": ("tests/typed_backward_leaf_v1/build_binding.py",
        "4813365f5c3a12965079683cc1d9ee039fc84e74cd6a68243afccb3c319f815a"),
}
BACKWARD_SUPPORT_SHA = "d4af0ca0e6291afac38ad732a35b684bf358414d721aafe0f2908e6c35fc0b36"
INPUT_IMAGES = {
    "parent2019": (2019,"0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6",
        "babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"),
    "backward2012": (2012,"0c9f0dc73461d262c95a0536d33f54f3ca4d325b00567161d1053e5c9b5359e5",
        "bf9c52da6b2e01087b8baee838d6c22b1372f2035e7d8e25ab34a1c988061ce2"),
}
COMMON_SHA = "c6c9880b122da65632044173336de67908994b665be27f54fa2862b37c6f2da9"
PINNED = {
    "tests/native_extensions_v3/cold_pair.py": "4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58",
    "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py": "ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de",
    "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865",
    "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta": "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e",
    "tools/current_runtime/linker_input32_v1/portable.py": "ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a",
    "tools/stack_budget/inspect_stack.py": "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92",
}
TOOLS = {
    "compiler": "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",
    "linker": "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417",
}

def need(ok,message):
    if not ok:
        raise ValueError(message)

def read(path,pin=None):
    path=Path(path)
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"ordinary single-link complete input")
    raw=path.read_bytes()
    fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    need(fields(before)==fields(path.lstat()) and len(raw)==before.st_size,"stable complete input")
    need(pin is None or hashlib.sha256(raw).hexdigest()==pin,"complete fixed input: "+str(path))
    return raw

def identity(path):
    raw=read(path)
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def load(path,pin,name):
    path=Path(path)
    raw=read(path,pin)
    module=types.ModuleType(name)
    module.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module

def load_input_reader(role,path):
    path=Path(path).resolve(strict=True)
    need(role in READERS,"one declared complete input reader")
    if role!="backward2012":
        return load(path,READERS[role][1],"combined2043_complete_"+role)
    support_path=path.parent/"support.py"
    support=load(support_path,BACKWARD_SUPPORT_SHA,"combined2043_fixed_backward_support")
    marker=object()
    previous=sys.modules.get("support",marker)
    try:
        sys.modules["support"]=support
        result=load(path,READERS[role][1],"combined2043_complete_backward2012")
        need(result.support is support,"the unchanged reader imports its exact complete support module")
    finally:
        if previous is marker:
            sys.modules.pop("support",None)
        else:
            sys.modules["support"]=previous
    need(identity(support_path)["sha256"]==BACKWARD_SUPPORT_SHA,"whole reader support unchanged")
    return result

def current_inventory(repository,readers):
    repository=Path(repository).resolve(strict=True)
    need(set(readers)==set(READERS),"both complete input-image reader paths")
    readers={k:Path(v).resolve(strict=True) for k,v in readers.items()}
    paths={p for p in HERE.rglob("*") if p.is_file() and p.suffix in (".py",".hepta",".json")}
    paths|={repository/name for name in PINNED}
    paths|=set(readers.values())
    paths.add(readers["backward2012"].parent/"support.py")
    paths.add(repository/"tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py")
    result={str(p):identity(p) for p in sorted(paths)}
    for name,pin in PINNED.items():
        need(result[str(repository/name)]["sha256"]==pin,"complete frozen compiler dependency")
    for role,path in readers.items():
        need(result[str(path)]["sha256"]==READERS[role][1],"complete fixed input-image reader")
    need(result[str(readers["backward2012"].parent/"support.py")]["sha256"]==BACKWARD_SUPPORT_SHA,
         "all actual backward-reader support bytes")
    for name,pin in (("compose.py",COMPOSER_SHA),("upstream.json",UPSTREAM_SHA),("artifact_binding.py",ARTIFACT_SHA)):
        need(result[str(HERE/name)]["sha256"]==pin,"complete frozen combined authoring dependency")
    return result

def bind_inputs(sources,readers):
    need(set(sources)==set(readers)==set(READERS),"both entire input images")
    result={}
    common_sources={}
    for role in ("parent2019","backward2012"):
        source=Path(sources[role]).resolve(strict=True)
        reader_path=Path(readers[role]).resolve(strict=True)
        need(source.name=="runtime.hepta" and source.parent.name=="native","whole actual input native source")
        reader=load_input_reader(role,reader_path)
        bound=reader.bind_current(source.parent/"build.json",source.parent/"heptatorch")
        count,source_pin,native_pin=INPUT_IMAGES[role]
        need(bound["functions"]==count and bound["units"]==37
             and bound["source_sha256"]==source_pin and bound["native_sha256"]==native_pin
             and all(bound.get(k) is True for k in ("complete_build_custody_rechecked",
                 "all_external_build_inputs_rechecked","complete_parent_and_original_source_inverses_rechecked")),
             "complete actual input source, image, artifacts and ancestry")
        outer_path=source.parent.parent/"candidate.json"
        outer_raw=read(outer_path)
        need(dict(bytes=len(outer_raw),sha256=hashlib.sha256(outer_raw).hexdigest())==bound["candidate"],
             "the full input candidate is exactly the bound receipt")
        outer=json.loads(outer_raw)
        common=(Path(outer["parent_build_directory"])/"runtime.hepta").resolve(strict=True)
        common_raw=read(common,COMMON_SHA)
        need(bound["parent_binding"]["functions"]==1988
             and bound["parent_binding"]["source_sha256"]==COMMON_SHA,
             "each complete image binds the same exact1988 ancestry")
        common_sources[role]=(common,common_raw)
        result[role]=dict(source=str(source),reader=str(reader_path),
            reader_sha256=READERS[role][1],binding=bound)
    need(common_sources["parent2019"][1]==common_sources["backward2012"][1],
         "whole common ancestry bytes match across both complete input images")
    common=common_sources["parent2019"][0]
    result["common_parent"]=dict(source=str(common),identity=identity(common),
        both_input_parent_sources={k:str(v[0]) for k,v in common_sources.items()},
        complete_source_equality=True)
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("parent","backward","compiler","linker","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--parent-reader",type=Path,default=ROOT/READERS["parent2019"][0])
    parser.add_argument("--backward-reader",type=Path,default=ROOT/READERS["backward2012"][0])
    parser.add_argument("--repository",type=Path,default=ROOT)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated complete2043 cold build")
    repository=args.repository.resolve(strict=True)
    sources={"parent2019":args.parent.resolve(strict=True),"backward2012":args.backward.resolve(strict=True)}
    readers={"parent2019":args.parent_reader.resolve(strict=True),
             "backward2012":args.backward_reader.resolve(strict=True)}
    inventory=current_inventory(repository,readers)
    specification=json.loads(read(HERE/"upstream.json",UPSTREAM_SHA))
    need(specification["native_build_allowed"] is True
         and specification["backward_source_sha256"]==INPUT_IMAGES["backward2012"][1],
         "corrected explicitly fixed upstream source, without inherited numerical qualification")
    inputs=bind_inputs(sources,readers)
    common=Path(inputs["common_parent"]["source"])
    native_tools={name:getattr(args,name).resolve(strict=True) for name in TOOLS}
    for name,path in native_tools.items():
        need(identity(path)["sha256"]==TOOLS[name],"entire fixed native compiler or linker")
    output=args.output.resolve()
    output.mkdir(parents=True,exist_ok=False)
    partition=repository/"tools/current_runtime/integrated_is_set_to1317_v1"
    def run(path,values):
        subprocess.run([sys.executable,"-I","-S","-B",str(path),*map(str,values)],
                       cwd=repository,check=True)
    run(HERE/"compose.py",["--parent",sources["parent2019"],"--common-parent",common,
        "--backward",sources["backward2012"],"--output",output/"composed"])
    admission=json.loads(read(output/"composed/source-admission.json"))
    need(admission["functions"]==FUNCTIONS and admission["source_sha256"]==SOURCE_SHA
         and admission["complete_parent_inverse"] and admission["complete_original_backward_inverse"]
         and admission["all_retained_VJP_non_dispatch_bodies_unchanged"]
         and admission["all23_imported_nonalias_bodies_unchanged"]
         and admission["unchanged_parent_functions"]==2012
         and admission["automatic_backward_uses_combined216"] is False,
         "exact corrected complete2043 source and both entire source inverses")
    run(partition/"partition_portable.py",["--runtime",output/"composed/aggregate.hepta",
        "--rng",partition/"rng03.hepta","--owners",partition/"owners.hepta",
        "--name","typed-backward-combined2043-v1","--prefix",PREFIX,"--output",output/"source"])
    run(repository/"tools/current_runtime/linker_input32_v1/portable.py",[
        "--manifest",output/"source/manifest.json","--source-root",output/"source",
        "--compiler",native_tools["compiler"],"--linker",native_tools["linker"],
        "--output",output/"native"])
    native_report=json.loads(read(output/"native/build.json"))
    need(native_report["status"]=="PASS_NATIVE_BUILD_ONLY" and native_report["functions"]==FUNCTIONS
         and native_report["units_planned"]==UNITS and native_report["source_sha256"]==SOURCE_SHA
         and native_report["objects_reused"] is False and native_report["all_inputs_unchanged"] is True,
         "fresh full37-unit/2043-function source-cold build")
    artifact_reader=load(HERE/"artifact_binding.py",ARTIFACT_SHA,"complete2043_artifact_reader")
    artifacts=artifact_reader.bind(output/"native",FUNCTIONS,PREFIX,repository)
    derivation=artifact_reader.proof(repository)
    need(len(artifacts["artifacts"])==117 and artifacts["source_sha256"]==SOURCE_SHA
         and artifacts["native_sha256"]==native_report["native_sha256"],
         "all117 actual source/object/stream/tool artifacts")
    need(current_inventory(repository,readers)==inventory,"all complete authoring and reader sources unchanged")
    need(bind_inputs(sources,readers)==inputs,"both complete actual input images and all their ancestors unchanged")
    need(identity(common)==inputs["common_parent"]["identity"],"whole common source unchanged")
    need(artifact_reader.bind(output/"native",FUNCTIONS,PREFIX,repository)==artifacts,
         "all complete current artifacts unchanged after ancestry validation")
    result=dict(schema="heptatorch.typed-backward-combined.cold-build.v1",
        status="PASS_NATIVE_BUILD_ONLY",functions=FUNCTIONS,units=UNITS,
        source_sha256=SOURCE_SHA,native_sha256=native_report["native_sha256"],
        repository=str(repository),source_files=inventory,source_admission=admission,
        input_images=inputs,complete_native_artifacts=artifacts,
        native_artifact_reader_full_inverse=derivation,
        input_native_acceptance_inherited=False,runtime_qualified=False,automatic_backward=False,
        full_pytorch_rewrite_complete=False)
    (output/"candidate.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:result[k] for k in ("schema","status","functions","units","source_sha256",
        "native_sha256","runtime_qualified","automatic_backward")},sort_keys=True),flush=True)

if __name__=="__main__":
    main()
