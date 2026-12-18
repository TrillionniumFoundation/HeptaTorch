#!/usr/bin/env python3
"""Finite source controls for the complete-validation precheckout ordering repair."""
import ast,hashlib,json,shutil,subprocess,sys,traceback,types
from pathlib import Path
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def load(path,name):
 raw=path.read_bytes();m=types.ModuleType(name);m.__file__=str(path)
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def run(root,candidate,inverse_path):
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 parent_raw=(root/"parent.py").read_bytes();candidate_raw=candidate.read_bytes();inverse=json.loads(inverse_path.read_bytes())
 assert pin(parent_raw)=={k:inverse["parent"][k]for k in ("bytes","sha256")}
 assert pin(candidate_raw)=={k:inverse["candidate"][k]for k in ("bytes","sha256")}
 original=parent_raw.decode();changed=candidate_raw.decode()
 at=original
 for e in inverse["exact_edits"]:
  assert at.count(e["old"])==1;at=at.replace(e["old"],e["new"])
 assert at==changed
 for e in reversed(inverse["exact_edits"]):
  assert at.count(e["new"])==1;at=at.replace(e["new"],e["old"])
 assert at==original and len(inverse["exact_edits"])==4
 marker="  ordered=sorted(fixed.items());batch="
 assert original[original.index(marker):]==changed[changed.index(marker):]
 for text in (original,changed):compile(text,"fixed-validation-producer","exec",dont_inherit=True,optimize=0);ast.parse(text)
 reader_raw=(root/"validation_inputs.py").read_bytes();manifest_raw=(root/"frozen-validation-tree.json").read_bytes()
 assert pin(reader_raw)==dict(bytes=7751,sha256="24ce4627ea27fbf4d299d71676a7e3253e5571ad9a77c301b55fe63c3b091c8a")
 assert pin(manifest_raw)==dict(bytes=743177,sha256="95f8b75a195b26c0cdb046d7eaa1b9f440d20e3c437b9fea9b067d5e7adac3fd")
 reader=load(root/"validation_inputs.py","complete_original_validation_manifest")
 manifest=json.loads(manifest_raw);fixed=reader.verify_manifest(manifest)
 assert len(manifest["entries"])==3432 and len(fixed)==2829 and sum(r["size"]for r in fixed.values())==708963896
 module=load(candidate,"new_tree_only_validation_producer")
 out=root/"controls-v1";out.mkdir()
 (out/"executed.py").write_bytes(Path(__file__).read_bytes())
 calls=[]
 def command(name,args,body=None):
  directory=out/name;directory.mkdir()
  result=subprocess.run(args,input=body,stdin=subprocess.DEVNULL if body is None else None,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60,check=False)
  (directory/"stdout").write_bytes(result.stdout);(directory/"stderr").write_bytes(result.stderr)
  receipt=dict(argv=args,exit_code=result.returncode,stdout_EOF=True,stderr_EOF=True,timeout_seconds=60,
   stdout=pin(result.stdout),stderr=pin(result.stderr))
  (directory/"terminal.json").write_text(json.dumps(receipt,sort_keys=True,indent=2)+"\n");calls.append(receipt)
  assert result.returncode==0
  return result.stdout
 git=shutil.which("git");assert git
 repo=out/"bare"
 command("01-init",[git,"init","--bare","--template=",str(repo)])
 prefix=[git,"--git-dir="+str(repo)]
 first=command("02-file",[*prefix,"hash-object","-w","--stdin"],b"first fixture\n").decode().strip()
 second=command("03-tool",[*prefix,"hash-object","-w","--stdin"],b"mode755 fixture only\n").decode().strip()
 sub=command("04-subtree",[*prefix,"mktree"],("100755 blob "+second+"\ttool\n").encode()).decode().strip()
 validation=command("05-validation",[*prefix,"mktree"],("040000 tree "+sub+"\tdir\n100644 blob "+first+"\tfile.txt\n").encode()).decode().strip()
 tree=command("06-root",[*prefix,"mktree"],("040000 tree "+validation+"\tvalidation\n").encode()).decode().strip()
 for blob in (first,second):
  p=repo/"objects"/blob[:2]/blob[2:];assert p.is_file()and not p.is_symlink();p.unlink();assert not p.exists()
 raw=command("07-only-tree-objects",[*prefix,"ls-tree","-r","-t","-z","--full-tree",tree,"validation"])
 expected={
  "validation":dict(path="validation",mode="040000",type="tree",sha=validation),
  "validation/dir":dict(path="validation/dir",mode="040000",type="tree",sha=sub),
  "validation/dir/tool":dict(path="validation/dir/tool",mode="100755",type="blob",sha=second),
  "validation/file.txt":dict(path="validation/file.txt",mode="100644",type="blob",sha=first)}
 assert module.parse_tree(raw)==expected
 for blob in (first,second):assert not(repo/"objects"/blob[:2]/blob[2:]).exists()
 refusals=[]
 variants={
  "duplicate-entry":raw+raw.split(bytes([0]))[0]+bytes([0]),
  "unexpected-object-kind":raw.replace(b" tree ",b" commit ",1),
  "old-size-column-refused":raw.replace(bytes([9]),b" -"+bytes([9]),1)}
 for name,value in variants.items():
  try:module.parse_tree(value)
  except (ValueError,UnicodeError)as exc:refusals.append(dict(name=name,exception=type(exc).__name__,message=str(exc)))
  else:raise AssertionError("required metadata refusal "+name)
 report=dict(schema="heptatorch.validation2829.tree-only-order.controls.v3",
  status="PASS_FINITE_PRECHECKOUT_SOURCE_CONTROLS_ONLY",parent=pin(parent_raw),candidate=pin(candidate_raw),
  complete_whole_source_inverse=True,exact_literal_edits=4,all_final_blob_sizes_payloads_original_reader_and_postreads_byte_unchanged=True,
  original_complete_manifest=dict(entries=3432,files=2829,file_bytes=708963896),
  actual_missing_blob_tree_only_listing=True,actual_tree_entries=len(expected),actual_git_processes=calls,
  positive_controls=2,required_refusals=refusals,network_executed=False,compiler_executed=False,native_HIA_executed=False,
  Torch_executed=False,complete_validation_deployment_executed=False,original35_executed=False)
 raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();(out/"report.json").write_bytes(raw)
 print(json.dumps(dict(status=report["status"],positive_controls=2,required_refusals=len(refusals),report=pin(raw)),sort_keys=True),flush=True)
if __name__=="__main__":
 run(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]))

