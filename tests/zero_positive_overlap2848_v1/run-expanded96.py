#!/usr/bin/env python3
"""Run the unchanged independent 96-case observer against the fully read 2848 ELF."""
import argparse
import ast
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import sys
import tarfile
import traceback
import zipfile

HERE=Path(__file__).resolve().parent
BINDING_SHA="4ea8f9ca15182417ec8fc57a64a5ab5444fdf653b89b09f0d1b0cdde77dfbb2f"
BUILDER_SHA="a812dc9f8fcdf748714fbc21f779be337c474cc4891778a3c6773ae657cbcb5b"
ZIP_PIN=dict(bytes=188898,sha256="e425eee946b47db13696f32ff36d70caa78fbb07405689fc395392ac1c6b8e00")
FIXTURE_PIN=dict(bytes=26160,sha256="c7df168c0b22b84ead1bca69c2a49ebfdfd2994a838ca32d190c8d73ca496c57")
REFERENCE_PIN=dict(bytes=8224751,sha256="b8abe6404145b7e7a4f447aa94febb0431475daebae5a5070c1e5deef6b427ae")
BASIS_PIN=dict(bytes=24450,sha256="ab65b385b3d1e78ebbabac49744ff551f6a94f885e3017310c9c727e8189f1fc")


def need(value,message):
    if not value:raise AssertionError(message)


def pin(path):
    path=Path(path)
    with path.open("rb") as stream:
        return dict(bytes=path.stat().st_size,sha256=hashlib.file_digest(stream,"sha256").hexdigest())


def raw_pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def save(path,value):
    path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")


def load(path,name):
    before=pin(path);spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    need(pin(path)==before,"whole imported source unchanged")
    return module


def census(root):
    result={}
    for path in [root,*sorted(root.rglob("*"))]:
        info=path.lstat();row=dict(mode=stat.S_IMODE(info.st_mode))
        if stat.S_ISREG(info.st_mode):row.update(type="file",**pin(path))
        elif stat.S_ISDIR(info.st_mode):row.update(type="directory")
        elif stat.S_ISLNK(info.st_mode):row.update(type="symlink",target=os.readlink(path))
        else:raise AssertionError("unexpected restored file kind")
        result[str(path.relative_to(root))]=row
    return result


def restore(archive,output):
    need(pin(archive)==ZIP_PIN,"whole fixed delivered original ZIP")
    output.mkdir(parents=True,exist_ok=False)
    with zipfile.ZipFile(archive) as z:
        names=z.namelist()
        need(len(names)==len(set(names))==3 and z.testzip() is None,"all three complete ZIP members and CRC")
        need(all(PurePosixPath(n).name==n for n in names),"flat safe ZIP names")
        verification_name=next(n for n in names if n.endswith(".verification.json"))
        verification=json.loads(z.read(verification_name))
        need(verification["status"]=="PASS_COMPLETE_EVIDENCE_TAR_READBACK"
             and verification["files"]==20 and verification["original_bytes"]==8518783
             and verification["all_original_paths_bytes_modes_and_links_retained"] is True,
             "fixed complete source and reference original census")
        for name in names:
            data=z.read(name);(output/name).write_bytes(data)
        for key in ("archive","manifest"):
            item=verification[key];name=Path(item["path"]).name
            need(name in names and pin(output/name)=={k:item[k] for k in ("bytes","sha256")},
                 "complete original archive and manifest bytes")
    tarpath=output/Path(verification["archive"]["path"]).name
    manifestpath=output/Path(verification["manifest"]["path"]).name
    manifest={}
    with gzip.open(manifestpath,"rt",encoding="utf-8") as f:
        for line in f:
            row=json.loads(line);name=row.pop("path")
            need(name not in manifest and not PurePosixPath(name).is_absolute()
                 and ".." not in PurePosixPath(name).parts,"one safe original manifest member")
            manifest[name]=row
    need(len(manifest)==verification["entries"],"complete manifest count")
    with gzip.open(tarpath,"rb") as stream:
        while stream.read(1024*1024):pass
    tree=output/"tree";tree.mkdir()
    observed={};directory_modes=[]
    with tarfile.open(tarpath,"r:gz") as tar:
        for member in tar:
            name=member.name
            need(name in manifest and name not in observed,"one original tar entry")
            target=tree if name=="." else tree/name
            row=dict(mode=member.mode)
            if member.isdir():
                row.update(type="directory");target.mkdir(parents=True,exist_ok=True)
                directory_modes.append((target,member.mode))
            elif member.isfile():
                row.update(type="file",bytes=member.size)
                need(not target.exists() and target.parent.is_dir(),"fresh original file and existing parent")
                with tar.extractfile(member) as src,target.open("xb") as dst:
                    shutil.copyfileobj(src,dst,1024*1024)
                row["sha256"]=pin(target)["sha256"];target.chmod(member.mode)
            else:
                raise AssertionError("this fixed original package contains only files and directories")
            need(row==manifest[name],"whole original tar bytes, mode and kind: "+name)
            observed[name]=row
    for target,mode in reversed(directory_modes):target.chmod(mode)
    need(observed==manifest and census(tree)==manifest,"all restored original paths, bytes and modes")
    report=dict(status="PASS_COMPLETE_DELIVERED_REFERENCE96_RESTORATION",archive=pin(archive),
        members={name:pin(output/name)for name in names},entries=len(manifest),files=20,
        original_bytes=8518783,complete_ZIP_CRC=True,complete_gzip_CRC_EOF=True,
        every_original_path_byte_and_mode=True,Torch_executed_again=False)
    save(output/"restoration.json",report)
    return tree


