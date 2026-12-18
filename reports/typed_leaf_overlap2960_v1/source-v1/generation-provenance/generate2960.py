#!/usr/bin/env python3
"""Compose absolute-storage overlapping view VJP boundaries from frozen2954."""
import hashlib,importlib.util,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PARENT=ROOT/'aggregate2954.hepta/aggregate.hepta'
SUPPORT=ROOT/'source2954/reports/typed_leaf_overlap2954_v1/source-v1'
sys.path.insert(0,str(SUPPORT/'generation-provenance'))
from emitlib import F
PAT=re.compile(rb'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n',re.M)
CHANGED=('leafov1_admit','leafov1_scatter_seed','leafov1_extent','leafov1_normalize')
HELPERS=('leafbounds2960_view_span','leafbounds2960_base_shift')
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def finish(f):f.no();return f.finish()
def extent():
 f=F('leafov1_extent',['s','view','base']);s='s';bs=f.call('leafdiv2934_span',s,'base');vs=f.call('leafdiv2934_span',s,'view');ba=f.call('leaflayout2849_available',s,'base');va=f.call('leaflayout2849_available',s,'view');bp=f.call('dptr',s,'base');vp=f.call('dptr',s,'view');bo=f.get(s,bp,232);vo=f.get(s,vp,232);two=f.c(2);zero=f.c(0);limit=f.c(1073741824)
 valid=f.both(f.cmp('gt',bs,zero),f.cmp('gt',vs,zero),f.cmp('le',bs,ba),f.cmp('le',vs,va),f.cmp('le',bo,limit),f.cmp('le',vo,limit),f.cmp('eq',f.op('int.rem.checked',bo,two),zero),f.cmp('eq',f.op('int.rem.checked',vo,two),zero),f.cmp('eq',f.get(s,zero),zero));f.branch(valid,'domain',[bs,vs,bo,vo],'no')
 b=f.block('domain',['bs','vs','bo','vo']);two=f.c(2);base=f.op('int.div.checked',b['bo'],two);view=f.op('int.div.checked',b['vo'],two);be=f.add(base,b['bs']);ve=f.add(view,b['vs']);end=f.op('select',f.cmp('ge',be,ve),be,ve);start=f.op('select',f.cmp('le',base,view),base,view);f.ret(f.sub(end,start));return finish(f)
def view_span():
 f=F('leafbounds2960_view_span',['s','base','view']);vp=f.call('dptr','s','view');count=f.get('s',vp,8);f.branch(f.cmp('eq',count,f.c(0)),'empty',[],'nonempty',['s','base','view'])
 f.block('empty',[]);f.ret(f.c(1));b=f.block('nonempty',['s','base','view']);f.ret(f.call('leafov1_extent',b['s'],b['view'],b['base']));return f.finish()
def base_shift():
 f=F('leafbounds2960_base_shift',['s','view','base']);bp=f.call('dptr','s','base');vp=f.call('dptr','s','view');bo=f.get('s',bp,232);vo=f.get('s',vp,232);difference=f.sub(bo,vo);selected=f.op('select',f.cmp('ge',bo,vo),difference,f.c(0));f.ret(f.op('int.div.checked',selected,f.c(2)));return f.finish()
