"""Source-only preparation for the complete Half264/12 archive; no archive or numerical gate execution."""
import ast,builtins,hashlib,json,os,stat,symtable,sys
from pathlib import Path
ROOT=Path("/home/qian-qi/heptatorch-1b03-half264-12-archive-source-v1")
def read(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink();b=p.read_bytes();z=p.lstat()
 assert all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns"));return b
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(p,v):p.open("x").write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
payload=json.loads(sys.stdin.buffer.read());source=payload["source"];raw=source.encode();assert sha(raw)==payload["pin"]["sha256"]and len(raw)==payload["pin"]["bytes"]
tree=ast.parse(source);compile(source,"producer.py","exec",dont_inherit=True,optimize=0)
up=payload["controls"]["upstream-signbit-archive.py"];assert sha(up.encode())=="cc3bc661f157275e539635e100eac5d9c5830a46d0c714ea0cfc38052b1b7517"
defs=up[up.index("def sha(raw):"):up.index('report=dict(status="RUNNING"')]
suffix=up[up.index(' dump(root/"manifest.json",manifest);mr='):]
assert defs in source and source.endswith(suffix)
table=symtable.symtable(source,"producer.py","exec");bound={s.get_name()for s in table.get_symbols()if s.is_assigned()or s.is_imported()or s.is_namespace()}|set(dir(builtins))|{"__name__","__file__"}
unknown=set()
def walk(t):
 for s in t.get_symbols():
  if s.is_global()and s.is_referenced()and s.get_name()not in bound:unknown.add(s.get_name())
 for child in t.get_children():walk(child)
walk(table);assert not unknown,sorted(unknown)
job_node=next(n for n in ast.walk(tree)if isinstance(n,ast.Assign)and any(isinstance(x,ast.Name)and x.id=="job_specs"for x in n.targets))
jobs=ast.literal_eval(job_node.value);assert len(jobs)==16;facts=[]
for label,job,expected in jobs:
 d=Path("/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs")/job
 exraw=read(d/"exit.json");ex=json.loads(exraw);request=json.loads(read(d/"request.json"));witness=json.loads(read(d/"exit.witness.json"))
 assert ex["job_id"]==request["job_id"]==witness["job_id"]==job and ex["launch_nonce"]==request["launch_nonce"]==witness["launch_nonce"]and witness["exit_sha256"]==sha(exraw)
 assert ex["exit_code"]==expected and ex["output_complete"]and ex["output_durable"]and not ex["cancelled"]
 for ch in("stdout","stderr"):
  b=read(d/(ch+".log"));assert ex["log_bytes"][ch]==dict(seen=len(b),stored=len(b))and ex["log_synced"][ch]and not ex["log_truncated"][ch]
 for name in("child.json","launch.json","owner-intent.json","started.json"):read(d/name)
 facts.append(dict(label=label,job_id=job,expected_and_actual_exit_code=expected,exit_sha256=sha(exraw)))
os.umask(0o077);ROOT.mkdir(exist_ok=False);(ROOT/"producer.py").write_bytes(raw);(ROOT/"stage.py").write_text(sys.argv[1])
dump(ROOT/"controls.json",payload["controls"])
report=dict(status="PASS_COMPLETE_HALF_COHORT_ARCHIVE_SOURCE_ONLY",producer=dict(bytes=len(raw),sha256=sha(raw)),whole_common_tar_writer_reader_post_census_suffix_exact=True,common_helper_definitions_exact=True,unresolved_global_names=[],all16_prior_job_terminal_receipts_verified=facts,archive_executed=False,native_executed=False,Torch_executed=False,original_264_and12_numeric_Owner_predicates_unchanged=True)
dump(ROOT/"source-admission.json",report);print(json.dumps(dict(status=report["status"],producer=report["producer"],prior_job_terminals=len(facts)),sort_keys=True),flush=True)
