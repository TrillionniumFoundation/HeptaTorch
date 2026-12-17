"""Verify the unchanged private installation with exactly four recorded wheel names."""
import argparse,hashlib,json,stat,sys,types
from pathlib import Path

HERE=Path(__file__).resolve().parent
PREFIX=Path('/data/heptatorch-1b03-original35/private-v2')
WHEEL=PREFIX/'pytorch-reference-wheel.whl'
MANIFEST=Path('/data/heptatorch-1b03-original35/private-copy-manifest-v2.json')
MANIFEST_SHA='95cb5aed9fb317d633097da6bd03a4a25e2a4c0f53451879f8c08d0acf39a6d3'
ORIGINAL_SHA='04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1'
WHEEL_SHA='0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3'
WHEEL_BYTES=209530490
ALIASES=(WHEEL,)+tuple(Path('/data/heptatorch-26f138-signbit97-unknown2504-v'+str(version)+'/repository/build/pytorch-reference-wheel.whl') for version in (1,2,3))
EDITS=(
    ('need(stat.S_ISREG(current.st_mode) and current.st_nlink == 1, "ordinary singly-linked private file")',
     'need(stat.S_ISREG(current.st_mode) and (current.st_nlink == 1 or exact_current_wheel_alias(path, current)), "ordinary private file with only the four exact wheel aliases")'),
    ('all_regular_files=True, all_single_link=True, all_private_inodes_unique=True,',
     'all_regular_files=True, all_single_link=False, all_other_private_files_single_link=True,\n                exact_preserved_wheel_aliases=exact_current_wheel_alias_proof(), all_private_inodes_unique=True,'),
)
def need(condition,message):
    if not condition:raise AssertionError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def physical(st):
    return dict(device=st.st_dev,inode=st.st_ino,mode=stat.S_IMODE(st.st_mode),links=st.st_nlink,
                bytes=st.st_size,mtime_ns=st.st_mtime_ns,ctime_ns=st.st_ctime_ns)
def stable(path):
    before=path.lstat();need(stat.S_ISREG(before.st_mode),'ordinary complete source file')
    raw=path.read_bytes();need(physical(path.lstat())==physical(before) and len(raw)==before.st_size,'complete stable source bytes')
    return raw
def source(original_source):
    original_source=Path(original_source)
    need(original_source.is_absolute() and not original_source.is_symlink(),'the actual original absolute custodian source')
    raw=stable(original_source);retained=stable(HERE/'original_reference_environment.py')
    need(raw==retained and identity(raw)['sha256']==ORIGINAL_SHA,'all original 7644 custodian source bytes')
    text=raw.decode()
    for before,after in EDITS:
        need(text.count(before)==1 and after not in text,'exactly one explicit original clause');text=text.replace(before,after)
    derived=stable(HERE/'derived_reference_environment.py')
    need(text.encode()==derived,'the entire derived custodian has exactly two recorded edits')
    for before,after in reversed(EDITS):
        need(text.count(after)==1,'exact inverse clause population');text=text.replace(after,before)
    need(text.encode()==raw,'every original custodian source byte recovered')
    manifest=json.loads(stable(HERE/'source-inverse.json'))
    expected=dict(schema='heptatorch.private-v2.exact-four-wheel-aliases.source-inverse.v1',original=identity(raw),derived=identity(derived),
        edits=[dict(before=before,after=after,count=1) for before,after in EDITS],every_original_source_byte_recovered=True,
        all_other_original_predicates_preserved=True,historical_reports_modified=False)
    need(manifest==expected,'complete exact source inverse')
    return derived,dict(**expected,source_inverse=identity(stable(HERE/'source-inverse.json')))
