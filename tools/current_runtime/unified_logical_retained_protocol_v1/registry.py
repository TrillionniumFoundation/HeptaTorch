"""Read the complete fixed extension source corpus before allocating60025."""
import hashlib,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
EXCLUDED={'evidence','reports','native','objects','actual','originals'}
def need(v,m):
    if not v:raise ValueError(m)
def check(repository,capture):
    manifest=json.loads(capture(HERE/'opcode-registry.json'))
    need(manifest['fixed_ref']=='d24e6f0e4792494e64b7ab212efd819f5ce7a6f9','fixed extension tree')
    rows=manifest['files'];expected={x['path'] for x in rows}
    need(len(rows)==len(expected)==1122,'complete producer file population')
    directories=sorted({Path(x).parts[2] for x in expected})
    need(len(directories)==117,'all fixed extension directories')
    repository=Path(repository).resolve(strict=True);actual=set()
    for name in directories:
        root=repository/'tools/current_runtime'/name
        for p in root.rglob('*'):
            if p.is_file() and p.suffix in {'.hepta','.py'} and not EXCLUDED.intersection(p.relative_to(root).parts):
                actual.add(p.relative_to(repository).as_posix())
    need(actual==expected,'entire fixed directory census, no missing or added producer')
    all_rows=[];matches=[];new_literal=[];total=0
    function=re.compile(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n',re.M)
    for pin in rows:
        path=repository/pin['path'];need(path.is_relative_to(repository),'bounded complete input')
        raw=capture(path,dict(bytes=pin['bytes'],sha256=pin['sha256']));total+=len(raw)
        git=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
        need(git==pin['git_blob'],'whole original Git object: '+pin['path'])
        if path.suffix=='.hepta':
            for m in function.finditer(raw):
                values=sorted(set(map(int,re.findall(rb'"value"\s*:\s*(600[0-9][0-9])\b',m[0]))))
                if values:matches.append(dict(path=pin['path'],name=m[1].decode(),bytes=len(m[0]),
                    sha256=hashlib.sha256(m[0]).hexdigest(),values=values,
                    router_name=('command' in m[1].decode() or 'dispatch' in m[1].decode())))
                if re.search(rb'"value"\s*:\s*60025\b',m[0]):new_literal.append(pin['path'])
        all_rows.append(dict(path=pin['path'],bytes=len(raw),sha256=pin['sha256'],git_blob=git))
    need(total==7079541 and matches==manifest['hia_opcode_function_occurrences'],'entire source scan regenerated')
    need(not new_literal,'new retained slot unallocated in all frozen HIA producers')
    return dict(status='PASS_COMPLETE_FIXED_EXTENSION_CORPUS_OPCODE_RESCAN',fixed_ref=manifest['fixed_ref'],
        complete_files=len(rows),complete_source_bytes=total,directories=directories,
        complete_inputs=all_rows,hia_opcode_function_occurrences=matches,new_slot=60025,new_slot_HIA_occurrences=[],
        scope=manifest['scope'],final_complete_command_partition_checked_separately=True)
