#!/usr/bin/env python3
"""Bind all new physical control bytes, then exec the unchanged original stage algorithm under the same service PID."""
import argparse,ast,hashlib,json,os,sys,types
from pathlib import Path
import argparse,ast,hashlib,json,os,resource,signal,sys,time,traceback,types,zlib,re
from pathlib import Path
def boot(name,filename,expected):
 p=Path(__file__).with_name(filename);b=p.read_bytes()
 if (len(b),hashlib.sha256(b).hexdigest())!=expected:raise ValueError("complete fixed helper "+filename)
 m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m;exec(compile(b,str(p),"exec"),m.__dict__);return m
C=boot("_fixed_af72_common","AF72_CI_COMMON.py",(11433,"52d8453eb5a95aacf880661c06083802c32fe4c758ea7bc6f2ccdaf00ef9a099"))
F=boot("_fixed_af72_formal","DERIVE_FORMAL_CONTROLS.v2.py",(8960,"523ba2e1cbe58c0dffcb6e858351307557ed1e5fd6c73a7908f7e72fdb4b4768"))

def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("stage",choices=("source","toolchain","native","machine"))
 for n in("repo","chain-root","ci-root"):p.add_argument("--"+n,type=Path,required=True)
 for n in("head","suffix","unit"):p.add_argument("--"+n,required=True)
 a=p.parse_args();a.repo=C.clean(a.repo);a.chain_root=C.clean(a.chain_root);a.ci_root=C.clean(a.ci_root)
 C.need(a.unit=="heptatorch-current110-"+a.stage+"-"+a.suffix,"same original service identity")
 own,_=C.committed(a.repo,a.head,C.PREFIX+"/LAUNCH_FORMAL_STAGE.v2.py");C.need(own==Path(__file__).read_bytes(),"whole committed launcher")
 raw,chain_row=C.read(a.chain_root/"REPORT.json");chain=C.parse(raw)
 C.need(chain["status"]=="PASS_EXPLICIT_9D_C9A_AF72_COMPLETE113_AND_FORMAL_CONTROLS"and chain["head"]==a.head and chain["native_executed"]is False,"same complete explicit source chain")
 formal=a.chain_root/"formal";code,relation=F.generate(a.repo,a.head,Path(chain["package"]),formal,Path(chain["c9a_package"]))
 for name,b in code.items():
  actual,row=C.read(formal/name);C.need(actual==b and row==chain["formal"]["controls"][name],"same whole newly derived formal control")
 ci=formal/"CI.py";argv=[sys.executable,"-I","-S","-B",str(ci),a.stage,"--unit",a.unit,"--repo",str(a.repo),"--head",a.head,"--output",str(a.ci_root/a.stage)]
 if a.stage=="native":
  row=chain["formal"]["controls"]["SUPERVISED65.py"]
  argv+=["--toolchain",str(a.ci_root/"toolchain/build"),"--supervisor",str(formal/"SUPERVISED65.py"),"--supervisor-bytes",str(row["bytes"]),"--supervisor-sha256",row["sha256"]]
 elif a.stage=="machine":argv+=["--native-report",str(a.ci_root/"native/result/REPORT.json")]
 C.same(chain_row)
 C.dump(a.chain_root/"launches"/(a.stage+".json"),{"argv":argv,"same_service_PID":os.getpid(),"chain":chain_row,"whole_controls":chain["formal"]["controls"],"complete_new_derivation":relation,"exec_replaces_launcher":True,"new_native_qualification_inherited":False})
 os.execv(sys.executable,argv)
if __name__=="__main__":main()
