"""Read all original816 input bytes and outer inverses; run no native/Torch."""
import ast
import gzip
import hashlib
import json
from pathlib import Path
import stat

ROOT = Path('/tmp/heptatorch-interleaved2885-original816-v1')
OUT = Path(__file__).resolve().parent
SOURCE = '68dbaa4ec0e2c7aefdf76dd6997feff61c288c7fafd2a1533da401a2f45ed071'
NATIVE = '42c89d47d9e7f75226b8bd3825b7ddb23454cba4c10ff3d08a790c5969977e02'
CHANGED = {'binding.py','population-manifest.json','run-all.py','run-population-once.py'}
EDITS = {
    'run-all.py': [
        ('PASS_ACTUAL2848_ALL816_UNCHANGED_NATIVE_REGRESSIONS','PASS_ACTUAL2885_ALL816_UNCHANGED_NATIVE_REGRESSIONS'),
        ('complete_original_and2848_artifact_binding_before_after','complete_original_and2885_artifact_binding_before_after')],
    'run-population-once.py': [
        ('against the actual 2848 image.','against the actual 2885 image.'),
        ('entire_actual2848_binding','entire_actual2885_binding'),
        ("functions=2848,units=54,prefix='hiazerooverlap2848'","functions=2885,units=55,prefix='hialeafinter2885'"),
        ("module.PROFILES['actual2848']","module.PROFILES['actual2885']"),
        ("'--profile','actual2848'","'--profile','actual2885'"),
        ('PASS_ACTUAL2848_UNCHANGED_ORIGINAL_POPULATION','PASS_ACTUAL2885_UNCHANGED_ORIGINAL_POPULATION'),
        ('complete2848_binding_before_after','complete2885_binding_before_after')],
}

def need(ok, why):
    if not ok:
        raise ValueError(why)

def pin(path):
    st = path.lstat()
    need(stat.S_ISREG(st.st_mode) and not path.is_symlink(), 'regular source')
    with path.open('rb') as stream:
        digest = hashlib.file_digest(stream,'sha256').hexdigest()
    after = path.lstat()
    fields = ('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns')
    need(all(getattr(st,k)==getattr(after,k) for k in fields), 'whole physical file stable while read')
    return dict(bytes=st.st_size,sha256=digest,mode=stat.S_IMODE(st.st_mode),
                physical={k:getattr(st,k) for k in fields})

def exact_file(a,b):
    with a.open('rb') as sa,b.open('rb') as sb:
        while True:
            x,y=sa.read(262144),sb.read(262144)
            need(x==y,'all original unchanged chunks, including complete EOF')
            if not x:
                return

