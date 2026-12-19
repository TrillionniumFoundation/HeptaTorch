#!/usr/bin/env python3
import hashlib,os,sys,urllib.request
from pathlib import Path
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
assert not Path('/tmp/HeptaTorch-adagrad-core3675-public48-H-v1').exists(),'original future-fenced output must remain absent'
fence=Path('/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs/1a28b42008f-774e-66ce/launch.json').read_bytes()
assert len(fence)==820 and hashlib.sha256(fence).hexdigest()=='79b43c5ab0b5db6548566bdeb51e8ec2a1683319b2527b3499fec528c43e2730','complete officially confirmed original identity fence'
assert not Path('/tmp/HeptaTorch-adagrad-core3675-public48-H-v2').exists(),'second future-fenced output must remain absent'
with urllib.request.urlopen("https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/38532951b8e1eeb8069cb3033adc7db97e82525e/tests/owned_adagrad_core3675_public48_v1/evidence/native-request-v2/current-v2/stage-and-native-v2.py",timeout=30) as response:
    original=response.read(762947)
assert len(original)==762946 and hashlib.sha256(original).hexdigest()=='dc03c14792243a4b02e87ac383c4f7e45379fa36cb1cb7a0cfe602d54e430b27'
edits=[["ROOT=Path('/tmp/HeptaTorch-adagrad-core3675-public48-H-v2')","ROOT=Path('/tmp/HeptaTorch-adagrad-core3675-public48-H-v3')"],["need(not ROOT.exists(),'fresh complete public matrix output');ROOT.mkdir();SOURCE.mkdir()","need(not Path('/tmp/HeptaTorch-adagrad-core3675-public48-H-v2').exists(),'second future-fenced output remains absent')\nneed(not ROOT.exists(),'fresh complete public matrix output');ROOT.mkdir();SOURCE.mkdir()"]]
text=original.decode()
for before,after in edits:
    assert text.count(before)==1
    text=text.replace(before,after,1)
raw=text.encode()
assert len(raw)==763065 and hashlib.sha256(raw).hexdigest()=="47e7764a5c0c2d3ac7adffb8c9da8fb510c736170135f5e4bca0cf4afaa43a20"
for before,after in reversed(edits):
    assert text.count(after)==1
    text=text.replace(after,before,1)
assert text.encode()==original,'whole original immutable stage inverse'
path=Path('/tmp/HeptaTorch-adagrad-core3675-public48-stage-v3.py')
with path.open('xb') as stream:stream.write(raw)
assert path.read_bytes()==raw
os.execv('/usr/bin/python3',['/usr/bin/python3','-I','-S','-B',str(path)])
