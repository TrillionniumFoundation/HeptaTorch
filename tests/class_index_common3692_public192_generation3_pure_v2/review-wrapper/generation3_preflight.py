"""Check every current interpreter consumer and the exact new reference environment."""
import ast,hashlib,json,stat,sys
from pathlib import Path
ORIGINAL_REQUESTS={'native-source': {'path': '/tmp/HeptaTorch-common3692-nd192-native-H-v1/source-process-request.json', 'pin': {'bytes': 328, 'sha256': '30d88f3760dfb8286ec7e03a07416356adb8a7c3927990f9274ae281d663c649'}}, 'native-observation': {'path': '/tmp/HeptaTorch-common3692-nd192-native-H-v1/observation-process-request.json', 'pin': {'bytes': 697, 'sha256': '6927167e875d8ca79f95745735a05bef8cb3dd915317b6199eba7ee5bbe05364'}}, 'native-public': {'path': '/tmp/HeptaTorch-common3692-nd192-native-H-v1/observed/request.json', 'pin': {'bytes': 613, 'sha256': 'f444563189387bfd34035cc7e0c58727d1f3f2dd1c07f174392788830bc83b0b'}}, 'cold-outer': {'path': '/tmp/HeptaTorch-combined-core3692-v6-native-H-v1/native-sampled-v1/native-request.json', 'pin': {'bytes': 1039, 'sha256': '4cf7f2224ae82f22ba17445ab7a2dbe11b3bbf22d0004305499d8ecb65fbc2d5'}}, 'cold-source': {'path': '/tmp/HeptaTorch-combined-core3692-v6-native-H-v1/native-sampled-v1/build/processes/source/request.json', 'pin': {'bytes': 503, 'sha256': '4391f0ef038734764429c5ca58f0de6ce2926bba31b86003fce3c829935ddc55'}}, 'cold-partition': {'path': '/tmp/HeptaTorch-combined-core3692-v6-native-H-v1/native-sampled-v1/build/processes/partition/request.json', 'pin': {'bytes': 973, 'sha256': '19d3510bcd7acdf2d794481b6946f12bb009548325466f0c59e82bd98cebd5b1'}}, 'cold-native-first': {'path': '/tmp/HeptaTorch-combined-core3692-v6-native-H-v1/native-sampled-v1/build/processes/native-first/request.json', 'pin': {'bytes': 950, 'sha256': '055f7a9e10d5d2fd59facf7c798f7db4810056c58b69417b0b2e4037d104ffed'}}, 'cold-native-second': {'path': '/tmp/HeptaTorch-combined-core3692-v6-native-H-v1/native-sampled-v1/build/processes/native-second/request.json', 'pin': {'bytes': 951, 'sha256': '79ba6eebee57225129283de22ba98eaa59d40a917a3512802807656aacb51c47'}}}
UNCHANGED_ACTIVE_SOURCES={'pure.py': {'bytes': 8955, 'sha256': 'ebbd4a9f83a2178208bfe82bfcaafe8e18905601804e420820635609704bb4b4'}, 'source_check.py': {'bytes': 5873, 'sha256': '34b7eef40483b4593430eb106fe15f723c2adabe25718f79fbc296293fb795a2'}, 'basis-source/native_admission.py': {'bytes': 16240, 'sha256': '5eb037d72a9ba5736aba8a7b0c886568bb82888ea0cef576c2aa601a7723513b'}, 'basis-source/execution-source/image_admission.py': {'bytes': 30738, 'sha256': '427a0e953d8ef5d1919c86ee7cb3cc172df73d713f705780d2e15ee7182098b6'}, 'reference-successor/reference_admission.py': {'bytes': 13492, 'sha256': 'b32d5d46730c44e56cbe57117c4e59d39dac16a1633fc17a08dfcfe112c2c313'}, 'reference-successor/reference_rebind.py': {'bytes': 11209, 'sha256': '63770520367cd988da580c3f18364a9827838037a54e0c737b646f9633374280'}}
ENVIRONMENT={'bytes': 1837, 'sha256': 'b239fe224759fa0ebd8c2974e856ef0810df6f146a3af00b0aaee3310265d241'}
RESOURCE_INVERSE={'original': {'bytes': 8448, 'sha256': 'dd271a428a0de09cdaba4f9f650a81aa585659a88187fd5ac48ea3b6432ee078'}, 'derived': {'bytes': 8448, 'sha256': 'dfd9ac695131f879d94b2ee40ed7e83d841ac4a84a3f23ff597adbd9b5ef2707'}, 'whole_original_inverse': True, 'edits': [{'before': "actual['reference_environment']==dict(bytes=1771,sha256='37c4554eecf7706e43019e9ae06bca299dc9147fe4fc0ec05d1551e78cc3b3cc')", 'after': "actual['reference_environment']==dict(bytes=1837,sha256='b239fe224759fa0ebd8c2974e856ef0810df6f146a3af00b0aaee3310265d241')", 'count': 1}]}
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def check(cfg,source,wrapper):
    source=Path(source);wrapper=Path(wrapper);inputs={}
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated preflight flags')
    need(sys.executable=='/usr/bin/python3','all original native and cold request interpreter consumers')
    def read(p,want=None,mode=None):
        p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,'ordinary full preflight input')
        b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable complete preflight input')
        if want is not None:need(pin(b)==want,'entire preflight input pin '+str(p))
        if mode is not None:need(stat.S_IMODE(z.st_mode)==mode,'complete original preflight mode')
        inputs[str(p)]=pin(b);return b
    requests={n:json.loads(read(row['path'],row['pin'])) for n,row in ORIGINAL_REQUESTS.items()}
    need(len(requests)==8 and all(r['argv'][:4]==[sys.executable,'-I','-S','-B'] for r in requests.values()),'all eight whole actual original request interpreter paths')
    for n,want in UNCHANGED_ACTIVE_SOURCES.items():read(source/n,want,0o644)
    C=cfg['comparison'];NR=Path(C['native_root']);NP=NR/'source';B=Path(C['build_output']);PK=B.parent/'package';build=B/'build';pfx=[sys.executable,'-I','-S','-B']
    need(requests['native-source']==dict(argv=pfx+[str(NP/'source_check.py'),'--report',str(NR/'source-admission.json')],cwd=str(NP),timeout_seconds=300),'entire original native source request')
    nm=pin(read(source/'basis-source/execution-source/native-source-manifest.json'));cp=pin(read(source/'basis-source/execution-source/cases.json'))
    need(requests['native-observation']==dict(argv=pfx+[str(NP/'run_native.py'),'--build-output',str(B),'--supervisor',str(NP/'current_runtime_process.py'),'--repository',str(PK),'--output',str(NR/'observed'),'--manifest-sha256',nm['sha256']],cwd=str(NP),timeout_seconds=3600),'entire original native resource request')
    need(requests['native-public']==dict(argv=pfx+[str(NP/'native.py'),'--build-output',str(B),'--cases',str(NP/'cases.json'),'--cases-sha256',cp['sha256'],'--output',str(NR/'observed/native')],cwd=str(NR/'observed/sampler-repository'),timeout_seconds=3600),'entire original native public request')
    outer=requests['cold-outer'];need(outer['argv'][:5]==pfx+[str(PK/'build.py')] and outer['cwd']==str(B/'sampler-repository') and outer['timeout_seconds']==3600,'entire original cold outer interpreter and contract')
    args=dict(zip(outer['argv'][5::2],outer['argv'][6::2],strict=True));need(len(args)==6 and set(args)=={'--parent','--builder','--compiler','--linker','--supervisor','--output'} and args['--output']==str(build),'all original cold argument fields')
    legacy=PK/'source-package/basis-core3692/basis-core3675';part=build/'builder/tools/current_runtime/integrated_is_set_to1317_v1';partition=build/'partition'
    phases=[('source',PK/'source-package/compose.py',['--parent',args['--parent'],'--output',str(build/'source')]),('partition',legacy/'basis-core3670/partition.py',['--runtime',str(build/'source/aggregate.hepta'),'--rng',str(part/'rng03.hepta'),'--owners',str(part/'owners.hepta'),'--name','combined-core-public3692-rank','--prefix','combinedcore3692rank','--output',str(partition)])]
    for label in ('native-first','native-second'):phases.append((label,build/'builder/tools/current_runtime/linker_image16_v1/portable.py',['--manifest',str(partition/'manifest.json'),'--source-root',str(partition),'--compiler',args['--compiler'],'--linker',args['--linker'],'--output',str(build/label)]))
    for label,script,words in phases:need(requests['cold-'+label]==dict(argv=pfx+[str(script),*words],cwd=str(build),timeout_seconds=1200),'entire original cold phase request '+label)
    K=json.loads(read(source/'reference-successor/rebind-contract.json'));need(C['reference_environment_successor']==K['configuration'] and K['new_environment']==ENVIRONMENT,'whole declared current environment and reader contract agree')
    new_raw=read(K['configuration']['environment'],ENVIRONMENT,0o600);need(new_raw==read(source/'reference-successor/new-environment.json',ENVIRONMENT,0o644),'actual environment and complete frozen reader input equal')
    old=read(wrapper/'basis-generation3-v1-run_pure.py',RESOURCE_INVERSE['original'],0o644);new=read(wrapper/'run_pure.py',RESOURCE_INVERSE['derived'],0o644)
    need(json.loads(read(wrapper/'generation3-resource-environment-inverse.json'))==RESOURCE_INVERSE,'entire one-edit resource inverse record')
    v=old.decode()
    for e in RESOURCE_INVERSE['edits']:
        need(v.count(e['before'])==e['count']==1,'whole unique original resource environment predicate');v=v.replace(e['before'],e['after'])
    need(v.encode()==new,'whole current resource wrapper')
    for e in reversed(RESOURCE_INVERSE['edits']):
        need(v.count(e['after'])==e['count'],'whole unique resource environment inverse');v=v.replace(e['after'],e['before'])
    need(v.encode()==old,'every original resource byte recovered')
    needle=ast.dump(ast.parse("actual['reference_environment']",mode='eval').body)
    predicates=[n for n in ast.walk(ast.parse(new)) if isinstance(n,ast.Compare) and ast.dump(n.left)==needle]
    need(len(predicates)==1 and len(predicates[0].ops)==1 and isinstance(predicates[0].ops[0],ast.Eq) and len(predicates[0].comparators)==1,'one exact runtime reference environment equality')
    call=predicates[0].comparators[0];need(isinstance(call,ast.Call) and isinstance(call.func,ast.Name) and call.func.id=='dict' and not call.args and len(call.keywords)==2 and all(isinstance(x.value,ast.Constant) for x in call.keywords),'literal whole current runtime environment identity')
    need({x.arg:x.value.value for x in call.keywords}==ENVIRONMENT,'resource and reader consume the same actual new environment pin')
    for path,want in list(inputs.items()):read(path,want)
    return dict(status='PASS_ALL_EIGHT_ORIGINAL_ARGV_AND_NEW_ENVIRONMENT_CONSUMERS',inputs=inputs,requests=8,interpreter=sys.executable,new_environment=ENVIRONMENT,
                whole_original_worker_and_native_readers_unchanged=True,resource_one_complete_environment_inverse=True,all_source300_phase1200_resource3600_budgets_unchanged=True,
                native_executed=False,Torch_executed=False,process_memory_accessed=False,numerical_qualification_granted=False,old_current_custody_restored=False,original_fourteen_field_qualification=False)
