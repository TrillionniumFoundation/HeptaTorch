from pathlib import Path
import hashlib,json,os,sys
guard=Path(sys.argv[1]);raw=guard.read_bytes();assert len(raw)==int(sys.argv[2])and hashlib.sha256(raw).hexdigest()==sys.argv[3]
lock=(guard.parent/'stage-lock.json').read_bytes();assert len(lock)==int(sys.argv[4])and hashlib.sha256(lock).hexdigest()==sys.argv[5]
os.execv(sys.executable,[sys.executable,'-I','-S','-B',str(guard),*sys.argv[6:]])
