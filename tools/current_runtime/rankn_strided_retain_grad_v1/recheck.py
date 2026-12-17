#!/usr/bin/env python3
"""Read every paired2478 source/product/process byte and regenerate the complete2448 inverse."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
ORIGINAL=HERE.parent/"rankn_triangle_indices_v1/recheck.py"
ORIGINAL_SHA="58970eb3579627f593f50917a94b549f597843b4b3354b4913347e4e393ccb4c"
SOURCE="bc4961f840f453372c9a8e5d2d05d93ab56d188e3511f54f8d67c39b7db4e2b7"
NATIVE="6dc0901546bd53d49c0fba0d8b36f417f8e3f289bffdf3fee3685564b031b83d"
EDITS=[
  [
    "def main():\n    parser = argparse.ArgumentParser(description=__doc__)\n    parser.add_argument(\"--build-report\", type=Path, required=True)\n    parser.add_argument(\"--output\", type=Path, required=True)\n    args = parser.parse_args()\n",
    "def recheck(build_report, source_package):\n    args = type(\"ReadbackArguments\", (), {\"build_report\": Path(build_report)})()\n    source_package = Path(source_package).resolve(strict=True)\n",
    1
  ],
  [
    "HERE / \"build.py\"",
    "source_package / \"build.py\"",
    1
  ],
  [
    "HERE / \"compose.py\"",
    "source_package / \"compose.py\"",
    1
  ],
  [
    "42a223174a489bc6e87850ac3c4601805cc9ba7e5bf9412012e7e89e6be2e450",
    "bc4961f840f453372c9a8e5d2d05d93ab56d188e3511f54f8d67c39b7db4e2b7",
    1
  ],
  [
    "fce4d606f4ce7e802fa6f20a8f3bf7bb40244b607c1179de6922f14772e4e0b9",
    "6dc0901546bd53d49c0fba0d8b36f417f8e3f289bffdf3fee3685564b031b83d",
    1
  ],
  [
    "PASS_TRIANGLE_INDICES_PAIRED_COLD_BUILD_ONLY",
    "PASS_STRIDED_RETAINED_GRADIENT_PAIRED_COLD_BUILD_ONLY",
    1
  ],
  [
    " == 2313",
    " == 2478",
    3
  ],
  [
    " == 42",
    " == 45",
    1
  ],
  [
    " == 133",
    " == 142",
    1
  ],
  [
    "    parent_result = None\n    if top[\"parent_mode\"] == \"reconstructed_and_cold_built_2305\":\n        parent_path = HERE.parent / \"triangle_captured_training_v1/recheck.py\"\n        parent_reader = load(parent_path, \"complete_indices_parent_reader\")\n        bind(parent_path)\n        parent_result = parent_reader.recheck([top_path.parent / \"parent2305/report.json\"])\n        need(parent_result[\"status\"] == \"PASS_COMPLETE_TRIANGLE_CAPTURED_BUILD_RECORD_RECHECK\",\n             \"all original historical parent source/build records rechecked\")\n    else:\n        need(top[\"parent_mode\"] == \"provided_exact_2305\", \"explicit original parent mode\")\n",
    "    parent_result = None\n    need(top[\"parent_mode\"] == \"provided_exact_2448\" and top[\"parent\"][\"functions\"] == 2448\n         and top[\"parent\"][\"sha256\"] == \"d7665cd46ac8cc62f1296e0647e5306de8dae781e3d9331dae49e6fa0effc0fb\",\n         \"exact frozen2448 parent mode; default reconstruction has separate qualification\")\n",
    1
  ],
  [
    "    bind(__file__)\n",
    "    bind(__file__)\n    bind(EXACT_ORIGINAL_READER)\n",
    1
  ],
  [
    "heptatorch.triangle-indices.complete-build-recheck.v1",
    "heptatorch.strided-retained-gradient.complete-build-recheck.v1",
    1
  ],
  [
    "PASS_COMPLETE_TRIANGLE_INDICES_BUILD_RECORD_RECHECK",
    "PASS_COMPLETE_STRIDED_RETAINED_GRADIENT_BUILD_RECORD_RECHECK",
    1
  ],
  [
    "    with args.output.open(\"x\") as out:\n        out.write(json.dumps(result, sort_keys=True, indent=2) + \"\\n\")\n    print(json.dumps({k:v for k,v in result.items() if k not in (\"inputs\",\"reports\",\"parent_result\")}, sort_keys=True))\n",
    "    return result  # complete original2478 source/build/process readback\n",
    1
  ]
]

def derive():
 raw=ORIGINAL.read_bytes()
 if hashlib.sha256(raw).hexdigest()!=ORIGINAL_SHA:raise ValueError("entire original paired native build reader")
 source=raw.decode()
 for before,after,count in EDITS:
  if source.count(before)!=count or after in source:raise ValueError("exact complete build reader specialization")
  source=source.replace(before,after)
 inverse=source
 for before,after,count in reversed(EDITS):
  if inverse.count(after)!=count:raise ValueError("whole build reader inverse cardinality")
  inverse=inverse.replace(after,before)
 if inverse.encode()!=raw or ORIGINAL.read_bytes()!=raw:raise ValueError("all original build predicates recovered")
 namespace={"__name__":"retained2478_complete_original_build_reader","__file__":str(Path(__file__).resolve()),
            "EXACT_ORIGINAL_READER":str(ORIGINAL.resolve(strict=True))}
 exec(compile(source,str(HERE/"derived-recheck.py"),"exec"),namespace)
 return namespace["recheck"],dict(original_sha256=ORIGINAL_SHA,derived_sha256=hashlib.sha256(source.encode()).hexdigest(),
     complete_original_inverse=True,provided_exact_2448_only=True)

def recheck(build_report,source_package=HERE):
 function,proof=derive()
 result=function(Path(build_report),Path(source_package))
 result["reader_derivation"]=proof
 return result

def main():
 p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 p.add_argument("--build-report",type=Path,required=True);p.add_argument("--native-sha256",required=True)
 p.add_argument("--source-sha256",required=True);p.add_argument("--output",type=Path,required=True)
 a=p.parse_args()
 if a.native_sha256!=NATIVE or a.source_sha256!=SOURCE:raise ValueError("exact real2478 source and native image identities")
 value=recheck(a.build_report)
 with a.output.open("x") as stream:stream.write(json.dumps(value,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:value[k] for k in ("status","source_sha256","native_sha256","counts","complete_files_rechecked","complete_reports_rechecked")}))
if __name__=="__main__":main()
