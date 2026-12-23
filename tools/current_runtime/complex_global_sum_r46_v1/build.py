import argparse
from pathlib import Path
exec(compile((Path(__file__).absolute().parent/"common.py").read_bytes(),str(Path(__file__).absolute().parent/"common.py"),"exec"))

p=argparse.ArgumentParser(description="Cold-compile43 HIA modules and link the pinned Complex global sum image")
p.add_argument("--source-proof",required=True);p.add_argument("--compiler",required=True);p.add_argument("--linker",required=True);p.add_argument("--output",required=True);p.add_argument("--source-inputs-sha256",required=True)
a=p.parse_args();C=inputs(a.source_inputs_sha256);P,sref=proof(Path(a.source_proof).absolute());O=Path(a.output).absolute();need(not O.exists(),"fresh output");O.mkdir(parents=True)
need(P["after"]==C["source61"]and P["client_after"]==C["client14"],"exact qualified source")
tree(Path(P["candidate"]),C["source61"]);tree(Path(P["client14"]),C["client14"])
q={"root":str(O/"actual"),"source":sref,"compiler":str(Path(a.compiler).absolute()),"linker":str(Path(a.linker).absolute()),"toolchain":C["toolchain"],"controller":bind(ROOT/"cold_controller.py").decode()}
put(O/"REQUEST.json",enc(q));proc=run("cold",ROOT/"cold_controller.py",q,O,400)
need(proc["exit_code"]==0,"actual cold");B,bref=proof(O/"actual"/"REPORT.json")
need(B["status"]=="PASS_COLD"and B["native_processes"]==44 and B["objects"]==C["objects43"]and B["external_calls"]==20642 and B["all14_limits_unchanged"],"all43 objects and44 processes")
bind(B["native"]["path"],C["native"]);bind(Path(B["native"]["path"]).with_name("link.request.bin"),C["link_request"])
finish(O,{"status":"PASS_PUBLIC_COLD44_EXACT_IMAGE","source_proof":sref,"cold_report":bref,"native":B["native"],"process":proc,"functions":4069,"units":43,"external_calls":20642,"full_pytorch_rewrite_complete":False})
