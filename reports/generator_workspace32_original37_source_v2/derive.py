from pathlib import Path
import ast,hashlib,json,shutil,subprocess,sys
parent=Path("/home/agent/heptatorch-generator131-r3-v6")
old=parent/"original37-v1";new=parent/"original37-v2";new.mkdir()
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),mode=420)
edits={}
for name in ("native37.py","pure37.py"):
 raw=(old/name).read_bytes()
 before=b"owner,[S.IMAGE],inputs)"
 after=b"owner,[S.IMAGE]*6,inputs)"
 assert raw.count(before)==1 and after not in raw
 edits[name]=[(before,after,1)]
edits["shared.py"]=[
 (b'heptatorch.generator131.original37-complete-source.v1',b'heptatorch.generator131.original37-complete-source.v2',1),
 (b'    need(argv==expected,"whole exact original pipeline argv and actual execution ID")',
 b'    need(argv==expected,"whole exact original pipeline argv and actual execution ID")\n    previous_root=Path(argv[4]).parent.parent\n    need(outer["argv"]==[outer["argv"][0],"-I","-S","-B",str(target),"--previous",str(previous_root),\n         "--output",str(args.abi_suite),"--source-manifest-sha256",DESKTOP_INDEX],\n         "entire actual outer transport-successor argv joins the same previous source root")',1)]
proof={"schema":"heptatorch.original37.source-v2-whole-inverse.v1","changes":{},"native_executed":False,"old_source_native_execution_occurred":False,"old_source_outcome_reclassified":False}
for path in sorted(old.iterdir()):
 if path.name=="source-index.json":continue
 raw=path.read_bytes();actual=raw
 for a,b,count in edits.get(path.name,[]):
  assert actual.count(a)==count
  actual=actual.replace(a,b)
 if path.name=="README.md":
  actual += b"\n## Source v2 review correction\n\nThe original full raw reader requires one expected image per child. This\nunexecuted source successor supplies all six identical image pins at both\nnative and pure call sites, and adds the complete outer transport argv join.\nThe complete v1 sources and counted inverse remain preserved. No v1 native\nfailure is invented; no native or pure outcome is transferred.\n"
 inverse=actual
 if path.name=="README.md":inverse=inverse[:len(raw)]
 for a,b,count in reversed(edits.get(path.name,[])):
  assert inverse.count(b)==count
  inverse=inverse.replace(b,a)
 assert inverse==raw
 (new/path.name).write_bytes(actual);(new/path.name).chmod(420)
 if path.suffix==".py":compile(actual,str(new/path.name),"exec",dont_inherit=True,optimize=0)
 proof["changes"][path.name]=dict(original=pin(raw),derived=pin(actual),edits=[dict(before=a.decode(),after=b.decode(),count=c) for a,b,c in edits.get(path.name,[])],whole_original_inverse_exact=True)
files={p.name:pin(p.read_bytes()) for p in sorted(new.iterdir())}
index={"schema":"heptatorch.generator131.original37-complete-source.v2","file_count":6,"files":files}
raw=(json.dumps(index,sort_keys=True,indent=2)+"\n").encode();(new/"source-index.json").write_bytes(raw);(new/"source-index.json").chmod(420)
cli=[]
for name in ("run.py","native37.py","pure37.py"):
 argv=[sys.executable,"-I","-S","-B",str(new/name),"--help"]
 r=subprocess.run(argv,capture_output=True,timeout=30);assert r.returncode==0 and not r.stderr
 cli.append(dict(argv=argv,exit_code=r.returncode,stdout=r.stdout.decode(),stderr=r.stderr.decode()))
proof["source_index_sha256"]=hashlib.sha256(raw).hexdigest()
(parent/"original37-v2-whole-inverse.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
report=dict(status="PASS_COMPLETE_SOURCE_INVERSES_AND_THREE_REAL_ISOLATED_CLIS",source_index_sha256=proof["source_index_sha256"],files=files,actual_CLIs=cli,native_executed=False,original37_qualified=False,original131_qualified=False)
(parent/"original37-v2-format.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(dict(status=report["status"],source_index_sha256=proof["source_index_sha256"],inverse_files=len(proof["changes"]))))
