#!/usr/bin/env python3
"""Read every retained AD597 case against the independent mathematical contract.

The original actual-Torch 2ULP verdict remains unchanged. No native or Torch
process is launched. Every raw-replay input and both complete original file
inventories are rebound before and after this mathematical reader.
"""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import stat
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cases
CONTRACT = '2d98015aa4491ac4532c0e8d129b9089c7f13e2910c6e9884e50149a55c4cff1'
POPULATION = '0465dbd76b18ffdf5daa22afcf86d937a4b6951931e8b6f355dadb703601d2f3'

def need(value, message):
    if not value:
        raise ValueError(message)

def canonical(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()

def physical(s):
    return (s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)

class Inputs:
    def __init__(self):
        self.rows = {}
    def bind(self, path, expected=None, raw=False):
        path = Path(path).absolute(); before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), 'ordinary whole input')
        digest = hashlib.sha256(); pieces = [] if raw else None; size = 0
        with path.open('rb') as stream:
            while True:
                chunk = stream.read(1024*1024)
                if not chunk: break
                size += len(chunk); digest.update(chunk)
                if raw: pieces.append(chunk)
        after = path.stat()
        need(physical(before)==physical(after) and size==before.st_size, 'whole stable physical read')
        pin = dict(bytes=size,sha256=digest.hexdigest(),mode=stat.S_IMODE(after.st_mode))
        if expected is not None:
            need(set(expected)<=set(pin) and expected=={k:pin[k] for k in expected}, 'complete expected identity')
        need(self.rows.setdefault(str(path),pin)==pin, 'every prior input unchanged')
        return b''.join(pieces) if raw else pin
    def load(self,path,expected=None):
        return json.loads(self.bind(path,expected,raw=True))
    def recheck(self):
        for path,pin in list(self.rows.items()): self.bind(path,pin)

