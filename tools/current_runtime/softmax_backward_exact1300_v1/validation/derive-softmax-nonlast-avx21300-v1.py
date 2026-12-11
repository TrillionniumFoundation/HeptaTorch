#!/usr/bin/env python3
"""Bind fixed AVX2 nonlast Softmax FMA and exact source operand order; preserve op21/lastdim."""
import difflib, hashlib, importlib.util, json, sys, time, traceback
from pathlib import Path
BASE=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
PARENT=BASE/"softmax-serial-avx21299-draft-v1/source-v1"
ORDER=BASE/"softmax-vector-order1296-draft-v1/source-v1"
ORDER_SHA="7f035b53ca572ca8e10ca0ce824759bd79fcb3c4b84527500526fbaca647f1d1"
ORDER_PROOF="7a07bce750253efc736f036ff673a432c31dfa90ac057d2c845d359718dfc86c"
VECTOR=BASE/"softmax-vector-nan1296-draft-v1/source-v1"
SCALAR=BASE/"softmax-scalar-nan1295-draft-v1/source-v1"
COMPOSED=BASE/"integrated-math-targeted1295-draft-v1/source-v1"
GENERATOR_ORIGIN=BASE/"continuation-inputs/derive-softmax-nonlast-avx21300-v1-derivation.json"
OUT=BASE/"softmax-nonlast-avx21300-draft-v1/source-v1"
TOOLS=BASE/"HeptaTorch/tools/current_runtime"
HELPER=BASE/"continuation-inputs/derive-integrated-math-targeted1295-v1.py"
HELPER_SHA="f2efa47d5b386724977ce381fd3e80f049062ab97de64be024c364660faa2e5f"
PARENT_SHA="bc06ba3f54873be59d2158de0b899fa2854197db5597a798a9b7ef02d0cd3c1c"
VECTOR_SHA="2423d17421c15f0cd44e41b7c013705369a1ca4169e510cee40cba8bfdb6fa2d"
VECTOR_PROOF="2bcf778dc68ba299321a0ef89ae2c0eefd2ada4e36052b445274b06facdae151"
PARENT_PROOF="edb56a153896cc00521d67efe221f6a44059ba0661399fd2f8c5258d7999f14f"
SCALAR_SHA="1d8829c66f5945a55f1bb0067f8406b42a9b29490da28898f144bc84d30db0a0"
SCALAR_PROOF="533f7ba81747964d39646a51fe6676ed75f6fdb80212e87082b0cd0d555aff9b"
COMPOSED_SHA="aae68ceb86d3c542beef9804411bf251e5eebbbfd4461c7fca096797bc097a78"
COMPOSED_PROOF="48c9eafca02e1f09d0cc4a4964f5581c35f940163fd68a8f493d798ee9b72bce"
PARENT_REPORT="c72a539ec81f0a8978be22bdcc4f1847af8b00ba44639a33beed1fc2067cc13b"
PARENT_AUTHORITY="2348f5baa54aa8b471c4893335154631315ebd31c51d4ce93ac1a388b68fc13d"
CODE=json.loads("{\"changed\":{\"back_softmax_group\":{\"before\":\"fn back_softmax_group(v0:mutbuf,v1:u64,v2:u64) -> (u64) effects(read,write,trap) entry(b0)\\nblock b0(v0:mutbuf,v1:u64,v2:u64)\\n  v3:u64 = call(v0,v1) {\\\"function\\\":\\\"dptr\\\"}\\n  v4:u64 = const() {\\\"value\\\":48}\\n  v5:u64 = int.add.wrap(v3,v4)\\n  v6:u64 = call(v0,v5) {\\\"function\\\":\\\"backward_getw\\\"}\\n  v7:u64 = const() {\\\"value\\\":176}\\n  v8:u64 = int.add.wrap(v3,v7)\\n  v9:u64 = call(v0,v8) {\\\"function\\\":\\\"backward_getw\\\"}\\n  v10:u64 = const() {\\\"value\\\":96}\\n  v11:u64 = int.add.wrap(v3,v10)\\n  v12:u64 = const() {\\\"value\\\":8}\\n  v13:u64 = int.mul.wrap(v9,v12)\\n  v14:u64 = int.add.wrap(v11,v13)\\n  v15:u64 = call(v0,v14) {\\\"function\\\":\\\"backward_getw\\\"}\\n  v16:u64 = const() {\\\"value\\\":40}\\n  v17:u64 = int.add.wrap(v3,v16)\\n  v18:u64 = call(v0,v17) {\\\"function\\\":\\\"backward_getw\\\"}\\n  v19:u64 = const() {\\\"value\\\":0}\\n  backward_native_eligible:u64 = call(v0,v1) {\\\"function\\\":\\\"native_softmax_backward_eligible_f32\\\"}\\n  backward_native_use:bool = compare.ne(backward_native_eligible,v19)\\n  branch backward_native_use backward_native_sum(v0,v1,v2,v3,v6,v9,v15,v18,v19) b1(v0,v1,v2,v3,v6,v9,v15,v18,v19,v19)\\nblock backward_native_sum(bns:mutbuf,bny:u64,bng:u64,bnd:u64,bnp:u64,bna:u64,bnn:u64,bno:u64,bnz:u64)\\n  backward_native_total:u64 = call(bns,bny,bna,bng,bnn,bno) {\\\"function\\\":\\\"native_softmax_backward_sum_f32\\\"}\\n  jump b7(bns,bny,bng,bnd,bnp,bna,bnn,bno,bnz,backward_native_total)\\nblock b1(v20:mutbuf,v21:u64,v22:u64,v23:u64,v24:u64,v25:u64,v26:u64,v27:u64,v28:u64,v29:u64)\\n  v30:bool = compare.lt(v28,v26)\\n  branch v30 b2(v20,v21,v22,v23,v24,v25,v26,v27,v28,v29) b3(v20,v21,v22,v23,v24,v25,v26,v27,v29)\\nblock b2(v31:mutbuf,v32:u64,v33:u64,v34:u64,v35:u64,v36:u64,v37:u64,v38:u64,v39:u64,v40:u64)\\n  v51:u64 = call(v31,v32,v36,v33,v39) {\\\"function\\\":\\\"soft_index\\\"}\\n  v52:u64 = const() {\\\"value\\\":160}\\n  v53:u64 = int.add.wrap(v34,v52)\\n  v54:u64 = call(v31,v53) {\\\"function\\\":\\\"backward_getw\\\"}\\n  v55:u64 = const() {\\\"value\\\":4}\\n  v56:u64 = int.mul.wrap(v51,v55)\\n  v57:u64 = int.add.wrap(v54,v56)\\n  v58:u64 = call(v31,v57) {\\\"function\\\":\\\"get4\\\"}\\n  v59:u64 = const() {\\\"value\\\":20}\\n  v60:bool = compare.eq(v38,v59)\\n  branch v60 b4(v31,v32,v33,v34,v35,v36,v37,v38,v39,v40,v51,v58) b6(v31,v32,v33,v34,v35,v36,v37,v38,v39,v40,v58)\\nblock b3(v41:mutbuf,v42:u64,v43:u64,v44:u64,v45:u64,v46:u64,v47:u64,v48:u64,v50:u64)\\n  v102:u64 = const() {\\\"value\\\":0}\\n  jump b7(v41,v42,v43,v44,v45,v46,v47,v48,v102,v50)\\nblock b4(v61:mutbuf,v62:u64,v63:u64,v64:u64,v65:u64,v66:u64,v67:u64,v68:u64,v69:u64,v70:u64,v71:u64,v72:u64)\\n  v85:u64 = call(v61,v62,v71) {\\\"function\\\":\\\"tget\\\"}\\n  v86:u64 = call(v72,v85) {\\\"function\\\":\\\"native_softmax_exact_mul\\\"}\\n  jump b6(v61,v62,v63,v64,v65,v66,v67,v68,v69,v70,v86)\\nblock b6(v87:mutbuf,v88:u64,v89:u64,v90:u64,v91:u64,v92:u64,v93:u64,v94:u64,v95:u64,v96:u64,v98:u64)\\n  v99:u64 = call(v96,v98,v94) {\\\"function\\\":\\\"native_softmax_backward_add_f32\\\"}\\n  v100:u64 = const() {\\\"value\\\":1}\\n  v101:u64 = int.add.wrap(v95,v100)\\n  jump b1(v87,v88,v89,v90,v91,v92,v93,v94,v101,v99)\\nblock b7(v103:mutbuf,v104:u64,v105:u64,v106:u64,v107:u64,v108:u64,v109:u64,v110:u64,v111:u64,v112:u64)\\n  v113:bool = compare.lt(v111,v109)\\n  branch v113 b8(v103,v104,v105,v106,v107,v108,v109,v110,v111,v112) b9(v103)\\nblock b8(v114:mutbuf,v115:u64,v116:u64,v117:u64,v118:u64,v119:u64,v120:u64,v121:u64,v122:u64,v123:u64)\\n  v134:u64 = call(v114,v115,v119,v116,v122) {\\\"function\\\":\\\"soft_index\\\"}\\n  v135:u64 = const() {\\\"value\\\":160}\\n  v136:u64 = int.add.wrap(v117,v135)\\n  v137:u64 = call(v114,v136) {\\\"function\\\":\\\"backward_getw\\\"}\\n  v138:u64 = const() {\\\"value\\\":4}\\n  v139:u64 = int.mul.wrap(v134,v138)\\n  v140:u64 = int.add.wrap(v137,v139)\\n  v141:u64 = call(v114,v140) {\\\"function\\\":\\\"get4\\\"}\\n  v142:u64 = call(v114,v115,v134) {\\\"function\\\":\\\"tget\\\"}\\n  v143:u64 = const() {\\\"value\\\":20}\\n  v144:bool = compare.eq(v121,v143)\\n  branch v144 b10(v114,v115,v116,v117,v118,v119,v120,v121,v122,v123,v134,v141,v142) b11(v114,v115,v116,v117,v118,v119,v120,v121,v122,v123,v134,v141,v142)\\nblock b9(v124:mutbuf)\\n  v192:u64 = const() {\\\"value\\\":1}\\n  ret(v192)\\nblock b10(v145:mutbuf,v146:u64,v147:u64,v148:u64,v149:u64,v150:u64,v151:u64,v152:u64,v153:u64,v154:u64,v155:u64,v156:u64,v157:u64)\\n  v171:u64 = call(v156,v154) {\\\"function\\\":\\\"native_softmax_exact_sub\\\"}\\n  v172:u64 = call(v171,v157) {\\\"function\\\":\\\"native_softmax_exact_mul\\\"}\\n  jump b12(v145,v146,v147,v148,v149,v150,v151,v152,v153,v154,v155,v172)\\nblock b11(v158:mutbuf,v159:u64,v160:u64,v161:u64,v162:u64,v163:u64,v164:u64,v165:u64,v166:u64,v167:u64,v168:u64,v169:u64,v170:u64)\\n  v173:u64 = call(v170) {\\\"function\\\":\\\"expf\\\"}\\n  v175:u64 = call(v158,v159,v173,v169,v167) {\\\"function\\\":\\\"native_softmax_backward_log_value_f32\\\"}\\n  jump b12(v158,v159,v160,v161,v162,v163,v164,v165,v166,v167,v168,v175)\\nblock b12(v176:mutbuf,v177:u64,v178:u64,v179:u64,v180:u64,v181:u64,v182:u64,v183:u64,v184:u64,v185:u64,v186:u64,v187:u64)\\n  v189:u64 = call(v176,v180,v186,v187) {\\\"function\\\":\\\"gadd\\\"}\\n  v190:u64 = const() {\\\"value\\\":1}\\n  v191:u64 = int.add.wrap(v184,v190)\\n  jump b7(v176,v177,v178,v179,v180,v181,v182,v183,v191,v185)\\nend\\n\",\"after\":\"fn back_softmax_group(v0:mutbuf,v1:u64,v2:u64) -> (u64) effects(read,write,trap) entry(b0)\\nblock b0(v0:mutbuf,v1:u64,v2:u64)\\n  v3:u64 = call(v0,v1) {\\\"function\\\":\\\"dptr\\\"}\\n  v4:u64 = const() {\\\"value\\\":48}\\n  v5:u64 = int.add.wrap(v3,v4)\\n  v6:u64 = call(v0,v5) {\\\"function\\\":\\\"backward_getw\\\"}\\n  v7:u64 = const() {\\\"value\\\":176}\\n  v8:u64 = int.add.wrap(v3,v7)\\n  v9:u64 = call(v0,v8) {\\\"function\\\":\\\"backward_getw\\\"}\\n  v10:u64 = const() {\\\"value\\\":96}\\n  v11:u64 = int.add.wrap(v3,v10)\\n  v12:u64 = const() {\\\"value\\\":8}\\n  v13:u64 = int.mul.wrap(v9,v12)\\n  v14:u64 = int.add.wrap(v11,v13)\\n  v15:u64 = call(v0,v14) {\\\"function\\\":\\\"backward_getw\\\"}\\n  v16:u64 = const() {\\\"value\\\":40}\\n  v17:u64 = int.add.wrap(v3,v16)\\n  v18:u64 = call(v0,v17) {\\\"function\\\":\\\"backward_getw\\\"}\\n  v19:u64 = const() {\\\"value\\\":0}\\n  backward_native_eligible:u64 = call(v0,v1) {\\\"function\\\":\\\"native_softmax_backward_eligible_f32\\\"}\\n  backward_native_use:bool = compare.ne(backward_native_eligible,v19)\\n  branch backward_native_use backward_native_sum(v0,v1,v2,v3,v6,v9,v15,v18,v19) b1(v0,v1,v2,v3,v6,v9,v15,v18,v19,v19)\\nblock backward_native_sum(bns:mutbuf,bny:u64,bng:u64,bnd:u64,bnp:u64,bna:u64,bnn:u64,bno:u64,bnz:u64)\\n  backward_native_total:u64 = call(bns,bny,bna,bng,bnn,bno) {\\\"function\\\":\\\"native_softmax_backward_sum_f32\\\"}\\n  jump b7(bns,bny,bng,bnd,bnp,bna,bnn,bno,bnz,backward_native_total)\\nblock b1(v20:mutbuf,v21:u64,v22:u64,v23:u64,v24:u64,v25:u64,v26:u64,v27:u64,v28:u64,v29:u64)\\n  v30:bool = compare.lt(v28,v26)\\n  branch v30 b2(v20,v21,v22,v23,v24,v25,v26,v27,v28,v29) b3(v20,v21,v22,v23,v24,v25,v26,v27,v29)\\nblock b2(v31:mutbuf,v32:u64,v33:u64,v34:u64,v35:u64,v36:u64,v37:u64,v38:u64,v39:u64,v40:u64)\\n  v51:u64 = call(v31,v32,v36,v33,v39) {\\\"function\\\":\\\"soft_index\\\"}\\n  v52:u64 = const() {\\\"value\\\":160}\\n  v53:u64 = int.add.wrap(v34,v52)\\n  v54:u64 = call(v31,v53) {\\\"function\\\":\\\"backward_getw\\\"}\\n  v55:u64 = const() {\\\"value\\\":4}\\n  v56:u64 = int.mul.wrap(v51,v55)\\n  v57:u64 = int.add.wrap(v54,v56)\\n  v58:u64 = call(v31,v57) {\\\"function\\\":\\\"get4\\\"}\\n  v59:u64 = const() {\\\"value\\\":20}\\n  v60:bool = compare.eq(v38,v59)\\n  branch v60 b4(v31,v32,v33,v34,v35,v36,v37,v38,v39,v40,v51,v58) b6(v31,v32,v33,v34,v35,v36,v37,v38,v39,v40,v58)\\nblock b3(v41:mutbuf,v42:u64,v43:u64,v44:u64,v45:u64,v46:u64,v47:u64,v48:u64,v50:u64)\\n  v102:u64 = const() {\\\"value\\\":0}\\n  jump b7(v41,v42,v43,v44,v45,v46,v47,v48,v102,v50)\\nblock b4(v61:mutbuf,v62:u64,v63:u64,v64:u64,v65:u64,v66:u64,v67:u64,v68:u64,v69:u64,v70:u64,v71:u64,v72:u64)\\n  v85:u64 = call(v61,v62,v71) {\\\"function\\\":\\\"tget\\\"}\\n  nonlast_total:u64 = call(v61,v62,v66,v63,v72,v85,v70) {\\\"function\\\":\\\"native_softmax_backward_nonlast_fma_f32\\\"}\\n  nonlast_step:u64 = const() {\\\"value\\\":1}\\n  nonlast_next:u64 = int.add.wrap(v69,nonlast_step)\\n  jump b1(v61,v62,v63,v64,v65,v66,v67,v68,nonlast_next,nonlast_total)\\nblock b6(v87:mutbuf,v88:u64,v89:u64,v90:u64,v91:u64,v92:u64,v93:u64,v94:u64,v95:u64,v96:u64,v98:u64)\\n  v99:u64 = call(v96,v98,v94) {\\\"function\\\":\\\"native_softmax_backward_add_f32\\\"}\\n  v100:u64 = const() {\\\"value\\\":1}\\n  v101:u64 = int.add.wrap(v95,v100)\\n  jump b1(v87,v88,v89,v90,v91,v92,v93,v94,v101,v99)\\nblock b7(v103:mutbuf,v104:u64,v105:u64,v106:u64,v107:u64,v108:u64,v109:u64,v110:u64,v111:u64,v112:u64)\\n  v113:bool = compare.lt(v111,v109)\\n  branch v113 b8(v103,v104,v105,v106,v107,v108,v109,v110,v111,v112) b9(v103)\\nblock b8(v114:mutbuf,v115:u64,v116:u64,v117:u64,v118:u64,v119:u64,v120:u64,v121:u64,v122:u64,v123:u64)\\n  v134:u64 = call(v114,v115,v119,v116,v122) {\\\"function\\\":\\\"soft_index\\\"}\\n  v135:u64 = const() {\\\"value\\\":160}\\n  v136:u64 = int.add.wrap(v117,v135)\\n  v137:u64 = call(v114,v136) {\\\"function\\\":\\\"backward_getw\\\"}\\n  v138:u64 = const() {\\\"value\\\":4}\\n  v139:u64 = int.mul.wrap(v134,v138)\\n  v140:u64 = int.add.wrap(v137,v139)\\n  v141:u64 = call(v114,v140) {\\\"function\\\":\\\"get4\\\"}\\n  v142:u64 = call(v114,v115,v134) {\\\"function\\\":\\\"tget\\\"}\\n  v143:u64 = const() {\\\"value\\\":20}\\n  v144:bool = compare.eq(v121,v143)\\n  branch v144 b10(v114,v115,v116,v117,v118,v119,v120,v121,v122,v123,v134,v141,v142) b11(v114,v115,v116,v117,v118,v119,v120,v121,v122,v123,v134,v141,v142)\\nblock b9(v124:mutbuf)\\n  v192:u64 = const() {\\\"value\\\":1}\\n  ret(v192)\\nblock b10(v145:mutbuf,v146:u64,v147:u64,v148:u64,v149:u64,v150:u64,v151:u64,v152:u64,v153:u64,v154:u64,v155:u64,v156:u64,v157:u64)\\n  v171:u64 = call(v156,v154) {\\\"function\\\":\\\"native_softmax_exact_sub\\\"}\\n  v172:u64 = call(v171,v157) {\\\"function\\\":\\\"native_softmax_exact_mul\\\"}\\n  jump b12(v145,v146,v147,v148,v149,v150,v151,v152,v153,v154,v155,v172)\\nblock b11(v158:mutbuf,v159:u64,v160:u64,v161:u64,v162:u64,v163:u64,v164:u64,v165:u64,v166:u64,v167:u64,v168:u64,v169:u64,v170:u64)\\n  v173:u64 = call(v170) {\\\"function\\\":\\\"expf\\\"}\\n  v175:u64 = call(v158,v159,v173,v169,v167) {\\\"function\\\":\\\"native_softmax_backward_log_value_f32\\\"}\\n  jump b12(v158,v159,v160,v161,v162,v163,v164,v165,v166,v167,v168,v175)\\nblock b12(v176:mutbuf,v177:u64,v178:u64,v179:u64,v180:u64,v181:u64,v182:u64,v183:u64,v184:u64,v185:u64,v186:u64,v187:u64)\\n  v189:u64 = call(v176,v180,v186,v187) {\\\"function\\\":\\\"gadd\\\"}\\n  v190:u64 = const() {\\\"value\\\":1}\\n  v191:u64 = int.add.wrap(v184,v190)\\n  jump b7(v176,v177,v178,v179,v180,v181,v182,v183,v191,v185)\\nend\\n\"}},\"added\":{\"native_softmax_backward_nonlast_fma_f32\":\"fn native_softmax_backward_nonlast_fma_f32(s:mutbuf,y:u64,axis:u64,group:u64,grad:u64,saved:u64,acc:u64) -> (u64) effects(read,write,trap) entry(entry)\\nblock entry(s:mutbuf,y:u64,axis:u64,group:u64,grad:u64,saved:u64,acc:u64)\\n  d:u64 = call(s,y) {\\\"function\\\":\\\"dptr\\\"}\\n  rank:u64 = call(s,d) {\\\"function\\\":\\\"getw\\\"}\\n  one:u64 = const() {\\\"value\\\":1}\\n  following:u64 = int.add.wrap(axis,one)\\n  jump inner_loop(s,d,rank,group,grad,saved,acc,following,one)\\nblock inner_loop(ls:mutbuf,ld:u64,lr:u64,lg:u64,lgrad:u64,lsaved:u64,lacc:u64,li:u64,linner:u64)\\n  more:bool = compare.lt(li,lr)\\n  branch more extent(ls,ld,lr,lg,lgrad,lsaved,lacc,li,linner) choose(lg,lgrad,lsaved,lacc,linner)\\nblock extent(es:mutbuf,ed:u64,er:u64,eg:u64,egrad:u64,esaved:u64,eacc:u64,ei:u64,einner:u64)\\n  shape_offset:u64 = const() {\\\"value\\\":96}\\n  width:u64 = const() {\\\"value\\\":8}\\n  shape:u64 = int.add.wrap(ed,shape_offset)\\n  axis_bytes:u64 = int.mul.wrap(ei,width)\\n  at:u64 = int.add.wrap(shape,axis_bytes)\\n  size:u64 = call(es,at) {\\\"function\\\":\\\"getw\\\"}\\n  product:u64 = int.mul.wrap(einner,size)\\n  step:u64 = const() {\\\"value\\\":1}\\n  next_axis:u64 = int.add.wrap(ei,step)\\n  jump inner_loop(es,ed,er,eg,egrad,esaved,eacc,next_axis,product)\\nblock choose(cgroup:u64,cgrad:u64,csaved:u64,cacc:u64,cinner:u64)\\n  vec_width:u64 = const() {\\\"value\\\":8}\\n  four:u64 = const() {\\\"value\\\":4}\\n  two:u64 = const() {\\\"value\\\":2}\\n  zero:u64 = const() {\\\"value\\\":0}\\n  position:u64 = int.rem.checked(cgroup,cinner)\\n  tail:u64 = int.rem.checked(cinner,vec_width)\\n  complete:u64 = int.sub.wrap(cinner,tail)\\n  in_tail:bool = compare.ge(position,complete)\\n  tail_position:u64 = int.sub.wrap(position,complete)\\n  has_four:bool = compare.ge(tail,four)\\n  within_four:bool = compare.lt(tail_position,four)\\n  vector_four:bool = bool.and(has_four,within_four)\\n  scalar_start:u64 = select(has_four,four,zero)\\n  scalar_position:u64 = int.sub.wrap(tail_position,scalar_start)\\n  third_scalar:bool = compare.eq(scalar_position,two)\\n  saved_tail:bool = bool.or(vector_four,third_scalar)\\n  saved_first:bool = bool.and(in_tail,saved_tail)\\n  first:u64 = select(saved_first,csaved,cgrad)\\n  second:u64 = select(saved_first,cgrad,csaved)\\n  result:u64 = call(first,second,cacc) {\\\"function\\\":\\\"native_softmax_exact_fma132\\\"}\\n  ret(result)\\nend\\n\"},\"whole_clone_origin_map\":\"fn native_softmax_backward_map_f32(s:mutbuf,y:u64,axis:u64,group:u64,index:u64,op:u64) -> (u64) effects(read,write,trap) entry(entry)\\nblock entry(s:mutbuf,y:u64,axis:u64,group:u64,index:u64,op:u64)\\n  d:u64 = call(s,y) {\\\"function\\\":\\\"dptr\\\"}\\n  gradient_offset:u64 = const() {\\\"value\\\":160}\\n  gradient_at:u64 = int.add.wrap(d,gradient_offset)\\n  gradient:u64 = call(s,gradient_at) {\\\"function\\\":\\\"backward_getw\\\"}\\n  linear:u64 = call(s,y,axis,group,index) {\\\"function\\\":\\\"soft_index\\\"}\\n  width:u64 = const() {\\\"value\\\":4}\\n  byte_offset:u64 = int.mul.wrap(linear,width)\\n  at:u64 = int.add.wrap(gradient,byte_offset)\\n  grad_word:u64 = call(s,at) {\\\"function\\\":\\\"get4\\\"}\\n  softmax:u64 = const() {\\\"value\\\":20}\\n  is_softmax:bool = compare.eq(op,softmax)\\n  branch is_softmax product(s,y,linear,grad_word) identity(grad_word)\\nblock product(ps:mutbuf,py:u64,pi:u64,pg:u64)\\n  saved:u64 = call(ps,py,pi) {\\\"function\\\":\\\"tget\\\"}\\n  mapped:u64 = call(pg,saved) {\\\"function\\\":\\\"native_softmax_exact_mul\\\"}\\n  ret(mapped)\\nblock identity(ig:u64)\\n  ret(ig)\\nend\\n\",\"fmaf_source\":\"fn fmaf(v0:u64,v1:u64,v2:u64) -> (u64) effects(read,write,trap) entry(b0)\\nblock b0(v0:u64,v1:u64,v2:u64)\\n  v3:u64 = const() {\\\"value\\\":4294967295}\\n  v4:u64 = bit.and(v0,v3)\\n  v5:u64 = bit.and(v1,v3)\\n  v6:u64 = bit.and(v2,v3)\\n  v7:u64 = const() {\\\"value\\\":2147483647}\\n  v8:u64 = bit.and(v4,v7)\\n  v9:u64 = bit.and(v5,v7)\\n  v10:u64 = bit.and(v6,v7)\\n  v11:u64 = bit.xor(v4,v5)\\n  v12:u64 = const() {\\\"value\\\":2147483648}\\n  v13:u64 = bit.and(v11,v12)\\n  v14:u64 = const() {\\\"value\\\":2139095040}\\n  v15:bool = compare.gt(v8,v14)\\n  v16:bool = compare.gt(v9,v14)\\n  v17:bool = bool.or(v15,v16)\\n  v18:bool = compare.gt(v10,v14)\\n  v19:bool = bool.or(v17,v18)\\n  branch v19 b1() b2(v4,v5,v6,v8,v9,v10,v13)\\nblock b1()\\n  v34:u64 = const() {\\\"value\\\":2143289344}\\n  ret(v34)\\nblock b2(v27:u64,v28:u64,v29:u64,v30:u64,v31:u64,v32:u64,v33:u64)\\n  v35:u64 = const() {\\\"value\\\":2139095040}\\n  v36:bool = compare.eq(v30,v35)\\n  v37:bool = compare.eq(v31,v35)\\n  v38:bool = bool.or(v36,v37)\\n  branch v38 b3(v29,v30,v31,v32,v33) b4(v27,v28,v29,v30,v31,v32,v33)\\nblock b3(v41:u64,v42:u64,v43:u64,v44:u64,v45:u64)\\n  v53:u64 = const() {\\\"value\\\":0}\\n  v54:bool = compare.eq(v42,v53)\\n  v55:bool = compare.eq(v43,v53)\\n  v56:bool = bool.or(v54,v55)\\n  branch v56 b5() b6(v41,v44,v45)\\nblock b4(v46:u64,v47:u64,v48:u64,v49:u64,v50:u64,v51:u64,v52:u64)\\n  v83:u64 = const() {\\\"value\\\":2139095040}\\n  v84:bool = compare.eq(v51,v83)\\n  branch v84 b7(v48) b8(v46,v47,v48,v49,v50,v51,v52)\\nblock b5()\\n  v71:u64 = const() {\\\"value\\\":2143289344}\\n  ret(v71)\\nblock b6(v66:u64,v69:u64,v70:u64)\\n  v72:u64 = const() {\\\"value\\\":2139095040}\\n  v73:bool = compare.eq(v69,v72)\\n  v74:u64 = bit.xor(v70,v66)\\n  v75:u64 = const() {\\\"value\\\":2147483648}\\n  v76:u64 = bit.and(v74,v75)\\n  v77:u64 = const() {\\\"value\\\":0}\\n  v78:bool = compare.ne(v76,v77)\\n  v79:bool = bool.and(v73,v78)\\n  v80:u64 = const() {\\\"value\\\":2143289344}\\n  v81:u64 = bit.or(v70,v72)\\n  v82:u64 = select(v79,v80,v81)\\n  ret(v82)\\nblock b7(v87:u64)\\n  ret(v87)\\nblock b8(v92:u64,v93:u64,v94:u64,v95:u64,v96:u64,v97:u64,v98:u64)\\n  v99:u64 = const() {\\\"value\\\":0}\\n  v100:bool = compare.eq(v95,v99)\\n  v101:bool = compare.eq(v96,v99)\\n  v102:bool = bool.or(v100,v101)\\n  branch v102 b9(v94,v98) b10(v92,v93,v94,v97,v98)\\nblock b9(v105:u64,v109:u64)\\n  v117:u64 = call(v109,v105) {\\\"function\\\":\\\"addf\\\"}\\n  ret(v117)\\nblock b10(v110:u64,v111:u64,v112:u64,v115:u64,v116:u64)\\n  v118:u64 = const() {\\\"value\\\":0}\\n  v119:bool = compare.eq(v115,v118)\\n  branch v119 b11(v110,v111) b12(v110,v111,v112,v116)\\nblock b11(v120:u64,v121:u64)\\n  v134:u64 = call(v120,v121) {\\\"function\\\":\\\"mulf\\\"}\\n  ret(v134)\\nblock b12(v127:u64,v128:u64,v129:u64,v133:u64)\\n  v135:u64 = const() {\\\"value\\\":23}\\n  v136:u64 = int.shr.checked(v127,v135)\\n  v137:u64 = const() {\\\"value\\\":255}\\n  v138:u64 = bit.and(v136,v137)\\n  v139:u64 = int.shr.checked(v128,v135)\\n  v140:u64 = bit.and(v139,v137)\\n  v141:u64 = int.shr.checked(v129,v135)\\n  v142:u64 = bit.and(v141,v137)\\n  v143:u64 = const() {\\\"value\\\":8388607}\\n  v144:u64 = bit.and(v127,v143)\\n  v145:u64 = bit.and(v128,v143)\\n  v146:u64 = bit.and(v129,v143)\\n  v147:u64 = const() {\\\"value\\\":0}\\n  v148:bool = compare.ne(v138,v147)\\n  branch v148 b13(v129,v133,v138,v140,v142,v144,v145,v146) b14(v129,v133,v140,v142,v144,v145,v146)\\nblock b13(v151:u64,v155:u64,v156:u64,v157:u64,v158:u64,v159:u64,v160:u64,v161:u64)\\n  v175:u64 = const() {\\\"value\\\":8388608}\\n  v176:u64 = bit.or(v159,v175)\\n  jump b15(v151,v155,v156,v157,v158,v176,v160,v161)\\nblock b14(v164:u64,v168:u64,v170:u64,v171:u64,v172:u64,v173:u64,v174:u64)\\n  v177:u64 = const() {\\\"value\\\":1}\\n  jump b15(v164,v168,v177,v170,v171,v172,v173,v174)\\nblock b15(v180:u64,v184:u64,v185:u64,v186:u64,v187:u64,v188:u64,v189:u64,v190:u64)\\n  v191:u64 = const() {\\\"value\\\":0}\\n  v192:bool = compare.ne(v186,v191)\\n  branch v192 b16(v180,v184,v185,v186,v187,v188,v189,v190) b17(v180,v184,v185,v187,v188,v189,v190)\\nblock b16(v195:u64,v199:u64,v200:u64,v201:u64,v202:u64,v203:u64,v204:u64,v205:u64)\\n  v219:u64 = const() {\\\"value\\\":8388608}\\n  v220:u64 = bit.or(v204,v219)\\n  jump b18(v195,v199,v200,v201,v202,v203,v220,v205)\\nblock b17(v208:u64,v212:u64,v213:u64,v215:u64,v216:u64,v217:u64,v218:u64)\\n  v221:u64 = const() {\\\"value\\\":1}\\n  jump b18(v208,v212,v213,v221,v215,v216,v217,v218)\\nblock b18(v224:u64,v228:u64,v229:u64,v230:u64,v231:u64,v232:u64,v233:u64,v234:u64)\\n  v235:u64 = const() {\\\"value\\\":0}\\n  v236:bool = compare.ne(v231,v235)\\n  branch v236 b19(v224,v228,v229,v230,v231,v232,v233,v234) b20(v224,v228,v229,v230,v232,v233,v234)\\nblock b19(v239:u64,v243:u64,v244:u64,v245:u64,v246:u64,v247:u64,v248:u64,v249:u64)\\n  v263:u64 = const() {\\\"value\\\":8388608}\\n  v264:u64 = bit.or(v249,v263)\\n  jump b21(v239,v243,v244,v245,v246,v247,v248,v264)\\nblock b20(v252:u64,v256:u64,v257:u64,v258:u64,v260:u64,v261:u64,v262:u64)\\n  v265:u64 = const() {\\\"value\\\":1}\\n  jump b21(v252,v256,v257,v258,v265,v260,v261,v262)\\nblock b21(v268:u64,v272:u64,v273:u64,v274:u64,v275:u64,v276:u64,v277:u64,v278:u64)\\n  v279:u64 = const() {\\\"value\\\":897}\\n  v280:u64 = int.add.wrap(v273,v279)\\n  v281:u64 = int.add.wrap(v274,v279)\\n  v282:u64 = int.add.wrap(v275,v279)\\n  jump b22(v268,v272,v276,v277,v278,v280,v281,v282)\\nblock b22(v285:u64,v289:u64,v293:u64,v294:u64,v295:u64,v296:u64,v297:u64,v298:u64)\\n  v299:u64 = const() {\\\"value\\\":8388608}\\n  v300:bool = compare.lt(v293,v299)\\n  branch v300 b23(v285,v289,v293,v294,v295,v296,v297,v298) b25(v285,v289,v293,v294,v295,v296,v297,v298)\\nblock b23(v303:u64,v307:u64,v311:u64,v312:u64,v313:u64,v314:u64,v315:u64,v316:u64)\\n  v333:u64 = const() {\\\"value\\\":1}\\n  v334:u64 = int.shl.checked(v311,v333)\\n  v335:u64 = int.sub.wrap(v314,v333)\\n  jump b22(v303,v307,v334,v312,v313,v335,v315,v316)\\nblock b25(v338:u64,v342:u64,v346:u64,v347:u64,v348:u64,v349:u64,v350:u64,v351:u64)\\n  v352:u64 = const() {\\\"value\\\":8388608}\\n  v353:bool = compare.lt(v347,v352)\\n  branch v353 b26(v338,v342,v346,v347,v348,v349,v350,v351) b28(v338,v342,v346,v347,v348,v349,v350,v351)\\nblock b26(v356:u64,v360:u64,v364:u64,v365:u64,v366:u64,v367:u64,v368:u64,v369:u64)\\n  v386:u64 = const() {\\\"value\\\":1}\\n  v387:u64 = int.shl.checked(v365,v386)\\n  v388:u64 = int.sub.wrap(v368,v386)\\n  jump b25(v356,v360,v364,v387,v366,v367,v388,v369)\\nblock b28(v391:u64,v395:u64,v399:u64,v400:u64,v401:u64,v402:u64,v403:u64,v404:u64)\\n  v405:u64 = const() {\\\"value\\\":8388608}\\n  v406:bool = compare.lt(v401,v405)\\n  branch v406 b29(v391,v395,v399,v400,v401,v402,v403,v404) b30(v391,v395,v399,v400,v401,v402,v403,v404)\\nblock b29(v409:u64,v413:u64,v417:u64,v418:u64,v419:u64,v420:u64,v421:u64,v422:u64)\\n  v439:u64 = const() {\\\"value\\\":1}\\n  v440:u64 = int.shl.checked(v419,v439)\\n  v441:u64 = int.sub.wrap(v422,v439)\\n  jump b28(v409,v413,v417,v418,v440,v420,v421,v441)\\nblock b30(v425:u64,v429:u64,v433:u64,v434:u64,v435:u64,v436:u64,v437:u64,v438:u64)\\n  v442:u64 = int.add.wrap(v436,v437)\\n  v443:u64 = const() {\\\"value\\\":1024}\\n  v444:u64 = int.sub.wrap(v442,v443)\\n  v445:u64 = int.mul.wrap(v433,v434)\\n  v446:u64 = const() {\\\"value\\\":10}\\n  v447:u64 = int.shl.checked(v445,v446)\\n  v448:u64 = const() {\\\"value\\\":33}\\n  v449:u64 = int.shl.checked(v435,v448)\\n  v450:bool = compare.ge(v444,v438)\\n  branch v450 b31(v425,v429,v438,v444,v447,v449) b32(v425,v429,v438,v444,v447,v449)\\nblock b31(v453:u64,v457:u64,v466:u64,v467:u64,v468:u64,v469:u64)\\n  v489:u64 = int.sub.wrap(v467,v466)\\n  v490:u64 = call(v469,v489) {\\\"function\\\":\\\"shrjam\\\"}\\n  jump b33(v453,v457,v467,v468,v490)\\nblock b32(v472:u64,v476:u64,v485:u64,v486:u64,v487:u64,v488:u64)\\n  v491:u64 = int.sub.wrap(v485,v486)\\n  v492:u64 = call(v487,v491) {\\\"function\\\":\\\"shrjam\\\"}\\n  jump b33(v472,v476,v485,v492,v488)\\nblock b33(v495:u64,v499:u64,v509:u64,v510:u64,v511:u64)\\n  v512:u64 = const() {\\\"value\\\":2147483648}\\n  v513:u64 = bit.and(v495,v512)\\n  v514:bool = compare.eq(v499,v513)\\n  branch v514 b34(v499,v509,v510,v511) b35(v495,v499,v509,v510,v511)\\nblock b34(v521:u64,v531:u64,v532:u64,v533:u64)\\n  v553:u64 = int.add.wrap(v532,v533)\\n  jump b42(v521,v531,v553)\\nblock b35(v536:u64,v540:u64,v550:u64,v551:u64,v552:u64)\\n  v554:bool = compare.ge(v551,v552)\\n  branch v554 b36(v540,v550,v551,v552) b37(v536,v550,v551,v552)\\nblock b36(v561:u64,v571:u64,v572:u64,v573:u64)\\n  v593:u64 = int.sub.wrap(v572,v573)\\n  jump b38(v561,v571,v593)\\nblock b37(v576:u64,v590:u64,v591:u64,v592:u64)\\n  v594:u64 = int.sub.wrap(v592,v591)\\n  v595:u64 = const() {\\\"value\\\":2147483648}\\n  v596:u64 = bit.and(v576,v595)\\n  jump b38(v596,v590,v594)\\nblock b38(v603:u64,v613:u64,v616:u64)\\n  v617:u64 = const() {\\\"value\\\":0}\\n  v618:bool = compare.eq(v616,v617)\\n  branch v618 b39() b42(v603,v613,v616)\\nblock b39()\\n  v659:u64 = const() {\\\"value\\\":0}\\n  ret(v659)\\nblock b42(v686:u64,v696:u64,v699:u64)\\n  v700:u64 = const() {\\\"value\\\":144115188075855872}\\n  v701:bool = compare.ge(v699,v700)\\n  branch v701 b43(v686,v696,v699) b45(v686,v696,v699)\\nblock b43(v708:u64,v718:u64,v721:u64)\\n  v742:u64 = const() {\\\"value\\\":1}\\n  v743:u64 = call(v721,v742) {\\\"function\\\":\\\"shrjam\\\"}\\n  v744:u64 = int.add.wrap(v718,v742)\\n  jump b42(v708,v744,v743)\\nblock b45(v751:u64,v761:u64,v764:u64)\\n  v765:u64 = const() {\\\"value\\\":72057594037927936}\\n  v766:bool = compare.lt(v764,v765)\\n  branch v766 b46(v751,v761,v764) b47(v751,v761,v764)\\nblock b46(v773:u64,v783:u64,v786:u64)\\n  v807:u64 = const() {\\\"value\\\":1}\\n  v808:u64 = int.shl.checked(v786,v807)\\n  v809:u64 = int.sub.wrap(v783,v807)\\n  jump b45(v773,v809,v808)\\nblock b47(v793:u64,v803:u64,v806:u64)\\n  v810:u64 = const() {\\\"value\\\":30}\\n  v811:u64 = call(v806,v810) {\\\"function\\\":\\\"shrjam\\\"}\\n  v812:u64 = call(v793,v803,v811) {\\\"function\\\":\\\"packf\\\"}\\n  ret(v812)\\nend\\n\"}")
sha=lambda b:hashlib.sha256(b).hexdigest()
def require(ok,message):
 if not ok:raise ValueError(message)
