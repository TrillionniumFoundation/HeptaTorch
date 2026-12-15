#!/usr/bin/env python3
"""Exact scoped publisher; complete actual stdout, stderr and stdin for every Git child."""
import hashlib,json,os,subprocess as real,sys,time,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
ORIGINAL_SHA="01e99a1628737e5bb1ab2ce5cba934f22474738d5d0a97144729bb80c212cc4a"
PUBLICATION_ROOT="/home/qian-qi/heptatorch-1b03-cross2230-publication-git-v1"
PRIVATE_OBJECTS=PUBLICATION_ROOT+"/objects"
ARCHIVE_ROOT="/home/qian-qi/heptatorch-1b03-cross2230-complete-publication-v1"
ARCHIVE_SHA="77539aad4d0273b40c1725923ecf90fd3f196025127797a53fd0d36b91d7ee67"
RECEIPT_SHA="8b6fd33e8bdc1ebf2739789f7b625947ba7a389cae63e3ae3244a6beaf63a3fb"
ALLOWED_PATHS={ "evidence/cross-family2230-complete/"+name for name in
 ("complete.tar.xz.part-000","complete.tar.xz.part-001","files.json","archive-receipt.json") }
CHANGES=[
  [
    "import subprocess",
    "import subprocess as _original_subprocess\nsubprocess = _CAPTURE_PROCESS"
  ],
  [
    "    need({x[\"path\"] for x in files}==set([\"evidence/common2019-logical147-complete/complete.tar.xz\",\"evidence/common2019-logical147-complete/files.json\",\"evidence/common2019-logical147-complete/archive-receipt.json\"]) and args.parent==\"bbb392a7caea55905b96070775cc5cab4f628772\",\"exact authorized logical147 three files and fixed parent\")",
    "    need({x[\"path\"] for x in files}.issubset(_ALLOWED_PATHS) and {x[\"path\"] for x in files}==set(manifest[\"exact_paths\"]) and args.parent==manifest[\"parent\"] and manifest[\"archive_sha256\"]==_ARCHIVE_SHA,\"exact authorized cross2230 archive members and parent\")"
  ],
  [
    "args.branch==\"codex/hia-common2019-logical147-raw-20261215\"",
    "args.branch==\"codex/hia-cross-family2230-full-raw-20261214\""
  ],
  [
    "    need(output.resolve().is_relative_to(Path(\"/data\")),\"publication files and private index use data filesystem\")",
    "    need(output.resolve().is_relative_to(Path(_PUBLICATION_ROOT)),\"private publication and index in the explicit task root filesystem directory\")"
  ],
  [
    "    need(objects.is_relative_to(Path(\"/data/heptatorch-1b03-sum2-publication-v2\")),\"explicit task-owned data object store\")",
    "    need(objects==Path(_PRIVATE_OBJECTS),\"exact task-owned private root object store\")"
  ],
  [
    "                and item[\"path\"] in (\"evidence/common2019-logical147-complete/complete.tar.xz\",\"evidence/common2019-logical147-complete/files.json\",\"evidence/common2019-logical147-complete/archive-receipt.json\"),\"explicit confined evidence Git path\")",
    "                and item[\"path\"] in _ALLOWED_PATHS,\"explicit confined cross2230 archive Git path\")"
  ],
  [
    "            source=Path(item[\"source\"]).resolve(strict=True)\n",
    "            source=Path(item[\"source\"]).resolve(strict=True)\n            need(source.parent==Path(_ARCHIVE_ROOT) and source.name==relative.name,\"exact archive source and destination names\")\n"
  ],
  [
    "report=dict(schema=\"heptatorch.explicit-private-data-git-object-publication.v1\",status=\"RUNNING\",parent=args.parent,",
    "report=dict(schema=\"heptatorch.cross2230.explicit-private-root-git-publication.v1\",status=\"RUNNING\",parent=args.parent,publisher_derivation=_DERIVATION,"
  ],
  [
    "shared_worktree_not_modified=True,full29920_qualification_claimed_by_publisher=False",
    "shared_worktree_not_modified=True,runtime_qualification_inferred_from_push=False"
  ]
]
def need(ok,message):
    if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def derive():
    path=HERE/"frozen_publisher.py";original=path.read_bytes();need(sha(original)==ORIGINAL_SHA,"whole immutable original publisher")
    derived=original
    for before,after in CHANGES:
        need(derived.count(before.encode())==1,"one exact publication scope replacement")
        derived=derived.replace(before.encode(),after.encode(),1)
    inverse=derived
    for before,after in reversed(CHANGES):
        need(inverse.count(after.encode())==1,"one exact inverse publication scope replacement")
        inverse=inverse.replace(after.encode(),before.encode(),1)
    need(inverse==original and path.read_bytes()==original,"whole original publisher inverse")
    return derived,dict(schema="heptatorch.cross2230.exact-publisher-adapter.v1",original_sha256=sha(original),derived_sha256=sha(derived),
        declared_changes=len(CHANGES),complete_original_publisher_inverse=True,
        shared941_HEAD_and_real_index_guards_preserved=True,private_object_index_and_exact_lease_readback_predicates_preserved=True,
        authorized_new_scope_only=True,complete_all_git_child_stream_capture=True)
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"Python -I -S -B")
    raw=(Path(ARCHIVE_ROOT)/"archive-receipt.json").read_bytes()
    need(sha(raw)==RECEIPT_SHA,"whole final actual archive receipt")
    receipt=json.loads(raw);need(receipt["status"]=="PASS_COMPLETE_ARCHIVE_READBACK"and receipt["archive"]["sha256"]==ARCHIVE_SHA
        and receipt["files"]==5804 and receipt["tar_members"]==5805 and receipt["original_bytes"]==951677603
        and receipt["all_input_bytes_modes_physical_and_census_unchanged"],"complete actual raw archive and census")
    need(sys.argv.count("--output")==1,"one explicit output")
    output=Path(sys.argv[sys.argv.index("--output")+1]).absolute()
    need(output.is_relative_to(Path(PUBLICATION_ROOT)),"only explicit task root output")
    derived,proof=derive();rows=[]
    def save_rows():
        (output/"all-git-processes.json").write_text(json.dumps(dict(schema="heptatorch.complete-actual-git-child-streams.v1",processes=rows),sort_keys=True,indent=2)+"\n")
    def capture(command,*args,**kwargs):
        need(isinstance(command,list)and command and command[0]=="git"and not args,"only unchanged explicit Git argv")
        need(kwargs.get("stdout")==real.PIPE and kwargs.get("stderr")==real.PIPE,"all original Git streams captured")
        need(not kwargs.get("shell")and not kwargs.get("text")and kwargs.get("encoding")is None,"original non-shell binary stream protocol")
        folder=output/"git-processes"/str(len(rows)).zfill(4);folder.mkdir(parents=True,exist_ok=False)
        input_raw=kwargs.get("input");need(input_raw is None or isinstance(input_raw,bytes),"whole binary command input")
        input_raw=b""if input_raw is None else input_raw
        (folder/"stdin").write_bytes(input_raw)
        row=dict(argv=command,check_requested=bool(kwargs.get("check")),started=False,timed_out=False,
            stdin=dict(bytes=len(input_raw),sha256=sha(input_raw)),process_directory=str(folder))
        rows.append(row);save_rows();tick=time.monotonic();check=kwargs.pop("check",False)
        try:
            row["started"]=True
            result=real.run(command,*args,check=False,**kwargs)
            out=result.stdout;err=result.stderr
            need(isinstance(out,bytes)and isinstance(err,bytes),"whole actual Git byte streams")
            (folder/"stdout").write_bytes(out);(folder/"stderr").write_bytes(err)
            row.update(exit_code=result.returncode,stdout=dict(bytes=len(out),sha256=sha(out)),stderr=dict(bytes=len(err),sha256=sha(err)),
                stdout_EOF=True,stderr_EOF=True)
            if check:result.check_returncode()
            return result
        except real.TimeoutExpired as error:
            row.update(timed_out=True,stdout_EOF=False,stderr_EOF=False,error_type=type(error).__name__,error=str(error))
            for name,body in(("stdout",error.stdout),("stderr",error.stderr)):
                body=b""if body is None else body;(folder/name).write_bytes(body)
                row[name]=dict(bytes=len(body),sha256=sha(body))
            raise
        except BaseException as error:
            row.update(error_type=type(error).__name__,error=str(error));raise
        finally:
            row["elapsed_seconds"]=time.monotonic()-tick
            (folder/"process.json").write_text(json.dumps(row,sort_keys=True,indent=2)+"\n");save_rows()
    proxy=types.SimpleNamespace(run=capture,PIPE=real.PIPE)
    module=types.ModuleType("cross2230_fixed_exact_publisher");module.__file__=str(Path(__file__).resolve())
    module.__dict__.update(_CAPTURE_PROCESS=proxy,_ALLOWED_PATHS=ALLOWED_PATHS,_PUBLICATION_ROOT=PUBLICATION_ROOT,
        _PRIVATE_OBJECTS=PRIVATE_OBJECTS,_ARCHIVE_ROOT=ARCHIVE_ROOT,_ARCHIVE_SHA=ARCHIVE_SHA,_DERIVATION=proof)
    exec(compile(derived,str(HERE/"frozen_publisher.py")+":cross2230","exec",dont_inherit=True,optimize=0),module.__dict__)
    try:module.main()
    finally:
        need(sha((HERE/"frozen_publisher.py").read_bytes())==ORIGINAL_SHA,"original publisher source unchanged")
        if output.exists():
            for row in rows:
                folder=Path(row["process_directory"])
                for name in("stdin","stdout","stderr"):
                    if name in row:
                        b=(folder/name).read_bytes();need(row[name]==dict(bytes=len(b),sha256=sha(b)),"all full actual Git streams reread")
            (output/"publisher-source-derivation.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
if __name__=="__main__":main()
