"""Install complete proven owner-domain helpers in an independent original206 tree."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import stat
import sys
import types

HERE=Path(__file__).resolve().parent
REL='tools/current_runtime/successor_admission'
NS='tools/current_runtime/retained800_owner_source_domains_v1'
CONFIG='7da41486fce06ab562889e49608b49a102f50e87baf94fb68486bb9bf07da836'
OWNER='1f9a9f38a27cc82e7dc0a18ef030cc0b0b0059ec5cb52425a9206884a0a5f1bb'
RUNTIME='9d7c87c3ede81ce1adffc1b5ea6e7cfa022d1f81c2f384892db94de8d00ae76a'

def need(ok,message):
    if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def pin(raw):return dict(bytes=len(raw),sha256=sha(raw))
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as f:f.write(raw)
    path.chmod(0o644)
def module(path,raw,role):
    m=types.ModuleType(role);m.__file__=str(path);sys.modules[role]=m
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__)
    return m
def facts(path):
    s=path.lstat();need(stat.S_ISREG(s.st_mode)and not path.is_symlink(),'whole regular source')
    raw=path.read_bytes();t=path.lstat()
    need((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns),'stable complete source')
    return dict(**pin(raw),mode=stat.S_IMODE(s.st_mode))
def inverse(raw,recipe):
    need(pin(raw)==recipe['candidate'],'whole derived helper before inverse')
    for e in reversed(recipe['edits']):
        new=e['new'].encode();old=e['old'].encode()
        need(raw.count(new)==1,'unique original inverse anchor '+e['label'])
        raw=raw.replace(new,old,1)
    need(pin(raw)==recipe['original'],'every original helper byte restored')
    return raw

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for n in('basis-candidate','owner','output'):ap.add_argument('--'+n,type=Path,required=True)
    a=ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated unoptimized interpreter')
    basis=a.basis_candidate.resolve(strict=True);owner=a.owner.resolve(strict=True);out=a.output.absolute()
    need(not out.exists()and basis!=out,'new independent integration directory')
    lockraw=(owner/'source-lock.json').read_bytes();need(sha(lockraw)==OWNER,'whole frozen owner source lock')
    lock=json.loads(lockraw);source_names={r['path']for r in lock['files']}
    need(len(source_names)==len(lock['files'])and {p.relative_to(owner).as_posix()for p in owner.rglob('*')if p.is_file()}==source_names|{'source-lock.json'},'entire owner source population')
    owned={}
    for r in lock['files']:
        p=owner/r['path'];need(facts(p)=={k:r[k]for k in('bytes','sha256','mode')}and p.stat().st_nlink==1,'all frozen whole owner sources')
        owned[r['path']]=p.read_bytes()
    owned['source-lock.json']=lockraw
    first=json.loads(owned['domain-inverses.json']);second=json.loads(owned['successor-v2-inverses.json'])
    need(inverse(owned['fe_routes.py'],first['fe_routes'])==owned['basis-current-fe_routes.py'],'whole actual FE reader inverse')
    need(inverse(inverse(owned['constructor_domain.py'],second['constructor']),first['constructor'])==owned['basis-constructor/constructor_domain.py'],'both complete constructor domain inverses')
    configraw=(basis/REL/'run-config.json').read_bytes()
    need(sha(configraw)==CONFIG and configraw==(HERE/'basis-run-config.json').read_bytes(),'entire prior original206 configuration')
    oldcfg=json.loads(configraw)
    need(oldcfg['runtime_implementation_sha256']==RUNTIME and (basis/REL/'runtime.py').read_bytes()==(HERE/'basis-reader-integration/basis-runtime.py').read_bytes(),'unchanged whole original runtime')
    need((basis/REL/'constructor.py').read_bytes()==owned['basis-constructor/constructor.py'],'entire original constructor reader unchanged')
    need((basis/REL/'fe_routes.py').read_bytes()==owned['basis-current-fe_routes.py'],'entire actual old FE reader before integration')
    original={p.relative_to(basis).as_posix():facts(p)for p in sorted(basis.rglob('*'))if p.is_file()}
    need(not any(p.is_symlink()for p in basis.rglob('*')),'no symlinks in complete basis')
    out.mkdir(parents=True);candidate=out/'candidate';shutil.copytree(basis,candidate,copy_function=shutil.copy2)
    for rel,want in original.items():
        need(facts(candidate/rel)==want,'complete independent candidate copy')
        s=(basis/rel).stat();t=(candidate/rel).stat()
        need((s.st_dev,s.st_ino)!=(t.st_dev,t.st_ino),'no mutable hardlink aliases')
    derivraw=(candidate/REL/'derivations.json').read_bytes();need(sha(derivraw)==oldcfg['derivations_sha256'],'entire prior52 original derivations')
    deriv=json.loads(derivraw);inventory=json.loads((candidate/REL/'original-inputs.json').read_bytes())
    registered={**inventory['original_files'],**oldcfg['additional_original_inputs']}
    need(len(inventory['original_files'])==205 and len(registered)==206 and len(deriv['files'])==52,'all206 original sources and52 complete inverse records')
    requested={NS+'/'+rel:raw for rel,raw in owned.items()}
    requested.update({REL+'/fe_routes.py':owned['fe_routes.py'],
        REL+'/constructor_domain.py':owned['constructor_domain.py'],
        REL+'/constructor-domain-pins.json':owned['basis-constructor/constructor-domain-pins.json'],
        REL+'/probability_domain.py':owned['probability_domain.py'],
        'tools/current_runtime/successor_image16_v1/fe_partition.py':owned['basis-constructor/fe_partition.py'],
        'tools/current_runtime/successor_image16_v1/bounded_guard.py':owned['basis-constructor/bounded_guard.py']})
    for rel,raw in owned.items():
        if rel.startswith('probability-inputs/'):requested[REL+'/'+rel]=raw
    need(not(set(requested)&set(registered)),'owner helpers never replace any original206 observer source')
    allowed_replacements={REL+'/fe_routes.py':owned['basis-current-fe_routes.py'],
                          REL+'/constructor_domain.py':owned['basis-constructor/constructor_domain.py']}
    changed={};added={};identical={}
    for rel,raw in sorted(requested.items()):
        dest=candidate/rel
        if dest.exists():
            before=dest.read_bytes()
            if before==raw:identical[rel]=pin(raw)
            else:
                need(rel in allowed_replacements and before==allowed_replacements[rel],'only the two explicit complete owner helper successors may change')
                changed[rel]=dict(before=pin(before),after=pin(raw));put(out/'basis-replaced-helpers'/rel,before)
                dest.write_bytes(raw);dest.chmod(0o644)
        else:put(dest,raw);added[rel]=pin(raw)
    need(REL+'/fe_routes.py'in changed,'actual old FE reader was replaced by its reversible successor')
    cfg=json.loads(configraw)
    for rel,raw in requested.items():cfg['helper_inputs'][rel]=sha(raw)
    newconfig=enc(cfg);(candidate/REL/'run-config.json').write_bytes(newconfig)
    restored=json.loads(newconfig)
    for rel in requested:
        if rel in oldcfg['helper_inputs']:restored['helper_inputs'][rel]=oldcfg['helper_inputs'][rel]
        else:del restored['helper_inputs'][rel]
    need(restored==oldcfg,'all complete original configuration entries preserved by inverse')
    need((candidate/REL/'derivations.json').read_bytes()==derivraw,'all52 original derivation records remain byte exact')
    put(out/'basis-run-config.json',configraw)
    put(out/'configuration-inverse.json',enc(dict(original=pin(configraw),candidate=pin(newconfig),helper_inputs_before={rel:oldcfg['helper_inputs'].get(rel)for rel in requested},helper_inputs_after={rel:sha(raw)for rel,raw in requested.items()},whole_semantic_inverse_exact=True,original_raw_bytes_preserved=True,derivations_unchanged=pin(derivraw))))
    commonpath=HERE/'basis-reader-integration/original-readers/basis-common3700-profile.py'
    common=module(commonpath,commonpath.read_bytes(),'owner_domains_whole_physical_reader');inputs=common.Inputs()
    rtpath=candidate/REL/'runtime.py';rt=module(rtpath,inputs.bind(rtpath,RUNTIME),'owner_domains_unchanged_original_runtime')
    rt.configuration(inputs.bind);proofs={}
    for rel,expected in registered.items():
        current=inputs.bind(candidate/rel)
        if rel in deriv['files']:
            recovered,proof=rt.restore_observer(rel,current,inputs.bind)
            need(sha(recovered)==expected and proof['whole_file_inverse_exact'],'execute unchanged complete original source inverse')
        else:
            old=inputs.bind(rt.original_path(rel,inputs.bind),expected)
            need(old==current and sha(current)==expected,'every unchanged original source byte remains exact')
            proof=dict(original_sha256=expected,derived_sha256=expected,whole_file_inverse_exact=True,stages=0,unchanged_original_bytes=True)
        proofs[rel]=proof
    inputs.recheck()
    for rel,want in original.items():
        need(facts(basis/rel)==want,'entire prior failed candidate unchanged')
        if rel not in changed and rel!=REL+'/run-config.json':need(facts(candidate/rel)==want,'every other original candidate file unchanged')
    for rel,raw in requested.items():need((candidate/rel).read_bytes()==raw and facts(candidate/rel)['mode']==0o644,'all complete installed owner helpers rechecked')
    actual={p.relative_to(candidate).as_posix():facts(p)for p in sorted(candidate.rglob('*'))if p.is_file()}
    need(set(actual)==set(original)|set(requested),'complete output inventory with no omitted source')
    for rel,raw in owned.items():need((owner/rel).read_bytes()==raw,'complete owner source final reread')
    report=dict(schema='heptatorch.original35.ai395-owner-source-integration.v1',status='PASS_COMPLETE_OWNER_SOURCE_INTEGRATION_ONLY',basis_candidate=str(basis),candidate=str(candidate),owner_source_lock=pin(lockraw),original_configuration=pin(configraw),derived_configuration=pin(newconfig),unchanged_derivations=pin(derivraw),whole_original_source_inverses=proofs,all206_original_files_verified=True,actual_original_runtime_inverses_executed=52,unchanged_original_files=154,changed_helpers=changed,added_helpers=added,identical_helpers=identical,all_original_expected_and_case_sources_unchanged=True,all_other_candidate_files_unchanged=True,entire_prior_failed_candidate_unchanged=True,original_configuration_semantic_inverse_exact=True,original_configuration_raw_bytes_preserved=True,basis_files=original,derived_files=actual,source_sha256='8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2',native_sha256='b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057',native_build_receipts_modified=False,native_executed=False,Torch_executed=False,numerical_qualification_transferred=False,original35_qualified=False,same_image_F64_qualified=False,complete_PyTorch_rewrite=False)
    raw=enc(report);put(out/'report.json',raw)
    print(json.dumps(dict(status=report['status'],report=pin(raw),original_sources=206,original_inverses=52,unchanged_originals=154,changed_helpers=len(changed),added_helpers=len(added))),flush=True)

if __name__=='__main__':main()
