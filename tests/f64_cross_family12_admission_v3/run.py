#!/usr/bin/env python3
"""One explicitly new admission cohort; fully save both successful calls and real refusals."""
import importlib.util,inspect,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
OBSERVER=Path("/workspace/scratch/26f138161a0c/heptatorch-native-f64chain3118-r113-v2/observer")
PROJECT=Path("/tmp/heptatorch-native-f64chain3118-reference-r113-v2")
BUILD=Path("/tmp/heptatorch-f64-mixed3122-r114-cold-v1/paired/native-first")
OUT=Path("/dev/shm/heptatorch-f64-cross-family12-r114-v3")
PROCESS="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
def module(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 c=module(OBSERVER/"core.py","new_cross12_core")
 c.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated parent")
 original=PROJECT/"tests/current_runtime_process.py";c.need(c.pin(original)["sha256"]==PROCESS,"entire original9586")
 supervisor=module(original,"new_cross12_original_process")
 c.need(not OUT.exists(),"new actual identity, never restart unknown v1");OUT.mkdir()
 data=OUT/"data";data.mkdir();directory=data/"process";directory.mkdir()
 command=[sys.executable,"-I","-S","-B",str(HERE/"probe.py"),"--observer",str(OBSERVER),"--project",str(PROJECT),"--build",str(BUILD),"--output",str(data/"native12")]
 kw=dict(cwd=HERE,mirror_stderr=False);inspect.signature(supervisor.execute).bind(command,directory,900,**kw)
 c.dump(data/"request.json",dict(command=command,cwd=str(HERE),timeout_seconds=900,old_unconfirmed_probe_not_replayed=True))
 receipt=supervisor.execute(command,directory,900,**kw);c.dump(data/"receipt.json",receipt)
 archive=HERE/"HeptaTorch_F64_CrossFamily12_Admission_r114_v3.zip"
 args=[sys.executable,"-I","-S","-B",str(OBSERVER/"archive.py"),"--root",str(data),"--output",str(archive)]
 for q in [HERE/"probe.py",HERE/"run.py",OBSERVER,PROJECT/"tests",PROJECT/"tools",BUILD/"runtime.hepta",BUILD/"heptatorch",BUILD/"build.json"]:
  args+=["--include",str(q)]
 adir=OUT/"archive-process";adir.mkdir()
 inspect.signature(supervisor.execute).bind(args,adir,600,**kw)
 ar=supervisor.execute(args,adir,600,**kw);c.dump(OUT/"archive-receipt.json",ar)
 good=lambda r:r["exit_code"]==0 and r["stdout_EOF"] and r["stderr_EOF"] and r["stderr_bytes"]==0 and not r["forced_cleanup"] and not r["cleanup_errors"]
 c.need(good(ar),"whole physical archive including any real failure")
 c.need(good(receipt),"normal admission collector physical checks")
 report=json.loads((data/"native12/report.json").read_bytes())
 summary={k:report[k] for k in ("schema","cases","source","native","frames","complete_Owner_observations","rejected","physical_errors","reference_executed","numerical_qualification_claimed")}
 summary.update(archive=c.pin(archive),manifest=c.pin(archive.with_suffix(".manifest.json")),readback=c.pin(archive.with_suffix(".readback.json")),native_receipt=receipt,archive_receipt=ar)
 c.dump(OUT/"summary.json",summary);print(json.dumps(summary,sort_keys=True),flush=True)
if __name__=="__main__":main()
