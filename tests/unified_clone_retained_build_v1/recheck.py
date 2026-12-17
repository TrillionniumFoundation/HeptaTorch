#!/usr/bin/env python3
"""Read all original cold products and independently reconstruct every source stage."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ORIGINAL=HERE/"basis-build-reader.py"
EDITS=HERE/"build-reader-edits.json"
REPLAY=HERE/"source_replay.py"
ORIGINAL_SHA="58970eb3579627f593f50917a94b549f597843b4b3354b4913347e4e393ccb4c"
REPLAY_SHA="a0bbf31eb26e68c6d6c7391e7ee2a538de26933a9ee281ba8cff625d4136ecd0"
SOURCE="f1ba50912c3c28fce27fbc88eaa1748b37e877623a4f36e8522d7a03cf4674b0"
NATIVE="2226d7758eb6f025c7513e53d03bbc211a85c9851cd1590bddfe1dfa0f6f0519"
STATUS="PASS_COMPLETE_UNIFIED_CLONE_RETAINED_BUILD_RECORD_RECHECK"

def need(value,message):
    if not value:raise ValueError(message)

def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def verify_replay_inverse():
    parent=HERE/"basis-source-replay.py";recipe=HERE/"source-replay-edits.json"
    original,recipe_raw=parent.read_bytes(),recipe.read_bytes();specification=json.loads(recipe_raw)
    need(identity(original)["sha256"]=="250a08b945a4721fb0e4592be0e2345a942893c92ac192b889c9623ca0fa8104"
         and specification["original_sha256"]==identity(original)["sha256"],"entire original complete source replay")
    source=original
    for change in specification["edits"]:
        before,after=change["before"].encode(),change["after"].encode()
        need(before and after and before!=after and source.count(before)==change["count"]
             and after not in source,"whole counted source replay transformation")
        source=source.replace(before,after)
    inverse=source
    for change in reversed(specification["edits"]):
        before,after=change["before"].encode(),change["after"].encode()
        need(inverse.count(after)==change["count"],"whole source replay inverse count")
        inverse=inverse.replace(after,before)
    need(inverse==original and source==REPLAY.read_bytes()
         and identity(source)["sha256"]==REPLAY_SHA==specification["derived_sha256"],
         "entire source replay regenerated and its original recovered")
    need(parent.read_bytes()==original and recipe.read_bytes()==recipe_raw,"source replay basis and recipe unchanged")
    return dict(original=identity(original),edits=identity(recipe_raw),derived=identity(source),complete_original_inverse=True)

def derive():
    original,edits,replay=ORIGINAL.read_bytes(),EDITS.read_bytes(),REPLAY.read_bytes()
    replay_inverse=verify_replay_inverse()
    need(identity(original)["sha256"]==ORIGINAL_SHA and identity(replay)["sha256"]==REPLAY_SHA,
         "whole fixed original reader and independent source replay")
    specification=json.loads(edits)
    need(specification["original_sha256"]==ORIGINAL_SHA,"whole original reader identity")
    source=original
    for edit in specification["edits"]:
        before,after=edit["before"].encode(),edit["after"].encode()
        need(before and after and source.count(before)==edit["count"] and after not in source,
             "complete counted reader source edit")
        source=source.replace(before,after)
    inverse=source
    for edit in reversed(specification["edits"]):
        before,after=edit["before"].encode(),edit["after"].encode()
        need(inverse.count(after)==edit["count"],"complete counted reader source inverse")
        inverse=inverse.replace(after,before)
    need(inverse==original and identity(source)["sha256"]==specification["derived_sha256"],
         "whole original paired product reader restored exactly")
    ast.parse(source);compile(source,str(HERE/"derived-reader.py"),"exec")
    namespace={"__name__":"heptatorch_unified_native_complete_reader","__file__":str(HERE/"recheck.py"),
        "ORIGINAL_READER_PATH":str(ORIGINAL),"READER_EDITS_PATH":str(EDITS),"SOURCE_REPLAY_PATH":str(REPLAY),"SOURCE_REPLAY_ORIGINAL_PATH":str(HERE/"basis-source-replay.py"),
        "SOURCE_REPLAY_EDITS_PATH":str(HERE/"source-replay-edits.json")}
    exec(compile(source,str(HERE/"derived-reader.py"),"exec"),namespace)
    need(ORIGINAL.read_bytes()==original and EDITS.read_bytes()==edits and REPLAY.read_bytes()==replay,
         "whole reader derivation inputs unchanged")
    return namespace["recheck"],dict(complete_original_reader_inverse=True,
        original=identity(original),derived=identity(source),edits=identity(edits),source_replay=identity(replay),complete_source_replay_inverse=replay_inverse)

def recheck(build_report,source_package):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated complete readback with every original assertion")
    original,proof=derive()
    result=original(Path(build_report),Path(source_package))
    need(result["status"]==STATUS and result["source_sha256"]==SOURCE and result["native_sha256"]==NATIVE,
         "only exact actually cold-built unified2629 image")
    need(result["counts"]==dict(native_products=296,native_processes=96,coordinator_processes=4),
         "both actual47-unit/148-product native cold builds")
    need(result["complete_files_rechecked"]==len(result["inputs"])
         and result["complete_reports_rechecked"]==len(result["reports"])==9,
         "complete actual input and original report census")
    need(result["source_reconstruction"]["original_partition_parser_full_source_admission"]
         and result["source_reconstruction"]["complete_source_proof_semantics_rechecked"],
         "strict original partition parser and complete eighteen-stage source replay")
    result["reader_derivation"]=proof
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("--build-report",type=Path,required=True)
    parser.add_argument("--source-package",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    value=recheck(args.build_report,args.source_package)
    with args.output.open("x") as stream:stream.write(json.dumps(value,sort_keys=True,indent=2)+"\n")
    print(json.dumps({key:value[key] for key in ("status","source_sha256","native_sha256","counts",
        "complete_files_rechecked","complete_reports_rechecked")},sort_keys=True),flush=True)

if __name__=="__main__":main()
