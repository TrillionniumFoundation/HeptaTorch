import json,pathlib,shlex,subprocess
targets=['unified3395-fma-source','unified3395-fma-runtime','unified3395-double-source','unified3395-double-runtime','unified3410-triple-source','unified3424-amsgrad-source','unified3424-amsgrad-runtime','unified3427-adam-source','unified3427-adam-runtime','unified3444-adam-ce-source','unified3444-adam-ce-runtime']
adapter='tools/current_runtime/native_path_arguments_v1.py'
rows=[]
for custom in (False,True):
    argv=['make','--no-print-directory','-f','/tmp/heptatorch-root-Makefile-joint3444','-n','-j8',*targets]
    if custom:
        argv+=['UNIFIED3427_ADAM_SOURCE_OUTPUT=build/parent with spaces','UNIFIED3444_ADAM_CE_SOURCE_OUTPUT=build/joint source with spaces','UNIFIED3444_ADAM_CE_OUTPUT=build/joint native with spaces','UNIFIED3444_ADAM_CE_BUILDER=/tmp/builder with spaces','UNIFIED_COMPILER=/tmp/compiler with spaces','UNIFIED_LINKER=/tmp/linker with spaces']
    r=subprocess.run(argv,capture_output=True,text=True,timeout=20)
    assert r.returncode==0 and r.stderr=='',(r.returncode,r.stderr)
    commands=[shlex.split(line) for line in r.stdout.replace('\\\n',' ').splitlines() if line.strip().startswith('python3 ')]
    assert len(commands)==11,len(commands)
    def driver(c):
        return c[c.index('--driver')+1] if c[4]==adapter else c[4]
    paths=[driver(c) for c in commands]
    assert len(set(paths))==11,paths
    assert sum(path.endswith('/compose.py') for path in paths)==6
    assert sum(c[4]==adapter for c in commands)==3
    source_path='tools/current_runtime/joint_adam_ce3444_v1/compose.py'
    native_path='tools/current_runtime/joint_adam_ce3444_v1/build.py'
    source=commands[paths.index(source_path)];native=commands[paths.index(native_path)]
    assert paths.index('tools/current_runtime/owned_adam_lerp3424_v1/compose.py')<paths.index(source_path)<paths.index(native_path)
    parent=('build/parent with spaces' if custom else 'build/unified3427-adam-source')+'/aggregate.hepta'
    assert source[source.index('--parent')+1]==native[native.index('--parent')+1]==parent
    source_out='build/joint source with spaces' if custom else 'build/unified3444-adam-ce-source'
    assert source[source.index('--output')+1]==native[native.index('--source-work')+1]==source_out
    assert native[native.index('--output')+1]==('build/joint native with spaces' if custom else 'build/unified3444-adam-ce-native')
    assert native[native.index('--builder')+1]==('/tmp/builder with spaces' if custom else '/tmp/tools/current_runtime/owned_amsgrad3410_v1/builder')
    rows.append(dict(custom_paths_with_spaces=custom,commands=len(commands),unique_source_producers=6,adapted_native_builds=3,exit_code=r.returncode,stdout=r.stdout,stderr=r.stderr))
print(json.dumps(dict(status='PASS_ELEVEN_TARGET_MAKE_DRY_RUN',runs=rows,native_executed=False),indent=2))
