"""Whole actual-reference custody, complete physical snapshots, and literal lifetime joins."""
import collections
import importlib.util
import itertools
import json
import math
from pathlib import Path
import binding
import population
spec=importlib.util.spec_from_file_location('rankn_math_original_evidence',binding.HERE/'basis-evidence.py')
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
recorded_inputs,process=base.recorded_inputs,base.process

def snapshot(value):
    raw=bytes.fromhex(value['physical_hex']);width=value['width']
    binding.need(value['dtype']=='torch.float64' and width==8 and len(raw)==value['storage_bytes']
        and len(raw)%width==0 and value['numel']==math.prod(value['shape'])
        and len(value['shape'])==len(value['strides'])<=64
        and min(value['shape']+value['strides']+[value['offset']],default=0)>=0,
        'all independently observed physical F64 geometry')
    logical=bytearray()
    if value['numel']:
        for coordinate in itertools.product(*(range(n) for n in value['shape'])):
            at=width*(value['offset']+sum(i*step for i,step in zip(coordinate,value['strides'])))
            binding.need(0<=at<=len(raw)-width,'complete actual physical address')
            logical.extend(raw[at:at+width])
    binding.need(logical.hex()==value['logical_hex'],'all actual logical bytes from whole actual physical storage')

def read_reference(bundle,repository,inputs):
    bundle,repository=Path(bundle).resolve(strict=True),Path(repository).resolve(strict=True)
    outer=json.loads(inputs.bind(bundle/'report.json'))
    binding.need(outer['status']=='PASS_COMPLETE_PRIVATE_ACTUAL_RANKN_F64_MATH285_REFERENCE'
        and outer['Torch_executed'] is True and outer['native_executed'] is False
        and outer['private_before_after_equal'] is True and outer['all_inputs_unchanged'] is True
        and Path(outer['repository']).resolve()==repository,'entire actual285 reference suite')
    recorded_inputs(outer,inputs);root=bundle/'reference';inventory=binding.census(root,inputs)
    binding.need(inventory==outer['reference_inventory'],'every actual reference file and mode')
    raw=inputs.bind(root/'report.json',outer['reference_report']['sha256'])
    binding.need(binding.identity(raw)==outer['reference_report'],'complete actual reference report')
    report=json.loads(raw)
    binding.need(report['schema']=='heptatorch.rankn-f64-math2449.actual-reference.v2'
        and report['status']=='OBSERVED_COMPLETE_FIXED_TORCH_RANKN_F64_MATH285'
        and report['cases']==len(report['rows'])==285 and not report['failures']
        and report['Torch_executed'] is True and report['native_executed'] is False
        and report['host_new_math_output_oracles_computed'] is False
        and report['all_inputs_unchanged'] is True and report['rng_unchanged'] is True
        and report['cpu_capability']=='AVX2' and report['requested_cpu_capability']=='avx2'
        and report['torch_threads']==1,'all fixed fresh actual285 observations')
    provenance=report['oracle_provenance']
    binding.need(provenance['status']=='PASS' and len(provenance['checks'])==11
        and all(v is True for v in provenance['checks'].values()),'eleven original actual oracle checks')
    recorded_inputs(report,inputs)
    collector=binding.module(binding.HERE/'reference.py','rankn_math_pure_collector_inverse',inputs)
    _,derivation=collector.collector(inputs)
    binding.need(report['collector_derivation']==derivation,'complete original collector inverse reproduced')
    private=[json.loads(inputs.bind(bundle/('private-'+p+'.json'))) for p in ('before','after')]
    binding.need(private[0]==private[1]==outer['private_environment'] and private[0]['wheel_members']==12567
        and private[0]['installation_files']==17482
        and private[0]['status']=='PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION'
        and private[0]['complete_wheel_member_bytes_and_modes_verified'] is True,'whole private wheel before and after')
    prefix=Path(outer['private_prefix']).resolve(strict=True);python=prefix/'bin/python3.12';records={}
    for label in ('private-before','reference','private-after'):
        row,request=process(bundle,label,inputs)
        binding.need(request['cwd']==str(repository) and row['argv'][:3]==[str(python),'-I','-B'],
            'same actual private interpreter and cwd')
        if label=='reference':
            wanted=[str(python),'-I','-B',str(binding.HERE/'reference.py'),'--repository',str(repository),
                '--private-prefix',str(prefix),'--population',str(bundle/'population.json'),'--output',str(root)]
            binding.need(row['argv']==wanted==report['actual_process']['argv']
                and row['pid']==report['actual_process']['pid'],'complete actual collector argv and PID')
        else:
            wanted=[str(python),'-I','-B',str(repository/'tests/rankn_float_copysign_v1/reference_environment.py'),
                '--prefix',str(prefix),'--wheel',str(prefix/'pytorch-reference-wheel.whl'),
                '--copied-manifest',outer['copied_manifest'],'--output',str(bundle/(label+'.json'))]
            binding.need(row['argv']==wanted,'whole original private custodian argv')
        records[label]=row
    binding.need(outer['stages']==[dict(stage=k,receipt=records[k]) for k in ('private-before','reference','private-after')],
        'whole original reference process census')
    binding.need(report['actual_process']['python']==dict(path=str(python),**binding.identity(inputs.bind(python))),
        'same actually executed interpreter bytes')
    fixed=population.make();pop=population.json_bytes(fixed)
    binding.need(inputs.bind(root/'population.json',binding.population_sha())==pop
        ==inputs.bind(bundle/'population.json',binding.population_sha())
        and report['population']==outer['population']==population.summary(fixed),'complete frozen population identity')
    old=population.basis()
    for index,(sample,row) in enumerate(zip(fixed['cases'],report['rows'])):
        binding.need(row==json.loads(inputs.bind(root/('case-%04d.json'%index)))
            and row['index']==index and row['id']==sample['id'] and row['accepted'] is True
            and row['rng_unchanged'] is True,'every original actual observation file')
        observed=row['observation']
        binding.need(observed['input']==sample and observed['input_sha256']==old.digest(sample)
            and observed['initial']['snapshot']==old.snapshot(sample['input'])
            and observed['complete_lifetime'] is True and observed['actual_unary_calls']==10
            and observed['inputs_unchanged'] is True,'whole input, actual operation census and lifetime result')
        snapshot(observed['initial']['snapshot'])
        binding.need([(r['action'],r['operation']) for r in observed['calls']]==list(population.ACTION.items()),
            'seven exact actual calls in order')
        identifiers=[observed['initial']['identity']]
        for call in observed['calls']:
            actual=call['snapshot'];snapshot(actual);identity=call['identity'];name='out_'+call['operation']
            binding.need(call['input_after']==observed['initial']
                and call['expected_sha256']==old.digest(sample['expected'][str(call['action'])]),'whole unchanged input and exact legacy contract')
            for key,value in sample['expected'][str(call['action'])].items():
                binding.need(actual[key]==value,'whole original legacy bit-class or literal shape expectation')
            binding.need(identity['version']==0 and not identity['requires_grad'] and identity['grad_fn'] is None
                and identity['is_leaf'] and not identity['is_view'] and identity['device']=='cpu'
                and identity['layout']=='torch.strided' and not identity['is_conj'] and not identity['is_neg'],
                'actual fresh noAD output identity')
            for key in ('tensor_impl','storage_impl'):
                binding.need(all(identity[key]!=previous[key] for previous in identifiers),'fresh independent actual '+key)
            identifiers.append(identity)
            binding.need(observed['after_input_released'][name]==dict(snapshot=actual,identity=identity),
                'all actual outputs survive input release')
        names={'input','input_backing'}|{'out_'+op for op in population.ACTION.values()}
        binding.need(set(observed['weak_alive_after_input'])==set(observed['final_weak_alive'])==names
            and observed['weak_alive_after_input']=={name:name.startswith('out_') for name in names}
            and not any(observed['final_weak_alive'].values())
            and collections.Counter(observed['collected_callbacks'])==collections.Counter(names),
            'every exact input, backing and output weak lifetime terminates once')
    wanted={'report.json','population.json','maps-before.txt','maps-after.txt','rng-before.bin','rng-after.bin'}
    wanted|={'case-%04d.json'%i for i in range(285)}
    binding.need(set(inventory)==wanted,'all and only complete actual reference files')
    binding.need(inputs.bind(root/'rng-before.bin')==inputs.bind(root/'rng-after.bin'),'whole actual RNG state unchanged')
    binding.need(binding.census(root,inputs)==inventory,'all actual reference evidence unchanged')
    return dict(report=report,report_identity=binding.identity(raw),root=root,suite=outer,
        complete_reference_inventory=inventory,original_processes=records)
