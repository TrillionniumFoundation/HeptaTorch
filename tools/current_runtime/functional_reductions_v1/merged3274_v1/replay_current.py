"""Replay the actual merged3274 records; prohibit native execution and Torch import."""
import argparse,hashlib,importlib.util,json,sys
from pathlib import Path
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for name in("basis-replay","actual","bindings","output"):p.add_argument("--"+name,type=Path,required=True)
 a=p.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 source=a.basis_replay.read_bytes();assert len(source)==10098 and hashlib.sha256(source).hexdigest()=="b94e2bbadc498f1e0a9e54da0f1f51772ee116a131fc8d0ec7d185433c6dd079"
 spec=importlib.util.spec_from_file_location("unchanged_reduction_replay",a.basis_replay);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 sys.addaudithook(m.deny_execution);a.output.mkdir(parents=True,exist_ok=False)
 report=m.replay_group(a.actual.resolve(),a.bindings.resolve(),a.output,"merged3274")
 assert report["image"]=={"bytes":13836288,"sha256":"3274a6f49c9a7ce08297bfba68de6831f93a8c2dd11decd352b2eb70ba1f25e2"}
 assert report["cases"]==report["passed_cases"]==74 and report["probes"]==18 and report["sessions"]==92 and report["frames"]==1902 and not report["failures"]
 result={"status":"PASS_MERGED3274_COMPLETE_RECORD_REPLAY","sessions":92,"frames":1902,"group":report,
 "native_executed":False,"Torch_executed":False,"all_original_case_assertions_executed":True,"source33_qualified":False,"original35_qualified":False,"default_promoted":False}
 (a.output/"report.json").write_bytes(m.enc(result));print(json.dumps(result,sort_keys=True));return 0
if __name__=="__main__":raise SystemExit(main())
