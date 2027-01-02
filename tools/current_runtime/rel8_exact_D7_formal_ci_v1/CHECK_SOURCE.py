#!/usr/bin/env python3
import hashlib
from pathlib import Path
_COMMON=Path(__file__).with_name("COMMON.py")
_RAW=_COMMON.read_bytes()
assert len(_RAW)==13318 and hashlib.sha256(_RAW).hexdigest()=="60ea03a476d0d1625006a4470ba1618adaacc91c7dcac2ac75581ec04bf7a827"
exec(compile(_RAW,str(_COMMON),"exec",dont_inherit=True,optimize=0),globals())

def main():
 a=args();bounded(10,15,268435456);start=time.monotonic();cpu=time.process_time()
 _,mh=checkout(a);restoration=parse(read(a.root/"restore/REPORT.json")[0]);need(restoration["status"]=="PASS_COMPLETE_ORIGINAL_INPUTS_AND_EXACT_NEW113"and restoration["head"]==a.head,"whole current physical input restoration")
 e,c,checked=package(a,True);same(checked["source"]["functions"],COUNTS["functions"],"whole function population")
 e.recheck(c);recheck();r={"schema":"heptatorch.rel8-exact-D7.formal-ci.original-source-stage.v1","status":"PASS_EXACT_CURRENT113_SOURCE","head":a.head,"manifest":mh,"source":SOURCE,"profile":PROFILE,"original_check":checked,"all113_bytes_and_versions_rechecked":True,"original14_limits":LIMITS,"native_or_model_executed":False,"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start}
 need(r["CPU_seconds"]<=10 and r["wall_seconds"]<=15,"original source10CPU15wall")
 rp=put(a.root/"source/SOURCE_CHECK_REPORT.json",r);signal.alarm(0);print(json.dumps({"status":r["status"],"report":short(rp)},sort_keys=True))
if __name__=="__main__":main()
