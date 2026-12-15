import hashlib,json,os,subprocess,sys,types
from pathlib import Path
root=Path("/data/heptatorch-1b03-originalsum32-archive-controls-v1");root.mkdir(exist_ok=False)
control=Path("/data/heptatorch-1b03-originalsum32-evidence-v1/control")
archive_code=(control/"archive_evidence.py").read_bytes()
verify_code=(control/"verify_archive.py").read_bytes()
assert hashlib.sha256(archive_code).hexdigest()=="5c2228a96c9e8fb57cd5b73d983ef0b5b1c36da26293d165deac0049b8e5b796"
assert hashlib.sha256(verify_code).hexdigest()=="f6cbd2de000abb7fd415ee7e4fbcdecf29d0c81d4fbc500bd7a5b67668ae059c"
source=root/"input";source.mkdir();(source/"empty").mkdir();(source/"payload:0").write_bytes(b"\x00\xffwhole\nbinary\n");os.link(source/"payload:0",source/"hardlink");(source/"link").symlink_to("payload:0")
module=types.ModuleType("fixed_original_archiver");module.__file__=str(control/"archive_evidence.py")
exec(compile(archive_code,module.__file__,"exec"),module.__dict__)
manifest=module.pack(root/"archive",{"sample":root},["sample/input"])
rows=[]
for label,negative in (("complete",False),("unlisted-extra-file",True)):
 if negative:(source/"unlisted-extra-file").write_bytes(b"rejection fixture, not native evidence\n")
 argv=[sys.executable,"-I","-S","-B",str(control/"verify_archive.py"),"--archive-directory",str(root/"archive"),"--output",str(root/(label+"-result.json"))]
 result=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 (root/(label+".stdout")).write_bytes(result.stdout);(root/(label+".stderr")).write_bytes(result.stderr)
 assert (result.returncode!=0) if negative else (result.returncode==0)
 if negative:assert b"all and only every physical selected file and directory" in result.stderr
 rows.append(dict(label=label,expected_rejection=negative,exit_code=result.returncode,stdout_bytes=len(result.stdout),stderr_bytes=len(result.stderr),argv=argv))
report=dict(status="PASS_ARCHIVE_TRANSPORT_CONTROLS_ONLY",complete_binary_empty_directory_hardlink_symlink_preserved=True,extra_unlisted_file_rejected=True,controls=rows,native_executed=False,numerical_qualification_claimed=False)
(root/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(report,sort_keys=True))