def function_blocks(raw):
    lines=raw.splitlines(keepends=True)
    return {node.name:(sum(map(len,lines[:node.lineno-1])),sum(map(len,lines[:node.end_lineno])))
            for node in ast.parse(raw).body if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef))}


def validate_fixture(fixture):
    path=fixture/"zero-positive-overlap96.py";basis=fixture/"basis-multizero96.py"
    need(pin(path)==FIXTURE_PIN and pin(basis)==BASIS_PIN,"entire fixed independent and original observers")
    derived=path.read_bytes();original=basis.read_bytes()
    proof=json.loads((fixture/"source-inverse.json").read_bytes())
    need(proof["modified_functions"]==["cases","geometry","seed_words"]
         and proof["derived"]==FIXTURE_PIN and proof["original"]==BASIS_PIN,
         "exact fixed population-only source transformation")
    old=function_blocks(original);new=function_blocks(derived)
    inverse=derived
    for name in sorted(proof["modified_functions"],key=lambda n:new[n][0],reverse=True):
        start,end=new[name];a,b=old[name];inverse=inverse[:start]+original[a:b]+inverse[end:]
    for before,after in proof["status_label_replacements"].items():
        need(inverse.count(after.encode())==original.count(before.encode())>0,
             "every original status label inverse occurrence")
        inverse=inverse.replace(after.encode(),before.encode())
    need(inverse==original,"every original observer and nonfunction source byte reconstructed")
    observer=load(path,"zerooverlap2848_exact_independent96_source")
    cases=observer.cases()
    need(cases==proof["rows"] and len(cases)==96,"all exact independent geometries")
    return dict(status="PASS_ENTIRE_ORIGINAL_MULTI96_OBSERVER_SOURCE_INVERSE",
        modified_functions=proof["modified_functions"],entire_original_reconstructed=True,
        source=FIXTURE_PIN,original=BASIS_PIN,cases=96,backward_calls=288)


def owner_readback(output):
    snapshots=json.loads((output/"owner-snapshots.json").read_bytes());identities={}
    for path in sorted((output/"owners").glob("*.bin.gz")):
        digest=hashlib.sha256();size=0
        with gzip.open(path,"rb") as stream:
            while True:
                chunk=stream.read(1024*1024)
                if not chunk:break
                digest.update(chunk);size+=len(chunk)
        need(digest.hexdigest()==path.name[:-7],"whole unique original Owner SHA256 and gzip CRC/EOF")
        identities[digest.hexdigest()]=size
    need(set(identities)=={row["sha256"]for row in snapshots}
         and all(identities[row["sha256"]]==row["bytes"]for row in snapshots),
         "complete original Owner observation census")
    return dict(status="PASS_ALL_COMPLETE_UNIQUE_OWNER_SHA256_GZIP_CRC_EOF",
        observations=len(snapshots),logical_bytes=sum(row["bytes"]for row in snapshots),
        unique_files=len(identities),unique_uncompressed_bytes=sum(identities.values()))


