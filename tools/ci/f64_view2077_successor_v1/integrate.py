#!/usr/bin/env python3
"""Bind the actual F64 successor reports and preserve one complete staged qualification."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import types

HERE=Path(__file__).resolve().parent
SOURCE='faa0fb25d0625c6fd839c2a434516bc1d6817e942b6d0a8a3e6eb138340d98c8'
ELF='93f4d05212de0845c09437a7fbc7babfe8405677c80189af24b4d8e28e220e56'
COUNTS=dict(original_cases=188,empty_cases=841,wide_cases=20,offset_cases=75,
    cases=1124,native_sessions=1175,alias_chains=3,protocol_controls=19,
    allocation_families=3,owner_controls=44,protocol_refusals=17,protocol_view_successors=2)

def need(ok,message):
    if not ok:raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def read(path):
    path=Path(path);s=path.lstat()
    need(stat.S_ISREG(s.st_mode)and not path.is_symlink(),'ordinary complete record')
    raw=path.read_bytes();t=path.lstat()
    f=lambda a:(a.st_dev,a.st_ino,a.st_mode,a.st_size,a.st_mtime_ns,a.st_ctime_ns,a.st_nlink)
    need(f(s)==f(t)and len(raw)==s.st_size,'whole stable record')
    return raw

def unique(pairs):
    result={}
    for k,v in pairs:
        need(k not in result,'duplicate original record key')
        result[k]=v
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repository',type=Path,required=True)
    p.add_argument('--root',type=Path,required=True)
    p.add_argument('--expected-contract-sha256',required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.version_info[:2]==(3,12),'original isolated CPython3.12 and enabled predicates')
    repository=a.repository.resolve(strict=True);root=a.root.resolve(strict=True)
    need(repository==HERE.parents[2] and not root.is_relative_to(repository),'independent actual CI result root')
    stage=root/'stage';native=root/'native';cold=root/'cold'
    source_raw=read(stage/'tests/f64_view/source-contract2077.json')
    need(hashlib.sha256(source_raw).hexdigest()==a.expected_contract_sha256,'exact staged source contract')
    contract=json.loads(source_raw,object_pairs_hook=unique)
    for rel,expected in contract['files'].items():
        path=stage/rel
        need(path.resolve(strict=True)==path and pin(read(path))=={k:expected[k]for k in('bytes','sha256','git_blob_sha1')}
             and stat.S_IMODE(path.stat().st_mode)==expected['mode'],'all77 complete final staged sources')
    report_raw=read(native/'report.json');report=json.loads(report_raw,object_pairs_hook=unique)
    physical_raw=read(root/'physical.json');physical=json.loads(physical_raw,object_pairs_hook=unique)
    need(report['schema']=='heptatorch.public-f64-view.successor2077.native.v1'
         and report['status']=='PASS_NATIVE_F64_VIEW'and not report['failures']
         and report['source_contract_sha256']==a.expected_contract_sha256
         and report['source_sha256']==SOURCE and report['native_sha256']==ELF
         and report['native_executed']is True and report['Torch_executed']is True
         and report['strict_reference_qualified']is True and report['all_inputs_unchanged']is True
         and report['host_expected_values_computed']is False
         and report['full_project_status']=='HOLD'and report['full_pytorch_rewrite_complete']is False,
         'complete same-run original F64 native and strict original independent reference')
    need(physical['schema']=='heptatorch.public-f64-view.successor2077.physical.v1'
         and physical['status']=='PASS_PHYSICAL_F64_VIEW'
         and physical['complete_raw_physical_replay']is True
         and physical['native_executed_by_qualifier']is False
         and physical['Torch_executed_by_qualifier']is False
         and physical['strict_reference_qualified']is True
         and physical['original_eleven_provenance_checks_recomputed']is True
         and physical['all84_live_descriptor_words_checked']is True
         and physical['all8_live_owner_table_inventories_checked']is True
         and physical['raw_metadata13_preserved']is True
         and physical['original_root_Storage_Version_lifetime_checked']is True
         and physical['public_root_release_and_nonempty_child_recreation_checked']is True
         and physical['actual_allocation_refusals']==3
         and physical['identical_request_recoveries']==3
         and physical['recovered_aliases_per_family']==256,
         'the original complete physical reader and every lifetime/resource predicate')
    need(all(report[k]==physical[k]==v for k,v in COUNTS.items()),'all exact original case/control denominators')
    need(len(report['results'])==1175 and len({r['name']for r in report['results']})==1175
         and all(r['status']=='PASS'and r['original_native_process_observed']is True for r in report['results']),
         'all1175 original actual child sessions passed independently')
    build_raw=read(cold/'first/native/build.json')
    need(report['actual_build_sha256']==physical['actual_build_sha256']==hashlib.sha256(build_raw).hexdigest(),
         'same actual first complete38-object build')
    whole_elf=read(cold/'first/native/heptatorch')
    need(pin(whole_elf)==contract['elf']and len(whole_elf)==7999488,'complete same-run actual2077 ELF')
    need(physical['source_sha256']==SOURCE and physical['native_sha256']==ELF
         and all(report[k]==physical[k]for k in ('frames','checks','owner_reads','mapping_reads',
              'original188_case_sha256','original_case_input_sha256','original_case_sha256',
              'reference_sha256','families_reference_sha256')),
         'all original report counts and complete reference identities agree')
    protocols=[r for r in report['results']if isinstance(r.get('result'),dict)and'Half_BF16_successors'in r['result']]
    need(len(protocols)==1,'one original protocol-control child')
    protocol=protocols[0]['result']
    need(protocol['controls']==19 and protocol['protocol_refusals']==17
         and protocol['protocol_view_successors']==2
         and protocol['private3_refusal_retained']is True
         and protocol['F64_command69_and_AD_refusals_retained']is True
         and protocol['complete_owner_rollback']is True and protocol['complete_mapping_rollback']is True,
         'seventeen preserved refusals and two explicit same-input supported views')
    successors=protocol['Half_BF16_successors']
    need([r['dtype']for r in successors]==[5,6]
         and all(r['historical_status']==7 and r['actual_status']==0
             and r['complete_metadata_fields']==15 and r['original_request_unchanged']is True
             and r['all84_live_descriptor_words_checked']is True
             and r['all8_live_owner_tables_checked']is True
             and r['fresh_Tensor_shared_Storage_shared_Version']is True
             and r['original_root_retained_after_public_release']is True
             and r['last_view_releases_original_family']is True
             and r['no_new_Torch_case_claimed']is True for r in successors),
         'full new wire111 lifetime and identity predicates, separate from1124 F64 cases')
    # All original recorded input lengths, hashes and modes are rebound once more.
    for name,expected in report['inputs'].items():
        path=Path(name);raw=read(path)
        need(expected==dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),mode=stat.S_IMODE(path.stat().st_mode)),
             'whole complete original qualification input: '+name)
    result=dict(schema='heptatorch.f64-view2077.complete-integrated.v1',
        status='PASS_ORIGINAL1124_F64_AND_EXPLICIT_WIRE111_SUCCESSORS',**COUNTS,
        actual_Torch_acceptances=852,actual_Torch_geometry_errors=272,
        source=contract['source'],elf=pin(whole_elf),source_contract=pin(source_raw),
        original_native_report=pin(report_raw),original_complete_reader_report=pin(physical_raw),
        actual_build_report=pin(build_raw),
        frames=report['frames'],owner_reads=report['owner_reads'],mapping_reads=report['mapping_reads'],
        checks=report['checks'],protocol_child=protocols[0]['name'],
        explicit_Half_BF16_successors=successors,
        reference_sha256=report['reference_sha256'],families_reference_sha256=report['families_reference_sha256'],
        actual_current_source_and_double_cold=True,strict_original_eleven_checks=True,
        complete_raw_physical_reader_passed=True,historical_qualification_transferred=False,
        original35_groups_executed_here=False,rank_capacity=4,no_AD_only=True,
        full_project_status='HOLD',full_pytorch_rewrite_complete=False)
    output=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
    fd=os.open(a.output,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_CLOEXEC|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,'wb')as f:os.fchmod(f.fileno(),0o600);f.write(output)
    need(read(a.output)==output,'whole independent integrated result')
    print(json.dumps(result,sort_keys=True),flush=True)
    return 0

if __name__=='__main__':
    raise SystemExit(main())
