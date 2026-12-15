#!/usr/bin/env python3
"""Independent complete2012 build/source/117-artifact and1988 ancestry binding."""
import json
from pathlib import Path
import support
SOURCE_SHA="0c9f0dc73461d262c95a0536d33f54f3ca4d325b00567161d1053e5c9b5359e5"
NATIVE_SHA="bf9c52da6b2e01087b8baee838d6c22b1372f2035e7d8e25ab34a1c988061ce2"
BUILDER_SHA="a4f3992d6f275f1888e5b9996855c53bf50d8240a5ed991f1ef7d39f99e622f8"
COMPOSER_SHA="ad8f5034155d744a32bd2649db11be5d9d28c2eff55c0feb1b95382573bf9904"
ARTIFACT_SHA="8bad8f37b88597b097fac5f7c2d4659cd2ffdc5f121a6208bc033508e6173873"
PARENT_READER_SHA="34cc4ec4e7174a19bad1eadeb16ccb7903347c057f43a091d6cba49ce3c66a3e"
def fixed(path,pin,name):
    support.need(support.identity(path)["sha256"]==pin,"whole frozen dependency: "+str(path))
    return support.load(path,name)
def bind_current(build_report,binary):
    report_path=Path(build_report).resolve(strict=True);binary=Path(binary).resolve(strict=True)
    native=report_path.parent
    support.need(report_path==native/"build.json"and binary==native/"heptatorch"and native.name=="native","one complete current build")
    candidate_path=native.parent/"candidate.json";candidate_identity=support.identity(candidate_path)
    candidate=json.loads(candidate_path.read_bytes())
    support.need(candidate["schema"]=="heptatorch.typed-backward-leaf.cold-build.v1"and candidate["status"]=="PASS_NATIVE_BUILD_ONLY"
                 and candidate["source_sha256"]==SOURCE_SHA and candidate["native_sha256"]==NATIVE_SHA
                 and candidate["functions"]==2012 and candidate["units"]==37,"exact2012 complete candidate")
    repository=Path(candidate["repository"]).resolve(strict=True)
    builders=[Path(p)for p in candidate["source_files"]if p.endswith("/tools/current_runtime/typed_backward_leaf_v1/build.py")]
    support.need(len(builders)==1,"one complete exact native builder")
    builder=fixed(builders[0],BUILDER_SHA,"typed220_complete_build_driver")
    inventory=builder.current_inventory(repository)
    support.need(inventory==candidate["source_files"],"all actual authoring/build input bytes rebound")
    parent_path=Path(candidate["parent_build_directory"]).resolve(strict=True)
    parent_reader=fixed(repository/"tests/typed_view_vjp_common_v1/build_binding.py",PARENT_READER_SHA,"typed220_complete1988_ancestry")
    parent=parent_reader.bind_current(parent_path/"build.json",parent_path/"heptatorch")
    support.need(parent==candidate["parent_binding"]and parent["functions"]==1988
                 and parent["source_sha256"]=="c6c9880b122da65632044173336de67908994b665be27f54fa2862b37c6f2da9"
                 and parent["native_sha256"]=="ae1a016f6e356ad330fc0fb95876585026561da8d16fcc98d80c5e347ca4198a","actual complete1988 parent and all ancestry")
    package=builders[0].parent
    composer=fixed(package/"compose.py",COMPOSER_SHA,"typed220_complete_source_inverse")
    source,admission=composer.compose(parent_path/"runtime.hepta")
    support.need(source==(native/"runtime.hepta").read_bytes()and support.sha(source)==SOURCE_SHA
                 and admission==candidate["source_admission"]and admission["complete_parent_inverse"]
                 and admission["unchanged_parent_functions"]==1981,"entire actual HIA and full1988 byte inverse")
    artifacts=fixed(package/"artifact_binding.py",ARTIFACT_SHA,"typed220_complete117_artifacts")
    derivation=artifacts.basis_check(repository);actual=artifacts.bind(native,2012,"hiatback220")
    support.need(actual==candidate["complete_native_artifacts"]and len(actual["artifacts"])==117
                 and derivation==candidate["artifact_reader_derivation"]and derivation["complete_inverse"],"all actual117 native/source/object/stream/tool artifacts")
    support.need(support.identity(binary)["sha256"]==NATIVE_SHA and builder.current_inventory(repository)==inventory
                 and support.identity(candidate_path)==candidate_identity,"complete executable/input/candidate custody unchanged")
    return dict(source_sha256=SOURCE_SHA,native_sha256=NATIVE_SHA,functions=2012,units=37,
        candidate=candidate_identity,build_report=support.identity(report_path),complete_native_artifacts=actual,
        source_files=inventory,source_admission=admission,parent_binding=parent,artifact_reader_derivation=derivation,
        complete_build_custody_rechecked=True,all_external_build_inputs_rechecked=True,
        complete_parent_and_original_source_inverses_rechecked=True,build_reader=support.identity(Path(__file__)))
