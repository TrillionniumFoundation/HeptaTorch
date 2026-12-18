"""Whole source inverses and deployment declarations; no admission execution."""
import argparse,ast,difflib,hashlib,json,stat,types
from pathlib import Path
def need(ok,message):
    if not ok:raise AssertionError(message)
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(b):return dict(bytes=len(b),sha256=sha(b),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def record(p):
    a=p.lstat();b=p.read_bytes();z=p.lstat();ks=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and all(getattr(a,k)==getattr(z,k) for k in ks),'stable ordinary complete input')
    return dict(**pin(b),mode=stat.S_IMODE(z.st_mode),physical_identity={k:getattr(z,k) for k in ks})
def defs(b):
    text=b.decode();counts={};out={}
    for n in ast.parse(text).body:
        if isinstance(n,(ast.FunctionDef,ast.ClassDef)):
            counts[n.name]=counts.get(n.name,0)+1;out[(n.name,counts[n.name])]=ast.get_source_segment(text,n)
    return out
def inverse(a,b):
    x,y=a.splitlines(keepends=True),b.splitlines(keepends=True);offsets=[0]
    for s in x:offsets.append(offsets[-1]+len(s))
    z=a;delta=0;rows=[]
    for tag,i,j,k,l in difflib.SequenceMatcher(None,x,y,autojunk=False).get_opcodes():
        if tag=='equal':continue
        left,right=b''.join(x[i:j]),b''.join(y[k:l]);at=offsets[i]+delta
        need(z[at:at+len(left)]==left,'exact forward range');z=z[:at]+right+z[at+len(left):]
        rows.append(dict(offset=at,before=left.decode(),after=right.decode()));delta+=len(right)-len(left)
    need(z==b,'whole forward')
    for r in reversed(rows):
        at,left,right=r['offset'],r['before'].encode(),r['after'].encode()
        need(z[at:at+len(right)]==right,'exact inverse range');z=z[:at]+left+z[at+len(right):]
    need(z==a,'whole inverse')
    old,new=defs(a),defs(b);common=[k for k in old if k in new]
    changed=[k for k in common if old[k]!=new[k]];unchanged=[k for k in common if old[k]==new[k]]
    cn=sorted({k[0] for k in changed})
    return dict(before=pin(a),after=pin(b),edits=rows,whole_forward_exact=True,whole_inverse_exact=True,
        changed_definition_occurrences=changed,unchanged_definition_occurrences=unchanged,
        added_definition_occurrences=[k for k in new if k not in old],removed_definition_occurrences=[k for k in old if k not in new],
        changed_names=cn,unchanged_names=sorted({k[0] for k in unchanged}-set(cn)))