def census(root, inputs):
    result = {}
    for path in sorted(root.rglob('*')):
        info = path.lstat()
        need(not stat.S_ISLNK(info.st_mode), 'no original evidence symlink')
        if stat.S_ISDIR(info.st_mode): continue
        need(stat.S_ISREG(info.st_mode) and info.st_nlink==1, 'complete ordinary evidence file')
        result[str(path.relative_to(root))] = inputs.bind(path)
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument('--native',type=Path,required=True)
    p.add_argument('--raw-replay',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated mathematical reader with all checks enabled')
    records=a.native.resolve(strict=True); replay_path=a.raw_replay.resolve(strict=True); out=a.output.absolute()
    need(not out.is_relative_to(records) and not records.is_relative_to(out)
         and not out.is_relative_to(HERE) and not HERE.is_relative_to(out), 'independent fresh output')
    out.mkdir(parents=True,exist_ok=False); attempts=[]
    def audit(event,arguments):
        if event in {'subprocess.Popen','os.system','os.exec','os.posix_spawn','os.posix_spawnp','os.fork','os.forkpty'}:
            attempts.append(event); raise RuntimeError('no process in independent mathematical reader')
        if event=='import' and arguments and (arguments[0]=='torch' or arguments[0].startswith('torch.')):
            raise RuntimeError('no Torch in independent mathematical reader')
    sys.addaudithook(audit); inputs=Inputs()
    report=dict(schema='heptatorch.f64-ad597.independent-mathematical-profile.v1',status='FAIL_INCOMPLETE',
        native_executed=False,Torch_executed=False,host_expected_values_computed=True,
        original_strict_parity_reclassified=False,original_records_modified=False,
        globally_correct_rounding_qualified=False,cases=[],failures=[])
    try:
        own={'contract.json','numeric.py','cases.py','read.py'}
        need({path.name for path in HERE.iterdir()}==own, 'complete frozen mathematical producer package')
        for name in sorted(own): inputs.bind(HERE/name)
        report['contract']=inputs.load(HERE/'contract.json',dict(sha256=CONTRACT))
        inputs.bind(Path(sys.executable).resolve(strict=True))
        pure=inputs.load(replay_path)
        need(pure['status']=='PASS_COMPLETE_F64_AD597_RAW_REPLAY' and pure['cases']==597
             and pure['native_executed'] is False and pure['Torch_executed'] is False
             and pure['all_inputs_unchanged'] is True and pure['original_records_modified'] is False
             and pure['original_numerical_failure_reclassified'] is False and not pure['process_launch_attempts'],
             'complete original raw replay prerequisite')
        for path,pin in pure['inputs'].items(): inputs.bind(path,pin)
        inventory=census(records,inputs)
        need(inventory==pure['complete_native_inventory'] and len(inventory)==pure['complete_files_read'],
             'every original native evidence file rebound in full')
        original=inputs.load(records/'report.json',pure['original_report'])
        need(original['status']==pure['original_native_status'] and original['cases']==597
             and len(original['results'])==597 and original['all_inputs_unchanged'] is True
             and not original['structural_failures'] and original['native_executed'] is True
             and original['actual_Torch_reference_admitted'] is True and original['Torch_executed'] is False
             and original['host_expected_values_computed'] is False, 'entire actually executed original597')
        need(original['failures']==pure['failures'] and original['numerical_failures']==pure['numerical_failures']
             and original['summary']==pure['summary'], 'original strict verdict and whole histogram unchanged')
        report.update(original_strict_parity_status=original['status'],original_strict_parity_failures=original['failures'],
            original_actual_Torch_summary=original['summary'],source_sha256=original['source_sha256'],native_sha256=original['native_sha256'])
        population_raw=gzip.decompress(inputs.bind(Path(original['reference_source'])/'population.json.gz',raw=True))
        need(hashlib.sha256(population_raw).hexdigest()==POPULATION, 'complete frozen pre-execution population')
        population=json.loads(population_raw); need(len(population['cases'])==597,'all literal cases')
        reference_root=Path(original['reference_suite'])/'reference'; reference_inventory=census(reference_root,inputs)
        need(reference_inventory==pure['complete_actual_reference_inventory'], 'whole unchanged actual reference')
        reference=inputs.load(reference_root/'report.json',original['reference_report'])
        need(reference['cases']==len(reference['rows'])==597 and reference['Torch_executed'] is True
             and not reference['failures'], 'whole actual oracle population')
        totals={}
        for index,(saved,spec,actual) in enumerate(zip(original['results'],population['cases'],reference['rows'])):
            need(saved==inputs.load(records/('case-%04d'%index)/'observation.json')
                 and saved['index']==actual['index']==index and actual['spec']==spec,
                 'entire per-case native joins top report and frozen literal oracle')
            mathematical=cases.evaluate(saved,spec); data=canonical(mathematical); archive=gzip.compress(data,mtime=0)
            path=out/('case-%04d.mathematics.json.gz'%index)
            with path.open('xb') as stream: stream.write(archive)
            need(gzip.decompress(path.read_bytes())==data, 'all per-element mathematical outputs read back')
            row=dict(index=index,status=mathematical['status'],summary=mathematical['summary'],
                file=dict(path=path.name,bytes=len(archive),sha256=hashlib.sha256(archive).hexdigest()),
                decoded=dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
            report['cases'].append(row)
            if row['status']!='PASS_FIXED_SAMPLE_MATHEMATICAL_PROFILE': report['failures'].append(index)
            for key,value in row['summary'].items(): totals[key]=totals.get(key,0)+value
            if index%16==0 or row['status']!='PASS_FIXED_SAMPLE_MATHEMATICAL_PROFILE':
                print(json.dumps(dict(index=index,status=row['status'],summary=row['summary'])),flush=True)
        need(len(report['cases'])==597 and totals['forward_calls']==777 and totals['backward_calls']==1791,
             'all597 families, all777 forwards and all1791 backwards')
        need(census(records,inputs)==inventory and census(reference_root,inputs)==reference_inventory,
             'all original native and reference bytes unchanged after whole mathematics')
        inputs.recheck(); need(not attempts and 'torch' not in sys.modules,'no native or Torch process')
        report.update(status='PASS_COMPLETE_INDEPENDENT_F64_AD597_MATHEMATICAL_PROFILE' if not report['failures']
            else 'FAIL_COMPLETE_INDEPENDENT_F64_AD597_MATHEMATICAL_PROFILE',totals=totals,cases_checked=597,
            all_inputs_unchanged=True,whole_original_raw_replay_rebound=True,
            complete_original_native_files=len(inventory),complete_original_reference_files=len(reference_inventory))
    except BaseException as error:
        report.update(status='FAIL',error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
    report['inputs']=inputs.rows; report['process_launch_attempts']=attempts
    with (out/'report.json').open('xb') as stream: stream.write(canonical(report))
    print(json.dumps({key:report.get(key) for key in ('status','cases_checked','failures','totals','error')}),flush=True)
    return 0 if report['status']=='PASS_COMPLETE_INDEPENDENT_F64_AD597_MATHEMATICAL_PROFILE' else 1

if __name__=='__main__':
    raise SystemExit(main())
