import ast,base64,hashlib,importlib.util,json,os,pathlib,subprocess,sys,time
ROOT=pathlib.Path("/home/agent/heptatorch-generator131-r3-v34")
SOURCE=ROOT/"desktop59-objects-v5"
OUT=ROOT/"desktop59-objects-v5-format-v1"
OUT.mkdir(parents=True,exist_ok=False)
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
raw=(SOURCE/"run.py").read_bytes();compile(raw,str(SOURCE/"run.py"),"exec",dont_inherit=True,optimize=0)
spec=importlib.util.spec_from_file_location("transport_v5",SOURCE/"run.py");M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
basis=(ROOT/"desktop59-v1-run-basis-for-format.py").read_bytes()
assert hashlib.sha256(basis).hexdigest()=="43e1b1391bc1dfadf3e2181dac82b5e01aac8367d493234c9aa284837d8dc3ee"
node=next(n for n in ast.parse(basis).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="CHECKOUT" for t in n.targets))
original_configs=ast.literal_eval(node.value)
spec=importlib.util.spec_from_file_location("support_closure_v5",SOURCE/"support_closure.py");C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
contract_raw=(SOURCE/"source-contract.json").read_bytes();contract=C.load(SOURCE/"source-contract.json",hashlib.sha256(contract_raw).hexdigest())
declared=C.declared_files(contract)
configs=[C.derive(cfg,contract)[0] if cfg["label"]=="support" else cfg for cfg in original_configs]
repo=OUT/"synthetic-only";repo.mkdir()
rows=[]
def actual(argv):
 start=time.monotonic();p=subprocess.Popen(list(map(str,argv)),cwd=repo,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={"PATH":os.defpath,"LANG":"C.UTF-8","LC_ALL":"C.UTF-8","GIT_CONFIG_GLOBAL":"/dev/null","GIT_CONFIG_NOSYSTEM":"1"})
 out,err=p.communicate(timeout=60)
 row=dict(argv=list(map(str,argv)),pid=p.pid,exit_code=p.returncode,stdout_base64=base64.b64encode(out).decode(),stderr_base64=base64.b64encode(err).decode(),stdout_bytes=len(out),stderr_bytes=len(err),elapsed_seconds=time.monotonic()-start)
 rows.append(row);assert p.returncode==0
 return out
git="/usr/bin/git";actual([git,"init","--quiet","--initial-branch=fixture"])
names=[".gitattributes",".gitignore","README.md","tools/a.py","tools/nested/thing.hepta","tools/unused.tar.xz","tools/unused.zip","tools/lib.so","tools/tmp.o","tools/hex/reference.hex","tools/tool.so/inner.py","tools/native-bin","tools/current_runtime/generator_abi_workspace32_v2/build.py","tests/generator_workspace32_abi59_ci_v1/ci.py",".github/workflows/hia-workspace32-original59.yml","tests/current_runtime_process.py","tests/current_runtime_fixtures.py","tests/current_runtime_generator_fixtures.py","tests/current_runtime_generator131.py","validation/native-modules.json","validation/native-owned-modules.json","validation/native-owned-sessions.json","validation/native-stack-budget.json","validation/owned-module-package.sha256","validation/owned-session-package.sha256","validation/stack-budget-package.sha256","validation/current-generator131-source/manifest.json","validation/current-generator131-source/complete.tar.xz","validation/current-generator131-source/nested/source.py","artifacts/current_runtime/unified_sqrt_l9_2662_v1/capsule-manifest.json","artifacts/current_runtime/unified_sqrt_l9_2662_v1/payload.tar.xz","hepta/__init__.py","docs/notes.md","examples/hia_bootstrap/prog.hepta","unwanted/root.py"]
names=sorted(set(names)|set(declared))
for name in names:
 path=repo/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_text("# synthetic local Git sparse-selection fixture: "+name+"\n");path.chmod(0o755 if name=="tools/native-bin" else 0o644)
actual([git,"-c","core.hooksPath=/dev/null","add","."])
actual([git,"-c","core.hooksPath=/dev/null","-c","user.name=Local sparse fixture","-c","user.email=fixture@example.invalid","commit","--quiet","-m","Local sparse selection fixture"])
tree=M.parse_tree(actual([git,"ls-tree","-r","-z","HEAD"]))
actual([git,"config","core.sparseCheckout","true"]);actual([git,"config","core.sparseCheckoutCone","false"])
checked=[]
for cfg in configs:
 (repo/".git/info/sparse-checkout").write_text(cfg["patterns"])
 actual([git,"read-tree","-mu","HEAD"])
 observed={p.relative_to(repo).as_posix() for p in repo.rglob("*") if ".git" not in p.relative_to(repo).parts and p.is_file()}
 expected=M.selected_members(tree,cfg["patterns"])
 assert observed==set(expected),(cfg["label"],observed^set(expected))
 for name in observed:
  path=repo/name;body=path.read_bytes()
  assert M.git_sha(body)==tree[name]["blob"] and path.stat().st_mode&0o777==int(tree[name]["mode"],8)&0o777
 checked.append(dict(family=cfg["label"],actual_files=len(observed),whole_selected_names=sorted(observed),entire_original_patterns=cfg["patterns"]))
actual([sys.executable,"-I","-S","-B",SOURCE/"run.py","--help"])
manifest=(SOURCE/"source-index.json").read_bytes();admitted=M.own(hashlib.sha256(manifest).hexdigest());assert len(admitted)==5
report=dict(status="PASS_COMPLETE_V5_SOURCE_CLOSURE_CLI_AND_REAL_GIT_SPARSE_RULES",source=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),original_plan_source=dict(bytes=len(basis),sha256=hashlib.sha256(basis).hexdigest()),source_only=True,real_isolated=sys.flags.isolated,real_no_site=sys.flags.no_site,real_no_bytecode=sys.dont_write_bytecode,actual_synthetic_git_rules=checked,complete_original_declared_source_paths=declared,original_package_list_count=7,entire_original_support_config=original_configs[1],derived_support_config=configs[1],actual_processes=rows,complete_producer_inputs=admitted,actual_original_desktop_transport_executed=False,native_HIA_executed=False,original59_qualified_here=False,original131_qualified=False)
(OUT/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(dict(status=report["status"],actual_sparse_profiles=len(checked),synthetic_files=len(names),processes=len(rows),source=report["source"],source_only=True),sort_keys=True))