def main(root,out):
    root=root.resolve(strict=True);need(not out.exists(),'fresh source proof')
    repo=root/'repository';relative=Path('tools/current_runtime/f64_factory3485_noalias_materializer_v1');p=repo/relative
    raw=(p/'profile_origin.py').read_bytes();m=types.ModuleType('source_inverse_only');m.__file__=str(p/'profile_origin.py')
    exec(compile(raw,m.__file__,'exec',dont_inherit=True,optimize=0),m.__dict__)
    names=['profile_origin.py','prepare_execution.py','derive.py','generator_bridge.py']
    test='tests/f64_factory3485_isolated_profile_origin_v1/controls.py';oldtest='tests/f64_factory3485_profile_origin_v1/controls.py'
    paths=list(dict.fromkeys([Path(__file__).resolve(),*m.source_paths(),*[p/n for n in names],p/'profile_interface.py',
        root/'basis/profile.py',root/'historical/ae240-source-files.json',root/'historical/isolated-profile-derivation.json',
        root/'historical/ae240-controls-report.json',root/'controls-v1/report.json',root/'actual-generator-functions-v1/report.json',repo/test,repo/oldtest]))
    before={str(q):record(q) for q in paths}
    proofs={n:inverse((p/'basis/isolated-profile-ae240'/n).read_bytes(),(p/n).read_bytes()) for n in names}
    for n,want in [('prepare_execution.py',['prepare']),('derive.py',['derive_generator_bridge']),('generator_bridge.py',['reader_contract'])]:
        need(proofs[n]['changed_names']==want,'only declared production body changed: '+n)
    need(sha((p/'profile_interface.py').read_bytes())=='6a82e533cf17a91e3c3e29a969f3f4cf94a08fda127c930ab2dddb014fde4476','entire generic interface unchanged')
    old=(p/'basis/isolated-profile-ae240/profile.py').read_bytes();current=(root/'basis/profile.py').read_bytes()
    published=json.loads((root/'historical/isolated-profile-derivation.json').read_bytes());z=current
    need(len(published['edits'])==5,'five published profile edits')
    for r in reversed(published['edits']):
        at,a,b=r['offset'],r['before'].encode(),r['after'].encode();need(z[at:at+len(b)]==b,'published inverse exact');z=z[:at]+a+z[at+len(b):]
    need(z==old,'whole published profile inverse')
    for r in published['edits']:
        at,a,b=r['offset'],r['before'].encode(),r['after'].encode();need(z[at:at+len(a)]==a,'published forward exact');z=z[:at]+b+z[at+len(a):]
    need(z==current,'whole published profile forward')
    pp=inverse(old,current);need(pp['changed_names']==['whole_pair_reader'] and len(pp['unchanged_names'])==22,'all22 other profile definitions')
    need(published['source_owned_reader_files']==m.PAIR_PINS,'all6 complete actual-profile literal source pins')
    for n,expected in m.PAIR_PINS.items():
        actual=record(repo/m.PAIR_RELATIVE/n);need(all(actual[k]==v for k,v in expected.items()),'complete reader input '+n)
    controls=json.loads((root/'controls-v1/report.json').read_bytes())
    oldnames=[r['name'] for r in json.loads((root/'historical/ae240-controls-report.json').read_bytes())['cases']]
    need((controls['positive_controls'],controls['negative_controls'])==(3,40) and controls['retained_original_control_names']==oldnames
         and len(controls['added_complete_reader_source_controls'])==15,'all original3/25 plus15 complete-reader controls')
    ci=inverse((repo/oldtest).read_bytes(),(repo/test).read_bytes())
    previous=json.loads((root/'historical/ae240-source-files.json').read_bytes())
    need(type(previous)is list and len(previous)==500,'entire500-file declaration')
    rows={r['path']:r for r in previous};need(len(rows)==500,'unique previous paths');new=dict(rows)
    changed=[str(relative/n) for n in names]+[m.PROFILE_RELATIVE]
    added=[str(relative/'basis/isolated-profile-ae240'/n) for n in m.PREVIOUS]+[str(Path(m.PAIR_RELATIVE)/n) for n in m.PAIR_PINS]+[test]
    need(len(changed)==5 and len(added)==12 and all(k in rows for k in changed) and all(k not in rows for k in added),'exact5 changed12 added')
    for k in changed+added:new[k]=dict(path=k,**pin((repo/k).read_bytes()),mode=stat.S_IMODE((repo/k).stat().st_mode))
    need(len(new)==512 and all(new[k]==v for k,v in rows.items() if k not in changed),'all495 other declarations unchanged')
    files=enc([new[k] for k in sorted(new)]);after={str(q):record(q) for q in paths};need(after==before,'all proof inputs physically unchanged')
    report=dict(schema='heptatorch.E48.materializer.isolated-profile-whole-layer.v1',status='PASS_COMPLETE_ISOLATED_PROFILE_MATERIALIZER_SOURCE_LAYER_ONLY',
        production_inverses=proofs,profile_whole_inverse=pp,profile_published_five_edits=published,controls_whole_inverse=ci,
        profile_commit='a09bba87b7356dea6bbbda0c9048ad70c465fe36',reader_commit='f7472b0173545bbf411371a722de9e89475b5e7c',
        source_files=pin(files),unchanged_declarations=495,changed_declarations=[dict(before=rows[k],after=new[k]) for k in changed],
        added_declarations=[new[k] for k in added],all500_original_roles_retained=True,all512_declared_roles=512,
        complete512_physical_deployment_executed=False,input_count=len(before),inputs_before=before,inputs_after=after,
        original_population=dict(files=206,inputs=221,source_gates=33,groups=35,cases=16365,f64_cases=1124,f64_sessions=1175),
        old_profile_receipts_modified=False,admit_pair_executed=False,binding_reader_executed=False,compiler_executed=False,native_executed=False,Torch_executed=False,
        original206_materialized=False,original221_inputs_materialized=False,original33_source_gates_passed=False,full_original35_qualified=False)
    out.mkdir(parents=True);(out/'source-files.json').write_bytes(files);(out/'report.json').write_bytes(enc(report))
    readback=(out/'report.json').read_bytes()
    need(readback==enc(report) and enc(json.loads(readback))==enc(report),'complete output byte and canonical JSON readback')
    print(json.dumps(dict(status=report['status'],source_files=pin(files),changed=5,added=12,declared=512,input_count=len(before)),sort_keys=True),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.root,a.output)
