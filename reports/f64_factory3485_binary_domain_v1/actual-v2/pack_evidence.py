"""Pack all source evidence with complete gzip/JSON readback."""
import gzip,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
O=R/"binary-domain-publication-v1"
P="tools/current_runtime/f64_factory3485_binary_domain_v1"
Q="reports/f64_factory3485_binary_domain_v1/actual-v2"
D="reports/f64_factory3485_command_domain_v1/independent-v1"
def dump(v):return (json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def meta(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(n,b):
 p=O/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 p.chmod(0o644)
 assert p.read_bytes()==b
def gz(n,b):
 z=gzip.compress(b,compresslevel=9,mtime=0)
 assert gzip.decompress(z)==b and json.loads(gzip.decompress(z))==json.loads(b)
 put(n,z)
 return dict(path=n,compressed=meta(z),uncompressed=meta(b),full_eof_crc_and_bytes_equal=True)
def bundle(paths):
 return dump(dict(schema="heptatorch.complete-text-bundle.v1",files=[dict(path=str(p.relative_to(R)),**meta(p.read_bytes()),content=p.read_text()) for p in sorted(paths)]))
O.mkdir(exist_ok=False)
S=R/"original"/P
for n in ("binary_domain.py","bounded_guard.py","command_routes_basis.py"):put(P+"/"+n,(S/n).read_bytes())
put(P+"/README.md",(R/"binary-domain-readme.md").read_bytes())
put("tests/f64_factory3485_binary_domain_v1/controls.py",(R/"binary_domain_controls.py").read_bytes())
put(P+"/basis-inputs.json",dump(dict(fixed_commit="0eed51343a919fdf15775ef25a3b4135dfda0519",
 helpers=[dict(path="tools/current_runtime/successor_image16_v1/"+n,copy=P+"/"+n,**meta((S/n).read_bytes())) for n in ("bounded_guard.py","command_routes_basis.py")],
 source=meta((R/"comparison-v1/aggregate3485.hepta").read_bytes()),
 canonical=meta((R/"original/tools/current_runtime/source/runtime.hepta").read_bytes()))))
records=json.loads((R/"binary-domain-tool-records.json").read_bytes())
for n in ("actual_request","actual_execution","actual_terminal","controls_request","controls_execution","controls_terminal"):put(Q+"/"+n.replace("_","-")+".json",dump(records[n]))
packs=[]
for name,path in (("complete-source-report","binary-domain-actual-v2/report.json"),("complete-controls","binary-domain-controls-v2/report.json"),("complete-reader-v1-report","binary-domain-actual-v1/report.json")):packs.append(gz(Q+"/"+name+".json.gz",(R/path).read_bytes()))
packs.append(gz(Q+"/complete-reader-history.json.gz",bundle(list((R/"binary-domain-reader-history-v1").iterdir()))))
paths=list((R/"dispatch-independent-domains-v1").iterdir())+[R/"dispatch_diagnostics.py"]
paths+=list((R/"dispatch-syntax-failure-v1").iterdir())+list((R/"dispatch-domain-failure-v2").iterdir())
B=R/"original/tools/current_runtime/f64_factory3485_command_domain_v1"
paths+=[B/n for n in ("command_dispatch.py","basis-command_dispatch.py","command_routes_basis.py","bounded_guard.py","dispatch-derivation.json","dispatch-derivation-v2.json")]
packs.append(gz(D+"/complete-original-diagnostics.json.gz",bundle(paths)))
put(D+"/request.json",dump(records["diagnostics_request"]))
put(D+"/execution.json",dump(records["diagnostics_execution"]))
put(D+"/complete-stage-summary.json",(R/"dispatch-independent-domains-v1/report.json").read_bytes())
put(Q+"/complete-evidence-readback.json",dump(dict(packs=packs,all_complete_bytes_pass=True,native_executed=False,Torch_executed=False,full_original35_qualified=False,actual_source_images_republished=False)))
put(Q+"/pack_evidence.py",Path(__file__).read_bytes())
rows=[]
for p in sorted(O.rglob("*")):
 if p.is_file():
  b=p.read_bytes();rows.append(dict(path=p.relative_to(O).as_posix(),local=str(p),**meta(b),git_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest(),encoding="base64" if p.suffix==".gz" else "utf-8"))
with (R/"binary-domain-publication-index.json").open("xb") as f:f.write(dump(rows))
print(json.dumps(dict(files=len(rows),bytes=sum(r["bytes"] for r in rows),packs=packs),sort_keys=True))