def unwrap(r):
 require(not r.get("isError"),"actual tool result not an error")
 return r.get("structuredContent") or json.loads(next(x["text"]for x in r["content"]if x["type"]=="text"))
def main():
 started=time.monotonic()
 require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
         and sys.version_info[:2]==(3,12),"original isolated CPython3.12")
 raw=HELPER.read_bytes();require(sha(raw)==HELPER_SHA,"whole original composition utility")
 spec=importlib.util.spec_from_file_location("nonlast1300_original_composition_utility",HELPER)
 u=importlib.util.module_from_spec(spec);sys.modules[spec.name]=u
 exec(compile(raw,str(HELPER),"exec",dont_inherit=True,optimize=0),u.__dict__)
 u.OUT=OUT;u.WATCH={}
 OUT.mkdir(parents=True,exist_ok=False)
 u.bind(HELPER,HELPER_SHA);controller=u.bind(Path(__file__).resolve())
 generator_origin=json.loads(u.bind(GENERATOR_ORIGIN))
 require(sha(controller)==generator_origin["derived_sha256"],"whole current source generator")
 restored_generator=controller.decode()
 for edit in reversed(generator_origin["edits"]):
  require(restored_generator.count(edit["after"])==edit["count"],"whole generator inverse occurrence")
  restored_generator=restored_generator.replace(edit["after"],edit["before"])
 require(restored_generator==generator_origin["original_full_source"] and
  restored_generator.encode()==u.bind(Path(generator_origin["original_path"]),generator_origin["original_sha256"]),"entire original generator inverse")
 parent=u.bind(PARENT/"aggregate.hepta",PARENT_SHA)
 parent_proof=json.loads(u.bind(PARENT/"whole-source-derivation.json",PARENT_PROOF))
 parent_report=json.loads(u.bind(PARENT/"report.json",PARENT_REPORT))
 authority=json.loads(u.bind(PARENT/"actual-authority-raw-v1.json",PARENT_AUTHORITY))
 st=unwrap(authority["status_raw_call_tool_result"]);op=unwrap(authority["output_raw_call_tool_result"])
 require(st["job_id"]=="1a2670c22cf-10ced-ac91" and st["state"]=="succeeded" and st["exit_code"]==0
         and st["output_complete"] and st["output_durable"] and op["stdout"]["eof"] and op["stderr"]["eof"]
         and op["stdout"]["size"]==332 and op["stdout"]["next_offset"]==332 and op["stderr"]["size"]==0,
         "actual complete parent source authority")
 require(parent_report["source_sha256"]==PARENT_SHA and parent_report["functions"]==1299
         and parent_report["physical_units"]==26 and parent_report["whole_parent_byte_inverse"] and parent_report["whole_three_composed_parent_inverses"],
         "exact completed parent source report")
 build=u.module(PARENT/"build.py",u.BUILD,"nonlast1300_original_owners_build")
 original=u.module(TOOLS/"build.py",u.ORIGINAL_BUILD,"nonlast1300_original_global_build")
 require(build.LIMITS==original.LIMITS and build.COMPILER==original.COMPILER
         and build.LINKER==original.LINKER and build.INSPECTOR==original.INSPECTOR,"original limits/toolchain")
 parsed=build.parse_source(parent);bodies=u.dissect(parent,1299)["bodies"]
 require(parsed["definitions"]==bodies,"independent and original full parser agree")
 changes={};candidate=parent
 for name,row in CODE["changed"].items():
  before,after=row["before"].encode(),row["after"].encode()
  require(bodies[name]==before and before.splitlines()[0]==after.splitlines()[0],"complete old body and unchanged ABI "+name)
  operations=[];rebuilt=bytearray()
  for tag,i,j,k,l in difflib.SequenceMatcher(a=before,b=after,autojunk=False).get_opcodes():
   rebuilt.extend(after[k:l]);operations.append(dict(tag=tag,old_start=i,old_end=j,new_start=k,new_end=l,before_hex=before[i:j].hex(),after_hex=after[k:l].hex()))
  require(bytes(rebuilt)==after,"whole changed-function forward bytes")
  restored_body=b"".join(bytes.fromhex(x["before_hex"])for x in operations)
  require(restored_body==before,"whole changed-function inverse bytes")
  candidate=u.once(candidate,before,after)
  changes[name]=dict(before=row["before"],after=row["after"],before_sha256=sha(before),after_sha256=sha(after),operations=operations)
 added={name:dict(body=body,sha256=sha(body.encode()))for name,body in CODE["added"].items()}
 require(all(name not in bodies for name in added),"one truly new nonlast helper")
 for name,row in added.items():candidate+=row["body"].encode()
 restored=candidate
 for name,row in reversed(list(added.items())):restored=u.once(restored,row["body"].encode(),b"")
 for name,row in reversed(list(changes.items())):restored=u.once(restored,row["after"].encode(),row["before"].encode())
 require(restored==parent,"whole1299 immediate-parent inverse including every separator")
 child=build.parse_source(candidate);parts=u.dissect(candidate,1300)["bodies"]
 require(child["definitions"]==parts,"independent and original child parser agree")
 require(all(child["signatures"][n]==parsed["signatures"][n]for n in bodies),"all existing signatures/effects unchanged")
 require(set(parts)==set(bodies)|set(added),"complete function census")
 require({n for n in bodies if bodies[n]!=parts[n]}==set(changes),"only the one complete declared body changed")
 require(all(parts[n]==bodies[n]for n in bodies if n not in changes),"all1298 other whole bodies unchanged")
 require(parts["native_softmax_backward_map_f32"]==CODE["whole_clone_origin_map"].encode(),"whole map clone origin")
 require(parts["fmaf"]==CODE["fmaf_source"].encode()and sha(parts["fmaf"])=="b831013b4f0efb0e617dcb31820d90cf50547a1b5e080fca2735c0880ad77807","complete original finite FMA algorithm unchanged")
 helpers={"native_softmax_exact_mul":"82b00bda5f5f8b905ebbcb775551abc3788c241414e4ce7c2a526faaaa7d6d31",
          "native_softmax_exact_sub":"3b17dc953d91425378409b9bd5a969eb3686cdebaf40db3384e0880caf4400b8",
          "native_softmax_backward_add_f32":"8956fbfe0b1d177baefaf8908f6884fe915b8854a96d0e830dccc1af0199bcff"}
 for n,pin in helpers.items():require(sha(parts[n])==pin,"whole existing private helper unchanged "+n)
 serial_asm=u.bind(BASE/"softmax-fixed-avx2-backward-nonlast-entry-v1/kernel-33.asm","e3c6ef25921dd6cd44b751e39ed64794c51ca8a0c9d2840a9d37a8b85b138cee")
 serial_report=json.loads(u.bind(BASE/"softmax-fixed-avx2-backward-nonlast-entry-v1/report.json","346016c0b1ac0b536932a4b7b9e9d2e165d32b20cf7028d9d036d769f270ee27"))
 serial_authority=json.loads(u.bind(BASE/"softmax-fixed-avx2-backward-nonlast-entry-v1/actual-authority-raw-v1.json","5bbdcf12200d75eb5afec1e053564da08951218d8178858fc9abbc5df1bde8e1"))
 require(serial_report["actual_softmax_avx2_entry"]["address"]==0x7252260 and serial_report["actual_softmax_avx2_entry"]["size"]==8626 and serial_report["library"]["sha256"]=="afe839bc112b41f97b82776675a0fc44425f7d755c58db700fe75efee0a36170","fixed complete nonlast library dispatch identity")
 expected_instructions={
  "72533b5":"vmovups ymm0,YMMWORD PTR [rcx+rdx*4]",
  "72533ba":"vfmadd132ps ymm0,ymm4,YMMWORD PTR [rax+rdx*4]",
  "7253475":"vmovups xmm0,XMMWORD PTR [r15+rdx*4]",
  "7253481":"vfmadd132ps xmm0,xmm1,XMMWORD PTR [r11+rdx*4]",
  "72534a5":"vmovss xmm0,DWORD PTR [rcx+rdi*4]",
  "72534ba":"vfmadd132ss xmm0,xmm6,DWORD PTR [rax+rdi*4]",
  "72534d3":"vmovss xmm0,DWORD PTR [rcx+rdx*1+0x4]",
  "72534e2":"vfmadd132ss xmm0,xmm7,DWORD PTR [rax+rdx*1+0x4]",
  "72534f8":"vmovss xmm0,DWORD PTR [rax+rdx*1+0x8]",
  "7253502":"vfmadd132ss xmm0,xmm1,DWORD PTR [rcx+rdx*1+0x8]",
  "72535c5":"vsubps ymm0,ymm5,YMMWORD PTR [rbx+rdi*4]",
  "72535ca":"vmulps ymm0,ymm0,YMMWORD PTR [rcx+rdi*4]"}
 for address,insn in expected_instructions.items():
  rows=[x for x in serial_asm.decode().splitlines()if x.strip().startswith(address+":")]
  require(len(rows)==1 and insn in rows[0],"complete nonlast instruction "+address)
 fma_report=json.loads(u.bind(BASE/"softmax-fixed-avx2-fma132-nan-order-v1/report.json","bc62271bcde954d3ce4ae226642f4d1ab71871552994e918a608758025400284"))
 fma_authority=json.loads(u.bind(BASE/"softmax-fixed-avx2-fma132-nan-order-v1/actual-authority-raw-v1.json","cac33bb4a128ade7f172d0ec03324fd46f286cb1ac1397591cd5a1f3f080e278"))
 fma_words=u.bind(BASE/"softmax-fixed-avx2-fma132-nan-order-v1/instruction-only-execution.stdout","e62ae909ef865a443ed446ff09948199a9f396444e5df46a49997762202c427c")
 require(fma_report["instruction_results"]["triples"]==2744 and fma_report["instruction_results"]["all_nan_priorities"]==[[0,1,2]]
         and fma_report["instruction_results"]["generated_invalid_words"]==[0xffc00000]and len(fma_words.splitlines())==2744,"all actual FMA132 words and classified domain")
 for evidence,job in[(serial_authority,"1a267135cc2-10ced-acf4"),(fma_authority,"1a2670979f5-10ced-ac70")]:
  if job=="1a267135cc2-10ced-acf4":actual_status=unwrap(evidence["status"]);actual_output=unwrap(evidence["output"])
  else:actual_status=unwrap(evidence["status_raw_call_tool_result"]);actual_output=unwrap(evidence["output_raw_call_tool_result"])
  require(actual_status["job_id"]==job and actual_status["state"]=="succeeded"and actual_status["exit_code"]==0
          and actual_status["output_complete"]and actual_status["output_durable"]and actual_status["terminal_publication_confirmed"]
          and not actual_status["cancelled"]and not actual_status["timed_out"]
          and actual_output["stdout"]["eof"]and actual_output["stderr"]["eof"]and actual_output["stderr"]["size"]==0,"complete original ISA diagnostic authority")
 require(parent_proof["source_sha256"]==PARENT_SHA and parent_proof["functions"]==1299,"complete immediate serial proof identity")
 immediate_parent_restored=restored
 for name,row in reversed(list(parent_proof["added_helpers"].items())):
  body=row["body"].encode();require(sha(body)==row["sha256"],"whole serial ancestor helper")
  restored=u.once(restored,body,b"")
 for name,row in reversed(list(parent_proof["complete_changes"].items())):
  before,after=row["before"].encode(),row["after"].encode()
  require(sha(before)==row["before_sha256"] and sha(after)==row["after_sha256"],"whole serial ancestor function")
  require(b"".join(bytes.fromhex(x["before_hex"]) for x in row["operations"])==before and b"".join(bytes.fromhex(x["after_hex"]) for x in row["operations"])==after,"entire serial original function inverse")
  restored=u.once(restored,after,before)
 require(restored==u.bind(ORDER/"aggregate.hepta",ORDER_SHA),"whole serial bc06 to order7f inverse")
 parent_proof=json.loads(u.bind(ORDER/"whole-source-derivation.json",ORDER_PROOF))
 require(parent_proof["source_sha256"]==ORDER_SHA and parent_proof["functions"]==1296,"complete original order proof identity")
 order_before=parent_proof["original_function"].encode();order_after=parent_proof["derived_function"].encode()
 require(sha(order_before)==parent_proof["original_function_sha256"] and sha(order_after)==parent_proof["derived_function_sha256"],"whole order ancestor bodies")
 order_derived=order_before
 for edit in parent_proof["edits"]:require(edit["count"]==1,"one original order edit");order_derived=u.once(order_derived,edit["before"].encode(),edit["after"].encode())
 require(order_derived==order_after,"whole original order function edits")
 vector=u.once(restored,order_after,order_before)
 require(vector==u.bind(VECTOR/"aggregate.hepta",VECTOR_SHA),"whole order7f to vector2423 inverse")
 vector_proof=json.loads(u.bind(VECTOR/"whole-source-derivation.json",VECTOR_PROOF))
 require(vector_proof["source_sha256"]==VECTOR_SHA and vector_proof["functions"]==1296,"complete vector proof identity")
 helper=vector_proof["added_helper"]["body"].encode()
 require(sha(helper)==vector_proof["added_helper"]["sha256"],"complete vector helper")
 scalar=u.once(vector,helper,b"")
 for name,row in reversed(list(vector_proof["complete_changes"].items())):
  before,after=row["before"].encode(),row["after"].encode()
  require(sha(before)==row["before_sha256"] and sha(after)==row["after_sha256"],"whole vector ancestor body "+name)
  derived=before
  for a,b in row["edits"]:derived=u.once(derived,a.encode(),b.encode())
  require(derived==after,"full vector ancestor literal edits "+name)
  scalar=u.once(scalar,after,before)
 require(scalar==u.bind(SCALAR/"aggregate.hepta",SCALAR_SHA),"whole vector2423 to scalar1d88 inverse")
 scalar_proof=json.loads(u.bind(SCALAR/"whole-source-derivation.json",SCALAR_PROOF))
 a,b=scalar_proof["original_function"].encode(),scalar_proof["derived_function"].encode()
 require(sha(a)==scalar_proof["original_function_sha256"] and sha(b)==scalar_proof["derived_function_sha256"],"complete scalar ancestor function")
 scalar_body=a
 for row in scalar_proof["edits"]:
  require(row["count"]==1,"original scalar edit count")
  scalar_body=u.once(scalar_body,row["before"].encode(),row["after"].encode())
 require(scalar_body==b,"whole scalar ancestor literal edits")
 composed=u.once(scalar,b,a)
 require(composed==u.bind(COMPOSED/"aggregate.hepta",COMPOSED_SHA),"whole scalar1d88 to composedaae68 inverse")
 composed_proof=json.loads(u.bind(COMPOSED/"whole-parent-inverses.json",COMPOSED_PROOF))
 parent_restorations=[]
 for recipe in composed_proof["parents"]:
  recovered=u.restore(composed,recipe);physical=u.bind(Path(recipe["source_path"]),recipe["sha256"])
  require(recovered==physical,"complete composed-parent inverse "+recipe["name"])
  parent_restorations.append(dict(name=recipe["name"],path=recipe["source_path"],bytes=len(physical),
                                  sha256=sha(physical),whole_bytes_equal=True))
 owners=u.bind(PARENT/"owners.hepta",u.OWNERS);step=u.bind(PARENT/"step_impl.hepta",u.STEP)
 rng=u.bind(TOOLS/"source/units/rng03.hepta",u.RNG)
 u.emit("aggregate.hepta",candidate)
 for name,row in changes.items():u.emit("before/"+name+".hepta",row["before"].encode());u.emit("after/"+name+".hepta",row["after"].encode())
 for name,row in added.items():u.emit("added/"+name+".hepta",row["body"].encode())
 u.emit("clone-origin/native_softmax_backward_map_f32.hepta",CODE["whole_clone_origin_map"].encode())
 u.emit("unchanged/fmaf.hepta",parts["fmaf"])
 u.emit("restored-parent1299.hepta",immediate_parent_restored);u.emit("restored-order1296.hepta",restored);u.emit("restored-vector1296.hepta",vector)
 u.emit("restored-scalar1295.hepta",scalar);u.emit("restored-composed1295.hepta",composed)
 for name,raw in [("owners.hepta",owners),("step_impl.hepta",step),("build.py",u.bind(PARENT/"build.py",u.BUILD)),
                  ("partition.py",u.bind(TOOLS/"partition.py",u.PARTITION)),("derive_source.py",controller)]:
  u.emit(name,raw)
 alpha=u.module(TOOLS/"integrated_activation1119_ssa/alpha.py",u.ALPHA,"nonlast1300_original_alpha")
 provider=u.module(TOOLS/"integrated_activation1119_ssa/project.py",u.PROVIDER,"nonlast1300_original_signatures")
 support={};sigs=provider.signatures(parts,support)
 for path,raw in support.items():require(u.bind(path,sha(raw))==raw,"all signature support bytes")
 for raw in (owners,rng):
  for n,(params,results,effects)in build.parse_source(raw,unit=True)["signatures"].items():
   expected=(tuple(x.decode()for x in params),tuple(x.decode()for x in results))
   require(n not in sigs or sigs[n]==expected,"unchanged complete support ABI "+n)
 audits=[]
 for n,body in parts.items():
  alpha.audit(body,sigs,True);fn=alpha.parse(body,sigs)
  maximum=max(len(block["parameters"])for block in fn["blocks"])
  require(maximum<=build.LIMITS["parameters"]==16,"original block parameter ceiling")
  audits.append(dict(name=n,bytes=len(body),sha256=sha(body),blocks=len(fn["blocks"]),maximum_block_parameters=maximum))
 u.save("all-function-ssa.json",audits)
 partition=u.module(TOOLS/"partition.py",u.PARTITION,"nonlast1300_original_partition")
 require(partition.build.LIMITS==build.LIMITS,"original partition limits");partition.build=build
 units=partition.partition(candidate,rng,owners,"softmax_nonlast1300")
 require(len(units)==26,"unchanged26 physical units")
 manifest=dict(schema="heptatorch.complete-runtime-source.v1",name="softmax-nonlast-avx21300-source-v1",
               runtime=dict(path="runtime.hepta",sha256=sha(candidate),
                            **{k:child[k]for k in ("functions","blocks","instructions")}),units=[])
 u.emit("partition/runtime.hepta",candidate)
 for name,raw in units:
  path="units/"+name+".hepta";u.emit("partition/"+path,raw)
  manifest["units"].append(dict(name=name,path=path,sha256=sha(raw)))
 u.save("partition/manifest.json",manifest)
 actual,checked,summary=build.check_sources(manifest,OUT/"partition",u.bind)
 require(actual==candidate and len(checked)==26,"original complete source/partition reader")
 diagnosis=u.bind(BASE/"softmin-serial1299-case428-first-gradient-readonly-v1/report.json",
                  "230db3a380c23241f57c42209e7d370cba586905a142f8118c6a47977e54df27")
 u.emit("original-failure-case428.json",diagnosis)
 require(parts["back_softmax_group"].split(b"block b4(")[0]==bodies["back_softmax_group"].split(b"block b4(")[0] and parts["back_softmax_group"].split(b"block b6(")[1]==bodies["back_softmax_group"].split(b"block b6(")[1],"all group blocks outside nonlast op20 b4 unchanged")
 require(parts["native_softmax_exact_fma132"]==bodies["native_softmax_exact_fma132"] and sha(parts["native_softmax_exact_fma132"])=="5cb618c107512e28d1ea58232ac47a360b8431702b86435e0dc262ec9a78ba6e","existing FMA132 entire body unchanged")
 proof=dict(schema="heptatorch.nonlast-avx2-softmax1300.complete-source-inverse.v1",
            source_sha256=sha(candidate),parent_source_sha256=PARENT_SHA,functions=1300,
            complete_changes=changes,added_helpers=added,whole_parent_byte_inverse=True,all1298_other_bodies_unchanged=True,
            whole_three_composed_parent_inverses=parent_restorations,
            parent_proof_path=str(PARENT/"whole-source-derivation.json"),parent_proof_sha256=PARENT_PROOF,
            whole_serial_parent_inverse=True,order_source_sha256=ORDER_SHA,order_proof_path=str(ORDER/"whole-source-derivation.json"),order_proof_sha256=ORDER_PROOF,
            lastdim_all_bodies_unchanged=True,nonlast_accumulation_fused=True,
            whole_vector_parent_inverse=True,vector_source_sha256=VECTOR_SHA,
            vector_proof_path=str(VECTOR/"whole-source-derivation.json"),vector_proof_sha256=VECTOR_PROOF,
            whole_scalar_parent_inverse=True,scalar_source_sha256=SCALAR_SHA,
            scalar_proof_path=str(SCALAR/"whole-source-derivation.json"),scalar_proof_sha256=SCALAR_PROOF,
            whole_composed_parent_inverse=True,composed_source_sha256=COMPOSED_SHA,
            composed_proof_path=str(COMPOSED/"whole-parent-inverses.json"),composed_proof_sha256=COMPOSED_PROOF,
            scalar_softmax_unchanged=True,logsoftmax_original_mapping_and_arithmetic_preserved=True,
            short_vector_mapping_and_addition_preserved=True,global_arithmetic_unchanged=True,
            finite_tail_uses_existing_full_fmaf_sha256=sha(parts["fmaf"]),
            fixed_serial_machine_instructions=expected_instructions,fixed_serial_library_sha256=serial_report["library"]["sha256"],
            fixed_machine_isa_observation=fma_report["instruction_results"],
            nonlast_full8_operands=["grad","Saved","accumulator"],nonlast_tail4_operands=["Saved","grad","accumulator"],
            nonlast_scalar_tail_operands=[["grad","Saved","accumulator"],["grad","Saved","accumulator"],["Saved","grad","accumulator"]],
            operand_domain="actual inner_size modulo8 with chunks aligned8; no case index branches",
            all_existing_ABI_effects_unchanged=True,existing_private_helpers=helpers,no_native_qualification_transfer=True)
 u.save("whole-source-derivation.json",proof)
 for path,raw in list(u.WATCH.items()):require(u.bind(path,sha(raw))==raw,"all original inputs unchanged")
 u.save("input-inventory.json",{str(path):dict(bytes=len(raw),sha256=sha(raw))for path,raw in u.WATCH.items()})
 report=dict(status="PASS_NONLAST_AVX2_SOFTMAX1300_SOURCE_INVERSE_SSA_PARTITION_ONLY",
             source_sha256=sha(candidate),source_bytes=len(candidate),parent_source_sha256=PARENT_SHA,
             functions=1300,blocks=child["blocks"],instructions=child["instructions"],physical_units=len(units),
             changed_complete_functions=list(changes),unchanged_complete_functions=1298,
             new_private_helpers=list(added),scalar_softmax_unchanged=True,
             logsoftmax_original_mapping_and_arithmetic_preserved=True,short_vector_mapping_and_addition_preserved=True,
             whole_parent_byte_inverse=True,whole_vector_parent_inverse=True,whole_scalar_parent_inverse=True,whole_composed_parent_inverse=True,
             whole_three_composed_parent_inverses=True,original_finite_fmaf_body_unchanged=True,
             fixed_serial_isa_observations_bound=True,lastdim_all_bodies_unchanged=True,nonlast_accumulation_fused=True,whole_serial_parent_inverse=True,
             original_limits=build.LIMITS,partition_summary=summary,all_inputs_unchanged=True,
             original_sources_modified=False,reference_executed=False,interpreter_executed=False,
             compiler_executed=False,native_executed=False,whole800_source_seal=False,two_cold_qualification=False,
             parent_native_results_transferred=False,full_pytorch_rewrite_complete=False,
             seconds=time.monotonic()-started)
 u.save("report.json",report)
 print(json.dumps({k:report[k]for k in("status","source_sha256","functions","physical_units","changed_complete_functions","native_executed")},sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  if OUT.exists()and not(OUT/"failure.json").exists():
   with(OUT/"failure.json").open("xb")as stream:
    stream.write((json.dumps(dict(status="FAIL",traceback=traceback.format_exc(),
                                  original_sources_modified=False,native_executed=False),indent=2)+"\n").encode())
  raise
