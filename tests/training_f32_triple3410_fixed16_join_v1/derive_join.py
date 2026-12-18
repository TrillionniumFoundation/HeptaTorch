import ast,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
def pin(raw):
 if isinstance(raw,str):raw=raw.encode()
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(p,v):p.write_text(v if isinstance(v,str) else json.dumps(v,sort_keys=True,indent=2)+'\n')
original=(R/'basis-original-comparison-bootstrap.py').read_text();current=original;edits=[]
def edit(a,b,label,count=1):
 global current
 assert current.count(a)==count,(label,current.count(a))
 current=current.replace(a,b);edits.append(dict(label=label,before=a,after=b,count=count))
payload=json.loads((R/'basis-comparison-payload.json').read_text())
oldpayload=pin(json.dumps(payload,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode())
join=json.loads((R/'paired-reader-pin.json').read_text())
join.pop('output')
join.update(actual_admission_root='/tmp/HeptaTorch-triple3410-strict-paired-admission-H-v1',
            admission_proof=dict(bytes=768897,sha256='d6fea55259f0f92fab4dd23bbe45fea1e49a71e1746b26f1670a840490e7762b'),
            admission_summary=dict(bytes=792,sha256='a4538361c0a693efe74ee9cf56f756ded930378a60bcb4f72d3a3d9412e5d35a'))
edit('"""Execute the original triple16 observer on the independently built3410 image."""','"""Purely join complete original16 comparisons and custody with actual resource-observed3410 builds."""','pure original comparison replay scope')
edit('import gzip\nresult=',"import gzip\nORIGINAL_PAYLOAD="+repr(oldpayload)+"\nEXPECTED_JOIN="+repr(join)+"\nORIGINAL_OUTPUT="+repr(payload['output'])+"\nORIGINAL_COMPARISON_OUTPUT="+repr(payload['comparison']['output'])+"\nresult=",'complete old request and independently observed new pair identities')
edit('schema="heptatorch.f32-triple3410.original14-comparison-execution.v1"','schema="heptatorch.f32-triple3410.complete-cold-custody-original16-join.v1"','separate complete join schema')
a=' save(R/"request-config.json",C)\n'
b=''' save(R/"request-config.json",C)
 need(C["join"]==EXPECTED_JOIN,"entire independently observed new paired identities and reader")
 prior=json.loads(json.dumps(C));prior.pop("join");prior["output"]=ORIGINAL_OUTPUT;prior["comparison"]["output"]=ORIGINAL_COMPARISON_OUTPUT
 need(pin(json.dumps(prior,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode())==ORIGINAL_PAYLOAD,"whole exact original comparison request restored after two output relocations")
 need(C["comparison"]["output"]==str(R/"value-comparison"),"fresh pure comparison output within new join")
 J=C["join"];reader_raw=read(J["reader"]);need(pin(reader_raw)==J["reader_pin"],"whole actual strict paired reader")
 A=module(Path(J["reader"]),"whole_actual_triple3410_cold_admission_for_numeric_join")
 before=A.admit(J["paired_root"],J["native"],read,pin,need,expected_pair=J["pair"])
 prior_admission=Path(J["actual_admission_root"])
 original_proof=read(prior_admission/"paired-admission.json");original_summary=read(prior_admission/"report.json")
 need(pin(original_proof)==J["admission_proof"] and pin(original_summary)==J["admission_summary"] and json.loads(original_proof)==before,"entire independent actual1250-file admission reproduced")
 summary=json.loads(original_summary)
 need(summary["status"]=="PASS_COMPLETE_STRICT_ADMISSION" and summary["source"]==before["source"] and summary["native"]==before["native"] and summary["paired_report"]==J["pair"] and summary["proof"]==J["admission_proof"],"complete actual independent admission receipt")
 save(R/"paired-before.json",before)
 old_build=Path(C["comparison"]["build"]);new_build=Path(J["paired_root"])/"build"
 observed_native=read(old_build/"native-first/heptatorch");observed_source=read(old_build/"native-first/runtime.hepta")
 need(pin(observed_native)==before["native"] and pin(observed_source)==before["source"] and observed_native==read(new_build/"native-first/heptatorch")==read(new_build/"native-second/heptatorch") and observed_source==read(new_build/"native-first/runtime.hepta")==read(new_build/"native-second/runtime.hepta"),"every original observation image byte equals both actual resource-observed images and sources")
'''
edit(a,b,'actual complete cold gate before pure original comparison with full raw image join')
edit(' result.update(status="PASS_ORIGINAL14_NUMERICS_AND_LIFECYCLE_ONLY" if passed else "FAIL_ORIGINAL14_COMPARISON",',
''' after=A.admit(J["paired_root"],J["native"],read,pin,need,expected_pair=J["pair"]);save(R/"paired-after.json",after)
 need(before==after==json.loads(read(prior_admission/"paired-admission.json")) and read(J["reader"])==reader_raw and read(prior_admission/"report.json")==original_summary,"whole strict cold inputs modes products sources resources and independent proof unchanged across pure comparison")
 need(read(old_build/"native-first/heptatorch")==observed_native and read(old_build/"native-first/runtime.hepta")==observed_source,"every original executed image byte unchanged after comparison")
 result.update(full_cold_and_custody_join_completed=passed,numerically_qualified=passed,
               qualification_scope="CPU F32 rank5 and rank64 triple-matmul sixteen frozen cases only",
               source=before["source"],native=before["native"],resource_paired_report=before["report"],
               paired_before=pin(read(R/"paired-before.json")),paired_after=pin(read(R/"paired-after.json")),
               whole_original_comparison_request_inverse=True,all1250_actual_cold_inputs_reread_twice=True,
               source_and_ELF_whole_bytes_equal_old_observed_and_both_new_cold_builds=True,
               new_native_or_Torch_execution=False)
 result.update(status="PASS_COMPLETE_STRICT_COLD_CUSTODY_NUMERIC_JOIN" if passed else "FAIL_ORIGINAL14_COMPARISON",''',
 'second complete cold admission then narrowly scoped qualification')
edit('result["status"]!="PASS_ORIGINAL14_NUMERICS_AND_LIFECYCLE_ONLY"','result["status"]!="PASS_COMPLETE_STRICT_COLD_CUSTODY_NUMERIC_JOIN"','new full join terminal predicate')
restored=current
for e in reversed(edits):
 assert restored.count(e['after'])==e['count'],e['label']
 restored=restored.replace(e['after'],e['before'])
assert restored==original
ast.parse(current)
save(R/'join.py',current)
save(R/'join-inverse.json',dict(schema='heptatorch.triple3410.full-numeric-custody-wrapper-inverse.v1',original=pin(original),derived=pin(current),edits=edits,whole_original_inverse=True,entire_original_numeric_comparator_unchanged=True,entire_original_reference_custody_and_process_gates_unchanged=True,original900_second_comparison_timeout_unchanged=True))
# Independently verify the original17 inverse and all original numeric/lifetime source bytes.
proof=json.loads((R/'comparator-inverse.json').read_text());new=(R/'compare.py').read_text();old=(R/'basis-double3395-compare.py').read_text()
assert pin(old)==proof['original'] and pin(new)==proof['derived'] and len(proof['edits'])==17
back=new
for e in reversed(proof['edits']):
 at=e['offset'];assert back[at:at+len(e['after'])]==e['after'];back=back[:at]+e['before']+back[at+len(e['after']):]
assert back==old
def block(s):return s[s.index('    comparisons, differences, rows ='):s.index('    for filename, wanted in bound.items():')]
assert block(new)==block(old).replace('native-f32-double16/actual','actual')
newpayload=json.loads(json.dumps(payload));newpayload['output']='/tmp/HeptaTorch-triple3410-complete-cold-custody-join-H-v1';newpayload['comparison']['output']=newpayload['output']+'/value-comparison';newpayload['join']=join
save(R/'config.json',newpayload)
save(R/'source-check-report.json',dict(status='PASS_COMPLETE_JOIN_SOURCE_INVERSES',join=pin(current),join_edits=len(edits),old_bootstrap=pin(original),comparator=pin(new),comparator_edits=17,original_numeric_lifecycle_block_byte_equal=True,actual_new_join_executed=False,native_or_Torch_executed=False))
print(json.dumps(dict(status='PASS_COMPLETE_JOIN_SOURCE_INVERSES',join=pin(current),old_bootstrap=pin(original),join_edits=len(edits),original_comparator=pin(new))))

