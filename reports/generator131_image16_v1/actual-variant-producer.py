#!/usr/bin/env python3
"""Build the original Generator131 link variants and bind every object relocation.

This is a native tool/ABI preparation. It grants no numerical suite result.
The original request and stub functions are compiled unchanged from the full
pinned original test_entry.py, whose numerical and exit predicates are retained.
"""
import argparse
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import struct
import subprocess
import sys
import time
import traceback

COMPILER = 'b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'
OLD_RUNTIME = '0c5176e3aa968631ae592b887c5dc3cf1e8e3f48f73593f076e9d7965ffacfd7'
RUNTIME = '083667843c5ff479e5a282c0fc5053c75257c696291a4c9baf4f2ad0de2bee89'
OLD_SESSION = 'aae650e8822ef0b1e74d15108ad1d0f17ec791205ed5a158ec60b709f48f0e16'
LEGACY_SESSION = 'c7f152c0d10368b6ad891c5af34334ab41f2e83726b635fe931236e2d25f66bb'
CURRENT_SESSION = '63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68'
ABI_READER = '6bfd8a8bd62e76ad68c42dd525214d88833b5af45fe52593c50f5b319cbabc10'
PROBE_SOURCE = 'd9fe0187c86792d8ddfbbd1c85d5916ce8c88eb46e9698bc8760ea4d4bf66111'
PROBE_OBJECT = 'c798de5b634fb721cd590d69a0f6e0062c7357b394939000b1ecbbd15d2335f3'
PROBE_IMAGE = '2f68bf2ff9457e4e4eb9324dcb6e8d59caa2dbbebae34cd38e601c8623c8d8b1'
REORDER_IMAGE = 'b9c2471ff3c76d62940010a8f9d07a621299062ccb203b4adbc79a1478564893'
ORIGINAL_SOURCE_MANIFEST = 'e0a9f338adfafe2aac4e0fafa9786616640d5a5d24f3c187eba333af3c7ed70f'
BASE_PROFILE = 'bde1b00c10c9158ea298a77442df413f636672e56d300935a1632298be029528'

def need(ok, message):
    if not ok:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def ident(raw):
    return dict(bytes=len(raw), sha256=sha(raw))

