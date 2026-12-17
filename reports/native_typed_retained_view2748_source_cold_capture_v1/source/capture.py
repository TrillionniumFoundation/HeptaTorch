#!/usr/bin/env python3
"""Capture complete typed retained-view source failures and both exact cold builds."""
import argparse
import hashlib
import importlib.util
import json
import lzma
from pathlib import Path
import stat
import sys
import tarfile
import traceback

HERE=Path(__file__).resolve().parent
COMMON_SHA="a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471"
if hashlib.sha256((HERE/"common.py").read_bytes()).hexdigest()!=COMMON_SHA:raise AssertionError("whole common")
spec=importlib.util.spec_from_file_location("typed2748_capture_common",HERE/"common.py")
C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
ROOTS={
"source-v1":Path("/data/heptatorch-native-retainedview2748-source-v1"),
"source-v2":Path("/data/heptatorch-native-retainedview2748-source-v2"),
"readonly-diagnostic":Path("/data/heptatorch-native-retainedview2748-readonly-diagnostic-v1"),
"paired-v1":Path("/data/heptatorch-native-retainedview2748-paired-v1"),
}
SOURCE=dict(bytes=9091888,sha256="012feec6f14295ed7e05c9e41daf28423413f58096433230cb989a16f14d0d27")
NATIVE=dict(bytes=10493952,sha256="1b371bf337195af2ac57256ead6e575e9bacb737518c7e8fc9b28be5a582369b")

class CountingReader:
    def __init__(self,path):
        self.stream=Path(path).open("rb");self.count=0;self.sha=hashlib.sha256()
    def read(self,size=-1):
        raw=self.stream.read(size);self.count+=len(raw);self.sha.update(raw);return raw
    def close(self):self.stream.close()

