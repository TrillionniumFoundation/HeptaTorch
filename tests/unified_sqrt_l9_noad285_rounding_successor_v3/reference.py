#!/usr/bin/env python3
"""Fresh actual F64 Torch observations for all285 fixed rank0..64 recipes and seven actions."""
import argparse
import json
import os
from pathlib import Path
import runpy
import sys
import traceback
from types import SimpleNamespace
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import binding
import population

def collector(inputs):
    path=HERE/'basis-reference.py';raw=inputs.bind(path)
    before=b'actual_unary_calls=3, inputs_unchanged=True'
    after=b'actual_unary_calls=10, inputs_unchanged=True'
    binding.need(raw.count(before)==1 and after not in raw,'one original operation-census literal')
    source=raw.replace(before,after)
    binding.need(source.count(after)==1 and source.replace(after,before)==raw,'entire original reference inverse')
    ns=dict(__name__='rankn_math_derived_original_reference',__file__=str(path))
    exec(compile(source,str(path),'exec'),ns)
    return ns['collect_case'],dict(original=binding.identity(raw),derived=binding.identity(source),
        before=before.decode(),after=after.decode(),count=1,complete_original_inverse=True,
        entire_snapshot_identity_lifetime_and_input_checks_unchanged=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ('repository','private-prefix','population','output'):
        parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args();repo=args.repository.resolve(strict=True);prefix=args.private_prefix.resolve(strict=True)
    output=args.output.absolute();output.mkdir(parents=True,exist_ok=False)
    binding.need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.no_site,
        'private isolated interpreter and full original assertions')
    binding.need(Path.cwd().resolve()==repo and Path(sys.executable).resolve()==prefix/'bin/python3.12',
        'actual private CPython and explicit repository cwd')
    inputs=binding.Inputs();result=dict(schema='heptatorch.rankn-f64-math2449.actual-reference.v2',
        status='FAIL_INCOMPLETE',Torch_executed=False,native_executed=False,host_new_math_output_oracles_computed=False,
        rows=[],failures=[],actual_process=dict(pid=os.getpid(),argv=list(sys.orig_argv),
        python=dict(path=str(Path(sys.executable).resolve()),**binding.identity(Path(sys.executable).read_bytes()))))
    try:
        binding.bind_sources(repo,inputs)
        raw=inputs.bind(args.population,binding.population_sha())
        binding.need(raw==population.json_bytes(population.make()),'entire frozen population')
        fixed=json.loads(raw);(output/'population.json').write_bytes(raw)
        result['population']=population.summary(fixed)
        os.environ.update(ATEN_CPU_CAPABILITY='avx2',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
        original=sys.argv
        try:
            sys.argv=[str(repo/'tests/pytorch_oracle.py'),str(output/'NO_NATIVE_EXECUTION'),
                str(output/'oracle-provenance.json'),str(repo/'compatibility/pytorch-oracle-lock.json')]
            context=runpy.run_path(str(repo/'tests/pytorch_oracle.py'),run_name='rankn_math_reference_only')
        finally:sys.argv=original
        torch,provenance=context['torch'],context['PROVENANCE']
        binding.need(provenance['status']=='PASS' and len(provenance['checks'])==11
            and all(x is True for x in provenance['checks'].values()),'eleven original actual Torch provenance checks')
        binding.need(Path(torch.__file__).resolve().is_relative_to(prefix)
            and torch.backends.cpu.get_cpu_capability()=='AVX2' and torch.get_num_threads()==1,
            'actual private AVX2 one-thread Torch')
        collect,derivation=collector(inputs);fixtures=population.fixtures()
        result.update(Torch_executed=True,oracle_provenance=provenance,cpu_capability='AVX2',torch_threads=1,
            requested_cpu_capability='avx2',private_prefix=str(prefix),torch_module=str(Path(torch.__file__).resolve()),
            collector_derivation=derivation)
        (output/'maps-before.txt').write_bytes(Path('/proc/self/maps').read_bytes())
        rng=bytes(torch.get_rng_state().tolist());(output/'rng-before.bin').write_bytes(rng)
        for index,sample in enumerate(fixed['cases']):
            row=dict(index=index,id=sample['id'],accepted=False)
            try:
                observed=collect(torch,binding,fixtures,sample)
                row.update(observation=observed,accepted=True,rng_unchanged=bytes(torch.get_rng_state().tolist())==rng)
                binding.need(row['rng_unchanged'],'whole actual Generator state unchanged')
            except BaseException as error:
                row.update(accepted=False,error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
                result['failures'].append(index)
            binding.save(output/('case-%04d.json'%index),row);result['rows'].append(row)
            if index%32==0:print(json.dumps(dict(completed=index+1,failures=len(result['failures']))),flush=True)
        (output/'maps-after.txt').write_bytes(Path('/proc/self/maps').read_bytes())
        rng_after=bytes(torch.get_rng_state().tolist());(output/'rng-after.bin').write_bytes(rng_after)
        binding.need(rng_after==rng,'entire actual reference RNG unchanged')
        inputs.recheck();result.update(cases=len(result['rows']),all_inputs_unchanged=True,rng_unchanged=True)
        if len(result['rows'])==285 and not result['failures']:
            result['status']='OBSERVED_COMPLETE_FIXED_TORCH_RANKN_F64_MATH285'
    except BaseException as error:
        result.update(status='FAIL',error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
    result['inputs']=inputs.records;binding.save(output/'report.json',result)
    print(json.dumps({k:result.get(k) for k in ('status','cases','failures','error')}),flush=True)
    return 0 if result['status']=='OBSERVED_COMPLETE_FIXED_TORCH_RANKN_F64_MATH285' else 1

if __name__=='__main__':raise SystemExit(main())
