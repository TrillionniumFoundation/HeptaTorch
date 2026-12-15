#!/usr/bin/env python3
"""Reproduce the exact corrected2044 fixed4 and separate12 source package.

Reads frozen ancestors and source bodies, checks complete forward/inverse edits,
and parses Python source without importing or running any gate or candidate.
"""
from pathlib import Path,PurePosixPath
import argparse,ast,hashlib,json,os,re,stat,sys
HERE=Path(__file__).resolve().parent
CONTRACT=(12105,'7dadc37bc129b29be4c90cff3de4e007108b11763c1a0a7a001e9869a9b7841e')

def need(ok,message):
    if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def git(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def pin(raw):return dict(bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw))
def signature(row):
    return [row.st_dev,row.st_ino,row.st_size,row.st_mode,row.st_mtime_ns,row.st_ctime_ns,row.st_nlink]
def safe(root,name):
    part=PurePosixPath(name)
    need(not part.is_absolute()and '..'not in part.parts and str(part)==name,'canonical relative source name')
    path=root.joinpath(*part.parts)
    need(path.parent.resolve(strict=True).is_relative_to(root),'canonical original input parent')
    return path
def read(path,expected,ledger):
    need(not path.is_symlink(),'ordinary final source path')
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,'single-link source')
    with path.open('rb')as stream:
        opened=os.fstat(stream.fileno());raw=stream.read();closed=os.fstat(stream.fileno())
    need(signature(before)==signature(opened)==signature(closed)==signature(path.lstat()),
         'same complete input fd/path identities through EOF')
    need(pin(raw)==expected,'entire expected source bytes/SHA/Git')
    row=dict(pin=expected,physical_metadata=signature(before))
    if str(path)in ledger:need(ledger[str(path)]==row,'original source remains unchanged')
    ledger[str(path)]=row
    return raw
def replace_all(before,edits):
    current=before
    for edit in edits:
        need(current.count(edit['before'])==1,'unique complete forward edit')
        current=current.replace(edit['before'],edit['after'])
    inverse=current
    for edit in reversed(edits):
        need(inverse.count(edit['after'])==1,'unique complete inverse edit')
        inverse=inverse.replace(edit['after'],edit['before'])
    need(inverse==before,'whole-body inverse')
    return current
def function(raw,name,whole=False):
    text=raw.decode('utf-8');tree=ast.parse(text);nodes=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name==name]
    need(len(nodes)==1,'unique original top-level function/class')
    node=nodes[0];lines=text.splitlines(keepends=True)
    if not whole:return ''.join(lines[node.lineno-1:node.end_lineno])
    start=sum(map(len,lines[:node.lineno-1]));following=re.search(r'^(?:def|class) \w+',text[start+1:],re.M)
    return text[start:start+1+following.start()]if following else text[start:]
