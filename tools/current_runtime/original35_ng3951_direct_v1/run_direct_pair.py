"""Build fixed NG with the original direct builder and strict cold reader.

Both build.json files come from new physical builds. No old metadata is
projected and no numerical qualification transfers from an equal image.
"""
from pathlib import Path
import argparse, hashlib, json, os, stat, sys, time, traceback, types

HERE = Path(__file__).resolve().parent
INPUTS = {}

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def need(value, message):
    if not value:raise ValueError(message)

def read(path, expected=None):
    path=Path(path).absolute()
    need(path.resolve(strict=True)==path and not path.is_symlink(),'canonical regular input: '+str(path))
    with path.open('rb') as stream:
        before=os.fstat(stream.fileno());need(stat.S_ISREG(before.st_mode),'regular input')
        raw=stream.read();after=os.fstat(stream.fileno())
    fields=('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns')
    need(tuple(getattr(before,k) for k in fields)==tuple(getattr(after,k) for k in fields),'stable input')
    identity=pin(raw)
    if isinstance(expected,str):need(identity['sha256']==expected,'whole input digest: '+str(path))
    elif expected is not None:need(identity==expected,'whole input identity: '+str(path))
    need(str(path) not in INPUTS or INPUTS[str(path)]==identity,'unchanged bound input')
    INPUTS[str(path)]=identity
    return raw

def write(path,value,mode=0o644):
    raw=value if isinstance(value,bytes) else (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as stream:stream.write(raw)
    path.chmod(mode);need(path.read_bytes()==raw,'published complete file')

def module(path,raw,name):
    result=types.ModuleType(name);result.__file__=str(path)
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),result.__dict__)
    return result

def derive(original,replacements):
    current=original
    for label,before,after in replacements:
        before,after=before.encode(),after.encode()
        need(current.count(before)==1,'one forward anchor: '+label)
        current=current.replace(before,after,1)
    inverse=current
    for label,before,after in reversed(replacements):
        before,after=before.encode(),after.encode()
        need(inverse.count(after)==1,'one inverse anchor: '+label)
        inverse=inverse.replace(after,before,1)
    need(inverse==original,'entire original source restored')
    return current,dict(before=pin(original),after=pin(current),replacements=[dict(label=l,before=b,after=a,count=1) for l,b,a in replacements],whole_file_inverse=True)

