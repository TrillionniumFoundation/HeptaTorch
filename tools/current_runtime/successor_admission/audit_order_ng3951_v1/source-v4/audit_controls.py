"""Semantic and type counterexamples for the new source-only audit lemmas."""
import hashlib,json,re,time,traceback
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
    if not x:raise ValueError(m)

def run(a,checkers,out,P):
    out.mkdir(parents=True,exist_ok=False);cases=[]
    def replacement(label,function,old,new,checker,reason):
        raw=a[function];old=old.encode();new=new.encode();need(raw.count(old)==1,'unique exact mutation '+label)
        cases.append((label,function,raw.replace(old,new,1),checker,reason))
    replacement('wrong-private-success','private_tensor','  ret(value)\n','  bad_zero:u64 = const() {"value":0}\n  ret(bad_zero)\n','private','every partition returns exact old pointer or zero')
    replacement('wrong-private-owner-field','rankn_previous_private_tensor','  v77:u64 = const() {"value":192}\n','  v77:u64 = const() {"value":216}\n','private','entire canonical private lookup retained')
    n='typedview2765_view_valid';_,entry,pp,blocks=P.body_parse(a[n]);header='block '+entry+'('+','.join(v+':'+t for v,t in blocks[entry][0])+')\n';state=blocks[entry][0][0][0]
    added=header+'  adversarial_offset:u64 = const() {"value":0}\n  adversarial_value:u64 = const() {"value":9}\n  adversarial_write:u64 = call('+state+',adversarial_offset,adversarial_value) {"function":"putw"}\n'
    replacement('mutating-extra-validator',n,header,added,'private','every SSA instruction parsed')
    replacement('wrong-view-version-guard','to_view_base_node','  v139:u64 = const() {"value":224}\n','  v139:u64 = const() {"value":232}\n','version','whole success path forces version equality')
    replacement('inverted-version-refcount','so_version_live','  v17:bool = compare.eq(v15,v16)\n','  v17:bool = compare.ne(v15,v16)\n','version','exact live-version expression')
    replacement('inverted-live-version-test','so_tensor_live','  v34:bool = compare.eq(v32,v33)\n','  v34:bool = compare.ne(v32,v33)\n','version','every possible nonzero tensor-owner return passed live version')
    replacement('nonfloat-f64-admission','f64ad_geometry','  v11:u64 = const() {"value":4}\n','  v11:u64 = const() {"value":3}\n','phase','all current nonfloating returns are zero')
    replacement('counter-write-wrong-field','binary_saved_audit','  v347:u64 = const() {"value":616}\n','  v347:u64 = const() {"value":600}\n','phase','only explicit descriptor counter increment is written')
    replacement('counter-increment-two','binary_saved_audit','  v350:u64 = const() {"value":1}\n','  v350:u64 = const() {"value":2}\n','phase','counter used only by explicit +1')
    raw=a['binary_saved_audit'];old=b'  jump b32(v335,v336,v337,v353,v340)\n';need(raw.count(old)==1,'one binary counter continuation')
    changed=raw.replace(b'  v351:u64 = int.add.wrap(v349,v350)\n',b'  depends_on_scratch:bool = compare.eq(v349,v350)\n  v351:u64 = int.add.wrap(v349,v350)\n',1)
    changed=changed.replace(old,b'  branch depends_on_scratch b32(v335,v336,v337,v353,v340) b5(v335)\n',1)
    cases.append(('counter-dependent-refusal','binary_saved_audit',changed,'phase','counter used only by explicit +1'))
    replacement('cleanup-wrong-field','halfclone2806_global_dtype_audit','  v385:u64 = const() {"value":616}\n','  v385:u64 = const() {"value":608}\n','equations','whole counter loop/source equation b45')
    replacement('cleanup-retains-one','halfclone2806_global_dtype_audit','  v391:u64 = const() {"value":0}\n','  v391:u64 = const() {"value":1}\n','equations','whole counter loop/source equation b45')
    replacement('inverted-held-count','halfclone2806_global_dtype_audit','  v388:bool = compare.ne(v384,v387)\n','  v388:bool = compare.eq(v384,v387)\n','equations','whole counter loop/source equation b45')
    replacement('third-saved-parent','binary_saved_audit','  v77:u64 = const() {"value":2}\n','  v77:u64 = const() {"value":3}\n','equations','whole bounded phase equation binary_saved_audit.b11')
    replacement('inverted-new-phase-guard','halfclone2806_global_dtype_audit','  vo_clean:bool = compare.eq(v70,vo_zero)\n','  vo_clean:bool = compare.ne(v70,vo_zero)\n','order','complete phase order and arguments')
    replacement('skip-produces-error','halfclone2806_global_dtype_audit','  v45:u64 = const() {"value":0}\n','  v45:u64 = const() {"value":9}\n','order','complete phase order and arguments')
    replacement('scan-zero-accepted','to_view_audit','  lv_scan_one:u64 = const() {"value":1}\n','  lv_scan_one:u64 = const() {"value":0}\n','transition','new view flags rejection retains all predecessor arguments')
    replacement('terror-writes-count-header','terror','  v9:u64 = const() {"value":0}\n','  v9:u64 = const() {"value":8}\n','errors','terror writes only error9')
    replacement('audit-normalizes-wrong-error','dtype_original_object_command','  v1208:u64 = call(v1184,v1194) {"function":"terror"}\n','  v1208:u64 = call(v1184,v1185) {"function":"terror"}\n','errors','only normalized error9')
    raw=a['binary_saved_audit'];changes=[
        (b'  v350:u64 = const() {"value":1}\n',b'  narrow_counter:u8 = int.cast(v349) {"mode":"wrap"}\n  v350:u8 = const() {"value":1}\n'),
        (b'  v351:u64 = int.add.wrap(v349,v350)\n',b'  v351:u8 = int.add.wrap(narrow_counter,v350)\n  wide_counter:u64 = int.cast(v351) {"mode":"wrap"}\n  wide_one:u64 = const() {"value":1}\n'),
        (b'call(v335,v348,v351)',b'call(v335,v348,wide_counter)'),
        (b'int.add.wrap(v339,v350)',b'int.add.wrap(v339,wide_one)')]
    for old,new in changes:need(raw.count(old)==1,'unique narrow-type mutation');raw=raw.replace(old,new,1)
    cases.append(('narrow-u8-counter-arithmetic','binary_saved_audit',raw,'phase','only explicitly validated 64-bit arithmetic'))
    raw=a['binary_saved_audit'];old=b'  v347:u64 = const() {"value":616}\n'
    new=b'  floating_zero:f64 = const() {"value":0.0}\n  floating_equal:bool = compare.eq(floating_zero,floating_zero)\n'+old
    need(raw.count(old)==1,'unique floating type boundary');cases.append(('float-type-boundary','binary_saved_audit',raw.replace(old,new,1),'phase','selected instruction result types'))
    need(len(cases)==21,'complete declared control population')
    rows=[]
    for label,function,changed,checker,reason in cases:
        folder=out/label;folder.mkdir();old=a[function];(folder/'original.hepta').write_bytes(old);(folder/'mutated.hepta').write_bytes(changed)
        record=dict(name=label,function=function,checker=checker,expected_error_fragment=reason,
            original=dict(bytes=len(old),sha256=sha(old)),mutated=dict(bytes=len(changed),sha256=sha(changed)),native_executed=False)
        t=time.monotonic();mutated=dict(a);mutated[function]=changed
        if label=='mutating-extra-validator':
            need(b'buffer.store'in a['putw'],'actual primitive really stores memory')
            definitions={('control',n):b for n,b in mutated.items()};resolutions={}
            for n in(function,'putw'):
                for callee in re.findall(rb'\{"function":"([^"]+)"\}',mutated[n]):
                    c=callee.decode();resolutions[(('control',n),c)]=('control',c)
            record['complete_welltyped_mutation']={n:P.type_proof(('control',n),mutated[n],definitions,resolutions)for n in(function,'putw')}
            record['why_parser_rejects']='The intentionally read-only grammar refuses the actual underscore-result buffer.store in the complete putw primitive; the separate typed parser confirms the mutation is well typed.'
        try:
            checkers[checker](mutated);record.update(status='UNEXPECTED_ACCEPTANCE')
        except Exception as e:
            (folder/'traceback.txt').write_text(traceback.format_exc())
            record.update(error=repr(e),traceback_path='traceback.txt',status='EXPECTED_REJECTION'if reason in str(e)else'UNEXPECTED_ERROR')
        (folder/'execution.json').write_text(json.dumps(dict(elapsed_seconds=time.monotonic()-t),sort_keys=True,indent=2)+'\n')
        (folder/'result.json').write_text(json.dumps(record,sort_keys=True,indent=2)+'\n');rows.append(record)
    report=dict(status='PASS_ALL_21_SOURCE_CONTROLS'if all(r['status']=='EXPECTED_REJECTION'for r in rows)else'FAILED_CONTROLS',cases=len(rows),rows=rows,native_executed=False,source33_qualified=False,original_guard_budget_unchanged=True)
    (out/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    need(report['status']=='PASS_ALL_21_SOURCE_CONTROLS','source control result mismatch')
    return report
