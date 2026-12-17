#!/usr/bin/env python3
import argparse,hashlib,importlib.util,json,sys
from pathlib import Path
ROOT=Path("/dev/shm/heptatorch-fiveaxis2912-checkpoints")
BASE=Path("/dev/shm/heptatorch-fiveaxis2912-original876-v1")
COUNTS={"special48":48,"strided72":72,"rankn96":96,"zero_rank72":72,"zero_axis120":120,"inline_view216":216,"outer_nan96":96,"multiplezero96":96}
def need(x,m):
 if not x:raise AssertionError(m)
def pin(p):
 with p.open("rb") as f:return {"bytes":p.stat().st_size,"sha256":hashlib.file_digest(f,"sha256").hexdigest()}
def save(p,d):p.write_text(json.dumps(d,sort_keys=True,indent=2)+"\n")
p=argparse.ArgumentParser();p.add_argument("population",choices=COUNTS);a=p.parse_args()
group=BASE/"execution-v1/original816/groups"/a.population
summary=json.loads((group/"result/summary.json").read_text())
owner=json.loads((group/"complete-owner-readback.json").read_text())
terminal=json.loads((group/"process/terminal.json").read_text())
need(summary["status"]=="PASS_ACTUAL2912_UNCHANGED_ORIGINAL_POPULATION" and summary["cases"]==COUNTS[a.population] and summary["population"]==a.population,"complete actual group")
need(summary["source_sha256"]=="d902d868cd0676d6877b9cdfd6f791c38a3934be195bda9b932505112562e033" and summary["native_sha256"]=="9b4a37157ad9bbd072298dc2147d224e3a8dcc25701cfbaae9b257ccc713bdcd","same current image")
need(owner["all_paths_lengths_SHA256_GZIP_CRC_and_EOF_verified"] and owner["owner_observations"]==summary["owner_snapshots"] and owner["logical_referenced_bytes"]==summary["owner_logical_bytes"],"all original Owner predicates")
need(terminal["started"] and terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["stderr_bytes"]==0 and not terminal.get("timed_out") and not terminal.get("forced_cleanup") and not terminal.get("cleanup_errors") and not terminal.get("running_descendants_after_cleanup"),"actual complete original pidfd terminal")
spec={"name":"HeptaTorch_FiveAxis2912_Original816_"+a.population+"_CompleteOriginals_v1",
 "scope":"Complete newly executed original "+a.population+" on actual2912, including every captured response/Owner and complete original process/binding predicates. Original876 overall qualification still requires the final join.",
 "roots":{"original-group":str(group),"group-checkpoint-selector.py":str(Path(__file__).resolve()),
 "source-input-Library-readback.json":str(ROOT/"inputs-v1/library-post-create-readback.json"),
 "cold-Library-readback.json":"/dev/shm/heptatorch-fiveaxis2912-cold-preservation-v2/library-post-create-readback.json"}}
spec_path=ROOT/(a.population+"-spec.json");need(not spec_path.exists(),"new group archive attempt")
save(spec_path,spec)
builder_path=Path("/dev/shm/heptatorch-fiveaxis2912-source-hosted-v1/readback-v1/selected/execution/candidate-producer/build.py")
need(pin(builder_path)["sha256"]=="7adb39a2ce997edb03b5afe3f212fbb477a5c6418e2db47ae816da17c42b4c6a","fixed process capturer")
sp=importlib.util.spec_from_file_location("original_capture_for_checkpoint",builder_path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
t=m.run([sys.executable,"-I","-S","-B",str(ROOT/"pack-scoped.py"),"--spec",str(spec_path),"--output",str(ROOT/(a.population+"-v1"))],ROOT/(a.population+"-pack-process"),900)
ready=json.loads((ROOT/(a.population+"-v1")/"archive-ready.json").read_text())
need(ready["status"]=="PASS_COMPLETE_SCOPED_ARCHIVE_READY_FOR_LIBRARY","whole raw pack")
print(json.dumps(ready,sort_keys=True))
