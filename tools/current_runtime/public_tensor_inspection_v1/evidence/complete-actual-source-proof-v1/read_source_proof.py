#!/usr/bin/env python3
"""Verify this whole immutable source report archive without executing any producer."""
import argparse,hashlib,json,zlib
from pathlib import Path
GZIP={"bytes":374197,"sha256":"0c17ef8f47302af7f0c2f491f7029648c673fba7db1ab6b06e8bcc6777249f66"}
RAW={"bytes":2836516,"sha256":"953d5a32f95bbf50f1acdc9f98853b3c80fbaceae62e476d7b873f7af0436a1b"}
SOURCE={"bytes":11958990,"sha256":"8176bb94e8549f69d37a7c8a82718ef63d834575f57d7c56c40f57899cd944f2"}
def need(x,m):
    if not x:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--gzip",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    compressed=a.gzip.read_bytes();need(pin(compressed)==GZIP,"whole compressed report")
    decoder=zlib.decompressobj(31);raw=decoder.decompress(compressed,RAW["bytes"]+1)
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and pin(raw)==RAW,"single full gzip CRC/EOF and exact report")
    d=json.loads(raw);need(d["source"]==SOURCE and d["functions"]==3710 and d["status"]=="PASS_COMPLETE_VERSIONED_PUBLIC_TENSOR_INSPECTION_SOURCE_ONLY","complete actual source identity")
    need(d["changed_functions"]==["entry","frame_valid"] and len(d["added_functions"])==10 and d["unchanged_functions"]==3698,"whole function census")
    need(len(d["all_seventeen_direct_whole_source_inverses"])==17 and all(x["complete_byte_inverse"] for x in d["all_seventeen_direct_whole_source_inverses"]),"all whole source inverse records")
    need(len(d["negative_controls"])==8 and all(x["status"]=="REJECTED" for x in d["negative_controls"]),"all exact source control records")
    capacity=d["complete_original_partition_report"]["partition_capacity"]
    need(capacity["units"]==32 and capacity["external_call_sites"]==32471 and capacity["global_patch_capacity"]==32768,"complete original capacity record")
    need(d["old_HTORCH03_complete_entry_and_frame_bodies_preserved"] and d["old_opcode96_all_modes_and_refusals_preserved"] and d["all_complete_inputs_reread"],"legacy and source-readback records")
    need(not any(d[k] for k in ("native_compilation_executed","native_numeric_executed","Torch_executed","Owner_capture_executed","numerical_qualification_transferred")),"source-only scope")
    result={"status":"PASS_COMPLETE_IMMUTABLE_SOURCE_REPORT_READBACK","gzip":GZIP,"raw":RAW,"source":SOURCE,"functions":3710,"physical_inputs":len(d["physical_inputs"]),"source_gate_reexecuted":False,"native_executed":False,"Torch_executed":False,"Owner_capture_executed":False}
    with a.output.open("x") as f:f.write(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
