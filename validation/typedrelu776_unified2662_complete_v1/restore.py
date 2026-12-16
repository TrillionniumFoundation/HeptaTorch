"""Restore every complete actual typed776/unary15 file and verify all captured Owner bodies."""
import argparse,hashlib,io,json,lzma,stat,tarfile
from pathlib import Path,PurePosixPath
MANIFEST_SHA='1b38be6021d1452d265ae597509e8fce665767fea893476fe1ec5902dd58c511'
SOURCE='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
IMAGE='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
def need(v,m):
    if not v:raise ValueError(m)
def identity(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def restore(source,output):
    source=Path(source).resolve(strict=True);output=Path(output);output.mkdir(parents=True,exist_ok=False)
    raw=(source/'manifest.json').read_bytes();need(identity(raw)['sha256']==MANIFEST_SHA,'complete immutable manifest');manifest=json.loads(raw)
    need(manifest['schema']=='heptatorch.typed776.unified2662.complete-archive.v1' and manifest['files']==10669 and manifest['payload_bytes']==95122312,'every original suite file and byte')
    packed=(source/'complete.tar.xz').read_bytes();need(identity(packed)==manifest['archive'],'whole compressed archive identity')
    decoder=lzma.LZMADecompressor();tarraw=decoder.decompress(packed,max_length=manifest['payload_bytes']+(manifest['files']+2)*10240)
    need(decoder.eof and not decoder.unused_data,'one complete archive XZ stream and physical EOF');seen=set()
    with tarfile.open(fileobj=io.BytesIO(tarraw),mode='r:') as archive:
        for member in archive:
            name=PurePosixPath(member.name);need(member.isfile() and not name.is_absolute() and '..' not in name.parts and str(name)==member.name and member.name not in seen and member.name in manifest['inventory'],'every unique ordinary member')
            raw=archive.extractfile(member).read();pin=manifest['inventory'][member.name];need(dict(**identity(raw),mode=member.mode)==pin and member.size==len(raw),'whole member bytes and original mode')
            path=output.joinpath(*name.parts);path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(raw)
            path.chmod(member.mode);need(path.read_bytes()==raw and stat.S_IMODE(path.stat().st_mode)==member.mode,'whole actual restored bytes and mode');seen.add(member.name)
    need(seen==set(manifest['inventory']) and len(seen)==10669,'no extra or omitted evidence')
    def doc(name):return json.loads((output/name).read_bytes())
    suite=doc('execution-v1/suite-report.json');native=doc('execution-v1/native/report.json');qualifier=doc('execution-v1/native/physical-qualification.json');pure=doc('pure-v1/report.json')
    need(suite['status']=='PASS_COMPLETE_TYPEDRELU776_UNARY15_NATIVE_AND_PURE_ON_UNIFIED2662' and native['status']=='PASS' and pure['status']=='PASS_COMPLETE_TYPEDRELU776_UNARY15_SUCCESSOR_RAW_REPLAY_ON_UNIFIED2662','all actual original numerical and physical stages passed')
    need(suite['counts']==qualifier==pure['original_qualifier_result'],'complete original qualifier equals independent pure result')
    for document in (suite,native,pure):need(document['source_sha256']==SOURCE and document['native_sha256']==IMAGE and document['all_inputs_unchanged'],'one exact actual common2662 source and image')
    need(suite['complete_pure_report']==identity((output/'pure-v1/report.json').read_bytes()) and pure['original_report']==identity((output/'execution-v1/native/report.json').read_bytes()),'original whole reports bound across stages')
    need((output/'preflight/complete-build-before.json').read_bytes()==(output/'execution-v1/complete-build-after.json').read_bytes() and suite['complete_build_files']==1891,'all1891 complete paired build inputs unchanged')
    expected=dict(cases=776,native_sessions=776,frames=22167,assertions=76484,owner_snapshots=5768,bitwise_elements=559749,protocol_controls=90,actual_allocation_refusals=4,identical_request_recoveries=4,unknown_suffix_controls=8,native_AD_structure_controls=1)
    need(all(qualifier[k]==v for k,v in expected.items()),'whole actual original ReLU population and explicit control successors')
    need(qualifier['unary_control_successors']['explicit_numerical_successors']==15 and qualifier['AD_factory_control_Torch_compatibility_claimed'] is False and not qualifier['host_expected_values_computed'],'fifteen actual Torch unary observations and one native-only AD leaf')
    need(native['cases']==776 and native['expected_cases']==776 and len(native['results'])==776 and not native['failures'],'all776 original native case results')
    need(pure['complete_files_read']==10586 and pure['complete_captured_Owner_archives']==3177 and pure['complete_captured_Owner_logical_bytes']==2257499408 and not pure['process_launch_attempts'],'all complete independent pure records and no process launch')
    mapping={'complete_native_file_inventory':'execution-v1/native/','complete_reference_file_inventory':'execution-v1/relu-reference/','complete_original_reference_process_inventory':'execution-v1/processes/relu-reference/','complete_unary_reference_file_inventory':'execution-v1/unary-reference/','complete_unary_reference_process_inventory':'execution-v1/processes/unary-reference/'}
    for key,prefix in mapping.items():need(pure[key]=={n[len(prefix):]:p for n,p in manifest['inventory'].items() if n.startswith(prefix)},'every pure-recorded complete file retained at original bytes and mode: '+key)
    owners=[]
    for row in pure['complete_captured_Owner_inventory']:
        path=output/'execution-v1/native'/row['path'];compressed=path.read_bytes();decoder=lzma.LZMADecompressor();body=decoder.decompress(compressed,max_length=(64<<20)+1)
        need(decoder.eof and not decoder.unused_data and len(body)<=64<<20 and identity(body)=={k:row[k] for k in ('bytes','sha256')} and path.name==row['sha256']+'.owner.xz','every complete captured Owner body and physical EOF');owners.append(row['path'])
    need(len(owners)==3177 and len(set(owners))==3177,'all3177 distinct full captured Owner archives restored')
    need(not suite['original_failure_reclassified'] and not suite['previous_image_qualification_transferred'] and not suite['AD_factory_Torch_compatibility_claimed'] and suite['full_project_status']=='HOLD' and not suite['full_pytorch_rewrite_complete'],'historical failures, exact native-only control scope and full project gap retained')
    return dict(status='PASS_ALL10669_COMPLETE_TYPED776_FILES_AND3177_OWNER_BODIES_RESTORED',files=10669,payload_bytes=95122312,archive=manifest['archive'],source_sha256=SOURCE,native_sha256=IMAGE,counts=expected,explicit_unary_cases=15,complete_pure_files=10586,Owner_archives=3177,Owner_logical_bytes=2257499408,all_modes_and_bytes_restored=True,previous_image_qualification_transferred=False,AD_factory_Torch_compatibility_claimed=False,all35_qualified=False,full_project_status='HOLD')
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--source',type=Path,default=Path(__file__).resolve().parent);p.add_argument('--output',type=Path,required=True);a=p.parse_args();print(json.dumps(restore(a.source,a.output),sort_keys=True))
if __name__=='__main__':main()
