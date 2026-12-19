import ast,hashlib,json,pathlib,stat,subprocess,sys
base=pathlib.Path("/run/heptatorch-optimizer-f64-workbench-v3")
files=json.loads((base/"whole3708-native-restore-bundle.json").read_bytes());root=base/"whole3708-native-package-v1"
assert len(files)==15;root.mkdir(exist_ok=False)
for name,row in files.items():
 b=row["content"].encode();assert {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}==row["identity"]
 p=root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);p.chmod(0o644)
 assert p.read_bytes()==b and stat.S_IMODE(p.stat().st_mode)==0o644
 if name.endswith(".py"):ast.parse(b,filename=name)
helps=[]
for name in ("build.py","resource_build.py"):
 p=subprocess.run([sys.executable,"-I","-S","-B",str(root/name),"--help"],capture_output=True,timeout=30)
 assert p.returncode==0 and not p.stderr
 for flag in (b"--prior-native",b"--f64-package",b"--actual-current",b"--basis-native",b"--compiler",b"--output"):assert flag in p.stdout
 helps.append({"name":name,"stdout":{"bytes":len(p.stdout),"sha256":hashlib.sha256(p.stdout).hexdigest()},"exit_code":p.returncode})
print(json.dumps({"status":"PASS_COMPLETE_NATIVE15_SYNTAX_AND_TWO_NEW_CLI_ONLY","files":15,"help":helps,"physical_preflight_executed":False}))
