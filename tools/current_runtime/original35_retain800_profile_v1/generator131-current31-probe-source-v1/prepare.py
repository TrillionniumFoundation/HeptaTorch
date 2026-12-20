#!/usr/bin/env python3
"""Build the exact original31-object Generator probe and reordered images only."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys
import traceback
import types

ROOT=Path('/tmp/HeptaTorch-original35-retain800-ai395-complete33-reference-physical-v3/candidate')
BUILD=Path('/tmp/HeptaTorch-original35-retain800-ai395-fresh-pair-v1/actual-v1/native/build/native-first')
TOOLS=Path('/var/tmp/HeptaTorch-original-generator131-current3632-separate-tools-v1')
QUALIFIER=Path('/var/tmp/HeptaTorch-original-generator131-owner-source-restoration-v2/assembly-v1/references/qualifier131')
COLD='54803e9359ef508c343e77841e0c671f0a7f0b7e08306749add730cad8cb9f8e'
TOOL_REPORT='0aa76551646122a3a9cdf46e8cc66cf794a24e0fa3f0f093b54299c1dabb699b'
COMMON='5308515a6bd730ac4d3f583bbc7964abe03d22e4e48a32a7a55ac1367d666fd4'
PROBE='d9fe0187c86792d8ddfbbd1c85d5916ce8c88eb46e9698bc8760ea4d4bf66111'
def need(ok,message):
    if not ok:raise ValueError('current31 Generator images: '+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def identity(raw):return dict(bytes=len(raw),sha256=sha(raw))
def loaded(path,raw,name):
    m=types.ModuleType(name);m.__file__=str(path)
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def request(magic,objects,entry):
    return magic+struct.pack('<3Q',len(objects),len(entry),0)+entry+b''.join(struct.pack('<Q',len(obj))+obj for obj in objects)
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',required=True,type=Path);args=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.version_info[:3]==(3,12,16),'original isolated assertion-enabled interpreter')
    audit_path=TOOLS/'repository/tools/ci/linker_lookup_hoist_v1/audit.py';raw=audit_path.read_bytes()
    need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='fd3900fc5cb720813a6a9cb440664720c7629c0d',
         'entire fixed original native audit implementation')
    audit_module=loaded(audit_path,raw,'generator_original_native_audit')
    audit=audit_module.Audit(args.output)
    report=dict(schema='heptatorch.generator131.current31-original-image-preparation.v1',status='FAIL',
        original_cases_executed=False,application_or_Torch_executed=False,original_entry_deadline_seconds=30,
        current31_cold_directory_modified=False,original31_objects_recompiled=False,
        fixed_current31_objects_reused_for_original_probe_and_reordering=True,
        full_pytorch_rewrite_complete=False,processes=audit.processes,inputs=audit.inputs)
    try:
        audit.bind(Path(__file__).resolve());audit.bind(audit_path)
        common_path=TOOLS/'repository/tools/current_runtime/generator131_full35_tools_v1/common.py'
        common=loaded(common_path,audit.bind(common_path,COMMON),'complete_separate_tool_admission')
        admitted=common.readback(TOOLS/'build-v1',TOOL_REPORT,audit.bind)
        need(admitted['status']=='PASS_ALL_SIX_ORIGINAL_NATIVE_TOOL_PROCESSES_AND_SOURCES','complete independent three-tool readback')
        cold_path=ROOT/'tools/current_runtime/qualification.py'
        cold=loaded(cold_path,audit.bind(cold_path,'9608bf82e1ff8dabc21f83fc1386f635c2cdee1b7f776aa5aeb01c08e5afaf8b'),
                    'complete_original_current31_cold_reader')
        actual=cold.admit_build(BUILD,lambda path,expected=None:audit.bind(path,expected),expected=COLD)
        need(actual['source_sha256']=='8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2'
             and actual['native_sha256']=='b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057'
             and actual['units_planned']==31,'same complete current3632/31 cold application')
        receipt=json.loads(audit.bind(BUILD/'build.json',COLD))
        manifest_raw=audit.bind(BUILD/'manifest.json',receipt['manifest_sha256']);manifest=json.loads(manifest_raw)
        audit.retain('fixed-current-manifest.json',manifest_raw,0o400)
        audit.retain('fixed-current-cold-receipt.json',audit.bind(BUILD/'build.json',COLD),0o400)
        objects=[];units=[]
        need(len(manifest['units'])==len(receipt['units'])==31,'entire current object population')
        for source,compiled in zip(manifest['units'],receipt['units']):
            name=source['name'];need(name==compiled['name']and name.replace('_','').isalnum(),'exact canonical unit order')
            obj=audit.bind(BUILD/(name+'.o'),compiled['object_sha256'])
            source_raw=audit.bind(BUILD/(name+'.hepta'),source['sha256'])
            audit.retain('current-objects/'+name+'.o',obj,0o400)
            audit.retain('current-source/'+name+'.hepta',source_raw,0o400)
            units.append(dict(name=name,object=identity(obj),source=identity(source_raw)))
            objects.append(obj)
        probe=audit.bind(QUALIFIER/'probe.hia',PROBE);need(len(probe)==2659,'complete original probe source')
        audit.retain('original-probe.hia',probe,0o400)
        compiler=TOOLS/'build-v1/stack-build/native/stack-module-compiler'
        runtime=TOOLS/'build-v1/stack-build/native/stack-linker-runtime'
        entropy=TOOLS/'build-v1/stack-build/native/stack-linker-entropy'
        audit.bind(compiler,common.COMPILER[1]);audit.bind(runtime,common.NATIVE_PINS['runtime'][1]);audit.bind(entropy,common.NATIVE_PINS['entropy'][1])
        def native(label,path,value):
            out,err,row=audit.native(label,path,value,30)
            need(row['exit_code']==0 and row['stdout_EOF']is True and row['stderr_EOF']is True
                 and row['timed_out']is False and not err and out.startswith(b'\x7fELF'),
                 'actual complete original thirty-second '+label)
            return out
        obj=native('compile-original-probe',compiler,probe)
        audit.retain('original-probe.o',obj,0o400)
        probe_request=request(b'HIASTKR1',objects+[obj],b'probe')
        reorder_request=request(b'HIACGS01',objects[::-1],b'step')
        probe_image=native('link-current31-original-probe',runtime,probe_request)
        reordered=native('link-current31-reordered-entropy',entropy,reorder_request)
        audit.retain('products/step-probe',probe_image,0o700)
        audit.retain('products/reordered-service',reordered,0o700)
        need(len(audit.processes)==3,'exact original one probe compile and two complete current-object links')
        report.update(status='PASS_CURRENT31_ORIGINAL_PROBE_AND_REORDERED_LINKS_ONLY',
            original_cold_admission=actual,separate_tool_admission=admitted,
            current31_units=units,probe_object=identity(obj),probe=identity(probe_image),reordered=identity(reordered),
            probe_request=identity(probe_request),reordered_request=identity(reorder_request),
            actual_native_processes=3)
    except BaseException:report.update(status='FAIL',error=traceback.format_exc())
    finally:
        try:report['all_inputs_unchanged']=audit.stable()
        except BaseException:report.update(status='FAIL',input_recheck_error=traceback.format_exc())
        audit_module.save(audit.output/'report.json',report);audit.custody()
        print(json.dumps({k:report.get(k)for k in ('status','actual_native_processes','probe','reordered','error')},sort_keys=True),flush=True)
    return 0 if report['status']=='PASS_CURRENT31_ORIGINAL_PROBE_AND_REORDERED_LINKS_ONLY'else 1
if __name__=='__main__':raise SystemExit(main())
