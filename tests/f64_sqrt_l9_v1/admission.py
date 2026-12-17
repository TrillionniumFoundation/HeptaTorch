#!/usr/bin/env python3
"""Read every paired2475 original product and regenerate the exact HIA inverse."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
SOURCE="e2002ecbe0bbfa316b3faa5a07f0575c8d74277474aa9452ce6dfed72385c660"
IMAGE="28c17552f610efd51bfc1c588b5e3d7309783f110d7a0f69dd0710ed65f82080"
STATUS="PASS_COMPLETE_F64_SQRT_L9_BUILD_RECORD_RECHECK"


def recheck(report,package):
    original=HERE/"basis-build-reader.py";edits_path=HERE/"build-reader-edits.json"
    raw=original.read_bytes();edits_raw=edits_path.read_bytes();plan=json.loads(edits_raw)
    assert hashlib.sha256(raw).hexdigest()==plan["original_sha256"]=="58970eb3579627f593f50917a94b549f597843b4b3354b4913347e4e393ccb4c"
    source=raw.decode()
    for edit in plan["edits"]:
        assert source.count(edit["before"])==edit["count"],edit["name"]
        source=source.replace(edit["before"],edit["after"])
    inverse=source
    for edit in reversed(plan["edits"]):
        assert inverse.count(edit["after"])==edit["count"],edit["name"]
        inverse=inverse.replace(edit["after"],edit["before"])
    assert inverse.encode()==raw
    assert hashlib.sha256(source.encode()).hexdigest()==plan["derived_sha256"]=="c3d82240a05be61f8a8718ca163c68cad312a63113f851e22c0047810452fe64"
    namespace=dict(__name__="complete_f64ad2474_reader",__file__=str(Path(__file__).resolve()),
                   ORIGINAL_READER_PATH=str(original),EDITS_PATH=str(edits_path))
    exec(compile(source,str(original),"exec"),namespace)
    result=namespace["recheck"](Path(report),Path(package))
    assert result["status"]==STATUS and result["source_sha256"]==SOURCE and result["native_sha256"]==IMAGE
    assert result["counts"]==dict(native_products=302,native_processes=98,coordinator_processes=4)
    assert original.read_bytes()==raw and edits_path.read_bytes()==edits_raw
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--build-report",type=Path,required=True)
    p.add_argument("--source-package",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    result=recheck(a.build_report,a.source_package)
    with a.output.open("x") as stream:stream.write(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:result[k] for k in ("status","source_sha256","native_sha256","counts","complete_files_rechecked","complete_reports_rechecked")}))


if __name__=="__main__":main()
