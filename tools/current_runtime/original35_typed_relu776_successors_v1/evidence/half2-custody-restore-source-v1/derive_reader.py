#!/usr/bin/env python3
"""Keep the original Half2 reader intact except explicit historical/current source paths."""
import ast,hashlib,json,pathlib
R=pathlib.Path(__file__).resolve().parent
P=R/'package'
OLD=pathlib.Path('/run/heptatorch-optimizer-typedrelu776-successor-v3/package-v1/basis/basis-reference4/basis-half2/reader.py')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(v,m):
    if not v:raise ValueError(m)
def main():
    old=OLD.read_bytes();need(pin(old)==dict(bytes=7998,sha256='7cc88bde51670e704c364fd08910471fc1dc4de96fb39380d97310b53dd2d0cb'),'entire frozen actual Half2 reader')
    current=old;edits=[]
    def edit(before,after,label):
        nonlocal current
        a,b=before.encode(),after.encode();need(current.count(a)==1,'one full reader anchor '+label)
        current=current.replace(a,b,1);edits.append(dict(before=before,after=after,count=1,label=label))
    edit('HERE = Path(__file__).resolve().parent\nROOT = HERE.parents[1]',
         'HERE = Path("/var/tmp/HeptaTorch-typedrelu776-half2-custody-restored-H-v1/actual-v1/candidate/tests/original35_half_grad_factory_control")\n'
         'ROOT = HERE.parents[1]\n'
         'PRODUCER_ROOT = Path("/var/tmp/HeptaTorch-original35-half-factory2-reference-preparation-v1/actual-v1/candidate")',
         'new explicit physical source root; original producer label remains immutable')
    before='''    need(set(report['inputs'])=={str(path.resolve(strict=True)) for path in files},
         'complete exact independent producer source, interpreter and installation inventory')
    for spelling, item in report['inputs'].items():
        path = Path(spelling)
        bound = inputs.bind(path, item['sha256'])
        need(item == dict(path=str(path), bytes=len(bound), sha256=sha(bound), mode=stat.S_IMODE(path.stat().st_mode)),
             'complete companion reference input identity and mode')
'''
    after='''    producer_inputs = {}
    for candidate in files:
        current = Path(candidate).resolve(strict=True)
        original = PRODUCER_ROOT/current.relative_to(ROOT) if current.is_relative_to(ROOT) else current
        need(str(original) not in producer_inputs, 'one-to-one full original source role mapping')
        producer_inputs[str(original)] = current
    need(len(producer_inputs)==len(files) and set(report['inputs'])==set(producer_inputs),
         'complete exact independent producer source, interpreter and installation inventory')
    current_input_binding = []
    for spelling, item in report['inputs'].items():
        path = producer_inputs[spelling]
        bound = inputs.bind(path, item['sha256'])
        need(item == dict(path=spelling, bytes=len(bound), sha256=sha(bound), mode=stat.S_IMODE(path.stat().st_mode)),
             'complete companion reference input identity and mode')
        value=path.lstat()
        current_input_binding.append(dict(original=item,current_path=str(path),
            bytes=len(bound),sha256=sha(bound),mode=stat.S_IMODE(value.st_mode),
            current_physical=[value.st_dev,value.st_ino,value.st_size,stat.S_IMODE(value.st_mode),
                              value.st_mtime_ns,value.st_ctime_ns,value.st_nlink]))
'''
    edit(before,after,'explicit bijection of source-path labels with all original bytes/mode predicates')
    edit('    return dict(report=report, report_sha256=sha(raw), blob=blob, custody=proof, case_sha256=CASE_SHA256)',
         '    return dict(report=report, report_sha256=sha(raw), blob=blob, custody=proof, case_sha256=CASE_SHA256,\n'
         '                current_input_binding=current_input_binding,original_report_and_all_physical_custody_records_unchanged=True)',
         'retain both original records and independently observed current file identities')
    forward=old;reverse=current
    for e in edits:
        a,b=e['before'].encode(),e['after'].encode();need(forward.count(a)==1,'forward whole anchor');forward=forward.replace(a,b,1)
    for e in reversed(edits):
        a,b=e['before'].encode(),e['after'].encode();need(reverse.count(b)==1,'reverse whole anchor');reverse=reverse.replace(b,a,1)
    need(forward==current and reverse==old,'both complete file directions')
    def defs(raw):
        lines=raw.splitlines(keepends=True)
        return {n.name:b''.join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
    a,b=defs(old),defs(current);need(a.keys()==b.keys()and[k for k in a if a[k]!=b[k]]==['read_reference'],'only path-binding function changes')
    suffix="    def blob(item):"
    oldtail=old[old.index(suffix.encode()):old.index(b'    return dict(report=report')]
    newtail=current[current.index(suffix.encode()):current.index(b'    return dict(report=report')]
    need(oldtail==newtail,'all raw blob, case, stage, actual Tensor/Storage/Version/lifetime assertions unchanged')
    P.mkdir();(P/'basis-reader.py').write_bytes(old);(P/'reader.py').write_bytes(current)
    proof=dict(schema='heptatorch.typedrelu776.half2.current-source-binding.whole-inverse.v1',
        original=pin(old),derived=pin(current),edits=edits,changed_functions=['read_reference'],
        new_functions=[],removed_functions=[],whole_forward_and_reverse=True,
        original_numerical_reader_tail_unchanged=True,original_read_locator_body_unchanged=True,
        old_custody_implementation_unchanged=True,reference_resampled=False)
    (P/'reader-inverse.json').write_bytes(enc(proof));print(enc(proof).decode(),end='')
if __name__=='__main__':main()
