from pathlib import Path
import hashlib,inspect,json,types,sys
p=Path('/home/agent/heptatorch-generator131-r3-v6/workspace59-validator-v1')
raw=(p/'validator.py').read_bytes();module=types.ModuleType('workspace59_validator');exec(compile(raw,str(p/'validator.py'),'exec',dont_inherit=True,optimize=0),module.__dict__)
assert list(inspect.signature(module.validate_workspace59).parameters)==['plan','archive','lookup']
spec=json.loads((p/'fixed-plan.json').read_bytes());assert len(spec['fixed_ci_sources'])==28
report=dict(status='PASS_NEW_VALIDATOR_COMPILE_IMPORT_AND_EXACT_THREE_ARGUMENT_INTERFACE',source=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),fixed_plan=dict(bytes=len((p/'fixed-plan.json').read_bytes()),sha256=hashlib.sha256((p/'fixed-plan.json').read_bytes()).hexdigest()),actual_flags=dict(isolated=sys.flags.isolated,no_site=sys.flags.no_site,optimize=sys.flags.optimize,dont_write_bytecode=sys.dont_write_bytecode),actual_artifact_validated=False,native_executed=False,Torch_executed=False,original131_qualified=False)
(p/'actual-format.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report,sort_keys=True))
