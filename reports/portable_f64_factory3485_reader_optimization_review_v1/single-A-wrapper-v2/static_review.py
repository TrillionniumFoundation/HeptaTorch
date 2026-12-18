"""Read-only byte/AST review of the fixed single-A wrapper; never run it."""
import ast,hashlib,json
from pathlib import Path
R=Path("/dev/shm/heptatorch-noalias-parser-reader-c10d-v1/single-bind-v2")
raw=(R/"execute.py").read_bytes();old=(R/"basis.py").read_bytes();q=json.loads((R/"inverse.json").read_bytes())
assert len(raw)==9597 and hashlib.sha256(raw).hexdigest()=="9f413407f076a6be4a2e6254529964988116a693047b211c377b7de7f6843c1b"
assert len(old)==8959 and hashlib.sha256(old).hexdigest()=="2b0500b85ad0f2e76fb934eec6eb8eac10af6e087309729a9398644083fe6c7f"
assert len(q["edits"])==13
candidate=old
for row in q["edits"]:
 a,b=row["before"].encode(),row["after"].encode();n=row["offset"]
 assert candidate.count(a)==1 and candidate[n:n+len(a)]==a
 candidate=candidate[:n]+b+candidate[n+len(a):]
assert candidate==raw
for row in reversed(q["edits"]):
 a,b=row["before"].encode(),row["after"].encode();n=row["offset"]
 assert candidate[n:n+len(b)]==b
 candidate=candidate[:n]+a+candidate[n+len(b):]
assert candidate==old
a,b=ast.parse(old),ast.parse(raw)
fa={n.name:n for n in a.body if isinstance(n,ast.FunctionDef)}
fb={n.name:n for n in b.body if isinstance(n,ast.FunctionDef)}
assert list(fa)==list(fb)
for name in q["unchanged_function_asts"]:assert ast.dump(fa[name])==ast.dump(fb[name])
def runner_calls(tree):
 return [ast.dump(n) for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)
         and isinstance(n.func.value,ast.Name) and n.func.value.id=="runner" and n.func.attr=="process"]
assert runner_calls(a)==runner_calls(b) and len(runner_calls(b))==1
payload_raw=(R/"request-payload.json").read_bytes();payload=json.loads(payload_raw)
assert len(payload_raw)==8811 and hashlib.sha256(payload_raw).hexdigest()=="f1b09f4049fc01e00425e17019c75d4824bb595c0ac5447c3a356413329a831b"
assert len(payload["files"])==48 and payload["files"]==q["files"]
pkg=R.parent/"package-v1"
lock_raw=(pkg/"inputs.json").read_bytes();lock=json.loads(lock_raw)
assert hashlib.sha256(lock_raw).hexdigest()=="40e664b9930f570a3871be4d413f50e4fc3f02aea18b4f88df908293a6e80c56"
assert set(payload["files"])==set(lock["files"])|{"inputs.json"}
for name,row in payload["files"].items():
 v=(pkg/name).read_bytes()
 assert row==dict(bytes=len(v),sha256=hashlib.sha256(v).hexdigest())
env={}
def literal(node):
 if isinstance(node,ast.Constant):return node.value
 if isinstance(node,ast.Name):return env[node.id]
 if isinstance(node,ast.List):return [literal(v) for v in node.elts]
 if isinstance(node,ast.BinOp) and isinstance(node.op,ast.Div):return literal(node.left)/literal(node.right)
 if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and len(node.args)==1 and not node.keywords:
  if node.func.id=="Path":return Path(literal(node.args[0]))
  if node.func.id=="str":return str(literal(node.args[0]))
 raise AssertionError(ast.dump(node))
for n in b.body:
 if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ("OUT","PACKAGE","PYTHON"):
  env[n.targets[0].id]=literal(n.value)
command=next(n.value for n in fb["execute"].body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=="command")
assert literal(command)==payload["command"]
result=dict(status="PASS_READ_ONLY_THIRTEEN_SPAN_INVERSE_WITH_ONE_CENSUS_PREDICATE_GAP",
 changed_wrapper=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),entry_spans=13,
 fixed_runtime_files=48,whole_inverse=True,whole_forward=True,
 unchanged_helpers=q["unchanged_function_asts"],original_runner_process_call_ast_equal=True,
 exact_command_matches_payload=True,actual_current_desktop_tree_observed=False,
 finding=dict(kind="unlisted_special_files_ignored_by_new_recursive_census",
  explanation="An extra non-symlink FIFO/socket/device is in population but is neither is_file nor is_dir; both set equalities and the no-symlink predicate can remain true.",
  original_flat_census="All immediate names were included by iterdir, so an additional special-file name was rejected.",
  affected_run="669b is already launched; this review does not edit, stop, restart or relabel it.",
  scope="Source predicate counterexample; not evidence that the actual 6677 tree contained any special file."),
 wrapper_executed=False,reader_executed=False,native_executed=False,Torch_executed=False)
print(json.dumps(result,sort_keys=True,indent=2))
