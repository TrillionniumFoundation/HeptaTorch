import ast,hashlib,json,os,stat,sys
from pathlib import Path
R=Path("/home/qian-qi/heptatorch-1b03-index866-final-remote-archive-source-v1");os.umask(0o077);R.mkdir(exist_ok=False);(R/"stage.py").write_text(sys.argv[1])
p=json.loads(sys.stdin.buffer.read());raw=p["source"].encode();assert len(raw)==11141 and hashlib.sha256(raw).hexdigest()=="3cbd245771ec662054d3595f7ebf399b96aaf4f15d59c6e706db1cf56bdc0a50"
ast.parse(raw);compile(raw,"reader.py","exec",dont_inherit=True,optimize=0);(R/"reader.py").write_bytes(raw)
source=Path("/home/qian-qi/heptatorch-1b03-index866-archive-v2/producer.py").read_bytes();assert hashlib.sha256(source).hexdigest()=="8c985c16291bf1f3ef6a3016634b17f19181de0eefe78333116b3ce57c39b7c2"
t=source.decode();defs=t[t.index("def sha(raw):"):t.index('report=dict(status="RUNNING"')];fragment=t[t.index(" seen=set();count=0;total=0;lookup="):t.index(" actual=inspect(archive);parts=[]")]
compile(defs,"definitions.py","exec",dont_inherit=True,optimize=0);compile("if True:\n"+fragment,"fragment.py","exec",dont_inherit=True,optimize=0)
(R/"upstream-archive-producer.py").write_bytes(source);(R/"whole-original-definitions.py").write_text(defs);(R/"whole-original-member-reader.py").write_text(fragment)
report=dict(status="PASS_SOURCE_ONLY_REMOTE_ARCHIVE_READER_PREPARATION",source=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),original_full_producer=dict(bytes=len(source),sha256=hashlib.sha256(source).hexdigest()),whole_original_member_reader_and_post_census=dict(bytes=len(fragment.encode()),sha256=hashlib.sha256(fragment.encode()).hexdigest()),standalone_syntax_compile=True,actual_range_or_archive_reader_executed=False,native_executed=False,Torch_executed=False,all92_remote_and_all21091_original_members_required=True)
(R/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n");print(json.dumps(report,sort_keys=True),flush=True)
