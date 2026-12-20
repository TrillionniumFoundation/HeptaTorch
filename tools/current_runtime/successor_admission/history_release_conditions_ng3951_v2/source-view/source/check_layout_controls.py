"""Complete fresh layout counterexamples and positive controls for v2."""
import copy,gzip,hashlib,json,os
from pathlib import Path
import physical_layout_v2 as L

def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
    assert path.read_bytes()==raw

def model():
    return dict(owner_bytes=2100000,slots=8,
        descriptors=[dict(node=i,raw=1000000+672*i,kind=37 if i==3 else 38 if i==4 else 1)for i in range(1,5)],
        arrays=[dict(node=3,raw=2000000,count=2),dict(node=4,raw=2000064,count=1)])

def owner_fixture(offset=64,tagged_array=False,tagged_page=False,zero_count=False):
    data=bytearray(2100000);prefix=L.geometry(len(data),8);a=2000000;b=a+offset
    def put(address,value):data[address:address+8]=value.to_bytes(8,'little')
    put(L.RUNTIME_PREFIX+16,8);put(8,5);put(4096,L.TAG+1000000-prefix if tagged_page else 1000000)
    for node in range(1,5):
        d=1000000+672*node
        put(d+40,37 if node==3 else 38 if node==4 else 1);put(d+208,5);put(d+304,1)
    put(1000000+672*3+184,L.TAG+a-prefix if tagged_array else a)
    put(1000000+672*4+184,b)
    put(a,0 if zero_count else 2);put(a+8,1);put(a+16,1);put(a+24,0);put(a+32,0)
    if offset in (40,64):put(b,1);put(b+8,1);put(b+16,0)
    return bytes(data)

def change_word(raw,address,value):
    data=bytearray(raw);data[address:address+8]=value.to_bytes(8,'little');return bytes(data)

def cases():
    result=[]
    def add(label,kind,value,reason=None):result.append((label,kind,value,reason))
    add('shifted-base-count-overlap','owner',owner_fixture(8),'distinct resolved dynamic-array extents do not overlap')
    add('identical-base-sharing','owner',owner_fixture(0))
    add('distinct-disjoint','owner',owner_fixture(64))
    add('adjacent-half-open-extents','owner',owner_fixture(40))
    add('tagged-and-plain-identical-physical-base','owner',owner_fixture(0,tagged_array=True))
    add('tagged-plain-shifted-physical-overlap','owner',owner_fixture(8,tagged_array=True),'distinct resolved dynamic-array extents do not overlap')
    add('tagged-descriptor-page','owner',owner_fixture(64,tagged_page=True))
    add('zero-count-shared-array','owner',owner_fixture(0,zero_count=True))
    bad=change_word(owner_fixture(),1000000+672*4+184,1000000+672*2+208)
    add('array-count-overlaps-reference-field','owner',bad,'every complete dynamic array is disjoint from every complete descriptor')
    bad=change_word(owner_fixture(),1000000+672*4+184,3976)
    add('array-count-overlaps-owner-header','owner',bad,'complete dynamic array disjoint from all owner metadata')
    bad=change_word(owner_fixture(),8,65537)
    add('invalid-next-node-domain','owner',bad,'visited next-node header within admitted descriptor-id domain')
    bad=change_word(owner_fixture(),3976,65536)
    add('invalid-queue-tail-domain','owner',bad,'all supplied/visited/queue-tail descriptor ids admitted')
    bad=model();bad['descriptors'][3]['raw']=bad['descriptors'][2]['raw']
    add('distinct-descriptor-alias','model',bad,'distinct complete descriptor objects do not overlap')
    bad=model();bad['arrays'][1]['raw']=2000000
    add('same-base-count-disagreement','model',bad,'identical resolved bases share the same count and complete extent')
    bad=model();bad['arrays'][0].update(raw=L.TAG-8,count=1);bad['owner_bytes']=L.MAX
    add('raw-span-crosses-tag-boundary','model',bad,'raw extent does not cross the address tag boundary')
    bad=model();bad['arrays'][0].update(raw=L.MAX-7,count=1);bad['owner_bytes']=L.MAX
    add('raw-span-wraps-u64','model',bad,'raw extent does not wrap u64')
    bad=model();bad['arrays'][0].update(raw=L.TAG+bad['owner_bytes']-L.geometry(bad['owner_bytes'],8)-8,count=1)
    add('tagged-physical-extent-past-owner','model',bad,'resolved physical extent is within the actual owner')
    bad=model();bad['arrays'][0]['count']=True
    add('boolean-is-not-u64-count','model',bad,'dynamic parent count is an exact u64')
    bad=model();bad['arrays'].pop()
    add('missing-dynamic-array-record','model',bad,'every supplied dynamic descriptor has its complete array record')
    bad=model();bad['descriptors'][3]['node']=3
    add('duplicate-descriptor-id','model',bad,'unique admitted descriptor id')
    bad=model();bad['arrays'][0]['raw']=-1
    add('negative-raw-address','model',bad,'raw object address is an exact u64')
    bad=model();bad['arrays'][0]['count']=L.MAX
    add('array-size-integer-overflow','model',bad,'positive complete integer extent')
    bad=model();bad['slots']=65537
    add('slot-domain-overflow','model',bad,'admitted storage slot-count domain')
    bad=model();bad['owner_bytes']=139264
    add('owner-too-small-for-metadata','model',bad,'complete nonwrapping owner metadata prefix')
    valid=model();valid['owner_bytes']=L.MAX;valid['arrays'][0].update(raw=L.TAG-8,count=0)
    add('low-tag-exclusive-endpoint','model',valid)
    valid=model();valid['owner_bytes']=L.MAX;valid['arrays'][0].update(raw=L.MOD-8,count=0)
    add('high-u64-exclusive-endpoint','model',valid)
    return result

def check(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=False);rows=[]
    for index,(label,kind,value,expected)in enumerate(cases()):
        case=out/('%02d-'%index+label);evidence=dict(kind=kind)
        if kind=='owner':
            compressed=gzip.compress(value,mtime=0)
            save(case/'complete-owner.bin.gz',compressed);evidence.update(owner=pin(value),compressed=pin(compressed),old=1,new=2)
        else:save(case/'declared-layout.json',enc(value));evidence['layout']=pin(enc(value))
        reason=None;result=None
        try:result=L.bind_owner(value,1,2)if kind=='owner'else L.admit_layout(**value)
        except ValueError as error:reason=str(error)
        if expected is None:
            assert reason is None,(label,reason)
            save(case/'admission.json',enc(result));evidence['admission']=pin(enc(result))
        else:assert reason is not None and expected in reason,(label,expected,reason)
        row=dict(case=label,input=evidence,expected='PASS'if expected is None else expected,
            observed='PASS'if reason is None else reason,
            all_expected_outcomes_met=True,native_executed=False)
        save(case/'report.json',enc(row));rows.append(row)
    report=dict(status='PASS_ALL_EXPLICIT_LAYOUT_ADMISSION_CONTROLS',controls=len(rows),
        accepted=sum(row['observed']=='PASS'for row in rows),
        rejected=sum(row['observed']!='PASS'for row in rows),complete_rows=rows,
        old_shifted_base_count_counterexample_retained_as_rejection=True,
        finite_controls_are_not_global_geometry_admission=True,
        raw_endpoints_are_exclusive=True,native_executed=False,Torch_executed=False,
        global_kind_invariant_proved=False,source33_admitted=False)
    save(out/'report.json',enc(report));return report
