#!/usr/bin/env python3
import hashlib,os,sys,urllib.request
from pathlib import Path
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
assert not Path('/tmp/HeptaTorch-adagrad-core3675-public48-H-v1').exists(),'original future-fenced output must remain absent'
with urllib.request.urlopen("https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/7a45b1690db6b79d0e64e5a4102a1db8564dfd7d/tests/owned_adagrad_core3675_public48_v1/prepared-v1/stage-and-native-v1.py",timeout=30) as response:
    original=response.read(762826)
assert len(original)==762825 and hashlib.sha256(original).hexdigest()=='ebdd546dba7cf8efbf9f84fd4d2a3e5da706e3a75166208c92c898cc5acf745d'
edits=[["ROOT=Path('/tmp/HeptaTorch-adagrad-core3675-public48-H-v1')","ROOT=Path('/tmp/HeptaTorch-adagrad-core3675-public48-H-v2')"],["need(not ROOT.exists(),'fresh complete public matrix output');ROOT.mkdir();SOURCE.mkdir()","need(not Path('/tmp/HeptaTorch-adagrad-core3675-public48-H-v1').exists(),'original future-fenced output remains absent')\nneed(not ROOT.exists(),'fresh complete public matrix output');ROOT.mkdir();SOURCE.mkdir()"]]
text=original.decode()
for before,after in edits:
    assert text.count(before)==1
    text=text.replace(before,after,1)
raw=text.encode()
assert len(raw)==762946 and hashlib.sha256(raw).hexdigest()=="dc03c14792243a4b02e87ac383c4f7e45379fa36cb1cb7a0cfe602d54e430b27"
for before,after in reversed(edits):
    assert text.count(after)==1
    text=text.replace(after,before,1)
assert text.encode()==original,'whole original immutable stage inverse'
path=Path('/tmp/HeptaTorch-adagrad-core3675-public48-stage-v2.py')
with path.open('xb') as stream:stream.write(raw)
assert path.read_bytes()==raw
os.execv('/usr/bin/python3',['/usr/bin/python3','-I','-S','-B',str(path)])