def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    path.write_bytes(raw)
    return ident(raw)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ('cold','stack-build','runtime-linker','legacy-linker','generator-source','abi-auditor','base-profile','output'):
        ap.add_argument('--'+name, type=Path, required=True)
    args = ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'run with Python -I -S -B and assertions enabled')
    output = args.output.absolute()
    need(output.resolve() == output, 'canonical output')
    output.mkdir(parents=True, exist_ok=False)
    report = dict(schema='heptatorch.generator131-image16.native-variant-preparation.v1',
                  status='FAIL_NATIVE_VARIANT_PREPARATION',inputs={},processes=[],variants={},
                  original_test_predicates_modified=False, original131_qualification=False,
                  original35_qualification=False, numerical_qualification_transferred=False,
                  full_pytorch_rewrite_complete=False)

    def bind(path, pin=None):
        path = Path(path).absolute()
        need(path.resolve(strict=True) == path, 'canonical input')
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode), 'regular input')
        raw = path.read_bytes()
        after = path.lstat()
        fields = ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')
        need(all(getattr(before,k)==getattr(after,k) for k in fields), 'stable full input')
        row = dict(**ident(raw),mode=stat.S_IMODE(after.st_mode))
        need(pin is None or sha(raw)==pin, 'whole pinned input: '+str(path))
        need(report['inputs'].setdefault(str(path),row)==row, 'repeated input unchanged')
        return raw

    def native(label, tool, data, expected_exit=0, elf=True):
        directory = output / 'processes' / label
        directory.mkdir(parents=True, exist_ok=False)
        raw_tool = bind(tool)
        (directory/'input.bin').write_bytes(data)
        row = dict(label=label,argv=[str(tool)],environment={'PATH':''},tool=ident(raw_tool),
                   input=ident(data),expected_exit=expected_exit,deadline_seconds=120,
                   started=False,exit_code=None,stdout_EOF=False,stderr_EOF=False)
        report['processes'].append(row)
        save(directory/'request.json',row)
        save(output/'preparation.json',report)
        child = None
        stdout = stderr = b''
        started = time.monotonic()
        try:
            child = subprocess.Popen([str(tool)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                                     stderr=subprocess.PIPE,env={'PATH':''})
            row.update(started=True,pid=child.pid)
            birth = Path('/proc/%d/stat'%child.pid).read_bytes()
            fields = birth[birth.rfind(b')')+2:].split()
            need(int(birth.split(b' ',1)[0])==child.pid and int(fields[1])==os.getpid(),
                 'original process birth/parent')
            (directory/'birth.proc-stat.bin').write_bytes(birth)
            row.update(start_ticks=int(fields[19]),parent_pid=os.getpid(),birth=ident(birth))
            actual = Path('/proc/%d/exe'%child.pid).read_bytes()
            need(actual==raw_tool,'whole original /proc executable')
            (directory/'actual-exe.bin').write_bytes(actual)
            row['actual_proc_exe']=ident(actual)
            stdout,stderr=child.communicate(data,timeout=120)
            row.update(exit_code=child.returncode,stdout_EOF=True,stderr_EOF=True)
            need(child.returncode==expected_exit and not stderr,'exact tool exit and empty stderr: '+label)
            need((stdout.startswith(b'\x7fELF') if elf else not stdout),'whole ELF or exact empty refusal: '+label)
            need(bind(tool)==raw_tool and (directory/'input.bin').read_bytes()==data,
                 'complete original tool and supplied request unchanged')
            return stdout
        except BaseException:
            row['error']=traceback.format_exc()
            if child is not None and child.poll() is None:
                child.kill()
                stdout,stderr=child.communicate()
                row.update(exit_code=child.returncode,stdout_EOF=True,stderr_EOF=True,forced_cleanup=True)
            raise
        finally:
            (directory/'stdout.bin').write_bytes(stdout)
            (directory/'stderr.bin').write_bytes(stderr)
            row.update(stdout=ident(stdout),stderr=ident(stderr),elapsed_seconds=time.monotonic()-started)
            save(directory/'terminal.json',row)
            save(output/'preparation.json',report)

    try:
        bind(Path(__file__))
        abi_raw=bind(args.abi_auditor,ABI_READER)
        spec=importlib.util.spec_from_file_location('fixed_entry_abi',args.abi_auditor)
        abi=importlib.util.module_from_spec(spec)
        exec(compile(abi_raw,str(args.abi_auditor),'exec'),abi.__dict__)
        before_abi=abi.audit(args.cold)
        base_audit_identity=save(output/'base-entry-abi.json',before_abi)
        for path,row in before_abi['inputs_before'].items():
            bind(path,row['sha256'])
        base_profile=json.loads(bind(args.base_profile,BASE_PROFILE))
        need(base_profile['native_sha256']==before_abi['native']['sha256']
             and base_profile['native_bytes']==before_abi['native']['bytes']
             and base_profile['entry_address']==before_abi['entry']['address']
             and base_profile['expected_return_address']==before_abi['entry_calls'][0]['return_address']
             and base_profile['argument_convention']==before_abi['packed_abi'],
             'entire original profile ABI and actual image')
        base_profile['complete_object_relocation_binding']['report_sha256']=base_audit_identity['sha256']
        manifest=json.loads(bind(args.generator_source/'package-manifest.json',ORIGINAL_SOURCE_MANIFEST))
        need(len(manifest['files'])==manifest['file_count']==62,'complete original source population')
        for name,row in manifest['files'].items():
            raw=bind(args.generator_source/name,row['sha256'])
            need(len(raw)==row['bytes'] and (args.generator_source/name).stat().st_mode&0o777==row['mode'],
                 'all original source bytes/modes')
        test_raw=bind(args.generator_source/'test_entry.py')
        tree=ast.parse(test_raw)
        nodes=[node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name in ('request','stub')]
        need([node.name for node in nodes]==['request','stub'],'unique complete original request/stub functions')
        namespace={'struct':struct}
        exec(compile(ast.Module(body=nodes,type_ignores=[]),str(args.generator_source/'test_entry.py'),'exec'),namespace)
        request,stub=namespace['request'],namespace['stub']
        report['original_functions']={n.name:ident(ast.get_source_segment(test_raw.decode(),n).encode()) for n in nodes}
        stack=args.stack_build
        compiler=stack/'native/stack-module-compiler'
        old_runtime=stack/'native/stack-linker-runtime'
        old_legacy=stack/'native/stack-linker-session'
        linker=args.cold/'native/toolchain/stack-linker-session'
        for tool,pin in [(compiler,COMPILER),(old_runtime,OLD_RUNTIME),(old_legacy,OLD_SESSION),
                         (args.runtime_linker,RUNTIME),(args.legacy_linker,LEGACY_SESSION),(linker,CURRENT_SESSION)]:
            bind(tool,pin)
        units=json.loads(bind(args.cold/'native/manifest.json'))['units']
        objects=[(row['name'],bind(args.cold/'native'/(row['name']+'.o'))) for row in units]
        need(len(objects)==54,'all original 54 runtime objects')
        probe_source=bind(args.generator_source/'probe.hia',PROBE_SOURCE)
        probe_obj=native('01-probe-compile',compiler,probe_source)
        need(sha(probe_obj)==PROBE_OBJECT,'fixed original probe object')
        (output/'probe.o').write_bytes(probe_obj)
        probe_request=request(b'HIASTKR1',[raw for _,raw in objects]+[probe_obj],b'probe')
        need(ident(probe_request)==dict(bytes=13605413,sha256='8b54720b58a9e840ceebc6468e7203abe3354182edcd4583a31a1d60938455b8'),
             'entire original large runtime-link request')
        native('02-original-runtime-capacity-baseline',old_runtime,probe_request,3,False)
        probe=native('03-probe-link',args.runtime_linker,probe_request)
        need(ident(probe)==dict(bytes=10678272,sha256=PROBE_IMAGE),'fixed new probe image')
        legacy_request=request(b'HIASTKS1',[raw for _,raw in objects])
        native('04-original-legacy-capacity-baseline',old_legacy,legacy_request,3,False)
        native('05-expanded-legacy-original-ABI-refusal',args.legacy_linker,legacy_request,2,False)
        three=stub(('readbuf','mutbuf','buffer'))
        four=stub(('readbuf','mutbuf','buffer','readbuf'))
        object3=native('06-original-three-parameter-compile',compiler,three)
        object4=native('07-original-four-parameter-compile',compiler,four)
        small3=request(b'HIASTKS1',[object3])
        small4=request(b'HIASTKS1',[object4])
        linked_old=native('08-original-three-parameter-positive',old_legacy,small3)
        linked_new=native('09-expanded-three-parameter-positive',args.legacy_linker,small3)
        need(linked_old==linked_new,'whole original three-parameter application ELF unchanged')
        native('10-original-four-parameter-refusal',old_legacy,small4,2,False)
        native('11-expanded-four-parameter-refusal',args.legacy_linker,small4,2,False)
        reorder=native('12-original-reordered-service-link',linker,request(b'HIACGS01',[raw for _,raw in objects[::-1]]))
        need(ident(reorder)==dict(bytes=10674176,sha256=REORDER_IMAGE),'fixed original reordered service')
        for name,raw in [('step-probe',probe),('reordered-service',reorder)]:
            (output/name).write_bytes(raw)
            (output/name).chmod(0o700)

        def variant(label,elf,input_objects,expected_exports,expected_relocs):
            header,_,_=abi.parse_elf(elf,2)
            need(header[6]==0 and header[12]==0 and header[9]==56,'sectionless native variant')
            need(header[5]+header[10]*56<=len(elf),'complete variant program headers')
            programs=[struct.unpack_from('<IIQQQQQQ',elf,header[5]+56*i) for i in range(header[10])]
            loads=[p for p in programs if p[0]==1]
            need(len(loads)==1 and not any(p[0] in (2,3) for p in programs),'static unique RX load')
            segment=loads[0]
            need(segment[1]==5 and segment[2]==0 and segment[3]==0x400000
                 and segment[5]==segment[6]==len(elf),'entire immutable linked ELF load')
            bias=segment[3]-segment[2]
            mapped=[];symbols={}
            for name,raw in input_objects:
                obj=abi.parse_object(raw)
                anchor=None
                for lo,hi in sorted(obj['intervals'],key=lambda pair:pair[1]-pair[0],reverse=True):
                    if hi-lo<64:
                        break
                    candidate=obj['text'][lo:hi]
                    hit=elf.find(candidate)
                    if hit>=0 and elf.find(candidate,hit+1)==-1:
                        anchor=candidate
                        break
                need(anchor is not None,'unique full relocation-free anchor: '+name)
                offset=hit-lo
                need(offset>=4096 and offset+len(obj['text'])<=len(elf),'complete mapped object')
                obj.update(name=name,object=ident(raw),file_offset=offset,address=bias+offset,
                           anchor=dict(object_offset=lo,elf_offset=hit,**ident(anchor)))
                mapped.append(obj)
                for sym in obj['symbols']:
                    if sym['section']==0 or sym['info']&15==3:
                        continue
                    need(sym['section']==obj['text_section'] and sym['info']==18,'all global function symbols')
                    need(sym['value']+sym['size']<=len(obj['text']) and sym['name'] not in symbols,
                         'bounded unique original global function')
                    symbols[sym['name']]=dict(object=name,address=obj['address']+sym['value'],**sym)
            need(len(symbols)==expected_exports,'complete variant symbol population')
            spans=sorted((o['file_offset'],o['file_offset']+len(o['text'])) for o in mapped)
            need(all(a[1]<=b[0] for a,b in zip(spans,spans[1:])),'all mapped objects disjoint')
            reports=[];calls=[];relocations=0
            for obj in mapped:
                text=bytearray(obj['text'])
                for rel in obj['relocations']:
                    need(rel['symbol'] in symbols,'every original relocation symbol resolved')
                    target=symbols[rel['symbol']]['address']
                    place=obj['address']+rel['offset']
                    displacement=target+rel['addend']-place
                    need(-(1<<31)<=displacement<1<<31,'all signed rel32 displacements')
                    text[rel['offset']:rel['offset']+4]=struct.pack('<i',displacement)
                    if rel['symbol']=='entry':
                        calls.append(dict(object=obj['name'],relocation_offset=rel['offset'],
                                          call_address=place-1,return_address=place+4,entry_address=target))
                actual=elf[obj['file_offset']:obj['file_offset']+len(text)]
                need(text==actual,'every byte after every declared relocation: '+obj['name'])
                relocations+=len(obj['relocations'])
                reports.append(dict(name=obj['name'],object=obj['object'],text_file_offset=obj['file_offset'],
                    text_address=obj['address'],text_bytes=len(text),linked_text_sha256=sha(actual),
                    anchor=obj['anchor'],all_relocations=obj['relocations'],complete_relocated_text_equal=True))
            need(relocations==expected_relocs and len(calls)==1 and calls[0]['object']=='owners',
                 'complete relocation census and original sole entry caller')
            entry=symbols['entry']
            need({k:v for k,v in entry.items() if k!='address'}==
                 {k:v for k,v in before_abi['entry'].items() if k!='address'},'entire original entry symbol')
            entry_object=next(o for o in mapped if o['name']==entry['object'])
            owners=next(o for o in mapped if o['name']=='owners')
            prefix=bytes.fromhex(before_abi['packed_abi']['entry_prologue']['hex'])
            packet=bytes.fromhex(before_abi['packed_abi']['caller_packet']['hex'])
            need(entry_object['text'][entry['value']:entry['value']+len(prefix)]==prefix,
                 'all original packed entry arguments and result register')
            need(calls[0]['relocation_offset']==0x1753 and owners['text'][0x16d4:0x1752]==packet
                 and owners['text'][0x1757:0x175e]==b'\x48\x8b\x85'+struct.pack('<i',-0x9f0),
                 'entire original caller argument packet, call and result read')
            evidence=dict(schema='heptatorch.generator131-image16.complete-variant-binding.v1',
                status='PASS_COMPLETE_OBJECT_TEXT_RELOCATION_AND_PACKED_ABI_ONLY',variant=label,native=ident(elf),
                objects=reports,objects_count=len(mapped),relocations_recomputed=relocations,
                exports_resolved=len(symbols),entry=entry,entry_calls=calls,packed_abi=before_abi['packed_abi'],
                program_headers=programs,numerical_executed=False,original35_qualification=False)
            proof=save(output/(label+'-binding.json'),evidence)
            profile=dict(base_profile)
            profile.update(native_sha256=sha(elf),native_bytes=len(elf),entry_address=entry['address'],
                           expected_return_address=calls[0]['return_address'],
                           complete_object_relocation_binding=dict(objects=len(mapped),relocations=relocations,
                                                                  report_sha256=proof['sha256']))
            report['variants'][label]=dict(native=ident(elf),binding=proof,objects=len(mapped),relocations=relocations,
                                           exports=len(symbols),entry=entry['address'],returned=calls[0]['return_address'])
            return profile

        probe_profile=variant('probe',probe,objects+[('original-generator-probe',probe_obj)],2843,25745)
        reordered_profile=variant('reordered',reorder,objects[::-1],2842,25737)
        profiles=dict(schema='heptatorch.original35.complete-source-bound-family-profile-set.v1',
                      profiles=[base_profile,probe_profile,reordered_profile],
                      original35_qualification=False,numerical_qualification_transferred=False)
        report['profile_bundle']=save(output/'profiles.json',profiles)
        after_abi=abi.audit(args.cold)
        need(after_abi==before_abi,'complete original base source/object/native/ABI unchanged')
        save(output/'base-entry-abi-after.json',after_abi)
        for path,row in list(report['inputs'].items()):
            bind(path,row['sha256'])
        report.update(status='PASS_NATIVE_VARIANTS_AND_ORIGINAL_ABI_CONTRACT_ONLY',complete_inputs_unchanged=True,
                      old_runtime_large_request_exit=3,old_session_large_request_exit=3,
                      expanded_session_original_four_parameter_refusal_exit=2,
                      original_three_parameter_application_elf_equal=True,
                      original_small_four_parameter_refusal_unchanged=True)
    except BaseException:
        report['error']=traceback.format_exc()
        save(output/'preparation.json',report)
        raise
    save(output/'preparation.json',report)
    print(json.dumps({k:report[k] for k in ['status','variants','profile_bundle',
        'old_runtime_large_request_exit','old_session_large_request_exit',
        'expanded_session_original_four_parameter_refusal_exit']},sort_keys=True))

if __name__=='__main__':
    main()