def main():
    basis,current=ROOT/'basis2848',ROOT/'current2885'
    manifest=ROOT/'original-archive-manifest.jsonl.gz'
    m=pin(manifest)
    need((m['bytes'],m['sha256'])==(5190,'de8b87e09e4b79f9509cfe8bb47ca56ac2a71301a003520c8defa68d83733ae1'),
         'whole immutable manifest')
    rows={}
    with gzip.open(manifest,'rb') as stream:
        for raw in stream:
            row=json.loads(raw);name=row.pop('path')
            need(name not in rows and not Path(name).is_absolute() and '..' not in Path(name).parts,'unique original path')
            rows[name]=row
    need(len(rows)==189 and sum(r['type']=='file' for r in rows.values())==158
         and sum(r.get('bytes',0) for r in rows.values())==61620374,'full original 158-file denominator')
    need({'.',*[p.relative_to(basis).as_posix() for p in basis.rglob('*')]}==set(rows)
         and {'.',*[p.relative_to(current).as_posix() for p in current.rglob('*')]}==set(rows),
         'both complete original directory populations')
    original_ids,current_ids={},{}
    for name,row in rows.items():
        a,b=basis/name,current/name
        need(not a.is_symlink() and not b.is_symlink() and stat.S_IMODE(a.stat().st_mode)==stat.S_IMODE(b.stat().st_mode)==row['mode'],
             'every original mode and no symlinks')
        if row['type']=='directory':
            need(a.is_dir() and b.is_dir(),'all original directories')
            continue
        x,y=pin(a),pin(b)
        need({k:x[k] for k in ('bytes','sha256','mode')}=={k:row[k] for k in ('bytes','sha256','mode')},
             'every immutable original file')
        need((x['physical']['st_dev'],x['physical']['st_ino'])!=(y['physical']['st_dev'],y['physical']['st_ino']),
             'every source file independently copied')
        if name not in CHANGED:
            need({k:y[k] for k in ('bytes','sha256','mode')}=={k:row[k] for k in ('bytes','sha256','mode')},
                 'every complete unchanged fixture/helper/reference')
            exact_file(a,b)
        original_ids[name],current_ids[name]=x,y
    inverses={}
    for name,edits in EDITS.items():
        old,new=(basis/name).read_bytes(),(current/name).read_bytes()
        forward=old
        for a,b in edits:
            a,b=a.encode(),b.encode();need(forward.count(a)==1 and b not in forward,'exact outer selector')
            forward=forward.replace(a,b)
        need(forward==new,'complete actual outer wrapper independent forward derivation')
        reverse=new
        for a,b in reversed(edits):
            a,b=a.encode(),b.encode();need(reverse.count(b)==1,'exact outer inverse selector');reverse=reverse.replace(b,a)
        need(reverse==old,'entire original outer wrapper recovered')
        ast.parse(new)
        inverses[name]=dict(whole_forward_exact=True,whole_inverse_exact=True,changes=[dict(old=a,new=b) for a,b in edits])
    raw=(basis/'population-manifest.json').read_bytes()
    old,new=json.loads(raw),json.loads((current/'population-manifest.json').read_bytes())
    restored=dict(new)
    for k in ['binding','source_sha256','native_sha256','schema']:
        restored[k]=old[k]
    need((json.dumps(restored,indent=2,sort_keys=True)+'\n').encode()==raw,'entire old raw manifest inverse')
    need(new['source_sha256']==SOURCE and new['native_sha256']==NATIVE
         and new['binding']==dict(bytes=7772,sha256='0a6582a2f5337065595dd3a8a1e0d5c3c42d84dff688c052ee5e3537ec40a76e'),
         'complete actual profile and binder pins')
    need(new['populations']==old['populations'] and new['cases']==816 and len(new['populations'])==8
         and sum(r['cases'] for r in new['populations'])==816,'all original eight populations with full references')
    need({k:current_ids['binding.py'][k] for k in ('bytes','sha256')}==new['binding'],'entire fixed new full binder')
    supervisors={}
    for name,expected in [('prepare-inputs.py','481bb97da7ff8ec66311ea9b9ab4570c7a93fe73'),
                          ('run-supervised.py','0906056d7abaae7cee54013efff5965d1c11ba08')]:
        path=ROOT/name;raw=path.read_bytes();ast.parse(raw)
        need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==expected,'exact supervisor Git identity')
        supervisors[name]=pin(path)
    need(original_ids=={n:pin(basis/n) for n in original_ids}
         and current_ids=={n:pin(current/n) for n in current_ids} and m==pin(manifest),
         'every complete original and candidate source unchanged after review')
    report=dict(schema='heptatorch.interleaved2885.original816.independent-source-review.v1',
        status='PASS_COMPLETE158_SOURCE_POPULATION_AND_FOUR_OUTER_INVERSES_ONLY',
        original_archive_manifest=m,original_files=158,unchanged_files=154,changed_files=sorted(CHANGED),
        original_file_census=original_ids,candidate_file_census=current_ids,outer_inverses=inverses,
        population_manifest_full_inverse=True,complete_populations=new['populations'],cases=816,populations=8,
        reviewed_supervisors=supervisors,complete_old_binding_preserved=original_ids['binding.py'],
        whole_new_binding=current_ids['binding.py'],source_sha256=SOURCE,native_sha256=NATIVE,
        supervisor_review=dict(complete_source_and_build_binding_before_after=True,
            complete_pidfd_terminal_EOF_cleanup_checks=True,exact_ordered_eight_population_join=True,
            original_full_owner_readback_and_numeric_predicates_retained=True),
        actual_native_or_Torch_executed_by_review=False,actual_running816_result_observed_by_review=False,
        original2849_wrapper_reconstruction_claimed=False,old_unknown2876_job_restarted=False,
        original816_native_qualification_transferred=False,full_pytorch_rewrite_complete=False,blockers_found=[])
    with (OUT/'report.json').open('x') as stream:
        json.dump(report,stream,sort_keys=True,indent=2,allow_nan=False);stream.write('\n')
    print(json.dumps({k:report[k] for k in ['status','original_files','unchanged_files','cases','populations','blockers_found']}))

if __name__=='__main__':
    main()
