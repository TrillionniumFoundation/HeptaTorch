import ast,hashlib,json,os,sys
from pathlib import Path
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
O=Path("/home/qian-qi/heptatorch-1b03-index866-transport-proof-archive-source-v1");os.umask(0o077);O.mkdir(exist_ok=False);(O/"prepare.py").write_text(sys.argv[1])
raw=sys.stdin.buffer.read();(O/"prepare-input.json").write_bytes(raw);p=json.loads(raw);s=p["source"];b=s.encode();assert len(b)==p["pin"]["bytes"]and hashlib.sha256(b).hexdigest()==p["pin"]["sha256"]
ast.parse(s);compile(s,"explicit-index866-transport-proof-archive","exec")
assert s.count('canonical=A/"complete.tar.xz"')==1 and '"all92-range","1a27be34728-10ced-1eb53",0' in s
assert '("suffix03-http408","1a27bbc88e2-10ced-1e9e9",1)' in s
assert "all_failed_HTTP_bodies_and_all_Git_streams_included=True"in s
(O/"producer.py").write_bytes(b);assert(O/"producer.py").read_bytes()==b
r=dict(status="PASS_SOURCE_ONLY_COMPLETE_TRANSPORT_PROOF_ARCHIVE",source=p["pin"],all92_and_original21091_member_terminal_admission_required=True,all_original_failure_results_retained=True,duplicate_exclusions_require_full_interval_byte_comparison=True,actual_range_or_archive_executed=False,native_executed=False,Torch_executed=False)
(O/"source-admission.json").write_text(json.dumps(r,sort_keys=True,indent=2)+"\n");print(json.dumps(r,sort_keys=True),flush=True)