def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument("--source-manifest-sha256",required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    C.need(__debug__ and sys.flags.isolated==sys.flags.no_site==sys.flags.dont_write_bytecode==1,"real isolated complete capture")
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    packet=out/"packet";packet.mkdir()
    report=dict(schema="heptatorch.typed-retained-view2748.complete-source-cold-capture.v1",
        status="RUNNING",source_v1_remains_failed=True,normal144_new_image_qualified=False,
        retained_view160_qualified=False,application_numerics_executed=False,Torch_executed=False)
    try:
        inputs=C.source_manifest(HERE,a.source_manifest_sha256)
        process=C.module(HERE/"process.py","typed2748_original_process",
            dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"))
        old=json.loads(C.read(ROOTS["source-v1"]/"report.json"))
        old_terminal=json.loads(C.read(ROOTS["source-v1"]/"compose.terminal.json"))
        C.need(old["status"]=="FAIL_ACTUAL_SOURCE_COMPOSE_ONLY" and old_terminal["returncode"]==1
            and old_terminal["stdout_eof"] and old_terminal["stderr_eof"] and not old_terminal["timeout"],
            "preserve actual initial source failure and both complete streams")
        C.need(C.simple(C.identity(ROOTS["source-v1"]/"compose.stderr.bin"))==
            dict(bytes=721,sha256="09468f70e80f7ce4eb1bc51e8a65942c06a14b14f71a0a316160e2e8714f4800"),
            "entire original readonly-check failure traceback")
        source=json.loads(C.read(ROOTS["source-v2"]/"report.json"))
        C.need(source["status"]=="PASS_ACTUAL_SOURCE_COMPOSE_COMPLETE2743_INVERSE_ONLY"
            and source["actual_compose"]["returncode"]==0 and source["source_admission"]["functions"]==2748
            and source["source_admission"]["complete_parent_inverse"]
            and source["source_admission"]["unchanged_parent_functions"]==2739,
            "actual whole successor source inverse")
        paired_root=ROOTS["paired-v1"]/"paired"
        paired=json.loads(C.read(paired_root/"report.json"))
        top=json.loads(C.read(ROOTS["paired-v1"]/"report.json"))
        C.need(top["status"]=="PASS_ACTUAL_TYPED_RETAINED_VIEW2748_PAIRED_COLD_ONLY"
            and paired["status"]=="PASS_TYPED_RETAINED_VIEW2748_PAIRED_COLD_BUILD_ONLY"
            and paired["functions"]==2748 and paired["paired_artifacts"]==166
            and paired["complete_products_identical"] and paired["all_inputs_unchanged"]
            and paired["complete_parent_inverse"],"all actual paired cold predicates")
        C.need(C.simple(C.identity(paired_root/"composed/aggregate.hepta"))==SOURCE
            and C.simple(C.identity(paired_root/"native-first/heptatorch"))==NATIVE,
            "whole exact newly built source and native image")
        cold={}
        for label,row in paired["builds"].items():
            directory=Path(row["path"]);population=C.physical_files(directory)
            C.need(set(population)==set(row["artifacts"])|{"build.json"},"exact complete cold directory")
            build=json.loads(C.read(directory/"build.json"))
            C.need(build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["units_planned"]==53
                and not build["objects_reused"] and build["all_inputs_unchanged"]
                and len(build["processes"])==54 and all(x["exit_code"]==0 for x in build["processes"]),
                "all actual native compiler/linker terminals")
            cold[label]={}
            for name,expected in row["artifacts"].items():
                actual=C.identity(directory/name);C.need(C.simple(actual)==expected,"every full cold product")
                cold[label][name]=dict(**C.simple(actual),mode=actual["mode"])
        C.need(cold["native-first"]==cold["native-second"],"all166 source/object/request/tool/ELF bytes and modes equal")
        for terminal in paired["processes"]:
            C.need(terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"]
                and not terminal["timed_out"],"every complete paired coordinator terminal")
        populations={name:C.physical_files(root) for name,root in ROOTS.items()}
        paths={str(path):path for population in populations.values() for path in population.values()}
        for path,expected in paired["inputs"].items():
            actual=C.identity(path)
            C.need(C.simple(actual)=={k:expected[k] for k in ("bytes","sha256")},"whole additional cold input")
            paths[str(Path(path).absolute())]=Path(path).absolute()
        for child in paired["child_reports"].values():
            paths[str(Path(child["path"]).absolute())]=Path(child["path"]).absolute()
        originals={name:C.identity(path) for name,path in sorted(paths.items())}
        C.need(all(row["nlink"]==1 for row in originals.values()),"every physical source/cold original single-link")
        rows=[dict(archive_path="originals/%06d.bin"%index,original_path=name,
                   **C.simple(row),mode=row["mode"],original_identity=row["identity"],original_nlink=row["nlink"])
              for index,(name,row) in enumerate(originals.items())]
        archive=packet/"complete.tar.xz"
        with lzma.open(archive,"wb",preset=6) as compressed:
            with tarfile.open(fileobj=compressed,mode="w|",format=tarfile.PAX_FORMAT) as tar:
                for row in rows:
                    info=tarfile.TarInfo(row["archive_path"])
                    info.size=row["bytes"];info.mode=row["mode"];info.mtime=0;info.uid=info.gid=0;info.uname=info.gname=""
                    reader=CountingReader(row["original_path"])
                    try:
                        tar.addfile(info,reader)
                        C.need(reader.read(1)==b"" and reader.count==row["bytes"]
                            and reader.sha.hexdigest()==row["sha256"],"entire original re-read through archive and EOF")
                    finally:reader.close()
        C.unchanged(originals);C.unchanged(inputs)
        for name,root in ROOTS.items():C.need(set(C.physical_files(root))==set(populations[name]),"every source/cold directory unchanged")
        manifest=dict(schema="heptatorch.typed-retained-view2748.complete-packet.v1",
            files_count=len(rows),logical_bytes=sum(row["bytes"] for row in rows),files=rows,
            archive=dict(name=archive.name,**C.simple(C.identity(archive))),
            source=SOURCE,native=NATIVE,functions=2748,units_per_build=53,products_per_build=166,
            source_v1_remains_failed=True,source_v2_whole_inverse=True,
            numerical_qualification=False,normal144_new_image_qualified=False,retained_view160_qualified=False)
        manifest_pin=C.save(packet/"manifest.json",manifest)
        rawdir=out/"raw";rawdir.mkdir()
        for name,path in {
            "paired-report.json":paired_root/"report.json",
            "paired-producer-report.json":ROOTS["paired-v1"]/"report.json",
            "source-v1-failure-report.json":ROOTS["source-v1"]/"report.json",
            "source-v1-failure-stderr.txt":ROOTS["source-v1"]/"compose.stderr.bin",
            "source-v2-report.json":ROOTS["source-v2"]/"report.json",
            "source-v2-admission.json":ROOTS["source-v2"]/"composed/source-admission.json",
        }.items():
            with (rawdir/name).open("xb") as destination:destination.write(C.read(path))
        command=[sys.executable,"-I","-S","-B",str(HERE/"restore.py"),"--packet",str(packet),
                 "--manifest-sha256",manifest_pin["sha256"],"--output",str(out/"restored"),
                 "--report",str(out/"restored-restore-report.json")]
        child_dir=out/"restore-process";child_dir.mkdir()
        receipt=process.execute(command,child_dir,600,cwd=out,mirror_stdout=False,mirror_stderr=False)
        C.need(C.complete_receipt(receipt,command),"actual isolated complete packet restore succeeded")
        restored=json.loads(C.read(out/"restored-restore-report.json"))
        C.need(restored["files"]==len(rows) and restored["logical_bytes"]==manifest["logical_bytes"]
            and restored["all_bytes_and_modes_equal"] and not restored["qualification_replayed"]
            and not restored["original_absolute_paths_read"],"all independently restored original bytes/modes")
        C.unchanged(originals);C.unchanged(inputs)
        report.update(status="PASS_ALL_TYPED_RETAINED_VIEW2748_SOURCE_AND_COLD_ORIGINALS_CAPTURED_RESTORED",
            complete_original_files=len(rows),complete_original_bytes=manifest["logical_bytes"],
            original_roots={k:str(v) for k,v in ROOTS.items()},originals=originals,
            packet_manifest=C.simple(manifest_pin),packet_archive=C.simple(C.identity(archive)),
            source=SOURCE,native=NATIVE,whole_source_inverse=True,cold_products=166,
            cold_units=53,native_build_processes=108,all_cold_bytes_and_modes_equal=True,
            restore_receipt=receipt,restored_report=C.simple(C.identity(out/"restored-restore-report.json")),
            original_capture_source_inputs=inputs,all_complete_inputs_unchanged=True)
        C.save(out/"report.json",report)
        print(json.dumps({k:report[k] for k in ("status","complete_original_files","complete_original_bytes","packet_manifest","packet_archive","source","native")},sort_keys=True))
    except BaseException as error:
        report.update(status="FAIL_PRESERVED_TYPED2748_SOURCE_COLD_CAPTURE",
            error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
        C.save(out/"failure-report.json",report)
        raise
if __name__=="__main__":main()
