#!/usr/bin/env python3
"""Independent complete2067 build/source/117-artifact and2043 ancestry binding."""
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import support
SOURCE_SHA="9cf77ddb76d73679d8cfe2c43897425cce6c28a810b8f56702242af97db4a137"
NATIVE_SHA=None  # Exact ELF comes from the fully rebound complete source-cold artifacts, never a parent ELF.
BUILDER_SHA="fa7370776f27341709807be6b90db2ca0de189906023834f05beb11fa81b2348"
COMPOSER_SHA="8a1236185604bdfc6c868cad2903dd356ff419eaddc1950254427f5f3e562e93"
ARTIFACT_SHA="897e70225674a22eca009be68a780bcb94218dbf9b3850746f0d6d8f4f20ab20"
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
                 and candidate["functions"]==2067 and candidate["units"]==37,"exact2067 complete candidate")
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
                 and admission["unchanged_parent_functions"]==2040,"entire actual HIA and full2043 byte inverse")
    artifacts=fixed(package/"artifact_binding.py",ARTIFACT_SHA,"typed221_complete117_artifacts")
    derivation=artifacts.basis_check(repository);actual=artifacts.bind(native,2067,"hiatback221")
    support.need(actual==candidate["complete_native_artifacts"]and len(actual["artifacts"])==117
                 and derivation==candidate["artifact_reader_derivation"]and derivation["complete_inverse"],"all actual117 native/source/object/stream/tool artifacts")
    support.need(support.identity(binary)["sha256"]==native_sha and builder.current_inventory(repository)==inventory
                 and support.identity(candidate_path)==candidate_identity,"complete executable/input/candidate custody unchanged")
    return dict(source_sha256=SOURCE_SHA,native_sha256=native_sha,functions=2067,units=37,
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
    module=fixed(builders[0].parent/"artifact_binding.py",ARTIFACT_SHA,"typed221_pair_all117")
    raw_pair=module.check(first,second,2067,"hiatback221")
    support.need(raw_pair["compared_files"]==117 and raw_pair["actual_artifacts_compared_byte_for_byte"]and raw_pair["shared_artifact_inodes_rejected"],"all117 actual independent artifact bytes")
    return dict(schema="heptatorch.typed-backward221.complete-cold-pair.v1",status="PASS_COMPLETE2067_SOURCE_COLD_PAIR",
        first=a,second=b,complete_raw_pair=raw_pair,source_sha256=SOURCE_SHA,native_sha256=a["native_sha256"],
        source_cold_identity_not_runtime_qualification=True,native_executed=False,full_pytorch_rewrite_complete=False)
if __name__=="__main__":
    import argparse,sys
    p=argparse.ArgumentParser(description=__doc__)
    for n in("first","second","output"):p.add_argument("--"+n,type=Path,required=True)
    a=p.parse_args();support.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated complete binding")
    r=pair(a.first,a.second);support.dump(a.output,r)
    print(json.dumps({k:r[k]for k in("status","source_sha256","native_sha256","native_executed")},sort_keys=True))
