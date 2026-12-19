"""Bind the current Saved-only census and every complete earlier source projection."""
from pathlib import Path
from types import SimpleNamespace
import hashlib,importlib.util,json,re,stat
HERE=Path(__file__).resolve().parent
SOURCE=dict(bytes=12592828,sha256='215c7185138cf782728dc0a919b3ff32193a6bf105134c28cb40fe72998daca1')
PREVIOUS=dict(bytes=12576479,sha256='59845fcaf77e9e1577d073106f699ef53fd3014a963938d713d8aed438c40dec')
NATIVE=dict(bytes=13381632,sha256='8d7b99003ef84ed707a7e529b42e990a609d1ea36e3e3b25d786b0ad4e275aac')
OLD_BINDING=dict(bytes=11242,sha256='7e80e597427043b5bc1ccd3ed48eaf6db8b788944ebb74924314e20ce6093551')
OLD_HELPER=dict(bytes=5681,sha256='c6470e7b1d373023eead20d9445f035328fc15ae5108aa5803612dc3d296e28a')
BEFORE={
 'f32savedfill3836_metadata':dict(bytes=4691,sha256='4d5bc73314852d9e3c10f11d4ad9a16e2cf5c705b25a0c6904c43ebf8c124775'),
 'f32savedfill3838_incoming_valid':dict(bytes=3870,sha256='8a705fc0463020649f0ee25f18b6139f93f0266b8a83256f8ffc034b3ee1cdec')}
AFTER={
 'f32savedfill3836_metadata':dict(bytes=4890,sha256='dfb19ad892e026e3c75b4dae40b20330d0db44592c19745dbb954ed8b97ac5e3'),
 'f32savedfill3838_incoming_valid':dict(bytes=4255,sha256='6a62f2c7fd40ddcaa6bc0d1c885ed38e5fc919c56da7028b9b2728ca0127ebbb'),
 'f32savedfill3840_saved_refs':dict(bytes=9357,sha256='529a988bc905ba5556ba341be823a070c42789a80763ebb395de0bbc7436c09e'),
 'f32savedfill3840_retained_valid':dict(bytes=6408,sha256='882d4e39fc528931ea559a143593bbab3790995e8fa8098681a49537e632f0b3')}
ADDED=('f32savedfill3840_saved_refs','f32savedfill3840_retained_valid')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(s):return[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
def definitions(raw,count):
 rows=list(re.finditer(rb'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n',raw,re.M));need(len(rows)==len({m[1]for m in rows})==count,'complete unique function population');return{m[1].decode():m[0]for m in rows}
def verify_projection(current,previous):
 need(pin(current)==SOURCE and pin(previous)==PREVIOUS,'whole current and previous aggregate identities')
 before=definitions(previous,3838);after=definitions(current,3840)
 need(set(after)-set(before)==set(ADDED)and not(set(before)-set(after))and{n for n in before if before[n]!=after[n]}==set(BEFORE),'exact two changed and two new complete functions')
 for n,want in BEFORE.items():need(pin(before[n])==want,'complete old Saved census body '+n)
 for n,want in AFTER.items():need(pin(after[n])==want,'complete current Saved census body '+n)
 suffix=b''.join(after[n]for n in ADDED);need(current.endswith(suffix),'exact complete two-helper suffix')
 candidate=previous
 for n in BEFORE:need(candidate.count(before[n])==1,'unique whole replacement');candidate=candidate.replace(before[n],after[n])
 need(candidate+suffix==current,'entire forward current aggregate')
 restored=current[:-len(suffix)]
 for n in reversed(list(BEFORE)):need(restored.count(after[n])==1,'unique whole inverse');restored=restored.replace(after[n],before[n])
 need(restored==previous,'entire original3838 aggregate recovered')
 audit=dict(bytes=7304,sha256='a5ad06219aad77c27a5b55555315d2feca28046750426632ace8a485733e304e')
 need(pin(before['binary_saved_audit'])==audit and before['binary_saved_audit']==after['binary_saved_audit'],'whole original Saved audit unchanged')
 return dict(source=SOURCE,previous=PREVIOUS,whole_forward_equal=True,whole_reverse_equal=True,changed=BEFORE,after=AFTER,added=list(ADDED),unchanged_functions=3836,original_binary_saved_audit=audit,numeric_qualification_transferred=False)
def bind(args,read,admitted,binding):
 need(binding.get('ready')is True and binding['source']==SOURCE and binding['native']==NATIVE,'actual3840 source/native qualification binding required')
 need(admitted['source']==SOURCE and admitted['native']==NATIVE and admitted['all_inputs_whole_bytes_and_identity_rechecked'],'same fully admitted current image')
 legacy=admitted['original_parent_admission'];roots=admitted['complete3840_source_capacity_evidence']['portable_binding']['roots']
 need(binding['previous_source_root']==roots['previous_source_root']and binding['previous_binding']==OLD_BINDING,'exact source root of the fully reexecuted original3838 admission')
 old_raw=(HERE/'basis-runtime-admission-inputs3838.json').read_bytes();need(pin(old_raw)==OLD_BINDING,'whole original actual3838 observer binding')
 helper=HERE/'basis-source-binding3838.py';need(pin(helper.read_bytes())==OLD_HELPER,'complete unchanged previous source reader')
 spec=importlib.util.spec_from_file_location('saved3840_entire_original3838_binding',helper);B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
 previous,parent,historical,original_proof=B.bind(SimpleNamespace(source_root=Path(roots['previous_source_root'])),read,legacy,json.loads(old_raw))
 relative=Path(binding['aggregate_relative']);need(relative.as_posix()=='grafted/aggregate.hepta','exact current aggregate output path')
 path=Path(args.source_root)/relative;s=path.lstat();need(stat.S_ISREG(s.st_mode)and not path.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644,'ordinary current source input')
 key=str(path.resolve(strict=True));need(key in admitted['inputs'],'current complete source is a physical J input');row=admitted['inputs'][key]
 need({k:row[k]for k in('bytes','sha256')}==SOURCE and row['mode']==0o644 and row['physical']==ident(s),'same exact current physical J source identity')
 current=read(path,SOURCE);need(ident(path.lstat())==ident(s)and pin(current)==SOURCE,'entire stable current source reread')
 proof=verify_projection(current,previous)
 return current,parent,historical,dict(current3840_to3838=proof,complete_original3838_source_projections=original_proof,all_previous_source_and_native_admission_gates_reexecuted=True,reference_reexecuted=False,numeric_qualification_transferred=False)
