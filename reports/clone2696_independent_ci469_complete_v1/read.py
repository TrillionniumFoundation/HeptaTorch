#!/usr/bin/env python3
"""Read all bytes of the original independent clone2696 CI artifact and restore them without execution."""
import argparse
import hashlib
import io
import json
import stat
import struct
import sys
import zipfile
from pathlib import Path, PurePosixPath

ARCHIVE = dict(bytes=24360918, sha256='3cedde38f7545921610f58862aa7e38f78db2bb661106300e10f615ac6d316af')
MANIFEST = dict(bytes=97503, sha256='1c39848abb15871d90f6e7d3421dbf6a725a91004dabed264b6c751badd9fe2e')
SOURCE = dict(bytes=8951677, sha256='2d4c1bc3e5625eceef39f07e37349c5d2cb8ecc1934be05de29ba33e0e32377a')
IMAGE = dict(bytes=10362880, sha256='3091037b375bf81ec65bf96112b720bcac6f6fae0ee52a612e7621ccad86afd0')
COMMIT = '10cfac8fc024c0176e3b272bca3eae5e87bdf129'
CI_ROOT = '/home/runner/work/_temp/heptatorch-clone2696-portable/'
RUN = 49942651052
JOB = 153934366692
ARTIFACT = 17067615807

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()

