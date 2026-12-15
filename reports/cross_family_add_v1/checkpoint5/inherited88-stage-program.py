import ast,hashlib,json,os,sys,traceback
from pathlib import Path
root=Path("/home/qian-qi/heptatorch-1b03-cross-add2281-inherited88-source-v1");root.mkdir(exist_ok=False);os.umask(0o077)
raw=sys.stdin.buffer.read();files=json.loads(raw);(root/"payload.json").write_bytes(raw);(root/"producer.py").write_text(sys.argv[1])
report=dict(status="STAGING",native_executed=False,Torch_executed=False)
try:
 source=root/"source";source.mkdir()
 assert files["build_binding.py"].count("@@EXECUTION2230_SHA@@")==1
 files["build_binding.py"]=files["build_binding.py"].replace("@@EXECUTION2230_SHA@@",hashlib.sha256(files["frozen/original2230_execution_adapter.py"].encode()).hexdigest())
 for name,body in files.items():
  ast.parse(body);p=source/name;p.parent.mkdir(parents=True,exist_ok=True);p.open("x").write(body);p.chmod(0o400)
 recipe=Path("/data/heptatorch-1b03-cross217220-reference88-v1/source/recipes.jsonl").read_bytes()
 (source/"recipes.jsonl").open("xb").write(recipe);(source/"recipes.jsonl").chmod(0o400)
 sys.path.insert(0,str(source));import cases,gate,execution_adapter,execution_support,support,build_binding
 inventory=execution_support.producer_inventory();assert set(inventory)==set(files)|{"recipes.jsonl"}
 raw_specs,specs=cases.load(source/"recipes.jsonl");assert raw_specs==recipe and len(specs)==88
 rows=[json.loads(line)for line in Path("/data/heptatorch-1b03-cross217220-reference88-v1/reference/observations.jsonl").read_bytes().splitlines()]
 counts=execution_support.expected_counts(rows)
 proofs={}
 for role in("qualify","read_record","run"):
  derived,proof=execution_adapter.derive(role);ast.parse(derived);proofs[role]=proof
 report.update(status="PASS_COMPLETE_ORIGINAL88_SOURCE_AND_DENOMINATORS_ONLY",producer_files=inventory,expected_counts=counts,
   full_original_gate_admission=gate.ADMISSION,execution_derivations=proofs,producer_derivation=execution_support.DERIVATION)
except BaseException as ex:
 report.update(status="FAIL",error=str(ex),traceback=traceback.format_exc());raise
finally:(root/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(dict(status=report["status"],files=len(inventory),counts=counts)),flush=True)
