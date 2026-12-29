#!/usr/bin/env python3
"""Run the unchanged original 64-compiler-plus-linker build for an indexed source."""
import argparse, hashlib, json, resource, sys, time, traceback, types
from pathlib import Path

HERE=Path(__file__).resolve().parent
REPOSITORY=HERE.parents[2]
ENTRY='tools/current_runtime/r50.py'
ENTRY_SHA='d036426e0a55eb3425cf0152e6f1df1964e758eff6c1075cc5219dff50b6769c'
COMMON='tools/current_runtime/integrated_compat_r53_v1/apply.py'
COMMON_SHA='8644570d95314cf881216ae7bbb869330d1a50f0076be9a9b0d2910e1fb353db'
BUILDER='source82/tools/current_runtime/build.py'
SOURCE='source82/tools/current_runtime/source'

def need(ok,message):
    if not ok: raise ValueError(message)

def pin(raw):
    return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}

def load(name,path,expected):
    raw=path.read_bytes(); need(pin(raw)['sha256']==expected,'pinned complete source: '+str(path))
    obj=types.ModuleType(name); obj.__file__=str(path)
    exec(compile(raw,str(path),'exec'),obj.__dict__)
    return obj

def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument('--source',type=Path,required=True)
    p.add_argument('--source-index-sha256',required=True)
    p.add_argument('--compiler',type=Path,required=True)
    p.add_argument('--linker',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args(); output=None
    report={'schema':'heptatorch.integrated-highcomplex.cold.r53.v1','status':'PREPARING',
            'processes':[],'native_qualification_inherited':False,'runtime_qualified':False,
            'full_pytorch_rewrite_complete':False}
    try:
        need(sys.version_info>=(3,12) and sys.flags.isolated and sys.flags.no_site
             and sys.flags.dont_write_bytecode and not sys.flags.optimize,'use Python >=3.12 -I -S -B')
        common=load('hc_cold_common',REPOSITORY/COMMON,COMMON_SHA)
        entry=load('hc_cold_entry',REPOSITORY/ENTRY,ENTRY_SHA)
        source=entry.clean(args.source); target=entry.clean(args.output); candidate=source/'candidate'
        need(not target.exists() and source!=target and source not in target.parents
             and target not in source.parents and REPOSITORY not in target.parents,'fresh separate cold output')
        index_path=source/'SOURCE_INDEX.json'; index_raw=common.read(index_path); index=entry.parse(index_raw)
        need(pin(index_raw)['sha256']==args.source_index_sha256,'complete explicit source index')
        need(index['schema']=='heptatorch.integrated-compat.source110.r53.v1'
             and index['status']=='PASS_INTEGRATED_SOURCE_ONLY' and index['unit_count']==64
             and index['limits']==entry.LIMITS and len(index['files'])==110,'complete indexed64 source')
        common.tree(candidate,index['files'])
        before={n:common.read(candidate/n) for n in index['files']}
        need({n:pin(v) for n,v in before.items()}==index['files'],'all110 source pins')
        builder=load('hc_cold_builder',candidate/BUILDER,entry.BUILDER_SHA256)
        need(builder.LIMITS==entry.LIMITS,'unchanged original fourteen limits')
        compiler=entry.clean(args.compiler); linker=entry.clean(args.linker)
        need(pin(common.read(compiler))['sha256']==builder.COMPILER,'original compiler')
        need(pin(common.read(linker))['sha256']==builder.LINKER,'original linker')
        target.mkdir(parents=True); output=target
        report.update(source_index=pin(index_raw),source=str(source),limits=entry.LIMITS,
                      before_meminfo=Path('/proc/meminfo').read_text(),implementation=pin(Path(__file__).read_bytes()))
        entry.write_json(output/'REPORT.json',report)
        command=[sys.executable,'-I','-S','-B',str(candidate/BUILDER),'--manifest',
                 str(candidate/SOURCE/'manifest.json'),'--source-root',str(candidate/SOURCE),
                 '--compiler',str(compiler),'--linker',str(linker),'--output',str(output/'native')]
        started=time.monotonic()
        entry.run_stage(command,'cold-build',output,report)
        build_raw=common.read(output/'native/build.json'); built=entry.parse(build_raw)
        need(built['status']=='PASS_NATIVE_BUILD_ONLY' and not built['objects_reused']
             and built['all_inputs_unchanged'] and built['units_planned']==64,'actual original cold result')
        need(len(built['processes'])==65 and all(x['started'] and x['exit_code']==0
             and x['stdout_EOF'] and x['stderr_EOF'] and x['stderr_bytes']==0
             for x in built['processes']),'all original65 completed process streams')
        native=common.read(output/'native/heptatorch')
        need(pin(native)=={'bytes':built['native_bytes'],'sha256':built['native_sha256']},'complete native output')
        need(len(native)<=entry.LIMITS['image_bytes'],'unchanged image bound')
        need(common.read(index_path)==index_raw and
             all(common.read(candidate/n)==v for n,v in before.items()),'all110 final source reads')
        report.update(status='PASS_NATIVE_BUILD_ONLY',native=pin(native),build_record=pin(build_raw),
            compiler_processes=64,linker_processes=1,elapsed_seconds=time.monotonic()-started,
            max_child_rss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
            after_meminfo=Path('/proc/meminfo').read_text(),all110_inputs_rechecked=True,
            image_headroom_bytes=entry.LIMITS['image_bytes']-len(native))
        entry.write_json(output/'REPORT.json',report)
        print(json.dumps({'status':report['status'],'native':report['native'],
            'image_headroom_bytes':report['image_headroom_bytes'],'elapsed_seconds':report['elapsed_seconds']},sort_keys=True))
        return 0
    except Exception as error:
        report.update(status='FAIL_NATIVE_BUILD',error=repr(error))
        if output is not None:
            (output/'REPORT.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
            (output/'FAILURE.txt').write_text(traceback.format_exc())
        print(json.dumps({'status':report['status'],'error':repr(error)}),file=sys.stderr)
        return 1

if __name__=='__main__':
    raise SystemExit(main())
