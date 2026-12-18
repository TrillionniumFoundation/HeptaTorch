import json,pathlib,shlex,subprocess
targets=['unified3395-fma-source','unified3395-fma-runtime','unified3395-double-source','unified3395-double-runtime','unified3410-triple-source','unified3424-amsgrad-source','unified3424-amsgrad-runtime','unified3427-adam-source','unified3427-adam-runtime','unified3444-adam-ce-source','unified3444-adam-ce-runtime','unified3466-training-source','unified3466-training-runtime','unified3471-training-source','unified3471-training-runtime']
adapter='tools/current_runtime/native_path_arguments_v1.py'
rows=[]
for custom in (False,True):
    argv=['make','--no-print-directory','-f','/tmp/heptatorch-root-Makefile-joint3471','-n','-j8',*targets]
    if custom:
        argv+=['UNIFIED3427_ADAM_SOURCE_OUTPUT=build/parent with spaces','UNIFIED3444_ADAM_CE_SOURCE_OUTPUT=build/joint source with spaces','UNIFIED3444_ADAM_CE_OUTPUT=build/joint native with spaces','UNIFIED3444_ADAM_CE_BUILDER=/tmp/builder with spaces','UNIFIED3466_TRAINING_SOURCE_OUTPUT=build/full source with spaces','UNIFIED3466_TRAINING_OUTPUT=build/full native with spaces','UNIFIED3466_TRAINING_BUILDER=/tmp/full builder with spaces','UNIFIED3471_TRAINING_SOURCE_OUTPUT=build/corrected source with spaces','UNIFIED3471_TRAINING_OUTPUT=build/corrected native with spaces','UNIFIED3471_TRAINING_BUILDER=/tmp/corrected builder with spaces','UNIFIED_COMPILER=/tmp/compiler with spaces','UNIFIED_LINKER=/tmp/linker with spaces']
    r=subprocess.run(argv,capture_output=True,text=True,timeout=20)
    assert r.returncode==0 and r.stderr=='',(r.returncode,r.stderr)
    commands=[shlex.split(line) for line in r.stdout.replace('\\\n',' ').splitlines() if line.strip().startswith('python3 ')]
    assert len(commands)==15,len(commands)
    def driver(c):
        return c[c.index('--driver')+1] if c[4]==adapter else c[4]
    paths=[driver(c) for c in commands]
    assert len(set(paths))==15,paths
    assert sum(path.endswith('/compose.py') for path in paths)==8
    assert sum(c[4]==adapter for c in commands)==5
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
    full_source=commands[paths.index('tools/current_runtime/joint_training3466_v1/compose.py')]
    full_native=commands[paths.index('tools/current_runtime/joint_training3466_v1/build.py')]
    assert paths.index('tools/current_runtime/owned_adam_lerp3424_v1/compose.py')<paths.index('tools/current_runtime/joint_training3466_v1/compose.py')<paths.index('tools/current_runtime/joint_training3466_v1/build.py')
    assert full_source[full_source.index('--parent')+1]==full_native[full_native.index('--parent')+1]==parent
    full_output='build/full source with spaces' if custom else 'build/unified3466-training-source'
    assert full_source[full_source.index('--output')+1]==full_native[full_native.index('--source-work')+1]==full_output
    assert full_native[full_native.index('--output')+1]==('build/full native with spaces' if custom else 'build/unified3466-training-native')
    assert full_native[full_native.index('--builder')+1]==('/tmp/full builder with spaces' if custom else '/tmp/tools/current_runtime/owned_amsgrad3410_v1/builder')
    full_source=commands[paths.index('tools/current_runtime/joint_training3471_v1/compose.py')]
    full_native=commands[paths.index('tools/current_runtime/joint_training3471_v1/build.py')]
    assert paths.index('tools/current_runtime/owned_adam_lerp3424_v1/compose.py')<paths.index('tools/current_runtime/joint_training3471_v1/compose.py')<paths.index('tools/current_runtime/joint_training3471_v1/build.py')
    assert full_source[full_source.index('--parent')+1]==full_native[full_native.index('--parent')+1]==parent
    full_output='build/corrected source with spaces' if custom else 'build/unified3471-training-source'
    assert full_source[full_source.index('--output')+1]==full_native[full_native.index('--source-work')+1]==full_output
    assert full_native[full_native.index('--output')+1]==('build/corrected native with spaces' if custom else 'build/unified3471-training-native')
    assert full_native[full_native.index('--builder')+1]==('/tmp/corrected builder with spaces' if custom else '/tmp/tools/current_runtime/owned_amsgrad3410_v1/builder')
    rows.append(dict(custom_paths_with_spaces=custom,commands=len(commands),unique_source_producers=8,adapted_native_builds=5,exit_code=r.returncode,stdout=r.stdout,stderr=r.stderr))
print(json.dumps(dict(status='PASS_FIFTEEN_TARGET_MAKE_DRY_RUN',runs=rows,native_executed=False),indent=2))