def aliases():
    rows={}
    for path in ALIASES:
        for parent in path.parents:
            need(not parent.is_symlink() and parent.is_dir(),'no symbolic alias ancestor')
        before=path.lstat()
        need(stat.S_ISREG(before.st_mode) and not path.is_symlink(),'ordinary exact wheel alias')
        pin=physical(before)
        need((pin['device'],pin['inode'],pin['mode'],pin['links'],pin['bytes'])==(2067,37374456,384,4,WHEEL_BYTES),
             'the four fixed names share the recorded physical wheel with exactly four links')
        state=hashlib.sha256();count=0
        with path.open('rb') as stream:
            while block:=stream.read(1<<20):state.update(block);count+=len(block)
        need(count==WHEEL_BYTES and state.hexdigest()==WHEEL_SHA and physical(path.lstat())==pin,'every complete stable wheel alias byte')
        rows[str(path)]=dict(**pin,sha256=state.hexdigest())
    need(len(rows)==4 and len({tuple(row[k] for k in ('device','inode','mode','links','bytes','mtime_ns','ctime_ns','sha256')) for row in rows.values()})==1,
         'exactly the four known names explain the entire link population')
    return dict(schema='heptatorch.private-v2.exact-four-wheel-aliases.physical.v1',aliases=rows,alias_count=4,
        only_private_prefix_exception=str(WHEEL),all_alias_bytes_rehashed=True,all_other_private_files_require_single_link=True,
        no_installed_bytes_or_modes_changed=True,historical_single_link_proof_transferred=False)
def verify(prefix,wheel,copied_manifest,original_source):
    need(Path(prefix)==PREFIX and Path(wheel)==WHEEL and Path(copied_manifest)==MANIFEST,'only the exact existing private-v2 installation')
    need(identity(stable(MANIFEST))['sha256']==MANIFEST_SHA,'complete original copied file manifest')
    derived,inverse=source(original_source);before=aliases();exceptions=[]
    def exact(path,current):
        need(Path(path)==WHEEL and physical(current)=={k:v for k,v in before['aliases'][str(WHEEL)].items() if k!='sha256'},
             'the only allowed non-single private inode is the exact preserved wheel')
        exceptions.append(str(path));need(exceptions==[str(WHEEL)],'exactly one private wheel exception');return True
    def proof():
        need(exceptions==[str(WHEEL)],'the four-alias exception was used exactly once')
        after=aliases();need(after==before,'every physical wheel alias and byte unchanged through complete installation verification')
        return after
    module=types.ModuleType('exact_four_preserved_wheel_aliases_original_custodian');module.__file__=str(original_source)
    module.__dict__.update(exact_current_wheel_alias=exact,exact_current_wheel_alias_proof=proof)
    exec(compile(derived,str(original_source),'exec',dont_inherit=True,optimize=0),module.__dict__)
    result=module.verify(Path(prefix),Path(wheel),Path(copied_manifest))
    need(result['installation_files']==17482 and result['wheel_members']==12567 and result['all_single_link'] is False
         and result['all_other_private_files_single_link'] is True and exceptions==[str(WHEEL)],'complete private-v2 population and exact current link truth')
    result['exact_alias_source_recovery']=inverse
    return result
def historical_equal(historical,current):
    need(historical.get('all_single_link') is True and current.get('all_single_link') is False,'historical and current link facts stay distinct')
    need(current.get('all_other_private_files_single_link') is True and current.get('exact_preserved_wheel_aliases',{}).get('historical_single_link_proof_transferred') is False,
         'all current exceptions are explicit and no historical qualification transferred')
    extras={'all_other_private_files_single_link','exact_preserved_wheel_aliases','exact_alias_source_recovery'}
    need(set(current)==set(historical)|extras and not set(historical)&extras,'exact original and explicit new report field populations')
    need(all(current[k]==v for k,v in historical.items() if k!='all_single_link'),'every original member, installation, source, mode and manifest result preserved')
    return True
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('prefix','wheel','copied-manifest','original-source','output'):parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args();result=verify(args.prefix,args.wheel,args.copied_manifest,args.original_source)
    with args.output.open('x') as stream:stream.write(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
