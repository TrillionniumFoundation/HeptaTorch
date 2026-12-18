#!/usr/bin/env python3
import hashlib,os,sys,urllib.request
from pathlib import Path
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
url="https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/7a45b1690db6b79d0e64e5a4102a1db8564dfd7d/tests/owned_adagrad_core3675_public48_v1/prepared-v1/stage-and-native-v1.py"
with urllib.request.urlopen(url,timeout=30) as response:
    raw=response.read(762826)
assert len(raw)==762825 and hashlib.sha256(raw).hexdigest()=="ebdd546dba7cf8efbf9f84fd4d2a3e5da706e3a75166208c92c898cc5acf745d",'entire immutable public source stage'
path=Path('/tmp/HeptaTorch-adagrad-core3675-public48-stage-v1.py')
with path.open('xb') as stream:stream.write(raw)
assert path.read_bytes()==raw
os.execv('/usr/bin/python3',['/usr/bin/python3','-I','-S','-B',str(path)])