def write(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    flags=os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW
    fd=os.open(path,flags,0o644)
    with os.fdopen(fd,'wb')as stream:
        os.fchmod(stream.fileno(),0o644);stream.write(raw);stream.flush();os.fsync(stream.fileno())
    need(path.read_bytes()==raw and stat.S_IMODE(path.stat().st_mode)==0o644 and path.stat().st_nlink==1,
         'exact newly written ordinary source body')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated source derivation, never native execution')
    ledger={};contract_path=HERE/'source-contract.json'
    contract_raw=contract_path.read_bytes()
    need(len(contract_raw)==CONTRACT[0]and sha(contract_raw)==CONTRACT[1],'frozen complete source contract')
    read(contract_path,pin(contract_raw),ledger);contract=json.loads(contract_raw)
    own=Path(__file__).resolve();read(own,pin(own.read_bytes()),ledger)
    bodies={name:read(safe(HERE,name),expected,ledger)for name,expected in contract['runtime_files'].items()}
    origins={name:read(safe(HERE,name),expected,ledger)for name,expected in contract['origin_files'].items()}
    finite=contract['fixed4'];old=origins[finite['origin']].decode('utf-8')
    template=replace_all(old,finite['edits'])
    need(pin(template.encode())==finite['template_pin'],'whole original-to-template derivation')
    corrected=replace_all(template,finite['binding_edits'])
    need(corrected.encode()==bodies['fixed4/qualify.py'],'whole actual cold-bound finite gate')
    def check_class(text):
        return text[text.index('class Check:'):text.index('\ndef main():')]
    semantic=[e for e in finite['edits']if e['label']=='actual official first/recreated gradient Version']
    need(len(semantic)==1 and replace_all(check_class(old),semantic)==check_class(corrected),
         'all original finite predicates preserved except one actual Version literal')
    boundary=contract['boundary12']
    bound=replace_all(origins[boundary['template']].decode('utf-8'),boundary['edits'])
    need(bound.encode()==bodies['boundary12/qualify.py'],'whole twelve-gate actual binding')
    projection=contract['projection'];chunks=[]
    for item in projection['functions']:
        chunk=function(origins[projection['origin']],item['name'])
        need(pin(chunk.encode())=={k:item[k]for k in('bytes','sha256','git_blob_sha1')},
             'entire unchanged original projection function')
        chunks.append(chunk)
    assembled=projection['prefix']+projection['separator'].join(chunks)+projection['suffix']
    need(assembled.encode()==bodies['boundary12/projection.py'],'entire unchanged six-function projection assembly')
    transport=contract['replay_transport'];chunks=[]
    for item in transport['functions']:
        chunk=function(origins[transport['origin']],item['name'],whole=True)
        need(pin(chunk.encode())=={k:item[k]for k in('bytes','sha256','git_blob_sha1')},
             'entire original framing/event replay/bounded-path function')
        chunks.append(chunk)
    need((transport['prefix']+''.join(chunks)).encode()==bodies['boundary12/replay_transport.py'],
         'whole original record replay helper assembly')
    lineage=json.loads(bodies['fixed4/support-lineage.json'])
    need(len(lineage['files'])==6,'all six unchanged transport/Owner support modules')
    for item in lineage['files']:
        raw=bodies['fixed4/'+item['path']]
        need(len(raw)==item['bytes']and sha(raw)==item['sha256'],'full original support source')
    plan=json.loads(bodies['boundary12/fixed-layout-boundary-plan.json'])
    rows=[json.loads(line)for line in bodies['boundary12/actual-reference12.jsonl'].splitlines()]
    need(len(rows)==plan['declared_cases']==len(plan['cases'])==12 and len(plan['snapshot_fields'])==17,
         'all twelve original recipes and exact17 fields')
    need(all(row['recipe']==recipe and row['status']=='captured'and row['case_id']==index
             and row['checkpoints']==14 and row['snapshots']==47 and row['fields']==799
             for index,(row,recipe)in enumerate(zip(rows,plan['cases']))),
         'complete captured official reference rows, not inferred expected snapshots')
    parsed=[]
    for name,raw in bodies.items():
        if name.endswith('.py'):ast.parse(raw,filename=name);parsed.append(name)
    output=args.output.resolve()
    need(not output.exists()and not output.is_symlink()
         and output.parent.resolve(strict=True)==output.parent
         and not output.is_relative_to(HERE)and not HERE.is_relative_to(output),
         'independent new complete derived source directory')
    output.mkdir(exist_ok=False)
    for name,raw in bodies.items():write(output/name,raw)
    final={str(p.relative_to(output))for p in output.rglob('*')if p.is_file()}
    need(final==set(bodies),'all and only fifteen complete executable source/data files')
    for name,raw in bodies.items():need((output/name).read_bytes()==raw,'whole final source readback')
    for name,row in list(ledger.items()):read(Path(name),row['pin'],ledger)
    report=dict(schema='heptatorch.typed-autograd217.corrected2044-gates.source-derivation.v1',
        status='PASS_SOURCE_DERIVATION_ONLY',files=contract['runtime_files'],parsed_python=parsed,
        full_finite_8_edits_inverse=True,complete_Check_class_one_Version_edit=True,
        complete_boundary_binding_inverse=True,original_projection_functions=6,original_replay_helpers=3,
        actual_candidate=contract['candidate'],actual_cold=contract['actual_cold'],actual_ELF=contract['actual_ELF'],
        expected_denominators=contract['expected_denominators'],input_ledger=ledger,
        native_executed=False,Torch_executed=False,H_executed=False,
        no_prior_native_or_source_execution_credit_transferred=True)
    print(json.dumps(report,sort_keys=True,allow_nan=False),flush=True)
    return 0

if __name__=='__main__':
    raise SystemExit(main())