def clean(r):
    return (r.get('started') is True and r.get('exit_code')==0
            and r.get('stdout_EOF') is True and r.get('stderr_EOF') is True
            and r.get('stderr_bytes')==0 and not r.get('timed_out')
            and not r.get('forced_cleanup') and not r.get('cleanup_errors')
            and not r.get('running_descendants_after_cleanup') and not r.get('execution_error'))

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated assertions-enabled interpreter')
    parser=argparse.ArgumentParser(allow_abbrev=False)
    for name in ('m-source','old-candidate','tools-basis','output'):parser.add_argument('--'+name,type=Path,required=True)
    a=parser.parse_args();a.output.mkdir(parents=True,exist_ok=False);started=time.monotonic()
    report=dict(schema='heptatorch.original35.NG3951.direct-cold-pair.v1',status='RUNNING',stages=[],numerical_qualification=False,prior_numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    try:
        inventory=json.loads(read(HERE/'package-manifest.json'))
        for row in inventory['members']:
            relative=Path(row['path']);need(not relative.is_absolute() and '..' not in relative.parts,'contained package input')
            write(a.output/'executed-package'/relative,read(HERE/relative,{k:row[k] for k in ('bytes','sha256')}))
        write(a.output/'executed-package/package-manifest.json',read(HERE/'package-manifest.json'))
        supervisor_raw=read(HERE/'original-supervisor.py','36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
        supervisor=module(HERE/'original-supervisor.py',supervisor_raw,'original_direct_pair_supervisor')
        base=[sys.executable,'-I','-S','-B']
        def stage(name,argv):
            control=a.output/'controls'/name;control.mkdir(parents=True,exist_ok=False)
            write(control/'request.json',dict(argv=argv,timeout_seconds=1200))
            receipt=supervisor.execute(argv,control,1200,cwd=a.output)
            write(control/'controller-receipt.json',receipt)
            report['stages'].append(dict(name=name,receipt=receipt))
            need(clean(receipt),'complete successful original-supervisor stage: '+name)
        mreport=json.loads(read(a.m_source/'source-report.json'))
        need(mreport['source']==dict(bytes=11857640,sha256='717caa8457086f975c93eea2e76f7d6fd9c3adc47f0faab13320e4f79c44759b'),'exact M projected source')
        need(mreport['full_source']==dict(bytes=12998619,sha256='c0d503bee37beeaaf9db1256f003e257e63a66367b26863f2f94a57475deab52'),'exact M full source')
        n=a.output/'prepared-N';ng=a.output/'prepared-NG'
        stage('prepare-N',base+[str(HERE/'N/prepare.py'),'--basis',str(a.m_source),'--delta',str(HERE/'N/source'),'--output',str(n)])
        stage('prepare-NG',base+[str(HERE/'NG/prepare.py'),'--basis',str(n),'--delta',str(HERE/'NG/source'),'--output',str(ng)])
        sr=json.loads(read(ng/'source-report.json'))
        need(sr['status']=='PASS_COMPLETE_SOURCE_INVERSES_AND_31_UNIT_ADMISSION' and sr['complete_source_inverses'] and sr['all_unchanged_bodies_preserved'],'complete source admission')
        need(sr['source']==dict(bytes=11882484,sha256='0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3') and sr['full_source']==dict(bytes=13023463,sha256='7076f5fee64719658bf2f2f39ced8962a4fa249bb5e3a37ae01165e5500af235') and sr['projected_functions']==3747 and sr['full_functions']==3951 and sr['current_unit_count']==31 and sr['external_calls']==32382,'fixed NG complete identities')
        candidate=a.output/'candidate';source_root=candidate/'tools/current_runtime/source'
        runtime=read(ng/'runtime.hepta',sr['source']);write(source_root/'runtime.hepta',runtime)
        old_manifest_raw=read(ng/'manifest.json');manifest=json.loads(old_manifest_raw)
        expected=json.loads(read(HERE/'expected-NG-objects.json'))
        need(expected['source']==sr['source'] and expected['native']==dict(bytes=13795328,sha256='866b2872d65d328d915a7991456d3b215d32d4651426f5b37ac408d9b5564cac'),'frozen prior identities, no numerical transfer')
        need([r['name'] for r in manifest['units']]==expected['object_order'] and len(manifest['units'])==31,'all31 unit order')
        manifest['name']='clone_dirty3951_original35_direct_v1';manifest['expected_native_sha256']=expected['native']['sha256']
        for row in manifest['units']:
            relative=Path(row['path']);need(not relative.is_absolute() and '..' not in relative.parts,'contained unit')
            write(source_root/relative,read(ng/relative,row['sha256']))
            row['expected_object_sha256']=expected['objects'][row['name']]['sha256']
        write(source_root/'manifest.json',manifest)
        write(a.output/'manifest-derivation.json',dict(original=pin(old_manifest_raw),current=pin((source_root/'manifest.json').read_bytes()),new_name=manifest['name'],only_additional_fields=['expected_native_sha256','units.*.expected_object_sha256'],source_and_all_unit_bytes_unchanged=True))
        builder=read(HERE/'basis/build.py','7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46')
        write(candidate/'tools/current_runtime/build.py',builder)
        original_q=read(HERE/'basis/basis-qualification.py','f4be6d41c29659c3132f1f64014ad9d8ebcf612db3a9cb556ee5ddd178a540b6')
        qraw,qproof=derive(original_q,[('actual established image16 linker','LINKER = "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e"','LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"')])
        qpath=candidate/'tools/current_runtime/qualification.py';write(qpath,qraw);write(a.output/'qualification-derivation.json',qproof)
        inspector=read(a.old_candidate/'tools/stack_budget/inspect_stack.py','71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92')
        write(candidate/'tools/stack_budget/inspect_stack.py',inspector)
        compiler=a.tools_basis/'toolchain/stack-module-compiler';linker=a.tools_basis/'toolchain/stack-linker-session'
        read(compiler,'b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f');read(linker,'63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68')
        common=base+[str(candidate/'tools/current_runtime/build.py'),'--manifest',str(source_root/'manifest.json'),'--source-root',str(source_root)]
        stage('source-check',common+['--check-only','--output',str(a.output/'source-check')])
        builds=[]
        for label in ('native-first','native-second'):
            target=a.output/label
            stage(label,common+['--compiler',str(compiler),'--linker',str(linker),'--output',str(target)])
            builds.append(target)
        qualifier=module(qpath,read(qpath,pin(qraw)),'NG3951_original_strict_cold_reader');admitted=[]
        for directory in builds:
            actual=qualifier.admit_build(directory,read)
            need(actual['status']=='PASS_NATIVE_BUILD_ONLY' and len(actual['units'])==31 and len(actual['processes'])==32,'actual strict original cold reader')
            need(actual['limits']==sr['limits'] and len(actual['limits'])==14,'all14 unchanged current limits')
            admitted.append(actual)
        product_names=[r['name']+suffix for r in manifest['units'] for suffix in ('.hepta','.o')]+['runtime.hepta','manifest.json','link.request.bin','heptatorch']
        need(len(product_names)==len(set(product_names))==66,'complete paired product denominator');products=[]
        for name in product_names:
            first,second=(d/name for d in builds);raw=read(first)
            need(raw==read(second) and stat.S_IMODE(first.stat().st_mode)==stat.S_IMODE(second.stat().st_mode),'paired bytes and modes: '+name)
            products.append(dict(path=name,**pin(raw),mode=stat.S_IMODE(first.stat().st_mode)))
        write(a.output/'pair-products.json',dict(status='PASS',products=products,actual_compiler_linker_processes=64,object_reuse=False))
        profile=dict(schema='heptatorch.successor.actual-two-cold-profile.v1',build_directory=str(builds[0]),build_sha256=pin(read(builds[0]/'build.json'))['sha256'],second_build_directory=str(builds[1]),second_build_sha256=pin(read(builds[1]/'build.json'))['sha256'],source_sha256=sr['source']['sha256'],source_manifest=str(source_root/'manifest.json'),cold_build_manifest=str(source_root/'manifest.json'),manifest_sha256=pin(read(source_root/'manifest.json'))['sha256'],source_manifest_role='actual pinned source-partition input consumed by both direct cold builders',native_sha256=admitted[0]['native_sha256'],functions=3747,units=31,object_order=expected['object_order'],object_sha256={r['name']:r['object_sha256'] for r in admitted[0]['units']},derived_qualification_sha256=pin(qraw)['sha256'],historical_native_PASS_transferred=False,numerical_qualification_granted=False,actual_original_direct_builder_sha256=pin(builder)['sha256'],build_metadata_projected=False)
        write(a.output/'actual-profile.json',profile)
        original_t=read(HERE/'basis/transition.py','e899c00a13b7e9a0ce98ce6c96680d983a3b877acb3c5d35821edc71de6ccd6f')
        traw,tproof=derive(original_t,[
            ('complete NG source envelope','CURRENT_SOURCE = \'8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2\'','CURRENT_SOURCE = \'0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3\''),
            ('complete NG source length','CURRENT_BYTES = 11423800','CURRENT_BYTES = 11882484'),
            ('all31 current units','profile["units"] == 17','profile["units"] == 31'),
            ('all31 actual object commitments','len(profile["object_sha256"]) == 17','len(profile["object_sha256"]) == 31'),
            ('current unit diagnostic','explicit current source and all17 actual objects','explicit current source and all31 actual objects'),
            ('contract current unit denominator','"functions": len(new), "units": 17','"functions": len(new), "units": 31'),
        ])
        write(a.output/'transition.py',traw);write(a.output/'transition-derivation.json',tproof)
        transition=module(a.output/'transition.py',traw,'NG3951_complete_canonical800_transition')
        canonical=read(HERE/'basis/canonical800.hepta','aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c');write(a.output/'canonical800.hepta',canonical)
        component=json.loads(read(a.output/'source-check/build.json'))
        component=dict(component,whole_source_inverse_verified=sr['complete_source_inverses'],source_increment_report_sha256=pin(read(ng/'source-report.json'))['sha256'])
        contract,delta,proof=transition.create(canonical,runtime,profile,component)
        need(proof['canonical_functions']==800 and proof['functions']==3747 and len(proof['changed_functions'])==133 and len(proof['added_functions'])==2947,'complete canonical classification')
        write(a.output/'source-transition.json',contract);write(a.output/'delta.hepta',delta);write(a.output/'canonical800-inverse.json',proof)
        before=dict(INPUTS)
        for spelling,identity in before.items():need(pin(Path(spelling).read_bytes())==identity,'unchanged final input: '+spelling)
        write(a.output/'inputs.json',before)
        report.update(status='PASS_COMPLETE_CANONICAL800_AND_NEW_DIRECT_COLD_PAIR',source=sr['source'],full_source=sr['full_source'],native=expected['native'],functions=3747,full_functions=3951,canonical_functions=800,changed_canonical_functions=133,added_functions=2947,units=31,actual_compiler_linker_processes=64,complete_equal_product_pairs=66,all14_limits_unchanged=True,all_inputs_unchanged=True,build_metadata_projected=False,original_qualification_body_unchanged=True,qualification_only_linker_literal_changed=True,build_reports=[pin(read(d/'build.json')) for d in builds],actual_profile=pin(read(a.output/'actual-profile.json')),canonical_inverse=pin(read(a.output/'canonical800-inverse.json')),elapsed_seconds=time.monotonic()-started)
        write(a.output/'report.json',report);print(json.dumps({k:v for k,v in report.items() if k!='stages'},sort_keys=True),flush=True)
        return 0
    except BaseException:
        report.update(status='FAIL',error=traceback.format_exc(),elapsed_seconds=time.monotonic()-started)
        write(a.output/'report.json',report);print(report['error'],file=sys.stderr,flush=True)
        return 1

if __name__=='__main__':raise SystemExit(main())
