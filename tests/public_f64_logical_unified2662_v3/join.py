"""Bind public192 to the same actual188 and mandatory1124 original35 view proof."""
import hashlib,json,view_saved_replay
from pathlib import Path
CONFIG=Path('/data/heptatorch-26f138-f64-view-unified2662-v1/preflight/f64_view/admission-config.json')
CONFIG_SHA='365ee25749ae9396f21e99d98a8dacdd3789b5f16846b6b1ec5d39045bb520f2'
REFERENCE_SHA='ced4dc968118032c03bc241bf48f36a1ec7cb303df4a1a89909b1b38d5e21b58'
NATIVE_SHA='22905160b741116ee2b999ec5aac11f23ec307c8e0e57295e4ed0df7163e97d2'
SOURCE='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
IMAGE='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
def need(v,m):
    if not v:raise ValueError(m)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def replay_predecessor(here):
    import port
    here=Path(here);manifest=json.loads(port.stable(here/'v1-source-inverse.json'));old=here/'predecessor-v1'
    need({p.relative_to(old).as_posix() for p in old.rglob('*') if p.is_file()}==set(manifest['files']) and len(manifest['files'])==43,'all43 complete prior common2662 source files')
    for relative,row in manifest['files'].items():
        before=port.stable(old/relative);after=port.stable(here/relative)
        need(identity(before)==row['original'] and identity(after)==row['derived'] and port.apply(before,row['edits'])==after,'every complete v1 source forward and inverse')
    for relative,pin in manifest['additions'].items():need(identity(port.stable(here/relative))==pin,'complete new explicit shared-reference reader')
    return dict(schema='heptatorch.public192.common2662.shared188-source-inverse.v2',complete_original_files=43,
        every_original_source_byte_recovered=True,original_numerical_Owner_and_resource_predicates_preserved=True,
        prior_image_or_prior_run_PASS_transferred=False,source_inverse=identity(port.stable(here/'v1-source-inverse.json')))
def mandatory(profile,driver,inputs):
    raw=inputs.bind(CONFIG,CONFIG_SHA);cfg=json.loads(raw)
    need(profile.config_raw==raw and profile.repository==Path(cfg['repository']),'the exact original common2662 view producer')
    native_root=Path(cfg['execution_directory'])/'native';native_raw=inputs.bind(native_root/'report.json',NATIVE_SHA)
    build_sha=identity(inputs.bind(profile.build_directory/'build.json'))['sha256']
    result=driver.qualify(json.loads(native_raw),profile.repository,profile.build_directory,build_sha,native_root,inputs)
    saved=view_saved_replay.read(profile,inputs,native_raw,result)
    need(result==json.loads(saved)['physical'] and result['status']=='PASS_PHYSICAL_F64_VIEW' and result['source_sha256']==SOURCE
        and result['native_sha256']==IMAGE and result['actual_build_sha256']==build_sha and result['cases']==1124
        and result['native_sessions']==1175 and result['original_cases']==188 and result['strict_reference_qualified']
        and result['original_eleven_provenance_checks_recomputed'] and result['reference_sha256']==REFERENCE_SHA,
        'complete mandatory same-build1124 and identical actual188 original35 binding')
    return dict(result=result,native_report=identity(native_raw),saved_physical_qualification=identity(saved),
        mandatory_original35_same_build1124_reexecuted=True,shared_actual188_reference_sha256=REFERENCE_SHA,
        native_executed=False,Torch_executed=False)

def replay_immediate(here):
    import port
    here=Path(here);manifest=json.loads(port.stable(here/'v2-source-inverse.json'));old=here/'predecessor-v2'
    need({p.relative_to(old).as_posix() for p in old.rglob('*') if p.is_file()}==set(manifest['files']) and len(manifest['files'])==88,'all88 complete prior source files')
    for relative,row in manifest['files'].items():
        before=port.stable(old/relative);after=port.stable(here/relative)
        need(identity(before)==row['original'] and identity(after)==row['derived'] and port.apply(before,row['edits'])==after,'whole88 predecessor source forward and inverse')
    for relative,pin in manifest['additions'].items():need(identity(port.stable(here/relative))==pin,'whole explicit real-pure-report source')
    return dict(complete_original_v2_files=88,every_original_source_byte_recovered=True,prior_actual_failure_reclassified=False)
