import ast,hashlib,json,os,sys
from pathlib import Path
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
O=Path("/home/qian-qi/heptatorch-1b03-bf16-half-remote-reader-preparation-v2");os.umask(0o077);O.mkdir(exist_ok=False);(O/"prepare.py").write_text(sys.argv[1])
raw=sys.stdin.buffer.read();(O/"prepare-input.json").write_bytes(raw);p=json.loads(raw);up=p["upstream"];assert hashlib.sha256(up.encode()).hexdigest()=="999b35657bdaaa38cdf26c22a7f3421dfc1431eaceffcfba2d030654e2ffa5d1"
(O/"complete-upstream-index-reader-v2.py").write_text(up)
configure=p["configure"];compile(configure,"configure-explicit-existing-range","exec");(O/"configure.py").write_text(configure);results=[]
assert [x["scope"]for x in p["fixtures"]]==["bf16copy280","half264-12"]
for x in p["fixtures"]:
 s=x["source"];b=s.encode();assert len(b)==x["pin"]["bytes"]and hashlib.sha256(b).hexdigest()==x["pin"]["sha256"]
 assert 'COMMIT="0000000000000000000000000000000000000000"'in s and '"1abcdef-abc-def"'in s
 inverse=s
 for e in reversed(x["edits"]):
  assert inverse.count(e["after"])==e["count"];inverse=inverse.replace(e["after"],e["before"])
 assert inverse==up and len(x["edits"])==22;ast.parse(s);compile(s,"unexecuted-syntax-fixture-"+x["scope"],"exec")
 producer=Path("/home/qian-qi/heptatorch-1b03-"+x["scope"]+"-archive-v1/producer.py").read_bytes();assert hashlib.sha256(producer).hexdigest()==x["config"]["producerSha"]
 whole=producer.decode();fragment=whole[whole.index(" seen=set();count=0;total=0;lookup="):whole.index(" actual=inspect(archive);parts=[]")]
 assert len(fragment.encode())==726 and hashlib.sha256(fragment.encode()).hexdigest()=="4b7f9468b7de4a801b6648de97adf4d3e840b72bba1d86f99c3928029f5fd2cf"
 (O/("unexecuted-syntax-fixture-"+x["scope"]+".py")).write_bytes(b);(O/(x["scope"]+"-whole-original-member-reader.py")).write_text(fragment)
 results.append(dict(scope=x["scope"],fixture_source=x["pin"],config=x["config"],edits=x["edits"],whole_upstream_source_inverse=True,whole_original_member_reader_sha256=hashlib.sha256(fragment.encode()).hexdigest(),original_members=x["config"]["members"],original_cases=x["config"]["cases"],original_sessions=x["config"]["sessions"],actual_commit_and_job_bound=False,range_or_member_reader_executed=False))
r=dict(status="PASS_SOURCE_ONLY_TWO_EXPLICIT_SCOPE_COMPLETE_CENSUS_READER_PREPARATION",fixtures=results,configure=dict(bytes=len(configure.encode()),sha256=hashlib.sha256(configure.encode()).hexdigest()),source_syntax_and_whole_inverse_checked=True,synthetic_bindings_only=True,actual_runtime_eligibility=False,native_executed=False,Torch_executed=False)
(O/"source-admission.json").write_text(json.dumps(r,sort_keys=True,indent=2)+"\n")
print(json.dumps(dict(status=r["status"],scopes=[x["scope"]for x in results],original_member_counts=[x["original_members"]for x in results],configure=r["configure"],source_only=True,synthetic_bindings_only=True),sort_keys=True),flush=True)
