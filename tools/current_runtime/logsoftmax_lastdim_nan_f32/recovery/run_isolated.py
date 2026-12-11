#!/usr/bin/env python3
"""Actually rebuild/link/execute the 690 official plus 12 inherited fixtures without the original home."""
import argparse,hashlib,json,shutil,subprocess
from pathlib import Path
if not __debug__:raise RuntimeError("isolation refuses optimized Python")
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,message):
 if not ok:raise ValueError(message)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--workspace",required=True,type=Path);p.add_argument("--output",required=True,type=Path);p.add_argument("--python",default="/usr/bin/python3")
 a=p.parse_args();W=a.workspace.resolve();O=a.output.resolve();O.mkdir(parents=True,exist_ok=False)
 bwrap=shutil.which("bwrap");need(bwrap is not None,"bwrap required for this explicit isolation gate")
 argv=[bwrap,"--unshare-all","--die-with-parent","--ro-bind","/usr","/usr"]
 for path in ("/lib","/lib64"):
  if Path(path).exists():argv+=["--ro-bind",path,path]
 argv+=["--proc","/proc","--dev","/dev","--tmpfs","/tmp","--dir","/home","--ro-bind",str(W),"/workspace","--bind",str(O),"/output","--chdir","/output","--clearenv","--setenv","PATH","/usr/bin",a.python,"-I","-S","-B","/workspace/HeptaTorch/tools/current_runtime/logsoftmax_lastdim_nan_f32/isolated_entry.py"]
 result=subprocess.run(argv,capture_output=True,timeout=600)
 (O/"bwrap.stdout").write_bytes(result.stdout);(O/"bwrap.stderr").write_bytes(result.stderr)
 record=dict(status="FAILED",argv=argv,returncode=result.returncode,stdout_EOF=True,stderr_EOF=True,stdout_sha256=sha(result.stdout),stderr_sha256=sha(result.stderr),stdout_bytes=len(result.stdout),stderr_bytes=len(result.stderr),original_home_mounted=False,source_workspace_readonly=True)
 (O/"report.json").write_text(json.dumps(record,sort_keys=True,indent=2)+"\n")
 need(result.returncode==0 and not result.stderr,"isolated native qualification failed: "+result.stderr.decode(errors="replace"))
 native=json.loads((O/"native/report.json").read_bytes())
 need(native["source_sha256"]=="d2ec127b50b937c41c3f42617d68d1964d0dc80c18ba69ec0cdc936da72c2c85","fixed complete candidate")
 need(native["candidate_official_exact"]==690 and native["candidate_inherited_controls_exact"]==12 and native["frames_per_image"]==702,"all actual isolated fixtures")
 need(native["images"]["candidate"]["native_sha256"]=="0789823e17d70c0a2551adbb91399f6551f99403a71a0e2fbd28329477f610db","identical rebuilt candidate image")
 need(native["images"]["parent"]["native_sha256"]=="e0aa8467709c1ab25b4f2fa3e73ac8a695f2fbf2f8ac18351b17b42d0bf5ad61","identical rebuilt parent image")
 files=[dict(path=str(path.relative_to(O)),bytes=path.stat().st_size,sha256=sha(path.read_bytes())) for path in sorted((O/"native").rglob("*")) if path.is_file()]
 record.update(status="PASS_NO_ORIGINAL_HOME_NATIVE_REBUILD_690_PLUS_12",actual_compilation=True,actual_linking=True,actual_native_execution=True,official_cases=690,inherited_controls=12,frames_per_image=702,total_frames=1404,candidate_native_sha256=native["images"]["candidate"]["native_sha256"],native_report_sha256=sha((O/"native/report.json").read_bytes()),files=files,full_runtime_qualified=False,autograd_qualified=False,source800_qualified=False)
 (O/"report.json").write_text(json.dumps(record,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:record[k] for k in ("status","official_cases","inherited_controls","total_frames","candidate_native_sha256")},sort_keys=True),flush=True)
if __name__=="__main__":main()
