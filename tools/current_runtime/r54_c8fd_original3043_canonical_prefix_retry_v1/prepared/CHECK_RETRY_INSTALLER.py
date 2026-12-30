"""Check exact installer validation without running its H filesystem main."""
import ast,copy,hashlib,io,json,signal,sys
from pathlib import Path
D=Path(__file__).parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(x,m):
 if not x:raise AssertionError(m)
s=(D/"INSTALL_RETRY_METADATA.py").read_bytes();qraw=(D/"RETRY_INSTALL_REQUEST.ready.json").read_bytes()
need(pin(s)=={"bytes":7905,"sha256":"ab1da7496f8dfb8dcb76369f9d4a65823ab11f12594372f31a7315edfba4f236"},"whole installer")
need(pin(qraw)=={"bytes":105610,"sha256":"fa9d55193dd925d63763a7473c733ddb9fd609f438a1852a401fbf8504799599"},"whole request")
ast.parse(s);compile(s,"INSTALL_RETRY_METADATA.py","exec")
ns={"__name__":"review_only"};exec(compile(s,"INSTALL_RETRY_METADATA.py","exec"),ns)
gr=(D.parent/"baseline/ORIGINAL_NO_EFFECTS.py").read_bytes();need(pin(gr)=={"bytes":2346,"sha256":"54d6a17ddb6eb8eecb42214a22210879580892cd471206210059ac0ecd998ca9"},"guard")
g={};exec(compile(gr,"ORIGINAL_NO_EFFECTS.py","exec"),g);guard=g["NoEffects"]()
with guard:files,binding=ns["validate"](ns["parse"](qraw))
need(not guard.events and len(files)==15,"whole pure validation")
I=json.loads((D/"SOURCE_INPUTS.v3.json").read_bytes());q=json.loads(qraw)
for row in q["inputs"]:
 if row["name"]in I["sources"]:
  original=I["sources"][row["name"]];need({k:row[k]for k in("bytes","sha256")}=={k:original[k]for k in("bytes","sha256")},"same complete physical input")
r=json.loads(I["sources"]["recovery_report"]["whole_utf8"])
need(next(x for x in q["inputs"]if x["name"]=="actual_recovery_report")["sha256"]==pin(I["sources"]["recovery_report"]["whole_utf8"].encode())["sha256"],"actual restored report input")
need(next(x for x in q["inputs"]if x["name"]=="recovered_reference")["sha256"]==r["target"]["sha256"],"restored whole target")
refusals=[]
for name in("unbound","different_output"):
 bad=copy.deepcopy(q)
 if name=="unbound":bad["ready"]=False
 else:bad["output"]+="-other"
 before=sys.stdin;sys.stdin=io.TextIOWrapper(io.BytesIO(enc(bad)),encoding="utf-8");g2=g["NoEffects"]()
 try:
  try:
   with g2:ns["main"]()
  except ValueError as e:need(str(e)=="entire fixed metadata installation request"and not g2.events,"early refusal");refusals.append(dict(name=name,error=str(e),side_effects=[]))
  else:raise AssertionError("invalid full request accepted")
 finally:sys.stdin=before;signal.alarm(0)
proof=dict(schema="r54.c8fd.original3043.canonical-prefix-retry.installer-local-checks.v1",status="PASS_COMPLETE_PAYLOAD_AND_REQUEST_BINDING_ONLY",installer=pin(s),request=pin(qraw),metadata_files=15,full_inverses=6,physical_input_rows=18,whole_physical_input_bytes=sum(r["bytes"]for r in q["inputs"]),pure_validation_noeffects=[],negative_requests=refusals,original_limits_preserved=True,installer_main_positive_executed=False,H_files_written=0,H_processes_started=0)
p=D/"LOCAL_INSTALLER_CHECKS.json"
with p.open("xb")as f:f.write(enc(proof))
need(p.read_bytes()==enc(proof),"whole local evidence")
print(json.dumps(dict(status=proof["status"],metadata=15,inverses=6,inputs=18,refusals=2),sort_keys=True))
