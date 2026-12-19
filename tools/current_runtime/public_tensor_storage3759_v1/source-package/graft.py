#!/usr/bin/env python3
"""Separately selected serialization of a live public Tensor's own Storage."""
import hashlib,json,re,stat
from pathlib import Path
PARENT={'bytes':12067234,'sha256':'be923898cedf863bde4cc38f274598d09a1befc28dcf74cc7589061ca192ac19'}
COUNT=3759
MAGIC=b'HTSTOR01'
MAGIC_U64=int.from_bytes(MAGIC,'little')
REPLACED=('entry','frame_valid')
ADDED=('publicstorage_copy_v1','publicstorage_entry_v1','publicstorage_frame_v1','publicstorage_lookup_v1',
       'publicstorage_previous_entry','publicstorage_previous_frame_valid','publicstorage_scalar_dispatch_v1',
       'publicstorage_typed_body_v1','publicstorage_typed_dispatch_v1','publicstorage_ua_entry_v1','publicstorage_view_v1')
IDENTITY=('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def encode(obj):return (json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(path):
    path=Path(path);a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),'ordinary complete source file')
    raw=path.read_bytes();b=path.lstat()
    need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k)for k in IDENTITY),'stable whole source identity')
    return raw
def package(root):
    root=Path(root).resolve(strict=True);raw=read(root/'source-lock.json');lock=json.loads(raw)
    need(lock['schema']=='heptatorch.public-tensor-storage.source-lock.v1','source lock schema')
    expected={**lock['files'],'source-lock.json':pin(raw)};paths=list(root.rglob('*'))
    need(len(expected)==lock['complete_file_count'] and all(not p.is_symlink()for p in paths) and
         {p.relative_to(root).as_posix()for p in paths if p.is_file()}==set(expected),'entire closed source package')
    out={}
    for name,wanted in expected.items():
        rel=Path(name);need(not rel.is_absolute()and'..'not in rel.parts and rel.as_posix()==name,'canonical source path')
        b=read(root/rel);need(pin(b)==wanted and stat.S_IMODE((root/rel).stat().st_mode)==0o644,'complete source bytes/mode0644')
        out[name]=b
    return out
def functions(raw):
    rows=list(re.finditer(rb'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n',raw,re.M))
    result={m[1].decode():m[0]for m in rows};need(len(rows)==len(result),'unique complete function definitions');return result
def inverse(before,after,row):
    need(pin(before)==row['original'] and pin(after)==row['derived'],'whole function input/output identities')
    f=before
    for e in row['edits']:
        a,b=e['before'].encode(),e['after'].encode();need(f.count(a)==1,'unique complete forward edit');f=f.replace(a,b,1)
    need(f==after,'entire function forward reproduction')
    r=after
    for e in reversed(row['edits']):
        a,b=e['before'].encode(),e['after'].encode();need(r.count(b)==1,'unique complete inverse edit');r=r.replace(b,a,1)
    need(r==before,'entire function inverse')
    return {'name':row['name'],'original':row['original'],'derived':row['derived'],'edits':len(row['edits']),
            'complete_forward':True,'complete_inverse':True}
