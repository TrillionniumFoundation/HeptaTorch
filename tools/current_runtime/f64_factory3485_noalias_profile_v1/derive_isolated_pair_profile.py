"""Explicit source-owned profile derivation for four isolated original readers."""
import ast,hashlib,json,pprint,re
from pathlib import PurePosixPath
ORIGINAL_BYTES=28576
ORIGINAL_SHA256="882251cd128b73bd6ec606b8411da747f6bdff1660dd7b9c1a71d1ffc71a1597"
PAIR_PACKAGE="tools/current_runtime/portable_f64_factory3485_noalias_pair_v2"
def need(ok,message):
 if not ok:raise ValueError("explicit isolated pair profile: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def definitions(raw):
 text=raw.decode();return[(n.name,ast.get_source_segment(text,n))for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))]
def source_pins(files):
 need(type(files)is dict and {"read_pair.py","inputs.json"}<=set(files),"complete source-owned reader and lock")
 normalized={}
 for name,row in sorted(files.items()):
  need(type(name)is str and name and "\\"not in name,"ordinary source spelling")
  path=PurePosixPath(name)
  need(str(path)==name and not path.is_absolute()and ".."not in path.parts,"canonical relative source path")
  need(type(row)is dict and set(row)=={"bytes","sha256","mode"},"exact source fields")
  need(type(row["bytes"])is int and row["bytes"]>=0 and type(row["mode"])is int and row["mode"]==0o644,"complete ordinary source bytes/mode")
  need(type(row["sha256"])is str and re.fullmatch("[0-9a-f]{64}",row["sha256"])is not None,"whole source digest")
  normalized[name]=dict(row)
 need(normalized["read_pair.py"]["bytes"]>0 and normalized["inputs.json"]["bytes"]>0,"nonempty executable source and lock")
 return normalized
def derive(original,files):
 need(type(original)is bytes and (len(original),sha(original))==(ORIGINAL_BYTES,ORIGINAL_SHA256),"whole unchanged36bf profile")
 files=source_pins(files);lock=files["inputs.json"]["sha256"];reader=files["read_pair.py"]["sha256"]
 first='    inputs.record(reader, lock["files"]["binding.py"])\n'
 inserted=first+(
  '    isolated_package = ROOT / '+repr(PAIR_PACKAGE)+'\n'
  '    isolated_source_pins = '+pprint.pformat(files,sort_dicts=True,width=100).replace("\n","\n    ")+'\n'
  '    for relative, record in isolated_source_pins.items():\n'
  '        inputs.record(isolated_package / relative, record)\n'
  '    isolated_reader = isolated_package / "read_pair.py"\n'
  '    isolated = load(isolated_reader, "explicit_four_original_reader_processes",\n'
  '                    inputs, '+repr(reader)+')\n')
 argv='    argv = [source_python, "-I", "-S", "-B", str(reader),\n'
 arguments='            "--expected-lock-sha256", COLD_LOCK_SHA, "--output", str(output / "pair.json")]\n'
 new_arguments='            "--expected-lock-sha256", COLD_LOCK_SHA,\n            "--expected-reader-lock-sha256", '+repr(lock)+',\n            "--output", str(output / "pair.json")]\n'
 result='    result = parse(raw)\n'
 readback=result+(
  '    isolated_execution = isolated.verify_execution(output / "pair.json",\n'
  '        '+repr(lock)+', bind=inputs.bind)\n'
  '    need(type(isolated_execution) is dict\n'
  '         and isolated_execution.get("schema") == "heptatorch.noalias3485.isolated-pair-execution-readback.v2"\n'
  '         and isolated_execution.get("status") == "PASS_COMPLETE_FOUR_ISOLATED_ORIGINAL_BINDINGS_READBACK_ONLY"\n'
  '         and isolated_execution.get("original_pair_function_executed") is False\n'
  '         and isolated_execution.get("binding_reader_reexecuted") is False\n'
  '         and isolated_execution.get("subprocess_launched") is False\n'
  '         and isolated_execution.get("permanent_audit_hook_installed") is False\n'
  '         and isolated_execution["main_pair_result"]["path"] == str(output / "pair.json")\n'
  '         and isolated_execution["main_pair_result"]["bytes"] == len(raw)\n'
  '         and isolated_execution["main_pair_result"]["sha256"] == sha(raw),\n'
  '         "complete source-owned isolated execution readback")\n')
 returned='                        original_source_interpreter=source_interpreter), output\n'
 new_returned=('                        original_source_interpreter=source_interpreter,\n'
  '                        isolated_original_reader_execution=isolated_execution,\n'
  '                        isolated_reader_source_pins=isolated_source_pins,\n'
  '                        isolated_reader_lock_sha256='+repr(lock)+',\n'
  '                        original_pair_function_executed=False), output\n')
 edits=[
  ("bind the entire separate source-owned reader and original cold consumer",first,inserted),
  ("invoke the explicitly pinned isolated reader entry",argv,argv.replace("str(reader)","str(isolated_reader)")),
  ("retain old consumer identity and add the independent reader lock",arguments,new_arguments),
  ("independently verify every isolated execution artifact",result,readback),
  ("retain complete readback and explicit source execution identity",returned,new_returned)]
 current=original;rows=[]
 for label,before,after in edits:
  left,right=before.encode(),after.encode()
  need(current.count(left)==1 and right not in current,"one whole source anchor: "+label)
  offset=current.index(left);current=current[:offset]+right+current[offset+len(left):]
  rows.append(dict(label=label,offset=offset,before=before,after=after))
 restored=current
 for row in reversed(rows):
  offset=row["offset"];left=row["before"].encode();right=row["after"].encode()
  need(restored[offset:offset+len(right)]==right,"whole inverse span")
  restored=restored[:offset]+left+restored[offset+len(right):]
 need(restored==original,"complete original profile recovered")
 old,new=definitions(original),definitions(current)
 need([x[0]for x in old]==[x[0]for x in new],"every original complete definition retained")
 changed=[a[0]for a,b in zip(old,new,strict=True)if a!=b]
 need(changed==["whole_pair_reader"],"only explicit pair process routing changes")
 compile(current,"<explicit-isolated-pair-profile>","exec",dont_inherit=True,optimize=0)
 for fixed in (
  '    packages = [backend(inputs, row["consumer_package"]) for row in top]\n',
  '    inputs.record(reader, lock["files"]["binding.py"])\n',
  '    terminal = runner.process(argv, package, output / "process")\n',
  '    need(result["profile"] == COLD_PROFILE and result["source"]["sha256"] == SOURCE\n',
  '    inputs.recheck()\n'):
  need(original.count(fixed.encode())==current.count(fixed.encode()),"unchanged original admission predicate or supervisor call")
 return current,dict(
  schema="heptatorch.noalias3485.explicit-isolated-pair-profile-inverse.v1",
  original=dict(bytes=len(original),sha256=sha(original)),
  derived=dict(bytes=len(current),sha256=sha(current)),
  edits=rows,whole_inverse_exact=True,changed_definitions=changed,
  unchanged_complete_definitions=[a[0]for a,b in zip(old,new,strict=True)if a==b],
  original_consumer_lock_unchanged=True,original_source_interpreter_unchanged=True,
  original_source_runner_unchanged=True,original_outer_deadline_and_memory_unchanged=True,
  source_owned_reader_package=PAIR_PACKAGE,source_owned_reader_files=files,
  source_owned_reader_lock_sha256=lock,
  old_cold_receipts_modified=False,old_consumer_sources_modified=False,
  pair_executed=False,profile_admission_executed=False,native_executed=False,Torch_executed=False,
  numerical_qualification_transferred=False)
