from pathlib import Path
import hashlib,os,sys
p=Path('/data/heptatorch-root-unified3227-original48-r126-v2/observer48/archive.py')
raw=p.read_bytes();assert len(raw)==3880 and hashlib.sha256(raw).hexdigest()=='555fde8fa7066697560a6ad98953d369d8be335e5b0447d5e563f6b07661b128'
os.umask(0o022)
P='/data/heptatorch-root-shared-profiles-r126-v1/r126-avx2_ha3227-paired-v1'
sys.argv=[str(p),'--root','/data/heptatorch-root-unified3227-original48-r126-v2','--include',P+'/native-first/runtime.hepta','--include',P+'/native-first/heptatorch','--include',P+'/native-first/build.json','--include',P+'/report.json','--include','/data/heptatorch-root-unified3227-original48-r126-v1','--output','/data/HeptaTorch_Unified3227_Original48_Complete_r127_v1.zip']
exec(compile(raw,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})
