"""Validate the immutable CI16 v2 package and its single reader repair."""
import ast,hashlib,json,os,pathlib,resource,signal,sys,time,types
P=pathlib.Path;q=json.loads("".join(sys.argv[1:]));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(60);t=time.monotonic();root=P(q["root"]);root.mkdir(parents=True);repo=root/"repository"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
fixed={}
for n,s in q["files"].items():
 p=P(n);assert not p.is_absolute()and ".."not in p.parts
 b=s.encode()
 if n.endswith(".py"):ast.parse(b,filename=n);compile(b,n,"exec")
 fixed[n]=put(repo/p,b)
pre=q["original_root"];c=P(pre)/"controls";old=(c/"ORIGINAL_CI16.py").read_bytes();parent=(c/"ORIGINAL_CI15.py").read_bytes()
assert pin(parent)==q["parent_reader"]
U=types.ModuleType("_ci16_v2_frozen_package_reader");U.__file__=str(c/"ORIGINAL_CI15.py");exec(compile(parent,U.__file__,"exec"),U.__dict__)
package,files=U.verify_package(repo,q["declaration"]);cfg=U.parse(files["INPUTS.json"]);prior=U.parse((c/"INPUTS16.json").read_bytes())
inv=U.parse(files["CANONICAL_READER_INVERSE.json"]);assert inv["before"]["whole_utf8"].encode()==old
current=old
for e in inv["edits"]:
 before=e["before"].encode();after=e["after"].encode();assert current.count(before)==1;current=current.replace(before,after,1)
assert len(inv["edits"])==1 and current==files["RUN_CI16.py"]==inv["after"]["whole_utf8"].encode()
for k in prior:
 if k not in("namespace","workflow"):assert cfg[k]==prior[k],k
assert set(cfg)==set(prior)|{"canonical_reader_repair"}
assert cfg["stage_count"]==16 and cfg["stage_budget_sum_seconds"]==3180 and cfg["workflow_timeout_minutes"]==60
assert pin((repo/cfg["workflow"]["path"]).read_bytes())==U.ident(cfg["workflow"])
pres=U.parse(files["PRESERVED_ORIGINAL15.json"]);oldpres=U.parse((P(pre)/"repository"/prior["census"]["namespace"]/"SPEC.json").read_bytes())
assert pres["old_file_edits"]==[] and pres["added_stage"]==cfg["stages"][0]
assert pres["whole_run_utf8"].encode()==parent and pres["new_wrapper"]==pin(current)and pres["new_workflow"]==cfg["workflow"]
recheck=(P(pre)/"RECHECK_REPORT.json").read_bytes();assert pin(recheck)==cfg["canonical_reader_repair"]["record_recheck"]
rr=U.parse(recheck);assert rr["status"]=="PASS_CORRECTED_CI16_RECORD_VALIDATION_ONLY"and rr["original_job_status"]=="FAIL_UNCHANGED"
R=dict(schema="r47.ci16.canonical-reader-package-preflight.v2",status="PASS_PACKAGE_AND_SINGLE_READER_REPAIR",files=fixed,manifest_verified=True,one_assertion_replaced=True,all_original16_stage_declarations_and_budgets_unchanged=True,all_original_source_package_pins_unchanged=True,complete_prior_failed_artifact_recheck=pin(recheck),original_GitHub_run_status="FAIL_UNCHANGED",source_executed=False,compiler_executed=False,native_executed=False,new_GitHub_execution=False,elapsed_seconds=time.monotonic()-t)
b=(json.dumps(R,sort_keys=True,indent=2)+"\n").encode();r=put(root/"REPORT.json",b);print(json.dumps(dict(status=R["status"],report=r,elapsed_seconds=R["elapsed_seconds"]),sort_keys=True))
