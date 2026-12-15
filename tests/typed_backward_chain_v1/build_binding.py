#!/usr/bin/env python3
"""Independent complete2069 build/source/120-artifact and2043 ancestry binding."""
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import support
SOURCE_SHA="3ccf2f4fe3d65179213d76ce161c9f3be2df52baffc017bbac2ec763f18f5296"
NATIVE_SHA=None  # Exact ELF comes from the fully rebound complete source-cold artifacts, never a parent ELF.
BUILDER_SHA="200fb9021b57a868c9d4ca28d4651e0f0e517f974adc36077ea697c87d8eb317"
COMPOSER_SHA="32ff9c7b50db1669056c02f490c1b3f41cc34a30d573cb852508dccb9ea87823"
ARTIFACT_SHA="5625e696bb5ca77f86535eb17da264f4ae8afe412cac6b8ab1b0234a99826bcf"
PARENT_READER_SHA="e1a415409fe79cf39254e6e8ec4d66ff7933136d7487ebc94603be98f75cfe18"
def fixed(path,pin,name):
    support.need(support.identity(path)["sha256"]==pin,"whole frozen dependency: "+str(path))
    return support.load(path,name)
def bind_current(build_report,binary):
    report_path=Path(build_report).resolve(strict=True);binary=Path(binary).resolve(strict=True)
    native=report_path.parent
    support.need(report_path==native/"build.json"and binary==native/"heptatorch"and native.name=="native","one complete current build")
    candidate_path=native.parent/"candidate.json";candidate_identity=support.identity(candidate_path)
    candidate=json.loads(candidate_path.read_bytes())
    native_sha=support.identity(binary)["sha256"]
    support.need(NATIVE_SHA is None or native_sha==NATIVE_SHA,"selected exact complete source-cold ELF")
    support.need(candidate["schema"]=="heptatorch.typed-backward-chain.cold-build.v1"and candidate["status"]=="PASS_NATIVE_BUILD_ONLY"
                 and candidate["source_sha256"]==SOURCE_SHA and candidate["native_sha256"]==native_sha
                 and candidate["functions"]==2069 and candidate["units"]==38,"exact2069 complete candidate")
    repository=Path(candidate["repository"]).resolve(strict=True)
    builders=[Path(p)for p in candidate["source_files"]if p.endswith("/tools/current_runtime/typed_backward_chain_v1/build.py")]
    support.need(len(builders)==1,"one complete exact native builder")
    builder=fixed(builders[0],BUILDER_SHA,"typed221_complete_build_driver")
    inventory=builder.current_inventory(repository)
    support.need(inventory==candidate["source_files"],"all actual authoring/build input bytes rebound")
    parent_path=Path(candidate["parent_build_directory"]).resolve(strict=True)
    parent_reader=fixed(repository/"tests/typed_backward_combined_v1/build_binding.py",PARENT_READER_SHA,"typed221_complete2043_ancestry")
    parent=parent_reader.bind_current(parent_path/"build.json",parent_path/"heptatorch")
    support.need(parent==candidate["parent_binding"]and parent["functions"]==2043
                 and parent["source_sha256"]=="d2dcab4179fcd712bcffe687687920227e40cc482f738e9a5e70043dc639518b"
                 and parent["native_sha256"]=="0fb77e7ed6e2f275782da4ccffc0aa83522c798171a8069f72bc188527e0b6fd","actual complete2043 parent and all ancestry")
    package=builders[0].parent
    composer=fixed(package/"compose.py",COMPOSER_SHA,"typed221_complete_source_inverse")
    source,admission=composer.compose(parent_path/"runtime.hepta")
    support.need(source==(native/"runtime.hepta").read_bytes()and support.sha(source)==SOURCE_SHA
                 and admission==candidate["source_admission"]and admission["complete_parent_inverse"]
                 and admission["unchanged_parent_functions"]==2039 and admission["complete_previous_source_inverse"]
                 and admission["previous_source_inverse"]["sha256"]=="3b58cab4fad1793e15bbd62815c35ec44884972f6656598db9e404fa7b910604",
                 "entire actual HIA, full2043 inverse and whole prior2067 inverse")
    artifacts=fixed(package/"artifact_binding.py",ARTIFACT_SHA,"typed221_complete120_artifacts")
    derivation=artifacts.basis_check(repository);actual=artifacts.bind(native,2069,"hiatback221")
    support.need(actual==candidate["complete_native_artifacts"]and len(actual["artifacts"])==120
                 and derivation==candidate["artifact_reader_derivation"]and derivation["complete_inverse"],"all actual120 native/source/object/stream/tool artifacts")
    support.need(support.identity(binary)["sha256"]==native_sha and builder.current_inventory(repository)==inventory
                 and support.identity(candidate_path)==candidate_identity,"complete executable/input/candidate custody unchanged")
    return dict(source_sha256=SOURCE_SHA,native_sha256=native_sha,functions=2069,units=38,
        candidate=candidate_identity,build_report=support.identity(report_path),complete_native_artifacts=actual,
        source_files=inventory,source_admission=admission,parent_binding=parent,artifact_reader_derivation=derivation,
        complete_build_custody_rechecked=True,all_external_build_inputs_rechecked=True,
        complete_parent_and_original_source_inverses_rechecked=True,build_reader=support.identity(Path(__file__)))

def pair(first,second):
    first=Path(first).resolve(strict=True);second=Path(second).resolve(strict=True)
    support.need(first!=second,"two separate source-cold builds")
    a=bind_current(first/"build.json",first/"heptatorch")
    b=bind_current(second/"build.json",second/"heptatorch")
    support.need(a["native_sha256"]==b["native_sha256"],"both independently built source-cold ELF identities")
    outer=json.loads((first.parent/"candidate.json").read_bytes())
    builders=[Path(x)for x in outer["source_files"]if x.endswith("/tools/current_runtime/typed_backward_chain_v1/build.py")]
    module=fixed(builders[0].parent/"artifact_binding.py",ARTIFACT_SHA,"typed221_pair_all120")
    raw_pair=module.check(first,second,2069,"hiatback221")
    support.need(raw_pair["compared_files"]==120 and raw_pair["actual_artifacts_compared_byte_for_byte"]and raw_pair["shared_artifact_inodes_rejected"],"all120 actual independent artifact bytes")
    return dict(schema="heptatorch.typed-backward221.complete-cold-pair.v1",status="PASS_COMPLETE2069_SOURCE_COLD_PAIR",
        first=a,second=b,complete_raw_pair=raw_pair,source_sha256=SOURCE_SHA,native_sha256=a["native_sha256"],
        source_cold_identity_not_runtime_qualification=True,native_executed=False,full_pytorch_rewrite_complete=False)
if __name__=="__main__":
    import argparse,sys
    p=argparse.ArgumentParser(description=__doc__)
    for n in("first","second","output"):p.add_argument("--"+n,type=Path,required=True)
    a=p.parse_args();support.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated complete binding")
    r=pair(a.first,a.second);support.dump(a.output,r)
    print(json.dumps({k:r[k]for k in("status","source_sha256","native_sha256","native_executed")},sort_keys=True))