def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("archive","build","artifact-reader","output"):p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "original assertions under Python -I -S -B")
    need(shutil.disk_usage(a.build).free>=25*1024**3,"leave the coordinated desktop disk floor")
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    a.output.mkdir(parents=True,exist_ok=False)
    cold=json.loads((a.build/"build.json").read_bytes());builder_path=Path(cold["builder"]["path"])
    need(pin(HERE/"binding.py")["sha256"]==BINDING_SHA and pin(builder_path)["sha256"]==BUILDER_SHA,
         "fixed complete actual2848 binding and original process supervisor")
    fixed=[Path(__file__),HERE/"binding.py",HERE/"basis-binding2841.py",HERE/"binding-inverse.json",
           builder_path,a.archive,a.artifact_reader]
    inputs_before={str(path):pin(path)for path in fixed};save(a.output/"inputs-before.json",inputs_before)
    source=(HERE/"binding.py").read_text();proof=json.loads((HERE/"binding-inverse.json").read_bytes())
    for change in reversed(proof["substitutions"]):
        need(source.count(change["after"])==change["count"],"every complete build binding inverse count")
        source=source.replace(change["after"],change["before"])
    need(source.encode()==(HERE/"basis-binding2841.py").read_bytes(),"entire unchanged original full binder inverse")
    binder=load(HERE/"binding.py","zerooverlap2848_full_reader_for96")
    builder=load(builder_path,"zerooverlap2848_original_complete_process_supervisor")
    tree=restore(a.archive,a.output/"restored")
    tree_before=census(tree);save(a.output/"restored-inputs-before.json",tree_before)
    source_inverse=validate_fixture(tree/"fixture");save(a.output/"complete-source-inverse.json",source_inverse)
    reference=tree/"reference-v1/actual/report.json"
    need(pin(reference)==REFERENCE_PIN,"whole exact fresh pinned original reference")
    refsummary=json.loads((tree/"reference-v1/summary.json").read_bytes())
    refterminal=json.loads((tree/"reference-v1/process/terminal.json").read_bytes())
    need(refsummary["cases"]==96 and refsummary["backward_calls"]==288
         and refsummary["actual"]==REFERENCE_PIN and refsummary["terminal"]==refterminal
         and refterminal["exit_code"]==0 and refterminal["stdout_EOF"] and refterminal["stderr_EOF"]
         and refterminal["stderr_bytes"]==0,"entire original fresh96 successful process terminal")
    for name in ("stdout","stderr"):
        need(pin(tree/("reference-v1/process/runner."+name))==dict(bytes=refterminal[name+"_bytes"],
             sha256=refterminal[name+"_sha256"]),"whole original fresh reference streams")
    need((tree/"reference-v1/source-inputs-before.json").read_bytes()==
         (tree/"reference-v1/source-inputs-after.json").read_bytes(),"all original reference inputs unchanged")
    binary=a.build/"native/heptatorch"
    before=binder.bind(a.build/"build.json",binary,artifact_reader=a.artifact_reader)
    save(a.output/"build-binding-before.json",before)
    failure=None;terminal=None
    try:
        terminal=builder.run([sys.executable,"-I","-S","-B",str(tree/"fixture/zero-positive-overlap96.py"),
            "--mode","native","--binary",str(binary),"--reference",str(reference),
            "--output",str(a.output/"native-v1")],a.output/"native-process-v1",1800)
    except BaseException:
        failure=traceback.format_exc();save(a.output/"native-child-failure.json",dict(traceback=failure))
    finally:
        after=binder.bind(a.build/"build.json",binary,artifact_reader=a.artifact_reader)
        save(a.output/"build-binding-after.json",after)
        need(after==before,"whole actual build, source inverse, all inputs and original objects unchanged")
        inputs_after={str(path):pin(path)for path in fixed};save(a.output/"inputs-after.json",inputs_after)
        tree_after=census(tree);save(a.output/"restored-inputs-after.json",tree_after)
        need(inputs_after==inputs_before and tree_after==tree_before,"entire original sources/reference unchanged")
    native_report_path=a.output/"native-v1/report.json"
    if not native_report_path.exists():
        save(a.output/"qualification.json",dict(status="FAIL_NATIVE_CHILD_WITHOUT_COMPLETE_REPORT",
            failure=failure,complete_actual_build_binding_before_after=True))
        raise AssertionError("native original observer has no final report; preserve its original failure")
    result=json.loads(native_report_path.read_bytes())
    readback=owner_readback(a.output/"native-v1");save(a.output/"complete-owner-readback.json",readback)
    passed=(failure is None and result["status"]=="PASS_FINITE_ZERO_POSITIVE_OVERLAP96_NATIVE_STRESS"
            and result["cases"]==result["planned_cases"]==96 and not result["failures"])
    report=dict(status="PASS_ACTUAL_ZERO_POSITIVE_OVERLAP2848_EXPANDED96" if passed else
        "FAIL_ACTUAL_ZERO_POSITIVE_OVERLAP2848_EXPANDED96",cases=result["cases"],planned_cases=96,
        backward_calls=288 if passed else None,frames=result["frames"],owner_readback=readback,
        source=before["source_sha256"],native=before["native_sha256"],native_report=pin(native_report_path),
        binding=pin(HERE/"binding.py"),complete_actual_build_binding_before_after=True,
        every_original_numerical_Version_held_release_and_Owner_assertion_unchanged=True,
        entire_original_observer_source_inverse=True,whole_original_binding_source_inverse=True,
        complete_reference_originals_restored=True,reference=REFERENCE_PIN,Torch_executed_again=False,
        complete_private_environment_qualification_transferred=False,original_sources_unchanged=True,
        native_child_terminal=terminal,native_child_failure=failure,full_pytorch_rewrite_complete=False)
    save(a.output/"qualification.json",report)
    print(json.dumps({k:report[k]for k in ("status","cases","frames","source","native","owner_readback")}),flush=True)
    need(passed,"all original expanded96 assertions and actual process completion")


if __name__=="__main__":main()