def verified_archive(raw):
    need(pin(raw)==ARCHIVE, 'one complete original GitHub artifact ZIP')
    files, inventory = {}, {}
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        members=archive.infolist()
        need(len(members)==469 and len({m.filename for m in members})==469, 'all469 unique original members')
        for member in members:
            name=member.filename
            path=PurePosixPath(name)
            mode=member.external_attr>>16
            need(not member.is_dir() and not path.is_absolute() and '..' not in path.parts
                 and '\\' not in name and str(path)==name and stat.S_IFMT(mode) in (0,stat.S_IFREG),
                 'ordinary bounded original ZIP file')
            body=archive.read(member)
            need(len(body)==member.file_size, 'every complete original extent and ZIP CRC')
            files[name]=body
            inventory[name]=dict(**pin(body),zip_crc32=member.CRC,zip_compressed_bytes=member.compress_size,
                                 zip_external_attributes=member.external_attr,zip_mode=mode&0o7777)
    def read(name):
        need(name in files, 'complete original member '+name)
        return files[name]
    def document(name):
        return json.loads(read(name))
    def project_path(path):
        need(path.startswith(CI_ROOT), 'one exact independent runner input root')
        name=path[len(CI_ROOT):]
        need(name.startswith(('restored/','rebuilt/source/')) and name in files, 'all input bytes inside original artifact')
        return name
    manifest_raw=read('restored/capsule-manifest.json')
    need(pin(manifest_raw)==MANIFEST, 'complete independently frozen capsule manifest')
    manifest=json.loads(manifest_raw)
    restore=document('restored/restore-report.json')
    cold=document('rebuilt/report.json')
    build=document('rebuilt/native/build.json')
    original=document('restored/native/build.json')
    partition=document('rebuilt/source/partition.json')
    runner=document('runner-inputs.json')
    need(runner['commit']==COMMIT and runner['run_id']==str(RUN) and runner['run_attempt']=='1'
         and runner['manifest_bytes']==MANIFEST['bytes'] and runner['manifest_sha256']==MANIFEST['sha256']
         and runner['runner_os']=='Linux' and runner['runner_arch']=='X64' and runner['machine']=='x86_64',
         'one actual independent Linux x86-64 runner and exact published commit')
    need(not runner['tensor_numerical_qualification'] and not runner['default_image_promoted']
         and not runner['full_pytorch_rewrite_complete'], 'independent build scope')
    need(len(manifest['members'])==234 and manifest['source']==SOURCE and manifest['native']==IMAGE
         and manifest['functions']==2696 and not manifest['independent_CI_qualified']
         and not manifest['runtime_qualified'] and not manifest['prior_numeric_qualifications_transferred'],
         'frozen pre-CI capsule unchanged; fresh CI result remains separately qualified')
    member_pins={}
    for name, expected in manifest['members'].items():
        member_pins[name]=pin(read('restored/'+name))
        need(member_pins[name]=={k:expected[k] for k in ('bytes','sha256')}, 'all234 complete original restored capsule files')
    need(restore['files']==234 and restore['logical_file_bytes']==66185472
         and restore['restored']==member_pins and restore['manifest']==MANIFEST
         and restore['all_bytes_and_modes_restored'] and restore['archive_single_xz_stream']
         and not restore['native_executed'] and not restore['compiler_executed']
         and not restore['torch_executed'], 'entire original restore report and every actual archived byte')
    need(cold['status']=='PASS_COMPLETE_PORTABLE_COLD_BUILD_AND_ALL_166_PRODUCTS'
         and cold['manifest']==MANIFEST and cold['functions']==2696 and cold['units']==53
         and cold['native_processes']==54 and cold['coordinator_processes']==2
         and cold['all_capsule_files_unchanged'] and cold['all_project_inputs_inside_capsule_or_fresh_partition']
         and cold['original_product_inventory_byte_equal'] and not cold['runtime_qualified']
         and not cold['prior_numeric_qualifications_transferred'] and not cold['full_pytorch_rewrite_complete'],
         'complete actual independent cold build result')
    need(cold['source_sha256']==SOURCE['sha256'] and cold['native_sha256']==IMAGE['sha256']
         and cold['new_build']==pin(read('rebuilt/native/build.json'))
         and cold['new_partition']==pin(read('rebuilt/source/partition.json')), 'all entire original report joins')
    need(partition['status']=='SOURCE_CHECKED_NATIVE_NOT_RUN' and partition['functions']==2696
         and partition['units_planned']==53 and not partition['runtime_executed']
         and build['status']=='PASS_NATIVE_BUILD_ONLY' and build['all_inputs_unchanged']
         and not build['objects_reused'] and not build['torch_executed']
         and not build['result_executable_executed'] and not build['historical_runtime_executed'],
         'fresh original native products, no numerical execution inferred')
    metadata_keys=('source_sha256','native_sha256','native_bytes','functions','blocks','instructions',
        'units_planned','complete_core_bodies_matched','global_exports','module_dependencies',
        'compiler_sha256','linker_sha256','limits','stack','units','linker_image16_derivation')
    for key in metadata_keys:
        need(build[key]==original[key], 'complete original build metadata '+key)
    need(read('rebuilt/source/manifest.json')==read('restored/native/manifest.json')
         and pin(read('rebuilt/source/runtime.hepta'))==SOURCE
         and read('restored/runtime/aggregate.hepta')==read('rebuilt/source/runtime.hepta'),
         'whole source and partition binding')
    products={}
    for name, expected in manifest['native_products'].items():
        body=read('rebuilt/native/'+name)
        need(body==read('restored/native/'+name) and pin(body)==expected, 'every entire freshly compiled native product')
        products[name]=pin(body)
    need(len(products)==166 and products==cold['complete_products'], 'all166 fresh products independently read')
    need(pin(read('rebuilt/native/heptatorch'))==IMAGE
         and pin(read('rebuilt/native/toolchain/stack-module-compiler'))==manifest['compiler']
         and pin(read('rebuilt/native/toolchain/stack-linker-session'))==manifest['linker'], 'complete fixed toolchain and output ELF')
    elf=read('rebuilt/native/heptatorch')
    need(elf[:6]==b'\x7fELF\x02\x01' and struct.unpack_from('<HH',elf,16)==(2,62), 'native Linux x86-64 executable')
    phoff=struct.unpack_from('<Q',elf,32)[0]
    phsize,phnum=struct.unpack_from('<HH',elf,54)
    need(phsize==56 and phoff+phsize*phnum<=len(elf), 'complete bounded ELF program headers')
    program_headers=[list(struct.unpack_from('<IIQQQQQQ',elf,phoff+i*phsize)) for i in range(phnum)]
    need(program_headers==manifest['ELF']['program_headers'] and not any(p[0] in (2,3) for p in program_headers),
         'same complete static ELF with no interpreter or dynamic segment')
    units=build['units'];processes=build['processes']
    need(len(units)==53 and len(processes)==54 and [p['name'] for p in processes]==[u['name'] for u in units]+['link'],
         'all53 compilation processes and one final linker')
    for record in processes:
        name=record['name']
        need(record['started'] and record['exit_code']==0 and record['stdout_EOF'] and record['stderr_EOF']
             and record['stderr_bytes']==0 and not record.get('timed_out'), 'complete actual compiler/linker exit and EOF')
        stdin='link.request.bin' if name=='link' else name+'.hepta'
        stdout='heptatorch' if name=='link' else name+'.o'
        for key,path in [('input',stdin),('stdout',stdout),('stderr',name+'.stderr')]:
            need(pin(read('rebuilt/native/'+path))==dict(bytes=record[key+'_bytes'],sha256=record[key+'_sha256']),
                 'every complete compiler/linker input and output stream')
    for unit in units:
        name=unit['name']
        need(read('rebuilt/source/units/'+name+'.hepta')==read('rebuilt/native/'+name+'.hepta')
             and pin(read('rebuilt/native/'+name+'.hepta'))['sha256']==unit['source_sha256']
             and pin(read('rebuilt/native/'+name+'.o'))==dict(bytes=unit['object_bytes'],sha256=unit['object_sha256'])
             and unit['compiler_exit']==unit['compiler_stderr_bytes']==0, 'whole source/object/unit linkage')
    need([p['stage'] for p in cold['processes']]==['partition','native'], 'both actual original coordinator processes')
    for stage in cold['processes']:
        prefix='rebuilt/processes/'+stage['stage']+'/'
        receipt=stage['receipt'];request=document(prefix+'request.json')
        need(document(prefix+'runner.json')==receipt and receipt['argv']==request['argv']
             and receipt['timeout_seconds']==request['timeout_seconds']==1200
             and request['cwd']==CI_ROOT+'restored'
             and receipt['started'] and receipt['exit_code']==0
             and receipt['stdout_EOF'] and receipt['stderr_EOF'] and receipt['stderr_bytes']==0
             and not receipt['forced_cleanup'] and not receipt.get('timed_out')
             and not receipt['cleanup_errors'] and not receipt['running_descendants_after_cleanup']
             and not receipt['terminated_process_groups'], 'whole original coordinator request, terminal and cleanup')
        for channel in ('stdout','stderr'):
            need(pin(read(prefix+'runner.'+channel))==dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256']),
                 'complete actual coordinator stream')
    inputs={}
    for doc in (partition,build):
        for path,expected in doc['inputs'].items():
            actual=pin(read(project_path(path)))
            need(actual['sha256']==expected if isinstance(expected,str) else actual==expected, 'every actual complete project input')
            if path in inputs:need(inputs[path]==actual, 'identical shared project input')
            inputs[path]=actual
    need(len(inputs)==cold['project_input_files']==66 and inputs==cold['all_project_inputs'], 'all66 actual project input files')
    expected={'runner-inputs.json','rebuilt/report.json','rebuilt/native/build.json',
              'restored/capsule-manifest.json','restored/restore-report.json'}
    expected.update('restored/'+n for n in manifest['members'])
    expected.update('rebuilt/native/'+n for n in products)
    expected.update('rebuilt/source/units/'+u['name']+'.hepta' for u in units)
    expected.update('rebuilt/source/'+n for n in ('manifest.json','runtime.hepta','partition.json'))
    expected.update('rebuilt/processes/'+s+'/'+n for s in ('partition','native')
                    for n in ('request.json','runner.json','runner.stdout','runner.stderr'))
    need(set(files)==expected and len(expected)==469, 'all original artifact files accounted for exactly once')
    report=dict(schema='heptatorch.clone2696.independent-ci-complete-readback.v1',
        status='PASS_COMPLETE_ORIGINAL_INDEPENDENT_CI_469_FILES_AND_166_PRODUCTS',
        source_commit=COMMIT,workflow_run=RUN,workflow_job=JOB,artifact_id=ARTIFACT,artifact=ARCHIVE,
        source=SOURCE,native=IMAGE,manifest=MANIFEST,functions=2696,units=53,
        complete_artifact_files=469,complete_artifact_bytes=sum(len(v) for v in files.values()),
        complete_capsule_files=234,complete_capsule_bytes=66185472,complete_native_products=166,
        actual_compiler_linker_processes=54,actual_coordinator_processes=2,complete_project_inputs=66,
        all_original_ZIP_CRCs_and_bytes_read=True,all_fresh_native_products_equal_originals=True,
        actual_runner=runner,original_cold_build_report=pin(read('rebuilt/report.json')),
        original_native_build_report=pin(read('rebuilt/native/build.json')),
        original_partition_report=pin(read('rebuilt/source/partition.json')),
        original_restore_report=pin(read('restored/restore-report.json')),
        all_process_input_output_bytes_bound=True,all_actual_project_inputs=inputs,
        capsule_manifest_left_unchanged=True,independent_CI_build_qualified=True,
        native_executed_by_reader=False,Torch_executed_by_reader=False,compiler_executed_by_reader=False,
        runtime_qualified=False,numerical_PASS_transferred=False,default_image_promoted=False,
        full_pytorch_rewrite_complete=False,
        file_mode_scope='Complete ZIP external attributes are retained. Original capsule modes are in the unchanged234-member manifest and actual CI restore report; ZIP transport permissions are not relabelled as original filesystem modes.')
    return report,inventory,files

