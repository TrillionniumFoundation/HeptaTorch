#!/usr/bin/env python3
"""Fault-inject the complete mapping observer; these fixtures are not numerical evidence."""
import copy,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import binding,owner_commit

class Observation:
 def check(self,label,actual,expected):binding.need(actual==expected,label)

def controls():
 payload=bytes(range(250))*20
 before=dict(pointer=0x10010,length=5000,bytes=payload,live=1)
 after=dict(pointer=0x20010,length=5000,bytes=payload,live=1)
 maps_before=b'00010000-00012000 rw-p 00000000 00:00 0\n00022000-00024000 rw-p 00000000 00:00 0\n00040000-00042000 r-xp 00000000 08:01 42 /native\n'
 maps_after=b'00020000-00024000 rw-p 00000000 00:00 0\n00040000-00042000 r-xp 00000000 08:01 42 /native\n'
 positive=owner_commit.check(Observation(),before,after,maps_before,maps_after)
 baseline=(before,after,maps_before,maps_after);bad=[]
 def changed(label,field,value):
  values=copy.deepcopy(baseline);values[1][field]=value;bad.append((label,values))
 changed('one corrupted payload byte','bytes',payload[:-1]+b'\xff')
 changed('wrong complete Owner extent','length',5001)
 changed('dead committed Owner','live',0)
 changed('old Owner pointer retained','pointer',before['pointer'])
 changed('overlapping Owner allocation','pointer',0x11010)
 changed('misaligned native allocation header','pointer',0x20018)
 def mapped(label,raw):bad.append((label,(before,after,maps_before,raw)))
 mapped('old allocation leaked',b'00010000-00012000 rw-p 00000000 00:00 0\n'+maps_after)
 mapped('unrelated allocation added',maps_after+b'00050000-00051000 rw-p 00000000 00:00 0\n')
 mapped('unrelated executable mapping changed',maps_after.replace(b'r-xp',b'rw-p'))
 mapped('new Owner allocation partly absent',maps_after.replace(b'00020000-',b'00021000-'))
 mapped('new Owner allocation shared',maps_after.replace(b'rw-p',b'rw-s'))
 mapped('partial final mapping line',maps_after[:-1])
 mapped('invalid UTF8 mapping',maps_after+b'\xff\n')
 mapped('overlapping process mappings',maps_after+b'00040000-00041000 r-xp 00000000 08:01 42 /native\n')
 rejected=[]
 for label,args in bad:
  try:owner_commit.check(Observation(),*args)
  except (ValueError,UnicodeDecodeError) as error:rejected.append(dict(label=label,error_type=type(error).__name__,error=str(error)))
  else:raise ValueError('fault was accepted: '+label)
 binding.need(len(rejected)==14,'every explicit corrupt byte, extent, lifetime and mapping fixture rejected')
 return dict(status='PASS_COMPLETE_OWNER_COMMIT_OBSERVER_FAULT_CONTROLS',synthetic_successful_commit=positive,
             rejected=rejected,negative_controls=14,native_executed=False,Torch_executed=False,numerical_qualification=False)

if __name__=='__main__':print(json.dumps(controls(),sort_keys=True,indent=2),flush=True)
