#!/usr/bin/env python3
"""Read every paired2475 original product and regenerate the exact HIA inverse."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
SOURCE="13697c1c0314010b4b54f5db1616b3bc882e15026032212b662d6f61b31d0cbc"
IMAGE="bc84201ce00c9bf1c91727ce09f46271667aa6f2f295ae50945d9d485fbfa497"
STATUS="PASS_COMPLETE_F64_SHARED_VML_TANH_BUILD_RECORD_RECHECK"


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
    assert hashlib.sha256(source.encode()).hexdigest()==plan["derived_sha256"]=="7a31951a2f514beacb6d65a761b0bf763cb812a9eece28523895162848cfbad7"
    namespace=dict(__name__="complete_f64ad2474_reader",__file__=str(Path(__file__).resolve()),
                   ORIGINAL_READER_PATH=str(original),EDITS_PATH=str(edits_path))
    exec(compile(source,str(original),"exec"),namespace)
    result=namespace["recheck"](Path(report),Path(package))
    assert result["status"]==STATUS and result["source_sha256"]==SOURCE and result["native_sha256"]==IMAGE
    assert result["counts"]==dict(native_products=284,native_processes=92,coordinator_processes=4)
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