def package_original(archive_path, output):
    raw=Path(archive_path).read_bytes()
    report,inventory,_=verified_archive(raw)
    output=Path(output);output.mkdir(parents=True,exist_ok=False)
    parts=[]
    for offset in range(0,len(raw),8*1024*1024):
        name='original-ci.zip.part-%03d'%len(parts);data=raw[offset:offset+8*1024*1024]
        (output/name).write_bytes(data);parts.append(dict(path=name,**pin(data)))
    index=dict(schema='heptatorch.original-ci-zip-parts.v1',archive=ARCHIVE,parts=parts,
               files=469,inventory=pin(encoded(inventory)),reader=pin(Path(__file__).read_bytes()))
    (output/'archive-index.json').write_bytes(encoded(index))
    (output/'complete-file-inventory.json').write_bytes(encoded(inventory))
    (output/'complete-independent-readback.json').write_bytes(encoded(report))
    (output/'read.py').write_bytes(Path(__file__).read_bytes())
    return report

def restore_package(package, output):
    package=Path(package);output=Path(output)
    index=json.loads((package/'archive-index.json').read_bytes())
    need(index['archive']==ARCHIVE and index['files']==469
         and len(index['parts'])==3, 'whole original independent CI archive declaration')
    chunks=[]
    for n,row in enumerate(index['parts']):
        need(row['path']=='original-ci.zip.part-%03d'%n, 'all ordered original artifact pieces')
        data=(package/row['path']).read_bytes()
        need(pin(data)=={k:row[k] for k in ('bytes','sha256')}, 'every complete ZIP part')
        chunks.append(data)
    raw=b''.join(chunks);report,inventory,files=verified_archive(raw)
    need(pin(encoded(inventory))==index['inventory']
         and (package/'complete-file-inventory.json').read_bytes()==encoded(inventory)
         and (package/'complete-independent-readback.json').read_bytes()==encoded(report)
         and pin((package/'read.py').read_bytes())==index['reader'], 'whole frozen independent readback and reader')
    output.mkdir(parents=True,exist_ok=False)
    for name,body in files.items():
        target=output/'originals'/PurePosixPath(name);target.parent.mkdir(parents=True,exist_ok=True)
        with target.open('xb') as stream:stream.write(body)
        need(target.read_bytes()==body, 'every actual CI original restored and fully read back')
    observed={p.relative_to(output/'originals').as_posix() for p in (output/'originals').rglob('*') if p.is_file()}
    need(observed==set(files), 'exact469 restored complete original byte streams')
    result=dict(status='PASS_GIT_ONLY_COMPLETE_ORIGINAL_CI_469_FILES',qualification=report,
                original_byte_streams_restored=True,original_filesystem_modes_reconstructed=False,
                native_executed=False,Torch_executed=False,full_pytorch_rewrite_complete=False)
    (output/'restore-report.json').write_bytes(encoded(result))
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    choice=parser.add_mutually_exclusive_group(required=True)
    choice.add_argument('--archive',type=Path)
    choice.add_argument('--package',type=Path)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'use Python -I -S -B')
    if args.archive:result=package_original(args.archive,args.output)
    else:result=restore_package(args.package,args.output)
    print(json.dumps({k:result[k] for k in ('status','complete_artifact_files','complete_native_products') if k in result}),flush=True)

if __name__=='__main__':
    main()
