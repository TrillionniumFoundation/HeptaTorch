from pathlib import Path
import hashlib,json,subprocess,sys
P=Path(sys.argv[1])if len(sys.argv)>1 else Path("/tmp/heptatorch-d5c0a953b5f8-unified-source-bridge");OUT=P/"source-install-v1"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
cases=["success","existing-target","closed-extra","symlink-input","hardlink-input","wrong-request-byte","write-fault","publish-collision","input-changed"];results=[]
for case in cases:
 r=subprocess.run([sys.executable,"-I","-S","-B",str(P/"CHECK_INSTALL_FILESYSTEM_CHILD.v1.py"),str(P),case],capture_output=True,text=True,timeout=35)
 record=dict(case=case,returncode=r.returncode,stdout=r.stdout,stderr=r.stderr);path=OUT/("filesystem-"+case+".json");data=enc(record)
 if path.exists():raise ValueError("actual filesystem record already exists: "+case)
 path.write_bytes(data)
 if r.returncode:raise ValueError(case+" failed: "+r.stderr)
 value=json.loads(r.stdout)
 if value["status"]!="PASS_EXPECTED_FILESYSTEM_BOUNDARY":raise ValueError("wrong actual result")
 results.append(value)
report=dict(schema="r54.unified.source27.actual-local-production-filesystem-boundaries.v1",status="PASS_NINE_REAL_FILESYSTEM_CASES",cases=results,complete_production_install_main_unchanged=True,complete_production_Reader_unchanged=True,positive_and_all_refusal_failures_actually_executed=True,
 scope="Production filesystem lifecycle with an explicit three-real-file derivation adapter. Full production metadata/control verification is independently executed. The full1833 input read loop awaits remote execution.",
 full_original_input_loop_locally_executed=False,H_executed=False,model_executed=False,full_SOURCE_admission=None)
(OUT/"LOCAL_INSTALL_MAIN_FILESYSTEM_CHECKS.json").write_bytes(enc(report));print(json.dumps(dict(status=report["status"],cases=len(results),report=pin(enc(report))),sort_keys=True))
