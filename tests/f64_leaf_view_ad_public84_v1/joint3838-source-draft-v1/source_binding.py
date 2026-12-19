"""Bind the complete actual3838 source through both exact whole-parent inverses."""
from pathlib import Path
import hashlib,re,stat
SOURCE=dict(bytes=12576479,sha256='59845fcaf77e9e1577d073106f699ef53fd3014a963938d713d8aed438c40dec')
PREVIOUS=dict(bytes=12572609,sha256='e8565547c6ae0882adf74c865305c7ab6d21f9072569f7046d54ce0ede906323')
PARENT=dict(bytes=12564779,sha256='1b15b7fcfa5a5c0196c2fc14c707b818b62d284c49920c9c0fc2f545e70071d0')
HISTORICAL=dict(bytes=12485885,sha256='0a950cd8417319322cf736180b8811cebb04004469d59160d104caf4f34f01e1')
COMPONENTS={
 'metadata_before':dict(bytes=4691,sha256='4b4be5b9258af5ad422b14e6292f35c27ec60d716835cfa1e69fb0bb2b73bf21'),
 'metadata_after':dict(bytes=4691,sha256='4d5bc73314852d9e3c10f11d4ad9a16e2cf5c705b25a0c6904c43ebf8c124775'),
 'incoming_added':dict(bytes=3870,sha256='8a705fc0463020649f0ee25f18b6139f93f0266b8a83256f8ffc034b3ee1cdec'),
 'incoming_original':dict(bytes=3870,sha256='126e910ba8800254bdab613497d744458e8659fe92841c46ddfa59d681af3be4'),
 'reshape_before':dict(bytes=2740,sha256='58abe2d4cae82373fa968a25e6a82f52b0c4e8700f47b967a0bc5209b08bd2f4'),
 'reshape_after':dict(bytes=3914,sha256='027946daa80541c19f167a5d47a2daeed718277564bc35404d9a7b4c9e4440dd'),
 'fill_before':dict(bytes=1697,sha256='a1e710184c5696a8d1d1b2655f332f1c210ce5e27c415a8d98bd1ec4755931eb'),
 'fill_after':dict(bytes=3662,sha256='424f17927e1b889078102d866945dfa308a72af8ec04df9c06c7e66d12c273bf'),
}
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def definitions(raw,count):
 rows=list(re.finditer(rb'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n',raw,re.M));need(len(rows)==len({m[1]for m in rows})==count,'entire unique source census');return {m[1].decode():m[0]for m in rows}
def verify_projection(current,previous,parent,historical,parts):
 for raw,want in[(current,SOURCE),(previous,PREVIOUS),(parent,PARENT),(historical,HISTORICAL)]:need(pin(raw)==want,'entire actual source projection input')
 need(set(parts)==set(COMPONENTS),'complete eight component bodies')
 for key,want in COMPONENTS.items():need(pin(parts[key])==want,'complete fixed component '+key)
 mo,mn,added=parts['metadata_before'],parts['metadata_after'],parts['incoming_added']
 need(current.endswith(added)and current.count(mn)==1 and current[:-len(added)].replace(mn,mo,1)==previous,'entire current3838 to previous3837 inverse')
 ro,rn,fo,fn=(parts[n]for n in('reshape_before','reshape_after','fill_before','fill_after'))
 need(previous.endswith(mo)and previous.count(rn)==previous.count(fn)==1 and previous[:-len(mo)].replace(rn,ro,1).replace(fn,fo,1)==parent,'entire previous3837 to original3836 inverse')
 before=definitions(previous,3837);after=definitions(current,3838);prior=definitions(parent,3836);definitions(historical,3815)
 need(set(after)-set(before)=={'f32savedfill3838_incoming_valid'}and[n for n in before if before[n]!=after[n]]==['f32savedfill3836_metadata'],'one actual counter replacement and one added helper')
 need(set(before)-set(prior)=={'f32savedfill3836_metadata'}and{n for n in prior if prior[n]!=before[n]}=={'to_command','f64elementaryfill3132_previous_u1524_rankn_fill_admit'},'two original3837 target bodies and one helper')
 need(parent.count(parts['incoming_original'])==previous.count(parts['incoming_original'])==current.count(parts['incoming_original'])==1,'whole original incoming validator unchanged')
 return dict(source=SOURCE,previous=PREVIOUS,parent=PARENT,historical=HISTORICAL,current_to_previous_whole_inverse=True,previous_to_parent_whole_inverse=True,unchanged3837_functions=3836,original_incoming_validator_unchanged=True,components=COMPONENTS)
def bind(args,read,admitted,binding):
 need(binding.get('ready')is True and binding['source']==SOURCE and type(binding.get('native'))is dict,'actual new source/native binding must be frozen')
 need(admitted['source']==SOURCE and admitted['native']==binding['native']and admitted['all_inputs_whole_bytes_and_identity_rechecked'],'same complete actually admitted3838 image')
 provenance=binding['provenance'];need(set(provenance)=={'previous','parent','historical','components'},'exact complete parent provenance')
 def bound(path,want):
  requested=Path(path);s=requested.lstat();need(stat.S_ISREG(s.st_mode)and not requested.is_symlink(),'ordinary original path before canonicalization')
  path=requested.resolve(strict=True);key=str(path);need(key in admitted['inputs'],'same actual physical J input '+key);row=admitted['inputs'][key];need(path.lstat()==s,'unchanged original path identity before read')
  need(stat.S_ISREG(s.st_mode)and not path.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==row['mode']==0o644,'same original ordinary0644 source')
  need(row['physical']==[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns],'same exact original J physical identity')
  need({k:row[k]for k in('bytes','sha256')}==want,'whole J input source pin');raw=read(path,want);need(pin(raw)==want,'whole admitted bytes reread');return raw
 relative=Path(binding['aggregate_relative']);need(not relative.is_absolute()and '..'not in relative.parts,'bounded source-root relative path')
 current=bound(args.source_root/relative,SOURCE);previous=bound(provenance['previous'],PREVIOUS);parent=bound(provenance['parent'],PARENT);historical=bound(provenance['historical'],HISTORICAL)
 need(set(provenance['components'])==set(COMPONENTS),'all frozen component provenance paths')
 parts={k:bound(provenance['components'][k],want)for k,want in COMPONENTS.items()};proof=verify_projection(current,previous,parent,historical,parts)
 return current,parent,historical,proof
