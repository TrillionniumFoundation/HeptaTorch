#!/usr/bin/env python3
"""Recompute fixed16 qualification from every original native and pure file."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

def need(value, rule):
    if not value: raise ValueError(rule)

def pin(path):
    raw = Path(path).read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def census(root):
    result = {}
    for path in sorted(root.rglob('*')):
        need(not path.is_symlink(), 'no evidence symlinks')
        if path.is_file(): result[path.relative_to(root).as_posix()] = pin(path)
        else: need(path.is_dir(), 'only complete regular files and directories')
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    a = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'complete isolated report and original-file verification')
    root = a.root.resolve(strict=True);gate = root/'source/tests/retained_public_boundaries_unified_v1'
    a.output.mkdir(parents=True, exist_ok=False)
    spec = importlib.util.spec_from_file_location('retained16_final_binding',gate/'binding.py')
    binding = importlib.util.module_from_spec(spec);spec.loader.exec_module(binding)
    profile,native,replay,controls,source_proof,sources = binding.configure()
    nroot,proot = root/'native-v1',root/'pure-v1'
    n=json.loads((nroot/'report.json').read_bytes());p=json.loads((proot/'report.json').read_bytes())
    need(n['status']=='PASS_RETAINED_PUBLIC_BOUNDARIES16'
         and p['status']=='PASS_COMPLETE_RETAINED_PUBLIC_BOUNDARIES16_RAW_REPLAY', 'actual native and pure terminal status')
    need(n['failures']==p['failures']==[] and n['results']==p['results'] and len(n['results'])==16,
         'all sixteen original observations independently reconstructed')
    need(n['source_proof']==p['source_proof']==source_proof and n['sources']==p['sources']==sources,
         'whole original route inverse and complete unchanged source census')
    recipes=native.cases.cases();actual,reference=native.reader.read(profile.REFERENCE,recipes)
    need(n['reference']==p['reference']==reference and len(actual)==1908,'entire actual Torch1908 reference')
    need(n['build']==n['post_execution_build']==p['build']==p['post_execution_build'],
         'same complete image/products before and after both original runs')
    profiles={};backwards=numerical=private=refusals=queries=0;statuses={}
    for i,result in enumerate(n['results']):
        o=result['observation'];kind=result['profile']
        need(result['status']=='PASS' and o['all_owners_reclaimed'] is True,'each actual case fully reclaimed all owners')
        profiles[kind]=profiles.get(kind,0)+1
        need(len(o['backward'])==4,'all four original backward calls per case');backwards+=4
        if kind=='private-intermediate':
            need(o['private_branch_is_native_lifetime_control'] is True,'private branch remains native-only scope');private+=4
        else:
            need(o['actual_differences']==[],'all unchanged physical/logical/Version Torch comparisons');numerical+=4
        if kind=='public-protocol-boundaries':
            b=o['boundaries'];rows=b['refusals']
            need(len(rows)==o['public_request_errors']==74,'all declared invalid requests and real clear prefixes')
            need(b['internal_corrupt_rows_injected'] is False and b['malformed_stored_version_claimed'] is False,
                 'no internal-corruption coverage invented')
            for x,y in zip(rows[::2],rows[1::2]):
                need(x['name']==y['name'] and x['request']==y['request'] and x['mutating_clear_prefix'] is False
                     and y['mutating_clear_prefix'] is True,'each identical error alone and after actual gradient clears')
            for x in rows:
                need(x['actual_status']==x['expected_status'] in (1,7) and x['replies']==0
                     and x['before']==x['after'] and x['all_owner_bytes_equal'] is True,'every complete original refusal')
                key=str(x['actual_status']);statuses[key]=statuses.get(key,0)+1
            for x in b['queries']:
                need(x['before']==x['after'] and x['all_owner_bytes_equal'] is True,'query preserves whole Owner bytes')
            need(len(b['queries'])==o['successful_readonly_query_frames']==3,'leaf and both view query frames')
            refusals+=len(rows);queries+=len(b['queries'])
        relative='case-%02d'%i
        cn=json.loads((nroot/(relative+'.json')).read_bytes());cp=json.loads((proot/(relative+'.json')).read_bytes())
        need(cn['result']==cp['result']==result,'all independent complete original case reports')
    need(profiles=={'held-public-gradient':8,'private-intermediate':4,'public-protocol-boundaries':4},'fixed original12 plus public4')
    need(backwards==64 and numerical==48 and private==16 and refusals==296 and queries==12
         and statuses=={'1':200,'7':96},'independently accumulated mathematical and protocol denominators')
    for r in (n,p):
        need(r['cases']==16 and r['original_lifecycle_cases']==12 and r['public_protocol_cases']==4
             and r['backward_calls']==backwards and r['expected_new_public_error_rollbacks']==refusals
             and r['successful_readonly_query_frames']==queries,'all reported counters equal reconstructed observations')
        need(len(r['sessions'])==16 and [s['directory'] for s in r['sessions']]==['case-%02d'%i for i in range(16)],
             'all original session identities')
        for key in ('frames','owner_observations','rollback_frames'):
            need(r[key]==sum(s[key] for s in r['sessions']),'every complete transport denominator reconstructed')
    need(n['frames']==p['frames']==856 and n['owner_observations']==p['owner_observations']==1892
         and n['rollback_frames']==p['rollback_frames']==488,'same complete actual and pure transport totals')
    need(all(s['exit_code']==0 and s['stdout_EOF'] is True and s['stderr_EOF'] is True for s in n['sessions']),
         'every native child actually terminated successfully at both EOFs')
    ni,pi=census(nroot),census(proot)
    need(ni==p['original_inventory'] and len(ni)==p['complete_original_files']
         and sum(x['bytes'] for x in ni.values())==p['complete_original_bytes'],'all complete native files equal independent pure census')
    logical=sum(s['complete_owner_bytes_read'] for s in p['sessions'])
    need(logical==p['complete_owner_bytes_read'],'every logical Owner byte included')
    processes={}
    for name,mode in (('native','native'),('pure','replay')):
        proc=json.loads((root/(name+'-process.json')).read_bytes());argv=proc['argv']
        need(proc['exit_code']==0 and proc['stdout_EOF'] is True and proc['stderr_EOF'] is True
             and proc['stderr']['bytes']==0 and proc['stdout']==pin(root/(name+'.stdout'))
             and proc['stderr']==pin(root/(name+'.stderr')),'actual outer terminal status and all original stream bytes')
        need(argv[1:4]==['-I','-S','-B'] and Path(argv[4])==gate/'run.py'
             and argv[argv.index('--mode')+1]==mode,'actual frozen isolated gate command')
        processes[name]=dict(report=pin(root/(name+'-process.json')),**proc)
    final=binding.recheck(profile,a.output/'final-build')
    need(final==n['build'],'complete same-image final build recheck')
    need(census(nroot)==ni and census(proot)==pi,'every original native and pure file unchanged')
    need(all(pin(path)==identity for path,identity in sources.items()),'all complete original and current sources unchanged')
    report=dict(status='PASS_COMPLETE_UNIFIED2611_PUBLIC_BOUNDARIES16_QUALIFICATION',
        schema='heptatorch.retained-public-boundaries16.qualification.v1',
        source_sha256=profile.SOURCE,native_sha256=profile.NATIVE,
        route_constants=dict(retained=profile.RETAINED,layout=profile.LAYOUT),profile_counts=profiles,cases=16,
        backwards=backwards,actual_torch_comparison_backwards=numerical,native_lifetime_only_backwards=private,
        frames=856,owner_observations=1892,rollback_frames=488,new_public_error_rollbacks=refusals,
        exact_public_status_counts=statuses,successful_readonly_query_frames=queries,
        complete_native_files=len(ni),complete_native_bytes=sum(x['bytes'] for x in ni.values()),
        complete_pure_files=len(pi),complete_pure_bytes=sum(x['bytes'] for x in pi.values()),
        complete_owner_bytes_read=logical,processes=processes,build=final,source_proof=source_proof,
        sources=sources,reference=reference,originals=dict(native_report=pin(nroot/'report.json'),
            pure_report=pin(proot/'report.json'),native_files=ni,pure_files=pi),
        numerical_qualification_reexecuted=True,additional_torch_population=False,old2504_only=False,
        unified60024_native_qualified=True,internally_inconsistent_row_or_stored_version_qualified=False)
    binding.save(a.output/'qualification.json',report)
    print(json.dumps({k:report[k] for k in ('status','cases','frames','owner_observations',
        'complete_native_files','complete_pure_files','complete_owner_bytes_read')},sort_keys=True))

if __name__=='__main__': main()
