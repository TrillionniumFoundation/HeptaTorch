"""Strict descriptor-page lifetime readback derived from the unchanged native descriptor_page/alloc/header."""
import hashlib
import struct
def need(v,m):
    if not v:raise ValueError(m)
def capture(memory,raw,final=False):
    m=memory.Memory(raw);all_rows={};live={};counts=[]
    for kind in range(1,9):
        rows=[];current={}
        for slot in range(m.slots):
            words=list(struct.unpack_from('<8Q',raw,memory.BASE+128+((kind-1)*m.slots+slot)*64))
            need(words[1] in (0,1),"every physical row has a canonical live flag")
            rows.append(words)
            if words[1]:
                need(words[0]>0,"every live row has a real generation")
                token=(words[0]<<32)|(kind<<24)|(slot+1)
                need(tuple(words)==m.row(kind,token),"complete typed live row identity")
                current[str(token)]=words
        all_rows[str(kind)]=rows;live[str(kind)]=current;counts.append(len(current))
    pointers=[m.q(4096+i*8) for i in range(256)]
    holds=[m.q(6144+i*8) for i in range(256)]
    pages={}
    for page,(pointer,handle) in enumerate(zip(pointers,holds)):
        if pointer==0:
            need(handle==0,"absent descriptor page has no private hold")
            continue
        hold=list(m.row(6,handle));storage_token=hold[2];storage=list(m.row(2,storage_token))
        need(hold[3]==1 and hold[4:]==[0]*4,"original alloc kind6 full private hold")
        need(storage[3]==storage[4]==256*672 and storage[5:]==[1,1,0],
             "whole original page Storage extent and exact ownership counts")
        need(pointer==(1<<63)+storage[2] and pointer>>63==1,
             "original header page pointer equals relative complete owned Storage")
        start=m.start+storage[2]
        need(0<=start<=len(raw)-172032,"entire descriptor page lies in this complete Owner")
        page_bytes=raw[start:start+172032]
        pages[str(page)]=dict(relative_pointer=pointer,hold_token=handle,hold_row=hold,
            storage_token=storage_token,storage_row=storage,
            full_page=dict(bytes=len(page_bytes),sha256=hashlib.sha256(page_bytes).hexdigest()))
    need(set(pages)=={'0'} and 1<m.q(8)<=256,"this literal small-case session has exactly one original descriptor page")
    descriptors={}
    for index in range(1,m.q(8)):
        page=pointers[index>>8]
        at=m.start+(page&((1<<63)-1))+(index&255)*672
        node=list(struct.unpack_from('<84Q',raw,at))
        need(node[40]>0,"every historically allocated descriptor keeps its positive incarnation")
        if final:
            need(all(node[offset//8]==0 for offset in (200,208,240,248,304,312)),
                 "every historically allocated Tensor is inactive with no public/private incoming ownership")
        descriptors[str(index)]=node
    if final:
        need(counts==[0,1,0,0,0,1,0,0],"all eight tables contain only the unique original descriptor page ownership")
        page=pages['0']
        need(live['2']=={str(page['storage_token']):page['storage_row']}
             and live['6']=={str(page['hold_token']):page['hold_row']},
             "no arbitrary live Storage or private hold can remain")
    return dict(slots=m.slots,pool=m.pool,counts=counts,all_eight_table_rows=all_rows,
        all_eight_live_rows=live,descriptor_page_pointers=pointers,descriptor_page_holds=holds,
        pages=pages,allocated_descriptor_count=m.q(8)-1,complete_descriptor_words=descriptors,
        owner_bytes=len(raw),owner_sha256=hashlib.sha256(raw).hexdigest())
def finish(memory,raw,before):
    after=capture(memory,raw,final=True)
    need(after['descriptor_page_pointers']==before['descriptor_page_pointers']
         and after['descriptor_page_holds']==before['descriptor_page_holds'],
         "all 256 original pre-operation page pointers and hold identities unchanged")
    def ownership(x):
        return {k:{n:v for n,v in row.items() if n!='full_page'} for k,row in x['pages'].items()}
    need(ownership(after)==ownership(before),"every complete descriptor-page hold and Storage row equals its actual pre-operation snapshot")
    for key,node in before['complete_descriptor_words'].items():
        need(after['complete_descriptor_words'][key][40]==node[40],"each original descriptor incarnation survives release as inactive history")
    return after
