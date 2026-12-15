#!/usr/bin/env python3
"""Run the entire frozen136 automatic-backward gate on the exact chain2069 image."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import subprocess
import sys
import types

HERE = Path(__file__).resolve().parent
ORIGINAL_COMMIT = "59f1d503e1fd698385a3bb7bb7adcb1d6ea88d71"
ORIGINAL_FILES = {
    "build_binding.py": {
        "bytes": 4489,
        "git_blob_sha1": "8b047621bd66d4c11acd260d8c09446f1edd10ea"
    },
    "cases.py": {
        "bytes": 4545,
        "git_blob_sha1": "4ab7f1586c83677b82d6d924952514e7c60974b1"
    },
    "collect.py": {
        "bytes": 7170,
        "git_blob_sha1": "45b950258a51e8fa6a1cb471ac41092b1a454c16"
    },
    "execution_support.py": {
        "bytes": 3043,
        "git_blob_sha1": "fece60accd6869aa610929625ff9fe9dcdcf7cd2"
    },
    "gate.py": {
        "bytes": 20078,
        "git_blob_sha1": "899838f85295886b72e858ca4122b8be9eeef347"
    },
    "model.py": {
        "bytes": 10371,
        "git_blob_sha1": "756b6f046e61ee8b370dc69a9810c084812962b0"
    },
    "observer220.py": {
        "bytes": 6923,
        "git_blob_sha1": "e8d140ead052bb3874ec9e15f94d8e265b1fd281"
    },
    "qualify.py": {
        "bytes": 5193,
        "git_blob_sha1": "bf08e8230c629ef11eef7949676fd2982b9e64b9"
    },
    "read_record.py": {
        "bytes": 5107,
        "git_blob_sha1": "531bd53f5cb3da4006d431d7040d9378fca9f8e2"
    },
    "recipes.jsonl": {
        "bytes": 122262,
        "git_blob_sha1": "1d299e56f3181942ba3da6bb98dd8cea4b15d1f6"
    },
    "reference.py": {
        "bytes": 8174,
        "git_blob_sha1": "19d8ef57cb0855c65cf0b1408b80a02959249754"
    },
    "reference_binding.py": {
        "bytes": 8424,
        "git_blob_sha1": "423d9a5bbba6a29181d6a15edee28aa867432149"
    },
    "run.py": {
        "bytes": 4934,
        "git_blob_sha1": "76a914c2fa960de74531099e602894487f49d51d"
    },
    "snapshot.py": {
        "bytes": 1656,
        "git_blob_sha1": "61f2f337c76da73e07733acf4075748980815cb9"
    },
    "support.py": {
        "bytes": 1270,
        "git_blob_sha1": "7819cb36166f646b5b1223e0bd0fa7aa16efaee4"
    }
}
READER_SHA = "3a32b6fcb04d81a3a3d581aaf98de598eef143207da1daa0e27a28252b46b36d"
SUPERVISOR_SHA = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
OLD_COUNT = b'report["build"]["functions"]==2012'
NEW_COUNT = b'report["build"]["functions"]==2069'

def need(ok,message):
    if not ok:
        raise ValueError(message)

def read(path):
    path=Path(path)
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"ordinary complete single-link source")
    raw=path.read_bytes()
    fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    need(fields(before)==fields(path.lstat()) and len(raw)==before.st_size,"complete stable source")
    return raw

def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def whole_original(directory):
    directory=Path(directory).resolve(strict=True)
    result={}
    for name,row in ORIGINAL_FILES.items():
        raw=read(directory/name)
        blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\x00"+raw).hexdigest()
        need(len(raw)==row["bytes"] and blob==row["git_blob_sha1"],
             "entire exact committed original136 producer: "+name)
        result[name]=raw
    return result

def dump(path,value):
    with Path(path).open("x") as stream:
        stream.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("original220","original-package","binary","build-report","reference","supervisor","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated complete2069 inherited136 adapter")
    for name in ("original220","original_package","binary","build_report","reference","supervisor"):
        setattr(args,name,getattr(args,name).resolve(strict=True))
    original=whole_original(args.original220)
    reader=read(HERE/"build_binding.py")
    need(identity(reader)["sha256"]==READER_SHA and len(READER_SHA)==64,
         "entire fixed complete2069 build reader")
    need(identity(read(args.supervisor))["sha256"]==SUPERVISOR_SHA,"whole original process supervisor")
    out=args.output.resolve()
    need(not out.is_relative_to(HERE) and not out.is_relative_to(args.original220),
         "new observations outside both frozen producer directories")
    out.mkdir(parents=True,exist_ok=False)
    producer=out/"adapted-producer"
    producer.mkdir()
    admitted=types.ModuleType("chain2069_complete_actual_cold_admission")
    admitted.__file__=str(HERE/"build_binding.py")
    exec(compile(reader,admitted.__file__,"exec",dont_inherit=True,optimize=0),admitted.__dict__)
    image=admitted.bind_current(args.build_report,args.binary)
    need(image["functions"]==2069 and image["complete_build_custody_rechecked"]
         and image["all_external_build_inputs_rechecked"]
         and image["complete_parent_and_original_source_inverses_rechecked"],
         "whole actual2069 source/native120 artifacts and entire2043 ancestry")
    actual_elf=image["native_sha256"]
    need(len(actual_elf)==64 and all(c in "0123456789abcdef" for c in actual_elf),
         "actual complete cold ELF identity")
    old_pin=b"NATIVE_SHA=None"
    new_pin=("NATIVE_SHA="+json.dumps(actual_elf)).encode()
    need(reader.count(old_pin)==1 and new_pin not in reader,
         "one explicit current-source complete-cold ELF selection")
    selected_reader=reader.replace(old_pin,new_pin)
    need(selected_reader.replace(new_pin,old_pin)==reader,
         "whole independent complete reader inverse after selecting actual ELF")
    changed=dict(original)
    changed["build_binding.py"]=selected_reader
    raw=original["read_record.py"]
    need(raw.count(OLD_COUNT)==1 and NEW_COUNT not in raw,"one exact full-build function-count predicate")
    changed["read_record.py"]=raw.replace(OLD_COUNT,NEW_COUNT)
    need(changed["read_record.py"].replace(NEW_COUNT,OLD_COUNT)==raw,
         "complete original pure-replay inverse")
    need(set(changed)==set(original) and all(changed[n]==original[n]
         for n in original if n not in ("build_binding.py","read_record.py")),
         "every original numerical, reference, Owner, lifetime and process producer remains byte-identical")
    for name,body in changed.items():
        with (producer/name).open("xb") as stream:
            stream.write(body)
    inventory={n:identity(b) for n,b in changed.items()}
    need(all(read(producer/n)==body for n,body in changed.items()),"complete exact staged adapter")
    proof=dict(schema="heptatorch.chain2069.inherited136-adaptation.v1",
        original_commit=ORIGINAL_COMMIT,original_files={n:dict(**identity(b),git_blob_sha1=ORIGINAL_FILES[n]["git_blob_sha1"]) for n,b in original.items()},
        adapted_files=inventory,
        original_complete_build_reader=identity(reader),replaced_build_reader=identity(selected_reader),
        complete_source_cold_admission=image,
        actual_elf_selection=dict(before=old_pin.decode(),after=new_pin.decode(),count=1,complete_reader_inverse=True),
        read_record_replacements=[dict(before=OLD_COUNT.decode(),after=NEW_COUNT.decode(),count=1)],
        all_original_case_inputs_reference_math_metadata_Owner_and_lifetime_predicates_unchanged=True,
        complete_read_record_byte_inverse=True,complete_all_other_producer_byte_equality=True,
        original_cases=136,original_supported=120,original_refused=16,
        original_implementation_domain_unchanged=True,numerical_acceptance_inherited=False)
    dump(out/"adaptation.json",proof)
    command=[sys.executable,"-I","-S","-B",str(producer/"run.py"),
        "--binary",str(args.binary),"--build-report",str(args.build_report),
        "--reference",str(args.reference),"--original-package",str(args.original_package),
        "--supervisor",str(args.supervisor),"--output",str(out/"actual")]
    dump(out/"request.json",dict(argv=command,cwd=str(args.supervisor.parents[1])))
    result=dict(schema="heptatorch.chain2069.inherited136.v1",status="RUNNING",
        adaptation=identity(read(out/"adaptation.json")),original_cases=136,
        original_supported=120,original_refused=16,numerical_acceptance_inherited=False)
    try:
        with (out/"stdout").open("xb") as stdout,(out/"stderr").open("xb") as stderr:
            completed=subprocess.run(command,cwd=args.supervisor.parents[1],stdout=stdout,stderr=stderr,check=False)
        dump(out/"process.json",dict(returncode=completed.returncode,
            stdout=identity(read(out/"stdout")),stderr=identity(read(out/"stderr")),argv=command))
        need(completed.returncode==0,"actual complete136 native and physical replay command succeeds")
        observed=json.loads(read(out/"actual/report.json"))
        need(observed["status"]=="PASS_SUPERVISED_TYPED_BACKWARD136_WITH_COMPLETE_RAW_REPLAY"
             and observed["original_reference_cases"]==136 and observed["native_executed"]
             and observed["all120_actual_backwards_qualified"] and observed["all136_actual_raw_replays_complete"]
             and observed["complete_build_and_fresh_reference_bound_before_and_after"],
             "all original136 actual numerical and physical replay predicates")
        need(whole_original(args.original220)==original
             and read(HERE/"build_binding.py")==reader
             and all(read(producer/n)==body for n,body in changed.items()),
             "all complete original and adapted producer bytes unchanged")
        result.update(status="PASS_COMPLETE2069_INHERITED_AUTOMATIC136_AND_PHYSICAL_REPLAY",
            source_sha256=observed["source_sha256"],native_sha256=observed["native_sha256"],
            actual_counts=observed["actual_counts"],frames=observed["frames"],
            owner_observations=observed["owner_observations"],ordered_events=observed["ordered_events"],
            fields=observed["fields"],native_executed=True,all_original_predicates_reexecuted=True,
            report=identity(read(out/"actual/report.json")),
            scope="one op44 edge; finite seed; positive injective nonempty view; strict contiguous leaf; retain_graph=True",
            inherited_gate_uses_opcode220=True,full_pytorch_rewrite_complete=False)
    except BaseException as error:
        result.update(status="FAIL_COMPLETE2069_INHERITED136",error_type=type(error).__name__,error=str(error))
        raise
    finally:
        dump(out/"report.json",result)
    print(json.dumps(result,sort_keys=True),flush=True)

if __name__=="__main__":
    main()

