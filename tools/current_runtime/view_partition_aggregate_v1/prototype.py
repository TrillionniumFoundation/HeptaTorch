#!/usr/bin/env python3
"""Build a recorded incremental prototype; this is not a cold-build qualification."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import struct
import subprocess
import time
import types


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--basis', type=Path, required=True)
    parser.add_argument('--parent-cold', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    inputs = {}

    def bind(path, expected=None):
        path = Path(path).resolve(strict=True)
        keys = ('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')
        before = path.stat()
        physical = {k: str(getattr(before,k)) for k in keys}
        assert stat.S_ISREG(before.st_mode) and before.st_nlink == 1
        raw = path.read_bytes()
        assert physical == {k: str(getattr(path.stat(),k)) for k in keys}
        record = {'sha256':sha(raw),'bytes':len(raw),'physical':physical}
        assert expected is None or record['sha256'] == expected
        assert str(path) not in inputs or inputs[str(path)] == record
        inputs[str(path)] = record
        return raw

    def save(name, value):
        (output/name).write_text(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n')

    builder_path = args.basis.resolve()/'tools/current_runtime/build.py'
    builder = types.ModuleType('pinned_complete_builder')
    builder.__file__ = str(builder_path)
    exec(compile(bind(builder_path,'7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'),str(builder_path),'exec'),builder.__dict__)
    expected = json.loads(bind(Path(__file__).resolve().parent.parent/'view_grad_version_v1/expected-products.json'))
    parent = json.loads(bind(args.parent_cold/'build.json'))
    assert parent['status']=='PASS_NATIVE_BUILD_ONLY' and parent['native_sha256']==expected['native_sha256']
    assert parent['manifest_sha256']==expected['manifest_sha256'] and parent['limits']==builder.LIMITS
    source = builder_path.parent/'source'
    manifest_raw = bind(source/'manifest.json')
    manifest = json.loads(manifest_raw)
    runtime, units, summary = builder.check_sources(manifest,source,bind)
    inspector_path = builder.ROOT/'tools/stack_budget/inspect_stack.py'
    inspector = types.ModuleType('pinned_stack_inspector')
    exec(compile(bind(inspector_path,builder.INSPECTOR),str(inspector_path),'exec'),inspector.__dict__)
    compiler = args.parent_cold/'toolchain/stack-module-compiler'
    linker = args.parent_cold/'toolchain/stack-linker-session'
    bind(compiler,builder.COMPILER); bind(linker,builder.LINKER)
    report = {'schema':'heptatorch.partition-incremental-prototype.v1','status':'BUILDING',
              'source_sha256':sha(runtime),'manifest_sha256':sha(manifest_raw),'limits':builder.LIMITS,
              'objects_reused':True,'cold_build_executed':False,'functions':summary['functions'],
              'units':[],'processes':[],'full_pytorch_rewrite_complete':False}

    def run(tool, payload, name):
        started=time.monotonic()
        result=subprocess.run([str(tool.resolve())],input=payload,capture_output=True,cwd=output,env={'PATH':''},timeout=120)
        (output/(name+'.stdout')).write_bytes(result.stdout)
        (output/(name+'.stderr')).write_bytes(result.stderr)
        report['processes'].append({'name':name,'argv':[str(tool.resolve())],
            'request_sha256':sha(payload),'request_bytes':len(payload),'exit_code':result.returncode,
            'stdout_EOF':True,'stderr_EOF':True,'stdout_bytes':len(result.stdout),'stderr_bytes':len(result.stderr),
            'stdout_sha256':sha(result.stdout),'stderr_sha256':sha(result.stderr),'seconds':time.monotonic()-started})
        save('build.json',report)
        assert result.returncode==0 and not result.stderr, name
        assert result.stdout[:6]==b'\x7fELF\x02\x01'
        return result.stdout

    objects=[]; views=[]; external=0
    try:
        for entry, raw, parsed in units:
            name=entry['name']; old=expected['objects'][name]
            reused=sha(raw)==old['source_sha256']
            if reused:
                obj=bind(args.parent_cold/(name+'.o'),old['object_sha256'])
                path=str((args.parent_cold/(name+'.o')).resolve())
            else:
                (output/(name+'.hepta')).write_bytes(raw)
                obj=run(compiler,raw,name)
                (output/(name+'.stdout')).rename(output/(name+'.o'))
                path=str(output/(name+'.o'))
            assert len(obj)<=builder.LIMITS['object_bytes'] and struct.unpack_from('<H',obj,16)[0]==1
            view=inspector.inspect(raw,obj); views.append(view);objects.append(obj)
            shoff=struct.unpack_from('<Q',obj,40)[0];size,count=struct.unpack_from('<HH',obj,58)
            assert size==64
            sections=[struct.unpack_from('<IIQQQQIIQQ',obj,shoff+i*size) for i in range(count)]
            calls=0
            for sec in sections:
                if sec[1] not in (4,9):continue
                symbols=sections[sec[6]];stride=24 if sec[1]==4 else 16
                assert sec[9]==stride and symbols[9]==24
                for at in range(sec[4],sec[4]+sec[5],stride):
                    index=struct.unpack_from('<Q',obj,at+8)[0]>>32
                    section=struct.unpack_from('<H',obj,symbols[4]+index*24+6)[0]
                    calls+=int(index!=0 and section==0)
            external+=calls
            report['units'].append({'name':name,'source_sha256':sha(raw),'object_sha256':sha(obj),
                'object_bytes':len(obj),'object_path':path,'reused':reused,'external_calls':calls})
        report['actual_elf_external_calls']=external
        assert external<=32768, ('external call limit',external)
        budget=inspector.longest(views)
        assert budget['maximum_path_bytes']<=builder.LIMITS['stack_path_bytes']
        report['stack']={k:v for k,v in budget.items() if k!='per_function_path_bytes'}
        request=b'HIACGS01'+struct.pack('<3Q',len(objects),4,0)+b'step'
        request+=b''.join(struct.pack('<Q',len(obj))+obj for obj in objects)
        assert len(request)<=builder.LIMITS['link_bytes']
        (output/'link.request.bin').write_bytes(request)
        image=run(linker,request,'link')
        assert len(image)<=builder.LIMITS['image_bytes'] and struct.unpack_from('<H',image,16)[0]==2
        (output/'link.stdout').rename(output/'heptatorch');(output/'heptatorch').chmod(0o500)
        before=dict(inputs)
        for path,record in before.items():bind(path,record['sha256'])
        assert inputs==before
        report.update(status='PASS_INCREMENTAL_NATIVE_PROTOTYPE',native_sha256=sha(image),
                      native_bytes=len(image),all_inputs_unchanged=True)
    except Exception as error:
        report.update(status='FAIL',error=repr(error));save('build.json',report);raise
    finally:
        save('inputs.json',inputs)
    save('build.json',report)
    print(json.dumps({k:report[k] for k in ('status','native_sha256','actual_elf_external_calls','functions')}))


if __name__=='__main__':
    main()