def targets(inputs):
    old={n:b.encode()for n,b in json.loads(inputs['original-functions.json']).items()}
    changed={n:b.encode()for n,b in json.loads(inputs['changed-functions.json']).items()}
    added={n:b.encode()for n,b in json.loads(inputs['added-functions.json']).items()}
    contract=json.loads(inputs['entry-contract.json'])
    need(tuple(sorted(changed))==REPLACED and tuple(sorted(added))==ADDED and len(old)==10,'complete target populations')
    need(contract['parent']==PARENT and contract['functions']==COUNT and contract['new_request_magic']==MAGIC.decode() and
         contract['new_header_version']==1 and contract['new_opcode']==96 and contract['new_query']==3 and
         contract['new_request_bytes']==96 and contract['new_command_count']==1 and
         contract['requested_arguments']==['live_public_tensor_handle'] and
         contract['old_protocols']==['HTORCH03','HTOPT064','HTINSP01'] and
         contract['allocator_alignment_padding_exported'] is False and contract['physical_address_arguments'] is False,
         'explicit versioned public-handle Storage contract')
    private=json.loads(inputs['whole-function-inverses.json']);selectors=json.loads(inputs['selector-inverses.json'])
    need(len(private)==10 and {r['name']for r in private}==set(ADDED)-{'publicstorage_copy_v1'} and
         len(selectors)==2 and {r['name']for r in selectors}==set(REPLACED),'all ten private and two selector inverses')
    records=[inverse(old[r['source']],added[r['name']],r)for r in private]
    records += [inverse(old[r['name']],changed[r['name']],r)for r in selectors]
    need(added['publicstorage_copy_v1']==inputs['storage-copy.hepta'] and
         pin(inputs['storage-copy.hepta'])==contract['new_copy'],'complete bounded Storage copier')
    for name in REPLACED:need(pin(changed[name])==contract['replacement_pins'][name],'complete selector pin')
    for name,alias in [('entry','publicstorage_previous_entry'),('frame_valid','publicstorage_previous_frame_valid')]:
        need(added[alias].replace(('fn '+alias+'(').encode(),('fn '+name+'(').encode(),1)==old[name],
             'complete old entry/frame body preserved by declaration rename')
    return old,changed,added,contract,records
def project(candidate,parent,inputs):
    old,changed,added,contract,records=targets(inputs)
    need(pin(parent)==PARENT,'complete actual3748 parent identity')
    previous=functions(parent);current=functions(candidate)
    need(len(previous)==3748 and len(current)==COUNT and set(current)==set(previous)|set(ADDED) and
         not set(previous)&set(ADDED),'entire parent namespace plus eleven private functions')
    need({n for n in previous if previous[n]!=current[n]}==set(REPLACED),'only public entry and frame selectors change')
    for n,b in old.items():need(previous[n]==b,'entire original body '+n)
    for n,b in {**changed,**added}.items():need(current[n]==b,'entire frozen successor body '+n)
    for n,p in contract['unchanged_context'].items():
        need(pin(previous[n])==p and current[n]==previous[n],'complete allocation/lifetime/bounds context '+n)
    tail=b''.join(added[n]for n in ADDED);need(candidate.endswith(tail),'exact entire private suffix')
    reverse=candidate[:-len(tail)]
    for n in reversed(REPLACED):
        need(reverse.count(changed[n])==1,'unique entire inverse selector');reverse=reverse.replace(changed[n],old[n],1)
    need(reverse==parent,'entire parent source inverse')
    forward=parent
    for n in REPLACED:
        need(forward.count(old[n])==1,'unique complete original selector');forward=forward.replace(old[n],changed[n],1)
    need(forward+tail==candidate,'whole source forward reproduction')
    need(MAGIC not in parent and str(MAGIC_U64).encode()not in parent,'new version namespace absent throughout parent')
    return {'parent':PARENT,'source':pin(candidate),'functions':COUNT,'unchanged_parent_functions':3746,
            'changed_functions':list(REPLACED),'added_functions':list(ADDED),'whole_function_inverses':records,
            'whole_parent_inverse':True,'whole_forward_reproduction':True,'new_magic':MAGIC.decode(),
            'old_HTORCH03_HTOPT064_HTINSP01_preserved':True,'numerical_qualification':False,'Owner_capture_executed':False}
def apply(parent,inputs):
    old,changed,added,_,_=targets(inputs);candidate=parent
    for n in REPLACED:
        need(candidate.count(old[n])==1,'unique whole original selector');candidate=candidate.replace(old[n],changed[n],1)
    candidate+=b''.join(added[n]for n in ADDED)
    return candidate,project(candidate,parent,inputs)
