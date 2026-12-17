"""Whole old2436 observation driver inverse; native routing and strict2478 admission."""
import ast
import hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
ORIGINAL=HERE/"baseline.py"
ORIGINAL_SHA="1664b2b79eed0a7d8380f0be7c352c2d4ab3ecf5cf3ea5d3534663a818a5d6b4"
EDITS=[
  [
    "\"\"\"Capture all fixed retained1908 outcomes on frozen2436 without a host gradient model.\"\"\"",
    "\"\"\"Compare all fixed actual1908 retained gradients against real native2478 execution.\"\"\"",
    1
  ],
  [
    "s,need,identity,bind=base.s,base.need,base.identity,base.bind\n",
    "s,need,identity=base.s,base.need,base.identity\nBUILD_READER=ROOT/\"tools/current_runtime/rankn_strided_retain_grad_v1/recheck.py\"\nBUILD_READER_SHA=\"2cd739cf8d76a35cff4f72bd867bf77b62d40da9995216e96ae9ddeaee8d2a16\"\ndef bind(binary,report):\n    binary=Path(binary).resolve(strict=True);report=Path(report).resolve(strict=True)\n    complete=load(BUILD_READER,\"retained2478_whole_build_reader\",BUILD_READER_SHA)\n    proof=complete.recheck(report)\n    top=json.loads(report.read_bytes())\n    need(binary==Path(top[\"builds\"][\"native-first\"][\"path\"]).resolve(strict=True)/\"heptatorch\"\n         and identity(binary)[\"sha256\"]==proof[\"native_sha256\"]==complete.NATIVE\n         and proof[\"source_sha256\"]==complete.SOURCE,\"exact real2478 image and every source/build product\")\n    return dict(binary=str(binary),build_report=dict(path=str(report),**identity(report)),\n        source_sha256=complete.SOURCE,native_sha256=complete.NATIVE,complete_build_recheck=proof)\n",
    1
  ],
  [
    "OPCODE=60017",
    "OPCODE=60018",
    1
  ],
  [
    "observer=load(HERE/\"baseline_observer.py\",\"retained1908_complete_old2436_owner\",\n    \"5e480f622aa9cd7fa20b3063a83f73112561e6b2dc827a7e4520c9469ef0bd98\")",
    "observer=load(HERE/\"observer.py\",\"retained1908_complete_native_owner\",\n    \"f2770867aa256a6756d913bf32b9fdb3b45550f9f78fe3d4b1ad3541d9dc4b7f\")",
    1
  ],
  [
    "def retention_command(handle):\n    return (93,handle,0,0,0,0,0,0)",
    "def retention_command(handle):\n    return command(8,handle)",
    1
  ],
  [
    "    return command(3,handle) if leaf else (91,handle,0,0,0,0,0,0)\n",
    "    return command(3,handle)\n",
    1
  ],
  [
    "    return command(4,handle) if leaf else (92,handle,0,0,0,0,0,0)\n",
    "    return command(4,handle)\n",
    1
  ],
  [
    "[(94,target,0,0,0,0,0,0)]",
    "[command(9,target)]",
    1
  ],
  [
    "status=\"OBSERVED_OLD2436_RETAINED_GRADIENT_DIFFERENCES\" if differences else \"OBSERVED_OLD2436_RETAINED_GRADIENT_AGREEMENT\"",
    "status=\"FAIL_NATIVE_RETAINED_GRADIENT_DIFFERENTIAL\" if differences else \"PASS_NATIVE_RETAINED_GRADIENT_DIFFERENTIAL\"",
    1
  ],
  [
    "paths.update((Path(__file__).resolve(),HERE/\"baseline_observer.py\",ORIGINAL))",
    "paths.update((Path(__file__).resolve(),HERE/\"baseline.py\",HERE/\"derive.py\",HERE/\"observer.py\",HERE/\"baseline_observer.py\",ORIGINAL,BUILD_READER))\n    paths.add(BUILD_READER.parent.parent/\"rankn_triangle_indices_v1/recheck.py\")",
    1
  ],
  [
    "\"FAIL_OLD2436_RETAINED_BASELINE_CAPTURE\"",
    "\"FAIL_NATIVE_RETAINED_GRADIENT_CAPTURE\"",
    1
  ],
  [
    "schema=\"heptatorch.retained1908.old2436-baseline.v1\"",
    "schema=\"heptatorch.retained1908.native-differential.v1\"",
    1
  ],
  [
    "status=\"OPEN_OLD2436_RETAINED_GRADIENT_DIFFERENTIAL\" if not failures else \"FAIL_COMPLETE_RETAINED_BASELINE_CAPTURE\"",
    "status=\"PASS_NATIVE1908_RETAINED_NONLEAF_GRADIENT_DIFFERENTIAL\" if not failures and counts[\"full_agreements\"]==1908 else \"FAIL_COMPLETE_RETAINED_NATIVE_DIFFERENTIAL\"",
    1
  ],
  [
    "host_tensor_arithmetic=False,old2436_sources_modified=False",
    "host_tensor_arithmetic=False,frozen_parent_sources_modified=False",
    1
  ],
  [
    "retained_nonleaf_gradients_qualified=False",
    "retained_nonleaf_gradients_qualified=not failures and counts[\"full_agreements\"]==1908",
    1
  ],
  [
    "    need(not failures,\"complete original retained1908 baseline captured without hidden harness failures\")",
    "    need(not failures and counts[\"full_agreements\"]==1908 and counts[\"actual_mismatches\"]==0\n         and counts[\"backward_success\"]==7632 and counts[\"retention_success\"]==11880,\n         \"all1908 original actual comparisons,7632 backward and11880 retention calls pass unchanged\")",
    1
  ]
]

def derive():
 raw=ORIGINAL.read_bytes()
 if hashlib.sha256(raw).hexdigest()!=ORIGINAL_SHA:raise ValueError("entire old2436 baseline driver")
 source=raw.decode()
 for before,after,count in EDITS:
  if source.count(before)!=count or after in source:raise ValueError("exact complete native route edit")
  source=source.replace(before,after)
 inverse=source
 for before,after,count in reversed(EDITS):
  if inverse.count(after)!=count:raise ValueError("full native gate inverse cardinality")
  inverse=inverse.replace(after,before)
 if inverse.encode()!=raw:raise ValueError("all original baseline bytes recovered")
 def functions(text):
  return {n.name:ast.get_source_segment(text,n) for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)}
 old,new=functions(raw.decode()),functions(source)
 unchanged=("load","command","view_command","alias_command","state","compare_status","prefix","getter",
            "empty_counts","count_result","arguments")
 if any(old[n]!=new[n] for n in unchanged):raise ValueError("whole numerical/Owner/transport comparison functions unchanged")
 if ORIGINAL.read_bytes()!=raw:raise ValueError("whole original baseline unchanged")
 return source,dict(original=dict(bytes=len(raw),sha256=ORIGINAL_SHA),
   derived=dict(bytes=len(source.encode()),sha256=hashlib.sha256(source.encode()).hexdigest()),
   complete_original_inverse=True,whole_functions_unchanged=list(unchanged),
   numerical_comparisons_changed=False,population_changed=False)
