"""Physical wrapper for the source-owned complete immutable current110 pair checker."""
import hashlib, importlib.util, json, os, stat, sys
from pathlib import Path

CONTROLS = {
    'ORIGINAL_R53_VERIFIER.py':{'bytes':116572,'sha256':'9a15aee9371521337ae540b2efc848c1b1188eefdb5f7dfa7466933435356cf6'},
    'CURRENT110_COLD_PAIR.py':{'bytes':23107,'sha256':'0b9351277918e5cd685877dcd61b940d5eb1a03e70c1e5dee3ed30af50207256'},
    'PAGE_STACK_SOURCE.py':{'bytes':7824,'sha256':'d523e6247aabd41b1ff2855df0bcd137abbaee685a979f62f4bbf507bfc38e4c'},
}
def need(value,message):
    if not value:raise ValueError(message)
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def version(s):return tuple(getattr(s,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))
def admit(paired):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated assertion-enabled observer')
    paired=Path(paired);here=Path(__file__).resolve(strict=True).parent;ledger={};versions={}
    def read(path,wanted=None):
        path=Path(path);need(path.is_absolute() and path.resolve(strict=True)==path,'ordinary absolute whole input')
        with path.open('rb') as f:
            before=os.fstat(f.fileno());need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,'regular single-link input')
            raw=f.read();after=os.fstat(f.fileno())
        need(version(before)==version(after)==version(path.lstat()) and len(raw)==before.st_size,'whole input stable throughout read')
        got=pin(raw)
        if wanted is not None:need(got=={k:wanted[k] for k in ('bytes','sha256')},'whole physical identity: '+str(path))
        need(str(path) not in ledger or ledger[str(path)]==got,'one immutable input identity')
        need(str(path) not in versions or versions[str(path)]==version(before),'same physical version at repeated read')
        ledger[str(path)]=got;versions[str(path)]=version(before);return raw
    def control(name,label):
        path=here/name;raw=read(path,CONTROLS[name]);spec=importlib.util.spec_from_file_location(label,path);m=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m);return m
    V=control('ORIGINAL_R53_VERIFIER.py','_current110_scalar_original_source')
    C=control('CURRENT110_COLD_PAIR.py','_current110_scalar_pair_source')
    P=control('PAGE_STACK_SOURCE.py','_current110_scalar_page_source')
    profile=V.strict_json(read(paired/'PAIR_PROFILE.json'))
    need(profile['schema']=='heptatorch.current110.scalartype.paired-original-ci.v1' and profile['paired']==str(paired)
         and len(profile['archives'])==2 and profile['native']==C.NATIVE,'exact current paired source binding')
    captures=[]
    for row,wanted in zip(profile['archives'],C.ARCHIVES):
        need(row['run_id']==wanted['run_id'] and row['artifact_id']==wanted['artifact_id']
             and {k:row[k] for k in ('bytes','sha256')}=={k:wanted[k] for k in ('bytes','sha256')},'both independent original CI pins')
        captures.append(read(row['path'],wanted))
    report,current=C.verify_pair(V,P,*captures)
    need(read(paired/'composed/aggregate.hepta',profile['source'])==current['aggregate']
         and read(paired/'native-first/heptatorch',profile['native'])==current['native'],'paired observer executes exact complete canonical source/native')
    for path,wanted in list(ledger.items()):
        need(pin(read(path,wanted))==wanted and version(Path(path).lstat())==versions[path],'every physical input remains unchanged')
    return {'source':report['source'],'native':report['native'],'inputs':ledger,'input_versions':versions,'report':pin(C.encode(report)),
            'cold_builds':2,'objects_per_build':64,'processes_per_build':65,'functions':4470,
            'original14_limits':V.LIMITS,'every_image_byte_reconstructed_twice':True,'full_contract_qualified':False}
