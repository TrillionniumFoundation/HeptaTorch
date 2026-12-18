from functools import lru_cache
@lru_cache(maxsize=None)
def native_softmax_exact_div(v0,v1):
    pc='entry'
    while True:
        if pc=='entry':
            v10 = 2147483647
            v11 = (v0&v10)
            v12 = 2139095040
            v13 = (v11>v12)
            if v13:
                v2, = v0,
                pc='nan_left'
                continue
            else:
                v3,v4 = v0,v1
                pc='right'
                continue
        if pc=='nan_left':
            v14 = 4194304
            v15 = (v2|v14)
            return v15
        if pc=='right':
            v16 = 2147483647
            v17 = (v4&v16)
            v18 = 2139095040
            v19 = (v17>v18)
            if v19:
                v5, = v4,
                pc='nan_right'
                continue
            else:
                v6,v7 = v3,v4
                pc='ordinary'
                continue
        if pc=='nan_right':
            v20 = 4194304
            v21 = (v5|v20)
            return v21
        if pc=='ordinary':
            v22 = 2147483647
            v23 = (v6&v22)
            v24 = (v7&v22)
            v25 = 2139095040
            v26 = 0
            v27 = (v23==v26)
            v28 = (v24==v26)
            v29 = (v27 and v28)
            v30 = (v23==v25)
            v31 = (v24==v25)
            v32 = (v30 and v31)
            v33 = (v29 or v32)
            if v33:
                pc='invalid'
                continue
            else:
                v8,v9 = v6,v7
                pc='calculate'
                continue
        if pc=='invalid':
            v34 = 4290772992
            return v34
        if pc=='calculate':
            v35 = divf(v8,v9)
            return v35
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def divf(v0,v1):
    pc='b0'
    while True:
        if pc=='b0':
            v2 = 4294967295
            v3 = (v0&v2)
            v4 = (v1&v2)
            v5 = (v3^v4)
            v6 = 2147483648
            v7 = (v5&v6)
            v8 = 2147483647
            v9 = (v3&v8)
            v10 = (v4&v8)
            v11 = 2139095040
            v12 = (v9>v11)
            v13 = (v10>v11)
            v14 = (v12 or v13)
            if v14:
                pc='b1'
                continue
            else:
                v20,v21,v22,v23,v24 = v3,v4,v7,v9,v10
                pc='b2'
                continue
        if pc=='b1':
            v25 = 2143289344
            return v25
        if pc=='b2':
            v26 = 2139095040
            v27 = (v23==v26)
            if v27:
                v30,v32 = v22,v24
                pc='b3'
                continue
            else:
                v33,v34,v35,v36,v37 = v20,v21,v22,v23,v24
                pc='b4'
                continue
        if pc=='b3':
            v38 = 2139095040
            v39 = (v32==v38)
            v40 = 2143289344
            v41 = (v30|v38)
            v42 = (v40 if v39 else v41)
            return v42
        if pc=='b4':
            v43 = 2139095040
            v44 = (v37==v43)
            if v44:
                v47, = v35,
                pc='b5'
                continue
            else:
                v50,v51,v52,v53,v54 = v33,v34,v35,v36,v37
                pc='b6'
                continue
        if pc=='b5':
            return v47
        if pc=='b6':
            v55 = 0
            v56 = (v54==v55)
            if v56:
                v59,v60 = v52,v53
                pc='b7'
                continue
            else:
                v62,v63,v64,v65 = v50,v51,v52,v53
                pc='b8'
                continue
        if pc=='b7':
            v67 = 0
            v68 = (v60==v67)
            v69 = 2143289344
            v70 = 2139095040
            v71 = (v59|v70)
            v72 = (v69 if v68 else v71)
            return v72
        if pc=='b8':
            v73 = 0
            v74 = (v65==v73)
            if v74:
                v77, = v64,
                pc='b9'
                continue
            else:
                v80,v81,v82 = v62,v63,v64
                pc='b10'
                continue
        if pc=='b9':
            return v77
        if pc=='b10':
            v85 = 23
            v86 = checked_shr(v80,v85)
            v87 = 255
            v88 = (v86&v87)
            v89 = checked_shr(v81,v85)
            v90 = (v89&v87)
            v91 = 8388607
            v92 = (v80&v91)
            v93 = (v81&v91)
            v94 = 0
            v95 = (v88!=v94)
            if v95:
                v98,v101,v102,v103,v104 = v82,v88,v90,v92,v93
                pc='b11'
                continue
            else:
                v107,v111,v112,v113 = v82,v90,v92,v93
                pc='b12'
                continue
        if pc=='b11':
            v114 = 8388608
            v115 = (v103|v114)
            v119,v122,v123,v124,v125 = v98,v101,v102,v115,v104
            pc='b13'
            continue
        if pc=='b12':
            v116 = 1
            v119,v122,v123,v124,v125 = v107,v116,v111,v112,v113
            pc='b13'
            continue
        if pc=='b13':
            v126 = 0
            v127 = (v123!=v126)
            if v127:
                v130,v133,v134,v135,v136 = v119,v122,v123,v124,v125
                pc='b14'
                continue
            else:
                v139,v142,v144,v145 = v119,v122,v124,v125
                pc='b15'
                continue
        if pc=='b14':
            v146 = 8388608
            v147 = (v136|v146)
            v151,v154,v155,v156,v157 = v130,v133,v134,v135,v147
            pc='b16'
            continue
        if pc=='b15':
            v148 = 1
            v151,v154,v155,v156,v157 = v139,v142,v148,v144,v145
            pc='b16'
            continue
        if pc=='b16':
            v158 = 897
            v159 = ((v154+v158)&MASK)
            v160 = ((v155+v158)&MASK)
            v163,v168,v169,v170,v171 = v151,v156,v157,v159,v160
            pc='b17'
            continue
        if pc=='b17':
            v172 = 8388608
            v173 = (v168<v172)
            if v173:
                v176,v181,v182,v183,v184 = v163,v168,v169,v170,v171
                pc='b18'
                continue
            else:
                v201,v206,v207,v208,v209 = v163,v168,v169,v170,v171
                pc='b20'
                continue
        if pc=='b18':
            v196 = 1
            v197 = checked_shl(v181,v196)
            v198 = ((v183-v196)&MASK)
            v163,v168,v169,v170,v171 = v176,v197,v182,v198,v184
            pc='b17'
            continue
        if pc=='b20':
            v210 = 8388608
            v211 = (v207<v210)
            if v211:
                v214,v219,v220,v221,v222 = v201,v206,v207,v208,v209
                pc='b21'
                continue
            else:
                v225,v230,v231,v232,v233 = v201,v206,v207,v208,v209
                pc='b22'
                continue
        if pc=='b21':
            v234 = 1
            v235 = checked_shl(v220,v234)
            v236 = ((v222-v234)&MASK)
            v201,v206,v207,v208,v209 = v214,v219,v235,v221,v236
            pc='b20'
            continue
        if pc=='b22':
            v237 = 1024
            v238 = ((v232+v237)&MASK)
            v239 = ((v238-v233)&MASK)
            v240 = (v230<v231)
            if v240:
                v243,v248,v249,v252 = v225,v230,v231,v239
                pc='b23'
                continue
            else:
                v270,v275,v276,v279 = v225,v230,v231,v239
                pc='b25'
                continue
        if pc=='b23':
            v265 = 1
            v266 = checked_shl(v248,v265)
            v267 = ((v252-v265)&MASK)
            v270,v275,v276,v279 = v243,v266,v249,v267
            pc='b25'
            continue
        if pc=='b25':
            v280 = 26
            v281 = checked_shl(v275,v280)
            v282 = checked_div(v281,v276)
            v283 = checked_rem(v281,v276)
            v284 = 0
            v285 = (v283!=v284)
            v286 = 1
            v287 = (v282|v286)
            v288 = (v287 if v285 else v282)
            v289 = packf(v270,v279,v288)
            return v289
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def packf(v0,v1,v2):
    pc='b0'
    while True:
        if pc=='b0':
            v3 = 0
            v4 = (v2==v3)
            if v4:
                v5, = v0,
                pc='b1'
                continue
            else:
                v11,v12,v13 = v0,v1,v2
                pc='b3'
                continue
        if pc=='b1':
            return v5
        if pc=='b3':
            v14 = 134217728
            v15 = (v13>=v14)
            if v15:
                v16,v17,v18 = v11,v12,v13
                pc='b4'
                continue
            else:
                v25,v26,v27 = v11,v12,v13
                pc='b6'
                continue
        if pc=='b4':
            v22 = 1
            v23 = shrjam(v18,v22)
            v24 = ((v17+v22)&MASK)
            v11,v12,v13 = v16,v24,v23
            pc='b3'
            continue
        if pc=='b6':
            v28 = 67108864
            v29 = (v27<v28)
            if v29:
                v30,v31,v32 = v25,v26,v27
                pc='b7'
                continue
            else:
                v33,v34,v35 = v25,v26,v27
                pc='b8'
                continue
        if pc=='b7':
            v36 = 1
            v37 = checked_shl(v32,v36)
            v38 = ((v31-v36)&MASK)
            v25,v26,v27 = v30,v38,v37
            pc='b6'
            continue
        if pc=='b8':
            v39 = 898
            v40 = (v34<v39)
            if v40:
                v41,v42,v43 = v33,v34,v35
                pc='b9'
                continue
            else:
                v50,v51,v52 = v33,v34,v35
                pc='b11'
                continue
        if pc=='b9':
            v47 = 898
            v48 = ((v47-v42)&MASK)
            v49 = shrjam(v43,v48)
            v50,v51,v52 = v41,v47,v49
            pc='b11'
            continue
        if pc=='b11':
            v53 = 7
            v54 = (v52&v53)
            v55 = 3
            v56 = checked_shr(v52,v55)
            v57 = 4
            v58 = (v54>v57)
            v59 = (v54==v57)
            v60 = 1
            v61 = (v56&v60)
            v62 = 0
            v63 = (v61!=v62)
            v64 = (v59 and v63)
            v65 = (v58 or v64)
            v66 = ((v56+v60)&MASK)
            v67 = (v66 if v65 else v56)
            v68 = 16777216
            v69 = (v67>=v68)
            if v69:
                v70,v71,v74 = v50,v51,v67
                pc='b12'
                continue
            else:
                v83,v84,v87 = v50,v51,v67
                pc='b14'
                continue
        if pc=='b12':
            v80 = 1
            v81 = checked_shr(v74,v80)
            v82 = ((v71+v80)&MASK)
            v83,v84,v87 = v70,v82,v81
            pc='b14'
            continue
        if pc=='b14':
            v88 = 1152
            v89 = (v84>=v88)
            if v89:
                v90, = v83,
                pc='b15'
                continue
            else:
                v95,v96,v99 = v83,v84,v87
                pc='b16'
                continue
        if pc=='b15':
            v100 = 2139095040
            v101 = (v90|v100)
            return v101
        if pc=='b16':
            v102 = 8388608
            v103 = (v99>=v102)
            if v103:
                v104,v105,v108 = v95,v96,v99
                pc='b17'
                continue
            else:
                v109,v113 = v95,v99
                pc='b18'
                continue
        if pc=='b17':
            v114 = 897
            v115 = ((v105-v114)&MASK)
            v116 = 23
            v117 = checked_shl(v115,v116)
            v118 = (v104|v117)
            v119 = 8388607
            v120 = (v108&v119)
            v121 = (v118|v120)
            return v121
        if pc=='b18':
            v122 = (v109|v113)
            return v122
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def shrjam(v0,v1):
    pc='b0'
    while True:
        if pc=='b0':
            v2 = 0
            v3 = (v1==v2)
            if v3:
                v4, = v0,
                pc='b1'
                continue
            else:
                v6,v7 = v0,v1
                pc='b2'
                continue
        if pc=='b1':
            return v4
        if pc=='b2':
            v8 = 64
            v9 = (v7>=v8)
            if v9:
                v10, = v6,
                pc='b3'
                continue
            else:
                v12,v13 = v6,v7
                pc='b4'
                continue
        if pc=='b3':
            v14 = 0
            v15 = (v10!=v14)
            v16 = 1
            v17 = (v16 if v15 else v14)
            return v17
        if pc=='b4':
            v18 = checked_shr(v12,v13)
            v19 = 1
            v20 = checked_shl(v19,v13)
            v21 = ((v20-v19)&MASK)
            v22 = (v12&v21)
            v23 = 0
            v24 = (v22!=v23)
            v25 = (v19 if v24 else v23)
            v26 = (v18|v25)
            return v26
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def classnll3410_batch_mask(start_count,start_level):
    pc='start'
    while True:
        if pc=='start':
            v1 = 1
            v2 = ((start_count-v1)&MASK)
            v3 = 0
            bits_left,bits_level,bits_bits = v2,start_level,v3
            pc='bits'
            continue
        if pc=='bits':
            v4 = 0
            v5 = (bits_left>v4)
            if v5:
                shift_left,shift_level,shift_bits = bits_left,bits_level,bits_bits
                pc='shift'
                continue
            else:
                mask_level,mask_bits = bits_level,bits_bits
                pc='mask'
                continue
        if pc=='shift':
            v6 = 1
            v7 = checked_shr(shift_left,v6)
            v8 = 1
            v9 = ((shift_bits+v8)&MASK)
            bits_left,bits_level,bits_bits = v7,shift_level,v9
            pc='bits'
            continue
        if pc=='mask':
            v10 = 8
            v11 = checked_div(mask_bits,v10)
            v12 = 4
            v13 = (v11<v12)
            v14 = 4
            v15 = (v14 if v13 else v11)
            v16 = 1
            v17 = checked_shl(v16,v15)
            v18 = 1
            v19 = ((v17-v18)&MASK)
            v20 = ((mask_level*v15)&MASK)
            v21 = checked_shl(v19,v20)
            return v21
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def fromu(v0):
    pc='b0'
    while True:
        if pc=='b0':
            v1 = 0
            v2 = (v0==v1)
            if v2:
                pc='b1'
                continue
            else:
                v4, = v0,
                pc='b2'
                continue
        if pc=='b1':
            v5 = 0
            return v5
        if pc=='b2':
            v6 = 0
            v7,v8,v9 = v4,v6,v4
            pc='b3'
            continue
        if pc=='b3':
            v10 = 1
            v11 = (v9>v10)
            if v11:
                v12,v13,v14 = v7,v8,v9
                pc='b4'
                continue
            else:
                v15,v16 = v7,v8
                pc='b5'
                continue
        if pc=='b4':
            v18 = 1
            v19 = checked_shr(v14,v18)
            v20 = ((v13+v18)&MASK)
            v7,v8,v9 = v12,v20,v19
            pc='b3'
            continue
        if pc=='b5':
            v21 = 0
            v22 = 26
            v23 = (v16>v22)
            if v23:
                v24,v25 = v15,v16
                pc='b6'
                continue
            else:
                v28,v29 = v15,v16
                pc='b7'
                continue
        if pc=='b6':
            v32 = 26
            v33 = ((v25-v32)&MASK)
            v34 = shrjam(v24,v33)
            v39,v41 = v25,v34
            pc='b8'
            continue
        if pc=='b7':
            v35 = 26
            v36 = ((v35-v29)&MASK)
            v37 = checked_shl(v28,v36)
            v39,v41 = v29,v37
            pc='b8'
            continue
        if pc=='b8':
            v42 = 0
            v43 = 1024
            v44 = ((v43+v39)&MASK)
            v45 = packf(v42,v44,v41)
            return v45
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def ltf(v0,v1):
    pc='b0'
    while True:
        if pc=='b0':
            v2 = 4294967295
            v3 = (v0&v2)
            v4 = (v1&v2)
            v5 = 2147483647
            v6 = (v3&v5)
            v7 = (v4&v5)
            v8 = 2139095040
            v9 = (v6>v8)
            v10 = (v7>v8)
            v11 = (v9 or v10)
            if v11:
                pc='b1'
                continue
            else:
                v16,v17,v18,v19 = v3,v4,v6,v7
                pc='b2'
                continue
        if pc=='b1':
            v20 = 0
            return v20
        if pc=='b2':
            v21 = 0
            v22 = (v18==v21)
            v23 = (v19==v21)
            v24 = (v22 and v23)
            if v24:
                pc='b3'
                continue
            else:
                v29,v30 = v16,v17
                pc='b4'
                continue
        if pc=='b3':
            v33 = 0
            return v33
        if pc=='b4':
            v34 = 2147483648
            v35 = (v29&v34)
            v36 = (v30&v34)
            v37 = (v35!=v36)
            if v37:
                v42, = v35,
                pc='b5'
                continue
            else:
                v44,v45,v48 = v29,v30,v35
                pc='b6'
                continue
        if pc=='b5':
            v50 = 0
            v51 = (v42!=v50)
            v52 = 1
            v53 = (v52 if v51 else v50)
            return v53
        if pc=='b6':
            v54 = 0
            v55 = (v48==v54)
            if v55:
                v56,v57 = v44,v45
                pc='b7'
                continue
            else:
                v62,v63 = v44,v45
                pc='b8'
                continue
        if pc=='b7':
            v68 = (v56<v57)
            v69 = 1
            v70 = 0
            v71 = (v69 if v68 else v70)
            return v71
        if pc=='b8':
            v72 = (v62>v63)
            v73 = 1
            v74 = 0
            v75 = (v73 if v72 else v74)
            return v75
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def addf(v0,v1):
    pc='b0'
    while True:
        if pc=='b0':
            v2 = 4294967295
            v3 = (v0&v2)
            v4 = (v1&v2)
            v5 = 2147483647
            v6 = (v3&v5)
            v7 = (v4&v5)
            v8 = 2139095040
            v9 = (v6>v8)
            v10 = (v7>v8)
            v11 = (v9 or v10)
            if v11:
                pc='b1'
                continue
            else:
                v16,v17,v18,v19 = v3,v4,v6,v7
                pc='b2'
                continue
        if pc=='b1':
            v20 = 2143289344
            return v20
        if pc=='b2':
            v21 = 2139095040
            v22 = (v18==v21)
            if v22:
                v23,v24,v26 = v16,v17,v19
                pc='b3'
                continue
            else:
                v27,v28,v29,v30 = v16,v17,v18,v19
                pc='b4'
                continue
        if pc=='b3':
            v31 = 2139095040
            v32 = (v26==v31)
            v33 = (v23^v24)
            v34 = 2147483648
            v35 = (v33&v34)
            v36 = 0
            v37 = (v35!=v36)
            v38 = (v32 and v37)
            v39 = 2143289344
            v40 = (v39 if v38 else v23)
            return v40
        if pc=='b4':
            v41 = 2139095040
            v42 = (v30==v41)
            if v42:
                v44, = v28,
                pc='b5'
                continue
            else:
                v47,v48,v49,v50 = v27,v28,v29,v30
                pc='b6'
                continue
        if pc=='b5':
            return v44
        if pc=='b6':
            v51 = 0
            v52 = (v49==v51)
            v53 = (v50==v51)
            v54 = (v52 and v53)
            if v54:
                v55,v56 = v47,v48
                pc='b7'
                continue
            else:
                v59,v60,v61,v62 = v47,v48,v49,v50
                pc='b8'
                continue
        if pc=='b7':
            v63 = (v55&v56)
            v64 = 2147483648
            v65 = (v63&v64)
            return v65
        if pc=='b8':
            v66 = 0
            v67 = (v61==v66)
            if v67:
                v69, = v60,
                pc='b9'
                continue
            else:
                v72,v73,v74,v75 = v59,v60,v61,v62
                pc='b10'
                continue
        if pc=='b9':
            return v69
        if pc=='b10':
            v76 = 0
            v77 = (v75==v76)
            if v77:
                v78, = v72,
                pc='b11'
                continue
            else:
                v82,v83,v84,v85 = v72,v73,v74,v75
                pc='b12'
                continue
        if pc=='b11':
            return v78
        if pc=='b12':
            v86 = (v84<v85)
            if v86:
                v95,v96 = v83,v82
                pc='b15'
                continue
            else:
                v95,v96 = v82,v83
                pc='b15'
                continue
        if pc=='b15':
            v99 = 2147483648
            v100 = (v95&v99)
            v101 = (v96&v99)
            v102 = 23
            v103 = checked_shr(v95,v102)
            v104 = 255
            v105 = (v103&v104)
            v106 = checked_shr(v96,v102)
            v107 = (v106&v104)
            v108 = 8388607
            v109 = (v95&v108)
            v110 = (v96&v108)
            v111 = 0
            v112 = (v105!=v111)
            if v112:
                v117,v118,v119,v120,v121,v122 = v100,v101,v105,v107,v109,v110
                pc='b16'
                continue
            else:
                v127,v128,v130,v131,v132 = v100,v101,v107,v109,v110
                pc='b17'
                continue
        if pc=='b16':
            v133 = 8388608
            v134 = (v121|v133)
            v140,v141,v142,v143,v144,v145 = v117,v118,v119,v120,v134,v122
            pc='b18'
            continue
        if pc=='b17':
            v135 = 1
            v140,v141,v142,v143,v144,v145 = v127,v128,v135,v130,v131,v132
            pc='b18'
            continue
        if pc=='b18':
            v146 = 0
            v147 = (v143!=v146)
            if v147:
                v152,v153,v154,v155,v156,v157 = v140,v141,v142,v143,v144,v145
                pc='b19'
                continue
            else:
                v162,v163,v164,v166,v167 = v140,v141,v142,v144,v145
                pc='b20'
                continue
        if pc=='b19':
            v168 = 8388608
            v169 = (v157|v168)
            v175,v176,v177,v178,v179,v180 = v152,v153,v154,v155,v156,v169
            pc='b21'
            continue
        if pc=='b20':
            v170 = 1
            v175,v176,v177,v178,v179,v180 = v162,v163,v164,v170,v166,v167
            pc='b21'
            continue
        if pc=='b21':
            v181 = 3
            v182 = checked_shl(v179,v181)
            v183 = checked_shl(v180,v181)
            v184 = ((v177-v178)&MASK)
            v185 = shrjam(v183,v184)
            v186 = 0
            v187 = (v175==v176)
            if v187:
                v192,v194,v198,v199 = v175,v177,v182,v185
                pc='b22'
                continue
            else:
                v205,v207,v211,v212 = v175,v177,v182,v185
                pc='b23'
                continue
        if pc=='b22':
            v214 = ((v198+v199)&MASK)
            v249,v251,v257 = v192,v194,v214
            pc='b26'
            continue
        if pc=='b23':
            v215 = ((v211-v212)&MASK)
            v216 = 0
            v217 = (v215==v216)
            if v217:
                pc='b24'
                continue
            else:
                v249,v251,v257 = v205,v207,v215
                pc='b26'
                continue
        if pc=='b24':
            v244 = 0
            return v244
        if pc=='b26':
            v258 = 897
            v259 = ((v251+v258)&MASK)
            v260 = packf(v249,v259,v257)
            return v260
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def subf(v0,v1):
    pc='b0'
    while True:
        if pc=='b0':
            v2 = 2147483648
            v3 = (v1^v2)
            v4 = addf(v0,v3)
            return v4
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def mulf(v0,v1):
    pc='b0'
    while True:
        if pc=='b0':
            v2 = 4294967295
            v3 = (v0&v2)
            v4 = (v1&v2)
            v5 = (v3^v4)
            v6 = 2147483648
            v7 = (v5&v6)
            v8 = 2147483647
            v9 = (v3&v8)
            v10 = (v4&v8)
            v11 = 2139095040
            v12 = (v9>v11)
            v13 = (v10>v11)
            v14 = (v12 or v13)
            if v14:
                pc='b1'
                continue
            else:
                v20,v21,v22,v23,v24 = v3,v4,v7,v9,v10
                pc='b2'
                continue
        if pc=='b1':
            v25 = 2143289344
            return v25
        if pc=='b2':
            v26 = 2139095040
            v27 = (v23==v26)
            v28 = (v24==v26)
            v29 = (v27 or v28)
            if v29:
                v32,v33,v34 = v22,v23,v24
                pc='b3'
                continue
            else:
                v35,v36,v37,v38,v39 = v20,v21,v22,v23,v24
                pc='b4'
                continue
        if pc=='b3':
            v40 = 0
            v41 = (v33==v40)
            v42 = (v34==v40)
            v43 = (v41 or v42)
            v44 = 2143289344
            v45 = 2139095040
            v46 = (v32|v45)
            v47 = (v44 if v43 else v46)
            return v47
        if pc=='b4':
            v48 = 0
            v49 = (v38==v48)
            v50 = (v39==v48)
            v51 = (v49 or v50)
            if v51:
                v54, = v37,
                pc='b5'
                continue
            else:
                v57,v58,v59 = v35,v36,v37
                pc='b6'
                continue
        if pc=='b5':
            return v54
        if pc=='b6':
            v62 = 23
            v63 = checked_shr(v57,v62)
            v64 = 255
            v65 = (v63&v64)
            v66 = checked_shr(v58,v62)
            v67 = (v66&v64)
            v68 = 8388607
            v69 = (v57&v68)
            v70 = (v58&v68)
            v71 = 0
            v72 = (v65!=v71)
            if v72:
                v75,v78,v79,v80,v81 = v59,v65,v67,v69,v70
                pc='b7'
                continue
            else:
                v84,v88,v89,v90 = v59,v67,v69,v70
                pc='b8'
                continue
        if pc=='b7':
            v91 = 8388608
            v92 = (v80|v91)
            v96,v99,v100,v101,v102 = v75,v78,v79,v92,v81
            pc='b9'
            continue
        if pc=='b8':
            v93 = 1
            v96,v99,v100,v101,v102 = v84,v93,v88,v89,v90
            pc='b9'
            continue
        if pc=='b9':
            v103 = 0
            v104 = (v100!=v103)
            if v104:
                v107,v110,v111,v112,v113 = v96,v99,v100,v101,v102
                pc='b10'
                continue
            else:
                v116,v119,v121,v122 = v96,v99,v101,v102
                pc='b11'
                continue
        if pc=='b10':
            v123 = 8388608
            v124 = (v113|v123)
            v128,v131,v132,v133,v134 = v107,v110,v111,v112,v124
            pc='b12'
            continue
        if pc=='b11':
            v125 = 1
            v128,v131,v132,v133,v134 = v116,v119,v125,v121,v122
            pc='b12'
            continue
        if pc=='b12':
            v135 = 897
            v136 = ((v131+v135)&MASK)
            v137 = ((v132+v135)&MASK)
            v140,v145,v146,v147,v148 = v128,v133,v134,v136,v137
            pc='b13'
            continue
        if pc=='b13':
            v149 = 8388608
            v150 = (v145<v149)
            if v150:
                v153,v158,v159,v160,v161 = v140,v145,v146,v147,v148
                pc='b14'
                continue
            else:
                v178,v183,v184,v185,v186 = v140,v145,v146,v147,v148
                pc='b16'
                continue
        if pc=='b14':
            v173 = 1
            v174 = checked_shl(v158,v173)
            v175 = ((v160-v173)&MASK)
            v140,v145,v146,v147,v148 = v153,v174,v159,v175,v161
            pc='b13'
            continue
        if pc=='b16':
            v187 = 8388608
            v188 = (v184<v187)
            if v188:
                v191,v196,v197,v198,v199 = v178,v183,v184,v185,v186
                pc='b17'
                continue
            else:
                v202,v207,v208,v209,v210 = v178,v183,v184,v185,v186
                pc='b18'
                continue
        if pc=='b17':
            v211 = 1
            v212 = checked_shl(v197,v211)
            v213 = ((v199-v211)&MASK)
            v178,v183,v184,v185,v186 = v191,v196,v212,v198,v213
            pc='b16'
            continue
        if pc=='b18':
            v214 = ((v207*v208)&MASK)
            v215 = 20
            v216 = shrjam(v214,v215)
            v217 = ((v209+v210)&MASK)
            v218 = 1024
            v219 = ((v217-v218)&MASK)
            v220 = packf(v202,v219,v216)
            return v220
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def fmaf(v0,v1,v2):
    pc='b0'
    while True:
        if pc=='b0':
            v3 = 4294967295
            v4 = (v0&v3)
            v5 = (v1&v3)
            v6 = (v2&v3)
            v7 = 2147483647
            v8 = (v4&v7)
            v9 = (v5&v7)
            v10 = (v6&v7)
            v11 = (v4^v5)
            v12 = 2147483648
            v13 = (v11&v12)
            v14 = 2139095040
            v15 = (v8>v14)
            v16 = (v9>v14)
            v17 = (v15 or v16)
            v18 = (v10>v14)
            v19 = (v17 or v18)
            if v19:
                pc='b1'
                continue
            else:
                v27,v28,v29,v30,v31,v32,v33 = v4,v5,v6,v8,v9,v10,v13
                pc='b2'
                continue
        if pc=='b1':
            v34 = 2143289344
            return v34
        if pc=='b2':
            v35 = 2139095040
            v36 = (v30==v35)
            v37 = (v31==v35)
            v38 = (v36 or v37)
            if v38:
                v41,v42,v43,v44,v45 = v29,v30,v31,v32,v33
                pc='b3'
                continue
            else:
                v46,v47,v48,v49,v50,v51,v52 = v27,v28,v29,v30,v31,v32,v33
                pc='b4'
                continue
        if pc=='b3':
            v53 = 0
            v54 = (v42==v53)
            v55 = (v43==v53)
            v56 = (v54 or v55)
            if v56:
                pc='b5'
                continue
            else:
                v66,v69,v70 = v41,v44,v45
                pc='b6'
                continue
        if pc=='b4':
            v83 = 2139095040
            v84 = (v51==v83)
            if v84:
                v87, = v48,
                pc='b7'
                continue
            else:
                v92,v93,v94,v95,v96,v97,v98 = v46,v47,v48,v49,v50,v51,v52
                pc='b8'
                continue
        if pc=='b5':
            v71 = 2143289344
            return v71
        if pc=='b6':
            v72 = 2139095040
            v73 = (v69==v72)
            v74 = (v70^v66)
            v75 = 2147483648
            v76 = (v74&v75)
            v77 = 0
            v78 = (v76!=v77)
            v79 = (v73 and v78)
            v80 = 2143289344
            v81 = (v70|v72)
            v82 = (v80 if v79 else v81)
            return v82
        if pc=='b7':
            return v87
        if pc=='b8':
            v99 = 0
            v100 = (v95==v99)
            v101 = (v96==v99)
            v102 = (v100 or v101)
            if v102:
                v105,v109 = v94,v98
                pc='b9'
                continue
            else:
                v110,v111,v112,v115,v116 = v92,v93,v94,v97,v98
                pc='b10'
                continue
        if pc=='b9':
            v117 = addf(v109,v105)
            return v117
        if pc=='b10':
            v118 = 0
            v119 = (v115==v118)
            if v119:
                v120,v121 = v110,v111
                pc='b11'
                continue
            else:
                v127,v128,v129,v133 = v110,v111,v112,v116
                pc='b12'
                continue
        if pc=='b11':
            v134 = mulf(v120,v121)
            return v134
        if pc=='b12':
            v135 = 23
            v136 = checked_shr(v127,v135)
            v137 = 255
            v138 = (v136&v137)
            v139 = checked_shr(v128,v135)
            v140 = (v139&v137)
            v141 = checked_shr(v129,v135)
            v142 = (v141&v137)
            v143 = 8388607
            v144 = (v127&v143)
            v145 = (v128&v143)
            v146 = (v129&v143)
            v147 = 0
            v148 = (v138!=v147)
            if v148:
                v151,v155,v156,v157,v158,v159,v160,v161 = v129,v133,v138,v140,v142,v144,v145,v146
                pc='b13'
                continue
            else:
                v164,v168,v170,v171,v172,v173,v174 = v129,v133,v140,v142,v144,v145,v146
                pc='b14'
                continue
        if pc=='b13':
            v175 = 8388608
            v176 = (v159|v175)
            v180,v184,v185,v186,v187,v188,v189,v190 = v151,v155,v156,v157,v158,v176,v160,v161
            pc='b15'
            continue
        if pc=='b14':
            v177 = 1
            v180,v184,v185,v186,v187,v188,v189,v190 = v164,v168,v177,v170,v171,v172,v173,v174
            pc='b15'
            continue
        if pc=='b15':
            v191 = 0
            v192 = (v186!=v191)
            if v192:
                v195,v199,v200,v201,v202,v203,v204,v205 = v180,v184,v185,v186,v187,v188,v189,v190
                pc='b16'
                continue
            else:
                v208,v212,v213,v215,v216,v217,v218 = v180,v184,v185,v187,v188,v189,v190
                pc='b17'
                continue
        if pc=='b16':
            v219 = 8388608
            v220 = (v204|v219)
            v224,v228,v229,v230,v231,v232,v233,v234 = v195,v199,v200,v201,v202,v203,v220,v205
            pc='b18'
            continue
        if pc=='b17':
            v221 = 1
            v224,v228,v229,v230,v231,v232,v233,v234 = v208,v212,v213,v221,v215,v216,v217,v218
            pc='b18'
            continue
        if pc=='b18':
            v235 = 0
            v236 = (v231!=v235)
            if v236:
                v239,v243,v244,v245,v246,v247,v248,v249 = v224,v228,v229,v230,v231,v232,v233,v234
                pc='b19'
                continue
            else:
                v252,v256,v257,v258,v260,v261,v262 = v224,v228,v229,v230,v232,v233,v234
                pc='b20'
                continue
        if pc=='b19':
            v263 = 8388608
            v264 = (v249|v263)
            v268,v272,v273,v274,v275,v276,v277,v278 = v239,v243,v244,v245,v246,v247,v248,v264
            pc='b21'
            continue
        if pc=='b20':
            v265 = 1
            v268,v272,v273,v274,v275,v276,v277,v278 = v252,v256,v257,v258,v265,v260,v261,v262
            pc='b21'
            continue
        if pc=='b21':
            v279 = 897
            v280 = ((v273+v279)&MASK)
            v281 = ((v274+v279)&MASK)
            v282 = ((v275+v279)&MASK)
            v285,v289,v293,v294,v295,v296,v297,v298 = v268,v272,v276,v277,v278,v280,v281,v282
            pc='b22'
            continue
        if pc=='b22':
            v299 = 8388608
            v300 = (v293<v299)
            if v300:
                v303,v307,v311,v312,v313,v314,v315,v316 = v285,v289,v293,v294,v295,v296,v297,v298
                pc='b23'
                continue
            else:
                v338,v342,v346,v347,v348,v349,v350,v351 = v285,v289,v293,v294,v295,v296,v297,v298
                pc='b25'
                continue
        if pc=='b23':
            v333 = 1
            v334 = checked_shl(v311,v333)
            v335 = ((v314-v333)&MASK)
            v285,v289,v293,v294,v295,v296,v297,v298 = v303,v307,v334,v312,v313,v335,v315,v316
            pc='b22'
            continue
        if pc=='b25':
            v352 = 8388608
            v353 = (v347<v352)
            if v353:
                v356,v360,v364,v365,v366,v367,v368,v369 = v338,v342,v346,v347,v348,v349,v350,v351
                pc='b26'
                continue
            else:
                v391,v395,v399,v400,v401,v402,v403,v404 = v338,v342,v346,v347,v348,v349,v350,v351
                pc='b28'
                continue
        if pc=='b26':
            v386 = 1
            v387 = checked_shl(v365,v386)
            v388 = ((v368-v386)&MASK)
            v338,v342,v346,v347,v348,v349,v350,v351 = v356,v360,v364,v387,v366,v367,v388,v369
            pc='b25'
            continue
        if pc=='b28':
            v405 = 8388608
            v406 = (v401<v405)
            if v406:
                v409,v413,v417,v418,v419,v420,v421,v422 = v391,v395,v399,v400,v401,v402,v403,v404
                pc='b29'
                continue
            else:
                v425,v429,v433,v434,v435,v436,v437,v438 = v391,v395,v399,v400,v401,v402,v403,v404
                pc='b30'
                continue
        if pc=='b29':
            v439 = 1
            v440 = checked_shl(v419,v439)
            v441 = ((v422-v439)&MASK)
            v391,v395,v399,v400,v401,v402,v403,v404 = v409,v413,v417,v418,v440,v420,v421,v441
            pc='b28'
            continue
        if pc=='b30':
            v442 = ((v436+v437)&MASK)
            v443 = 1024
            v444 = ((v442-v443)&MASK)
            v445 = ((v433*v434)&MASK)
            v446 = 10
            v447 = checked_shl(v445,v446)
            v448 = 33
            v449 = checked_shl(v435,v448)
            v450 = (v444>=v438)
            if v450:
                v453,v457,v466,v467,v468,v469 = v425,v429,v438,v444,v447,v449
                pc='b31'
                continue
            else:
                v472,v476,v485,v486,v487,v488 = v425,v429,v438,v444,v447,v449
                pc='b32'
                continue
        if pc=='b31':
            v489 = ((v467-v466)&MASK)
            v490 = shrjam(v469,v489)
            v495,v499,v509,v510,v511 = v453,v457,v467,v468,v490
            pc='b33'
            continue
        if pc=='b32':
            v491 = ((v485-v486)&MASK)
            v492 = shrjam(v487,v491)
            v495,v499,v509,v510,v511 = v472,v476,v485,v492,v488
            pc='b33'
            continue
        if pc=='b33':
            v512 = 2147483648
            v513 = (v495&v512)
            v514 = (v499==v513)
            if v514:
                v521,v531,v532,v533 = v499,v509,v510,v511
                pc='b34'
                continue
            else:
                v536,v540,v550,v551,v552 = v495,v499,v509,v510,v511
                pc='b35'
                continue
        if pc=='b34':
            v553 = ((v532+v533)&MASK)
            v686,v696,v699 = v521,v531,v553
            pc='b42'
            continue
        if pc=='b35':
            v554 = (v551>=v552)
            if v554:
                v561,v571,v572,v573 = v540,v550,v551,v552
                pc='b36'
                continue
            else:
                v576,v590,v591,v592 = v536,v550,v551,v552
                pc='b37'
                continue
        if pc=='b36':
            v593 = ((v572-v573)&MASK)
            v603,v613,v616 = v561,v571,v593
            pc='b38'
            continue
        if pc=='b37':
            v594 = ((v592-v591)&MASK)
            v595 = 2147483648
            v596 = (v576&v595)
            v603,v613,v616 = v596,v590,v594
            pc='b38'
            continue
        if pc=='b38':
            v617 = 0
            v618 = (v616==v617)
            if v618:
                pc='b39'
                continue
            else:
                v686,v696,v699 = v603,v613,v616
                pc='b42'
                continue
        if pc=='b39':
            v659 = 0
            return v659
        if pc=='b42':
            v700 = 144115188075855872
            v701 = (v699>=v700)
            if v701:
                v708,v718,v721 = v686,v696,v699
                pc='b43'
                continue
            else:
                v751,v761,v764 = v686,v696,v699
                pc='b45'
                continue
        if pc=='b43':
            v742 = 1
            v743 = shrjam(v721,v742)
            v744 = ((v718+v742)&MASK)
            v686,v696,v699 = v708,v744,v743
            pc='b42'
            continue
        if pc=='b45':
            v765 = 72057594037927936
            v766 = (v764<v765)
            if v766:
                v773,v783,v786 = v751,v761,v764
                pc='b46'
                continue
            else:
                v793,v803,v806 = v751,v761,v764
                pc='b47'
                continue
        if pc=='b46':
            v807 = 1
            v808 = checked_shl(v786,v807)
            v809 = ((v783-v807)&MASK)
            v751,v761,v764 = v773,v809,v808
            pc='b45'
            continue
        if pc=='b47':
            v810 = 30
            v811 = shrjam(v806,v810)
            v812 = packf(v793,v803,v811)
            return v812
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def expf(v0):
    pc='b0'
    while True:
        if pc=='b0':
            v1 = 4294967295
            v2 = (v0&v1)
            v3 = 2147483647
            v4 = (v2&v3)
            v5 = 2139095040
            v6 = (v4>v5)
            if v6:
                pc='b1'
                continue
            else:
                v9, = v2,
                pc='b2'
                continue
        if pc=='b1':
            v11 = 2143289344
            return v11
        if pc=='b2':
            v12 = 1119092736
            v13 = ltf(v12,v9)
            v14 = 0
            v15 = (v13!=v14)
            if v15:
                pc='b3'
                continue
            else:
                v18, = v9,
                pc='b4'
                continue
        if pc=='b3':
            v20 = 2139095040
            return v20
        if pc=='b4':
            v21 = 3269197824
            v22 = ltf(v18,v21)
            v23 = 0
            v24 = (v22!=v23)
            if v24:
                pc='b5'
                continue
            else:
                v27, = v18,
                pc='b6'
                continue
        if pc=='b5':
            v29 = 0
            return v29
        if pc=='b6':
            v30 = 1069066811
            v31 = mulf(v27,v30)
            v32 = round_magnitude(v31)
            v33 = fromu(v32)
            v34 = 1024
            v35 = ((v34+v32)&MASK)
            v36 = 2147483648
            v37 = (v27&v36)
            v38 = 0
            v39 = (v37!=v38)
            if v39:
                v40,v43,v44 = v27,v32,v33
                pc='b7'
                continue
            else:
                v55,v59,v60 = v27,v33,v35
                pc='b9'
                continue
        if pc=='b7':
            v52 = negf(v44)
            v53 = 1024
            v54 = ((v53-v43)&MASK)
            v55,v59,v60 = v40,v52,v54
            pc='b9'
            continue
        if pc=='b9':
            v61 = 1060205056
            v62 = mulf(v59,v61)
            v63 = subf(v55,v62)
            v64 = 901758606
            v65 = mulf(v59,v64)
            v66 = subf(v63,v65)
            v67 = 936381697
            v68 = 961547521
            v69 = mulf(v66,v67)
            v70 = addf(v68,v69)
            v71 = 985008993
            v72 = mulf(v66,v70)
            v73 = addf(v71,v72)
            v74 = 1007192201
            v75 = mulf(v66,v73)
            v76 = addf(v74,v75)
            v77 = 1026206379
            v78 = mulf(v66,v76)
            v79 = addf(v77,v78)
            v80 = 1042983595
            v81 = mulf(v66,v79)
            v82 = addf(v80,v81)
            v83 = 1056964608
            v84 = mulf(v66,v82)
            v85 = addf(v83,v84)
            v86 = mulf(v66,v66)
            v87 = mulf(v86,v85)
            v88 = addf(v66,v87)
            v89 = 1065353216
            v90 = addf(v89,v88)
            v91 = scale2f(v90,v60)
            return v91
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def scale2f(v0,v1):
    pc='b0'
    while True:
        if pc=='b0':
            v2 = 23
            v3 = checked_shr(v0,v2)
            v4 = 255
            v5 = (v3&v4)
            v6 = 8388607
            v7 = (v0&v6)
            v8 = 8388608
            v9 = (v7|v8)
            v10 = 2147483648
            v11 = (v0&v10)
            v12 = ((v5+v1)&MASK)
            v13 = 127
            v14 = ((v12-v13)&MASK)
            v15 = 3
            v16 = checked_shl(v9,v15)
            v17 = packf(v11,v14,v16)
            return v17
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def negf(v0):
    pc='b0'
    while True:
        if pc=='b0':
            v1 = 2147483648
            v2 = (v0^v1)
            v3 = 4294967295
            v4 = (v2&v3)
            return v4
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def round_magnitude(v0):
    pc='b0'
    while True:
        if pc=='b0':
            v1 = 23
            v2 = checked_shr(v0,v1)
            v3 = 255
            v4 = (v2&v3)
            v5 = 126
            v6 = (v4<v5)
            if v6:
                pc='b1'
                continue
            else:
                v9,v10 = v0,v4
                pc='b2'
                continue
        if pc=='b1':
            v11 = 0
            return v11
        if pc=='b2':
            v12 = 126
            v13 = (v10==v12)
            if v13:
                pc='b3'
                continue
            else:
                v16,v17 = v9,v10
                pc='b4'
                continue
        if pc=='b3':
            v18 = 1
            return v18
        if pc=='b4':
            v19 = 8388607
            v20 = (v16&v19)
            v21 = 8388608
            v22 = (v20|v21)
            v23 = 150
            v24 = ((v23-v17)&MASK)
            v25 = checked_shr(v22,v24)
            v26 = 1
            v27 = checked_shl(v26,v24)
            v28 = ((v27-v26)&MASK)
            v29 = (v22&v28)
            v30 = ((v24-v26)&MASK)
            v31 = checked_shl(v26,v30)
            v32 = (v29>=v31)
            v33 = ((v25+v26)&MASK)
            v34 = (v33 if v32 else v25)
            return v34
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def logf(v0):
    pc='b0'
    while True:
        if pc=='b0':
            v1 = 4294967295
            v2 = (v0&v1)
            v3 = 2147483647
            v4 = (v2&v3)
            v5 = 0
            v6 = (v4==v5)
            if v6:
                pc='b1'
                continue
            else:
                v9,v10 = v2,v4
                pc='b2'
                continue
        if pc=='b1':
            v11 = 4286578688
            return v11
        if pc=='b2':
            v12 = 2139095040
            v13 = (v10>v12)
            v14 = 2147483648
            v15 = (v9&v14)
            v16 = 0
            v17 = (v15!=v16)
            v18 = (v13 or v17)
            if v18:
                pc='b3'
                continue
            else:
                v21,v22 = v9,v10
                pc='b4'
                continue
        if pc=='b3':
            v23 = 2143289344
            return v23
        if pc=='b4':
            v24 = 2139095040
            v25 = (v22==v24)
            if v25:
                pc='b5'
                continue
            else:
                v28, = v21,
                pc='b6'
                continue
        if pc=='b5':
            v30 = 2139095040
            return v30
        if pc=='b6':
            v31 = 23
            v32 = checked_shr(v28,v31)
            v33 = 255
            v34 = (v32&v33)
            v35 = 8388607
            v36 = (v28&v35)
            v37 = 0
            v38 = (v34!=v37)
            if v38:
                v41,v42 = v34,v36
                pc='b7'
                continue
            else:
                v46, = v36,
                pc='b8'
                continue
        if pc=='b7':
            v47 = 8388608
            v48 = (v42|v47)
            v52,v53 = v41,v48
            pc='b9'
            continue
        if pc=='b8':
            v49 = 1
            v52,v53 = v49,v46
            pc='b9'
            continue
        if pc=='b9':
            v54 = 897
            v55 = ((v52+v54)&MASK)
            v59,v60 = v53,v55
            pc='b10'
            continue
        if pc=='b10':
            v61 = 8388608
            v62 = (v59<v61)
            if v62:
                v66,v67 = v59,v60
                pc='b11'
                continue
            else:
                v71,v72 = v59,v60
                pc='b12'
                continue
        if pc=='b11':
            v73 = 1
            v74 = checked_shl(v66,v73)
            v75 = ((v67-v73)&MASK)
            v59,v60 = v74,v75
            pc='b10'
            continue
        if pc=='b12':
            v76 = 8388607
            v77 = (v71&v76)
            v78 = 1065353216
            v79 = (v77|v78)
            v80 = 11863283
            v81 = (v71>v80)
            if v81:
                v85,v86 = v71,v72
                pc='b13'
                continue
            else:
                v104,v105 = v72,v79
                pc='b15'
                continue
        if pc=='b13':
            v94 = 8388607
            v95 = (v85&v94)
            v96 = 1056964608
            v97 = (v95|v96)
            v98 = 1
            v99 = ((v86+v98)&MASK)
            v104,v105 = v99,v97
            pc='b15'
            continue
        if pc=='b15':
            v106 = 1065353216
            v107 = subf(v105,v106)
            v108 = 1028443341
            v109 = 1029149750
            v110 = mulf(v107,v108)
            v111 = subf(v109,v110)
            v112 = 1029934649
            v113 = mulf(v107,v111)
            v114 = subf(v112,v113)
            v115 = 1030811889
            v116 = mulf(v107,v114)
            v117 = subf(v115,v116)
            v118 = 1031798784
            v119 = mulf(v107,v117)
            v120 = subf(v118,v119)
            v121 = 1032358025
            v122 = mulf(v107,v120)
            v123 = subf(v121,v122)
            v124 = 1032997157
            v125 = mulf(v107,v123)
            v126 = subf(v124,v125)
            v127 = 1033734617
            v128 = mulf(v107,v126)
            v129 = subf(v127,v128)
            v130 = 1034594987
            v131 = mulf(v107,v129)
            v132 = subf(v130,v131)
            v133 = 1035611788
            v134 = mulf(v107,v132)
            v135 = subf(v133,v134)
            v136 = 1036831949
            v137 = mulf(v107,v135)
            v138 = subf(v136,v137)
            v139 = 1038323257
            v140 = mulf(v107,v138)
            v141 = subf(v139,v140)
            v142 = 1040187392
            v143 = mulf(v107,v141)
            v144 = subf(v142,v143)
            v145 = 1041385765
            v146 = mulf(v107,v144)
            v147 = subf(v145,v146)
            v148 = 1042983595
            v149 = mulf(v107,v147)
            v150 = subf(v148,v149)
            v151 = 1045220557
            v152 = mulf(v107,v150)
            v153 = subf(v151,v152)
            v154 = 1048576000
            v155 = mulf(v107,v153)
            v156 = subf(v154,v155)
            v157 = 1051372203
            v158 = mulf(v107,v156)
            v159 = subf(v157,v158)
            v160 = 1056964608
            v161 = mulf(v107,v159)
            v162 = subf(v160,v161)
            v163 = mulf(v107,v107)
            v164 = mulf(v163,v162)
            v165 = subf(v107,v164)
            v166 = 0
            v167 = 1024
            v168 = (v104>=v167)
            if v168:
                v173,v177 = v104,v165
                pc='b16'
                continue
            else:
                v183,v187 = v104,v165
                pc='b17'
                continue
        if pc=='b16':
            v189 = 1024
            v190 = ((v173-v189)&MASK)
            v191 = fromu(v190)
            v204,v205 = v177,v191
            pc='b18'
            continue
        if pc=='b17':
            v192 = 1024
            v193 = ((v192-v183)&MASK)
            v194 = fromu(v193)
            v195 = negf(v194)
            v204,v205 = v187,v195
            pc='b18'
            continue
        if pc=='b18':
            v206 = 901758606
            v207 = mulf(v205,v206)
            v208 = addf(v204,v207)
            v209 = 1060205056
            v210 = mulf(v205,v209)
            v211 = addf(v208,v210)
            return v211
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def classnll3410_log_exp_payload(start_word):
    pc='start'
    while True:
        if pc=='start':
            v1 = 2147483647
            v2 = (start_word&v1)
            v3 = 2139095040
            v4 = (v2>v3)
            if v4:
                nan_word, = start_word,
                pc='nan'
                continue
            else:
                ordinary_word, = start_word,
                pc='ordinary'
                continue
        if pc=='nan':
            v5 = 4194304
            v6 = (nan_word|v5)
            return v6
        if pc=='ordinary':
            v7 = expf(ordinary_word)
            return v7
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def classnll3410_log_fnma(a,b,c):
    pc='entry'
    while True:
        if pc=='entry':
            magnitude_mask = 2147483647
            infinity = 2139095040
            ma = (a&magnitude_mask)
            a_nan = (ma>infinity)
            if a_nan:
                q, = a,
                pc='quiet'
                continue
            else:
                sa,sb,sc = a,b,c
                pc='second'
                continue
        if pc=='second':
            sm = 2147483647
            si = 2139095040
            mb = (sb&sm)
            b_nan = (mb>si)
            if b_nan:
                q, = sb,
                pc='quiet'
                continue
            else:
                ta,tb,tc = sa,sb,sc
                pc='third'
                continue
        if pc=='third':
            tm = 2147483647
            ti = 2139095040
            mc = (tc&tm)
            c_nan = (mc>ti)
            if c_nan:
                q, = tc,
                pc='quiet'
                continue
            else:
                oa,ob,oc = ta,tb,tc
                pc='ordinary'
                continue
        if pc=='quiet':
            quiet_bit = 4194304
            quieted = (q|quiet_bit)
            return quieted
        if pc=='ordinary':
            negative_sign = 2147483648
            negative_a = (oa^negative_sign)
            computed = fmaf(negative_a,ob,oc)
            result_mask = 2147483647
            result_infinity = 2139095040
            result_magnitude = (computed&result_mask)
            generated_invalid = (result_magnitude>result_infinity)
            negative_indefinite = 4290772992
            result = (negative_indefinite if generated_invalid else computed)
            return result
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def native_softmax_exact_mul(v0,v1):
    pc='entry'
    while True:
        if pc=='entry':
            v10 = 2147483647
            v11 = (v0&v10)
            v12 = 2139095040
            v13 = (v11>v12)
            if v13:
                v2, = v0,
                pc='nan_left'
                continue
            else:
                v3,v4 = v0,v1
                pc='right'
                continue
        if pc=='nan_left':
            v14 = 4194304
            v15 = (v2|v14)
            return v15
        if pc=='right':
            v16 = 2147483647
            v17 = (v4&v16)
            v18 = 2139095040
            v19 = (v17>v18)
            if v19:
                v5, = v4,
                pc='nan_right'
                continue
            else:
                v6,v7 = v3,v4
                pc='ordinary'
                continue
        if pc=='nan_right':
            v20 = 4194304
            v21 = (v5|v20)
            return v21
        if pc=='ordinary':
            v22 = 2147483647
            v23 = (v6&v22)
            v24 = (v7&v22)
            v25 = 2139095040
            v26 = 0
            v27 = (v23==v26)
            v28 = (v24==v25)
            v29 = (v27 and v28)
            v30 = (v24==v26)
            v31 = (v23==v25)
            v32 = (v30 and v31)
            v33 = (v29 or v32)
            if v33:
                pc='invalid'
                continue
            else:
                v8,v9 = v6,v7
                pc='calculate'
                continue
        if pc=='invalid':
            v34 = 4290772992
            return v34
        if pc=='calculate':
            v35 = mulf(v8,v9)
            return v35
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def native_softmax_exact_sub(v0,v1):
    pc='entry'
    while True:
        if pc=='entry':
            v10 = 2147483647
            v11 = (v0&v10)
            v12 = 2139095040
            v13 = (v11>v12)
            if v13:
                v2, = v0,
                pc='nan_left'
                continue
            else:
                v3,v4 = v0,v1
                pc='right'
                continue
        if pc=='nan_left':
            v14 = 4194304
            v15 = (v2|v14)
            return v15
        if pc=='right':
            v16 = 2147483647
            v17 = (v4&v16)
            v18 = 2139095040
            v19 = (v17>v18)
            if v19:
                v5, = v4,
                pc='nan_right'
                continue
            else:
                v6,v7 = v3,v4
                pc='ordinary'
                continue
        if pc=='nan_right':
            v20 = 4194304
            v21 = (v5|v20)
            return v21
        if pc=='ordinary':
            v22 = 2147483647
            v23 = (v6&v22)
            v24 = (v7&v22)
            v25 = 2139095040
            v26 = 0
            v27 = (v23==v25)
            v28 = (v24==v25)
            v29 = (v27 and v28)
            v30 = (v6==v7)
            v31 = (v29 and v30)
            if v31:
                pc='invalid'
                continue
            else:
                v8,v9 = v6,v7
                pc='calculate'
                continue
        if pc=='invalid':
            v32 = 4290772992
            return v32
        if pc=='calculate':
            v33 = subf(v8,v9)
            return v33
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def native_softmax_exact_add(v0,v1):
    pc='entry'
    while True:
        if pc=='entry':
            v10 = 2147483647
            v11 = (v0&v10)
            v12 = 2139095040
            v13 = (v11>v12)
            if v13:
                v2, = v0,
                pc='nan_left'
                continue
            else:
                v3,v4 = v0,v1
                pc='right'
                continue
        if pc=='nan_left':
            v14 = 4194304
            v15 = (v2|v14)
            return v15
        if pc=='right':
            v16 = 2147483647
            v17 = (v4&v16)
            v18 = 2139095040
            v19 = (v17>v18)
            if v19:
                v5, = v4,
                pc='nan_right'
                continue
            else:
                v6,v7 = v3,v4
                pc='ordinary'
                continue
        if pc=='nan_right':
            v20 = 4194304
            v21 = (v5|v20)
            return v21
        if pc=='ordinary':
            v22 = 2147483647
            v23 = (v6&v22)
            v24 = (v7&v22)
            v25 = 2139095040
            v26 = 0
            v27 = (v23==v25)
            v28 = (v24==v25)
            v29 = (v27 and v28)
            v30 = (v6!=v7)
            v31 = (v29 and v30)
            if v31:
                pc='invalid'
                continue
            else:
                v8,v9 = v6,v7
                pc='calculate'
                continue
        if pc=='invalid':
            v32 = 4290772992
            return v32
        if pc=='calculate':
            v33 = addf(v8,v9)
            return v33
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def native_logsoftmax_log_positive(w):
    pc='check'
    while True:
        if pc=='check':
            p0 = 4294967295
            p1 = (w&p0)
            p2 = 1065353216
            p3 = (p1>=p2)
            p4 = 2139095040
            p5 = (p1<p4)
            p6 = (p3 and p5)
            if p6:
                d, = p1,
                pc='positive'
                continue
            else:
                legacy, = p1,
                pc='inherited'
                continue
        if pc=='positive':
            p7 = 1065353216
            p8 = 3212836864
            p9 = 1073741824
            p10 = 1068149419
            p11 = mulf(d,p10)
            p12 = 23
            p13 = checked_shr(p11,p12)
            p14 = 255
            p15 = (p13&p14)
            p16 = 127
            p17 = ((p15-p16)&MASK)
            p18 = fromu(p17)
            p19 = checked_shl(p17,p12)
            p20 = ((d-p19)&MASK)
            p21 = 1060205080
            p22 = 2969756424
            p23 = mulf(p21,p18)
            p24 = negf(p23)
            p25 = fmaf(p21,p18,p24)
            p26 = fmaf(p22,p18,p25)
            p27 = addf(p8,p20)
            p28 = subf(p27,p8)
            p29 = subf(p27,p28)
            p30 = subf(p8,p29)
            p31 = subf(p20,p28)
            p32 = addf(p30,p31)
            p33 = addf(p7,p20)
            p34 = subf(p33,p7)
            p35 = subf(p33,p34)
            p36 = subf(p7,p35)
            p37 = subf(p20,p34)
            p38 = addf(p36,p37)
            p39 = divf(p7,p33)
            p40 = mulf(p27,p39)
            p41 = negf(p40)
            p42 = fmaf(p39,p27,p41)
            p43 = negf(p38)
            p44 = negf(p33)
            p45 = fmaf(p44,p39,p7)
            p46 = fmaf(p43,p39,p45)
            p47 = fmaf(p32,p39,p42)
            p48 = fmaf(p40,p46,p47)
            p49 = mulf(p40,p40)
            p50 = 1050345308
            p51 = 1053596106
            p52 = fmaf(p50,p49,p51)
            p53 = 1059760858
            p54 = fmaf(p52,p49,p53)
            p55 = mulf(p40,p9)
            p56 = mulf(p48,p9)
            p57 = addf(p23,p55)
            p58 = subf(p23,p57)
            p59 = addf(p58,p55)
            p60 = addf(p59,p26)
            p61 = addf(p60,p56)
            p62 = mulf(p49,p40)
            p63 = mulf(p62,p54)
            p64 = addf(p57,p63)
            p65 = subf(p57,p64)
            p66 = addf(p65,p63)
            p67 = addf(p66,p61)
            p68 = addf(p64,p67)
            return p68
        if pc=='inherited':
            p69 = logf(legacy)
            return p69
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def native_softmax_exact_exp(v0,v1):
    pc='entry'
    while True:
        if pc=='entry':
            v10 = 2147483647
            v11 = (v0&v10)
            v12 = 2139095040
            v13 = (v11>v12)
            if v13:
                v2, = v0,
                pc='nan'
                continue
            else:
                v3,v4 = v0,v1
                pc='not_nan'
                continue
        if pc=='nan':
            v14 = 4194304
            v15 = (v2|v14)
            return v15
        if pc=='not_nan':
            v16 = 2147483647
            v17 = (v3&v16)
            v18 = 2139095040
            v19 = (v17==v18)
            if v19:
                v5, = v3,
                pc='infinite'
                continue
            else:
                v6,v7 = v3,v4
                pc='finite'
                continue
        if pc=='infinite':
            v20 = 4286578688
            v21 = (v5==v20)
            v22 = 0
            v23 = 2139095040
            v24 = (v22 if v21 else v23)
            return v24
        if pc=='finite':
            v25 = 0
            v26 = (v7==v25)
            if v26:
                v9, = v6,
                pc='scalar'
                continue
            else:
                v8, = v6,
                pc='vector'
                continue
        if pc=='vector':
            v27 = native_elu_vector_exp_negative(v8)
            return v27
        if pc=='scalar':
            v28 = native_elu_scalar_exp_negative(v9)
            return v28
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def native_elu_scalar_exp_negative(x):
    pc='start'
    while True:
        if pc=='start':
            e1 = 3268407732
            e2 = ltf(x,e1)
            e3 = 0
            e4 = (e2!=e3)
            if e4:
                pc='zero'
                continue
            else:
                e6, = x,
                pc='calculate'
                continue
        if pc=='zero':
            e5 = 0
            return e5
        if pc=='calculate':
            e7 = widen32(e6)
            e8 = 4631694138158056190
            e9 = mul64(e8,e7)
            e10 = 4
            e11 = opt_in_round_rne_word(e9,e10)
            e12 = 4843621399236968448
            e13 = add64(e11,e12)
            e14 = sub64(e9,e11)
            e15 = 31
            e16 = (e13&e15)
            e17 = native_elu_exp2_table(e16)
            e18 = 47
            e19 = checked_shl(e16,e18)
            e20 = ((e17-e19)&MASK)
            e21 = 47
            e22 = checked_shl(e13,e21)
            e23 = ((e20+e22)&MASK)
            e24 = 4520605740625372052
            e25 = 4552787166160930035
            e26 = 4581900536177775318
            e27 = native_elu_fma64(e24,e14,e25)
            e28 = mul64(e14,e14)
            e29 = 4607182418800017408
            e30 = native_elu_fma64(e26,e14,e29)
            e31 = native_elu_fma64(e27,e28,e30)
            e32 = mul64(e31,e23)
            e33 = narrow64(e32)
            return e33
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def narrow64(v0):
    pc='b0'
    while True:
        if pc=='b0':
            v1 = 32
            v2 = checked_shr(v0,v1)
            v3 = 2147483648
            v4 = (v2&v3)
            v5 = 52
            v6 = checked_shr(v0,v5)
            v7 = 2047
            v8 = (v6&v7)
            v9 = 4503599627370495
            v10 = (v0&v9)
            v11 = (v8==v7)
            if v11:
                v13,v15 = v4,v10
                pc='b1'
                continue
            else:
                v17,v18,v19 = v4,v8,v10
                pc='b2'
                continue
        if pc=='b1':
            v20 = 0
            v21 = (v15!=v20)
            v22 = 2143289344
            v23 = (v13|v22)
            v24 = 2139095040
            v25 = (v13|v24)
            v26 = (v23 if v21 else v25)
            return v26
        if pc=='b2':
            v27 = 873
            v28 = (v18<v27)
            if v28:
                v30, = v17,
                pc='b3'
                continue
            else:
                v34,v35,v36 = v17,v18,v19
                pc='b4'
                continue
        if pc=='b3':
            return v30
        if pc=='b4':
            v37 = 4503599627370496
            v38 = (v36|v37)
            v39 = 1
            v40 = ((v35+v39)&MASK)
            v41 = 26
            v42 = shrjam(v38,v41)
            v43 = packf(v34,v40,v42)
            return v43
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def mul64(v0,v1):
    pc='b0'
    while True:
        if pc=='b0':
            v2 = (v0^v1)
            v3 = 9223372036854775808
            v4 = (v2&v3)
            v5 = 9223372036854775807
            v6 = (v0&v5)
            v7 = (v1&v5)
            v8 = 9218868437227405312
            v9 = (v6>v8)
            v10 = (v7>v8)
            v11 = (v9 or v10)
            if v11:
                pc='b1'
                continue
            else:
                v17,v18,v19,v20,v21 = v0,v1,v4,v6,v7
                pc='b2'
                continue
        if pc=='b1':
            v22 = 9221120237041090560
            return v22
        if pc=='b2':
            v23 = 9218868437227405312
            v24 = (v20==v23)
            v25 = (v21==v23)
            v26 = (v24 or v25)
            if v26:
                v29,v30,v31 = v19,v20,v21
                pc='b3'
                continue
            else:
                v32,v33,v34,v35,v36 = v17,v18,v19,v20,v21
                pc='b4'
                continue
        if pc=='b3':
            v37 = 0
            v38 = (v30==v37)
            v39 = (v31==v37)
            v40 = (v38 or v39)
            v41 = 9221120237041090560
            v42 = 9218868437227405312
            v43 = (v29|v42)
            v44 = (v41 if v40 else v43)
            return v44
        if pc=='b4':
            v45 = 0
            v46 = (v35==v45)
            v47 = (v36==v45)
            v48 = (v46 or v47)
            if v48:
                v51, = v34,
                pc='b5'
                continue
            else:
                v54,v55,v56 = v32,v33,v34
                pc='b6'
                continue
        if pc=='b5':
            return v51
        if pc=='b6':
            v59 = 52
            v60 = checked_shr(v54,v59)
            v61 = 2047
            v62 = (v60&v61)
            v63 = checked_shr(v55,v59)
            v64 = (v63&v61)
            v65 = 4503599627370495
            v66 = (v54&v65)
            v67 = (v55&v65)
            v68 = 0
            v69 = (v62!=v68)
            if v69:
                v72,v75,v76,v77,v78 = v56,v62,v64,v66,v67
                pc='b7'
                continue
            else:
                v81,v85,v86,v87 = v56,v64,v66,v67
                pc='b8'
                continue
        if pc=='b7':
            v88 = 4503599627370496
            v89 = (v77|v88)
            v93,v96,v97,v98,v99 = v72,v75,v76,v89,v78
            pc='b9'
            continue
        if pc=='b8':
            v90 = 1
            v93,v96,v97,v98,v99 = v81,v90,v85,v86,v87
            pc='b9'
            continue
        if pc=='b9':
            v100 = 0
            v101 = (v97!=v100)
            if v101:
                v104,v107,v108,v109,v110 = v93,v96,v97,v98,v99
                pc='b10'
                continue
            else:
                v113,v116,v118,v119 = v93,v96,v98,v99
                pc='b11'
                continue
        if pc=='b10':
            v120 = 4503599627370496
            v121 = (v110|v120)
            v125,v128,v129,v130,v131 = v104,v107,v108,v109,v121
            pc='b12'
            continue
        if pc=='b11':
            v122 = 1
            v125,v128,v129,v130,v131 = v113,v116,v122,v118,v119
            pc='b12'
            continue
        if pc=='b12':
            v132 = 3073
            v133 = ((v128+v132)&MASK)
            v134 = ((v129+v132)&MASK)
            v137,v140,v141,v142,v143 = v125,v133,v134,v130,v131
            pc='b13'
            continue
        if pc=='b13':
            v144 = 4503599627370496
            v145 = (v142<v144)
            if v145:
                v148,v151,v152,v153,v154 = v137,v140,v141,v142,v143
                pc='b14'
                continue
            else:
                v169,v172,v173,v174,v175 = v137,v140,v141,v142,v143
                pc='b16'
                continue
        if pc=='b14':
            v164 = 1
            v165 = checked_shl(v153,v164)
            v166 = ((v151-v164)&MASK)
            v137,v140,v141,v142,v143 = v148,v166,v152,v165,v154
            pc='b13'
            continue
        if pc=='b16':
            v176 = 4503599627370496
            v177 = (v175<v176)
            if v177:
                v180,v183,v184,v185,v186 = v169,v172,v173,v174,v175
                pc='b17'
                continue
            else:
                v189,v192,v193,v194,v195 = v169,v172,v173,v174,v175
                pc='b18'
                continue
        if pc=='b17':
            v196 = 1
            v197 = checked_shl(v186,v196)
            v198 = ((v184-v196)&MASK)
            v169,v172,v173,v174,v175 = v180,v183,v198,v185,v197
            pc='b16'
            continue
        if pc=='b18':
            v199 = multiply_high(v194,v195)
            v200 = ((v194*v195)&MASK)
            v201 = 15
            v202 = checked_shl(v199,v201)
            v203 = 49
            v204 = checked_shr(v200,v203)
            v205 = (v202|v204)
            v206 = 562949953421311
            v207 = (v200&v206)
            v208 = 0
            v209 = (v207!=v208)
            v210 = 1
            v211 = (v205|v210)
            v212 = (v211 if v209 else v205)
            v213 = ((v192+v193)&MASK)
            v214 = 4096
            v215 = ((v213-v214)&MASK)
            v216 = pack64(v189,v215,v212)
            return v216
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def pack64(v0,v1,v2):
    pc='b0'
    while True:
        if pc=='b0':
            v3 = 0
            v4 = (v2==v3)
            if v4:
                v5, = v0,
                pc='b1'
                continue
            else:
                v11,v12,v13 = v0,v1,v2
                pc='b3'
                continue
        if pc=='b1':
            return v5
        if pc=='b3':
            v14 = 72057594037927936
            v15 = (v13>=v14)
            if v15:
                v16,v17,v18 = v11,v12,v13
                pc='b4'
                continue
            else:
                v25,v26,v27 = v11,v12,v13
                pc='b6'
                continue
        if pc=='b4':
            v22 = 1
            v23 = shrjam(v18,v22)
            v24 = ((v17+v22)&MASK)
            v11,v12,v13 = v16,v24,v23
            pc='b3'
            continue
        if pc=='b6':
            v28 = 36028797018963968
            v29 = (v27<v28)
            if v29:
                v30,v31,v32 = v25,v26,v27
                pc='b7'
                continue
            else:
                v33,v34,v35 = v25,v26,v27
                pc='b8'
                continue
        if pc=='b7':
            v36 = 1
            v37 = checked_shl(v32,v36)
            v38 = ((v31-v36)&MASK)
            v25,v26,v27 = v30,v38,v37
            pc='b6'
            continue
        if pc=='b8':
            v39 = 3074
            v40 = (v34<v39)
            if v40:
                v41,v42,v43 = v33,v34,v35
                pc='b9'
                continue
            else:
                v50,v51,v52 = v33,v34,v35
                pc='b11'
                continue
        if pc=='b9':
            v47 = 3074
            v48 = ((v47-v42)&MASK)
            v49 = shrjam(v43,v48)
            v50,v51,v52 = v41,v47,v49
            pc='b11'
            continue
        if pc=='b11':
            v53 = 7
            v54 = (v52&v53)
            v55 = 3
            v56 = checked_shr(v52,v55)
            v57 = 4
            v58 = (v54>v57)
            v59 = (v54==v57)
            v60 = 1
            v61 = (v56&v60)
            v62 = 0
            v63 = (v61!=v62)
            v64 = (v59 and v63)
            v65 = (v58 or v64)
            v66 = ((v56+v60)&MASK)
            v67 = (v66 if v65 else v56)
            v68 = 9007199254740992
            v69 = (v67>=v68)
            if v69:
                v70,v71,v74 = v50,v51,v67
                pc='b12'
                continue
            else:
                v83,v84,v87 = v50,v51,v67
                pc='b14'
                continue
        if pc=='b12':
            v80 = 1
            v81 = checked_shr(v74,v80)
            v82 = ((v71+v80)&MASK)
            v83,v84,v87 = v70,v82,v81
            pc='b14'
            continue
        if pc=='b14':
            v88 = 5120
            v89 = (v84>=v88)
            if v89:
                v90, = v83,
                pc='b15'
                continue
            else:
                v95,v96,v99 = v83,v84,v87
                pc='b16'
                continue
        if pc=='b15':
            v100 = 9218868437227405312
            v101 = (v90|v100)
            return v101
        if pc=='b16':
            v102 = 4503599627370496
            v103 = (v99>=v102)
            if v103:
                v104,v105,v108 = v95,v96,v99
                pc='b17'
                continue
            else:
                v109,v113 = v95,v99
                pc='b18'
                continue
        if pc=='b17':
            v114 = 3073
            v115 = ((v105-v114)&MASK)
            v116 = 52
            v117 = checked_shl(v115,v116)
            v118 = (v104|v117)
            v119 = 4503599627370495
            v120 = (v108&v119)
            v121 = (v118|v120)
            return v121
        if pc=='b18':
            v122 = (v109|v113)
            return v122
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def multiply_high(v0,v1):
    pc='b0'
    while True:
        if pc=='b0':
            v2 = 4294967295
            v3 = (v0&v2)
            v4 = 32
            v5 = checked_shr(v0,v4)
            v6 = (v1&v2)
            v7 = checked_shr(v1,v4)
            v8 = ((v3*v6)&MASK)
            v9 = ((v3*v7)&MASK)
            v10 = ((v5*v6)&MASK)
            v11 = checked_shr(v8,v4)
            v12 = (v9&v2)
            v13 = ((v11+v12)&MASK)
            v14 = (v10&v2)
            v15 = ((v13+v14)&MASK)
            v16 = ((v5*v7)&MASK)
            v17 = checked_shr(v9,v4)
            v18 = ((v16+v17)&MASK)
            v19 = checked_shr(v10,v4)
            v20 = ((v18+v19)&MASK)
            v21 = checked_shr(v15,v4)
            v22 = ((v20+v21)&MASK)
            return v22
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def native_elu_fma64(a,b,c):
    pc='start'
    while True:
        if pc=='start':
            e1 = 9223372036854775807
            e2 = 9218868437227405312
            e3 = 0
            e4 = (a&e1)
            e5 = (b&e1)
            e6 = (c&e1)
            e7 = (e4>=e2)
            e8 = (e5>=e2)
            e9 = (e7 or e8)
            e10 = (e6>=e2)
            e11 = (e9 or e10)
            e12 = (e4==e3)
            e13 = (e5==e3)
            e14 = (e12 or e13)
            e15 = (e11 or e14)
            if e15:
                e16,e17,e18 = a,b,c
                pc='nonfinite_or_zero_product'
                continue
            else:
                e21,e22,e23,e24 = a,b,c,e6
                pc='finite'
                continue
        if pc=='nonfinite_or_zero_product':
            e19 = mul64(e16,e17)
            e20 = add64(e19,e18)
            return e20
        if pc=='finite':
            e25 = 0
            e26 = (e24==e25)
            if e26:
                e27,e28 = e21,e22
                pc='zero_addend'
                continue
            else:
                e30,e31,e32 = e21,e22,e23
                pc='decode'
                continue
        if pc=='zero_addend':
            e29 = mul64(e27,e28)
            return e29
        if pc=='decode':
            e33 = 9223372036854775808
            e34 = (e30^e31)
            e35 = (e34&e33)
            e36 = (e32&e33)
            e37 = 52
            e38 = checked_shr(e30,e37)
            e39 = 2047
            e40 = (e38&e39)
            e41 = 0
            e42 = (e40!=e41)
            e43 = 4503599627370495
            e44 = (e30&e43)
            e45 = 4503599627370496
            e46 = (e44|e45)
            e47 = (e46 if e42 else e44)
            e48 = 1
            e49 = (e40 if e42 else e48)
            e50 = 3073
            e51 = ((e49+e50)&MASK)
            e52 = 52
            e53 = checked_shr(e31,e52)
            e54 = 2047
            e55 = (e53&e54)
            e56 = 0
            e57 = (e55!=e56)
            e58 = 4503599627370495
            e59 = (e31&e58)
            e60 = 4503599627370496
            e61 = (e59|e60)
            e62 = (e61 if e57 else e59)
            e63 = 1
            e64 = (e55 if e57 else e63)
            e65 = 3073
            e66 = ((e64+e65)&MASK)
            e67 = 52
            e68 = checked_shr(e32,e67)
            e69 = 2047
            e70 = (e68&e69)
            e71 = 0
            e72 = (e70!=e71)
            e73 = 4503599627370495
            e74 = (e32&e73)
            e75 = 4503599627370496
            e76 = (e74|e75)
            e77 = (e76 if e72 else e74)
            e78 = 1
            e79 = (e70 if e72 else e78)
            e80 = 3073
            e81 = ((e79+e80)&MASK)
            e82,e83,e84,e85,e86,e87,e88,e89 = e47,e51,e62,e66,e77,e81,e35,e36
            pc='normalize_a'
            continue
        if pc=='normalize_a':
            e90 = 4503599627370496
            e91 = (e82<e90)
            if e91:
                e92,e93,e94,e95,e96,e97,e98,e99 = e82,e83,e84,e85,e86,e87,e88,e89
                pc='normalize_a_left'
                continue
            else:
                e104,e105,e106,e107,e108,e109,e110,e111 = e82,e83,e84,e85,e86,e87,e88,e89
                pc='normalize_b'
                continue
        if pc=='normalize_a_left':
            e100 = 1
            e101 = checked_shl(e92,e100)
            e102 = 1
            e103 = ((e93-e102)&MASK)
            e82,e83,e84,e85,e86,e87,e88,e89 = e101,e103,e94,e95,e96,e97,e98,e99
            pc='normalize_a'
            continue
        if pc=='normalize_b':
            e112 = 4503599627370496
            e113 = (e106<e112)
            if e113:
                e114,e115,e116,e117,e118,e119,e120,e121 = e104,e105,e106,e107,e108,e109,e110,e111
                pc='normalize_b_left'
                continue
            else:
                e126,e127,e128,e129,e130,e131,e132,e133 = e104,e105,e106,e107,e108,e109,e110,e111
                pc='normalize_c'
                continue
        if pc=='normalize_b_left':
            e122 = 1
            e123 = checked_shl(e116,e122)
            e124 = 1
            e125 = ((e117-e124)&MASK)
            e104,e105,e106,e107,e108,e109,e110,e111 = e114,e115,e123,e125,e118,e119,e120,e121
            pc='normalize_b'
            continue
        if pc=='normalize_c':
            e134 = 4503599627370496
            e135 = (e130<e134)
            if e135:
                e136,e137,e138,e139,e140,e141,e142,e143 = e126,e127,e128,e129,e130,e131,e132,e133
                pc='normalize_c_left'
                continue
            else:
                e148,e149,e150,e151,e152,e153,e154,e155 = e126,e127,e128,e129,e130,e131,e132,e133
                pc='product'
                continue
        if pc=='normalize_c_left':
            e144 = 1
            e145 = checked_shl(e140,e144)
            e146 = 1
            e147 = ((e141-e146)&MASK)
            e126,e127,e128,e129,e130,e131,e132,e133 = e136,e137,e138,e139,e145,e147,e142,e143
            pc='normalize_c'
            continue
        if pc=='product':
            e156 = multiply_high(e148,e150)
            e157 = ((e148*e150)&MASK)
            e158 = 10
            e159 = checked_shl(e156,e158)
            e160 = 54
            e161 = checked_shr(e157,e160)
            e162 = (e159|e161)
            e163 = 10
            e164 = checked_shl(e157,e163)
            e165 = 2
            e166 = checked_shr(e152,e165)
            e167 = 62
            e168 = checked_shl(e152,e167)
            e169 = ((e149+e151)&MASK)
            e170 = 4096
            e171 = ((e169-e170)&MASK)
            e172 = (e171>=e153)
            if e172:
                e173,e174,e175,e176,e177,e178,e179,e180 = e171,e153,e162,e164,e166,e168,e154,e155
                pc='align_c'
                continue
            else:
                e184,e185,e186,e187,e188,e189,e190,e191 = e171,e153,e162,e164,e166,e168,e154,e155
                pc='align_product'
                continue
        if pc=='align_c':
            e181 = ((e173-e174)&MASK)
            e182 = native_elu_shift128_high(e177,e178,e181)
            e183 = native_elu_shift128_low(e177,e178,e181)
            e195,e196,e197,e198,e199,e200,e201 = e173,e175,e176,e182,e183,e179,e180
            pc='combine'
            continue
        if pc=='align_product':
            e192 = ((e185-e184)&MASK)
            e193 = native_elu_shift128_high(e186,e187,e192)
            e194 = native_elu_shift128_low(e186,e187,e192)
            e195,e196,e197,e198,e199,e200,e201 = e185,e193,e194,e188,e189,e190,e191
            pc='combine'
            continue
        if pc=='combine':
            e202 = (e200==e201)
            if e202:
                e203,e204,e205,e206,e207,e208,e209 = e195,e196,e197,e198,e199,e200,e201
                pc='same_sign'
                continue
            else:
                e218,e219,e220,e221,e222,e223,e224 = e195,e196,e197,e198,e199,e200,e201
                pc='opposite'
                continue
        if pc=='same_sign':
            e210 = ((e205+e207)&MASK)
            e211 = (e210<e205)
            e212 = 1
            e213 = 0
            e214 = (e212 if e211 else e213)
            e215 = ((e204+e206)&MASK)
            e216 = ((e215+e214)&MASK)
            e217 = native_elu_pack128(e208,e203,e216,e210)
            return e217
        if pc=='opposite':
            e225 = (e219>e221)
            e226 = (e219==e221)
            e227 = (e220>=e222)
            e228 = (e226 and e227)
            e229 = (e225 or e228)
            e230 = (e219 if e229 else e221)
            e231 = (e220 if e229 else e222)
            e232 = (e221 if e229 else e219)
            e233 = (e222 if e229 else e220)
            e234 = (e223 if e229 else e224)
            e235 = (e231<e233)
            e236 = 1
            e237 = 0
            e238 = (e236 if e235 else e237)
            e239 = ((e230-e232)&MASK)
            e240 = ((e239-e238)&MASK)
            e241 = ((e231-e233)&MASK)
            e242 = native_elu_pack128(e234,e218,e240,e241)
            return e242
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def native_elu_pack128(sign,exponent,high,low):
    pc='start'
    while True:
        if pc=='start':
            e1 = (high|low)
            e2 = 0
            e3 = (e1==e2)
            if e3:
                pc='zero'
                continue
            else:
                e5,e6,e7,e8 = sign,exponent,high,low
                pc='normalize'
                continue
        if pc=='zero':
            e4 = 0
            return e4
        if pc=='normalize':
            e9 = 1125899906842624
            e10 = (e7<e9)
            if e10:
                e11,e12,e13,e14 = e5,e6,e7,e8
                pc='left'
                continue
            else:
                e24,e25,e26,e27 = e5,e6,e7,e8
                pc='round'
                continue
        if pc=='left':
            e15 = 1
            e16 = checked_shl(e13,e15)
            e17 = 63
            e18 = checked_shr(e14,e17)
            e19 = (e16|e18)
            e20 = 1
            e21 = ((e12-e20)&MASK)
            e22 = 1
            e23 = checked_shl(e14,e22)
            e5,e6,e7,e8 = e11,e21,e19,e23
            pc='normalize'
            continue
        if pc=='round':
            e28 = 5
            e29 = checked_shl(e26,e28)
            e30 = 59
            e31 = checked_shr(e27,e30)
            e32 = (e29|e31)
            e33 = 576460752303423487
            e34 = (e27&e33)
            e35 = 0
            e36 = (e34!=e35)
            e37 = 1
            e38 = (e32|e37)
            e39 = (e38 if e36 else e32)
            e40 = pack64(e24,e25,e39)
            return e40
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def native_elu_shift128_low(high,low,shift):
    pc='start'
    while True:
        if pc=='start':
            e1 = 0
            e2 = (shift==e1)
            if e2:
                e3, = low,
                pc='unchanged'
                continue
            else:
                e4,e5,e6 = high,low,shift
                pc='classify'
                continue
        if pc=='unchanged':
            return e3
        if pc=='classify':
            e7 = 64
            e8 = (e6<e7)
            if e8:
                e9,e10,e11 = e4,e5,e6
                pc='small'
                continue
            else:
                e27,e28,e29 = e4,e5,e6
                pc='wide'
                continue
        if pc=='small':
            e12 = 64
            e13 = ((e12-e11)&MASK)
            e14 = checked_shl(e9,e13)
            e15 = checked_shr(e10,e11)
            e16 = 1
            e17 = checked_shl(e16,e11)
            e18 = 1
            e19 = ((e17-e18)&MASK)
            e20 = (e10&e19)
            e21 = 0
            e22 = (e20!=e21)
            e23 = (e14|e15)
            e24 = 1
            e25 = (e23|e24)
            e26 = (e25 if e22 else e23)
            return e26
        if pc=='wide':
            e30 = 128
            e31 = (e29<e30)
            if e31:
                e32,e33,e34 = e27,e28,e29
                pc='middle'
                continue
            else:
                e49,e50 = e27,e28
                pc='all'
                continue
        if pc=='middle':
            e35 = 64
            e36 = ((e34-e35)&MASK)
            e37 = checked_shr(e32,e36)
            e38 = 1
            e39 = checked_shl(e38,e36)
            e40 = 1
            e41 = ((e39-e40)&MASK)
            e42 = (e32&e41)
            e43 = (e42|e33)
            e44 = 0
            e45 = (e43!=e44)
            e46 = 1
            e47 = (e37|e46)
            e48 = (e47 if e45 else e37)
            return e48
        if pc=='all':
            e51 = (e49|e50)
            e52 = 0
            e53 = (e51!=e52)
            e54 = 1
            e55 = 0
            e56 = (e54 if e53 else e55)
            return e56
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def native_elu_shift128_high(high,low,shift):
    pc='start'
    while True:
        if pc=='start':
            e1 = 64
            e2 = (shift<e1)
            if e2:
                e3,e4 = high,shift
                pc='small'
                continue
            else:
                pc='zero'
                continue
        if pc=='small':
            e5 = checked_shr(e3,e4)
            return e5
        if pc=='zero':
            e6 = 0
            return e6
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def add64(v0,v1):
    pc='b0'
    while True:
        if pc=='b0':
            v2 = 9223372036854775807
            v3 = (v0&v2)
            v4 = (v1&v2)
            v5 = 9218868437227405312
            v6 = (v3>v5)
            v7 = (v4>v5)
            v8 = (v6 or v7)
            if v8:
                pc='b1'
                continue
            else:
                v13,v14,v15,v16 = v0,v1,v3,v4
                pc='b2'
                continue
        if pc=='b1':
            v17 = 9221120237041090560
            return v17
        if pc=='b2':
            v18 = 9218868437227405312
            v19 = (v15==v18)
            if v19:
                v20,v21,v23 = v13,v14,v16
                pc='b3'
                continue
            else:
                v24,v25,v26,v27 = v13,v14,v15,v16
                pc='b4'
                continue
        if pc=='b3':
            v28 = 9218868437227405312
            v29 = (v23==v28)
            v30 = (v20^v21)
            v31 = 9223372036854775808
            v32 = (v30&v31)
            v33 = 0
            v34 = (v32!=v33)
            v35 = (v29 and v34)
            v36 = 9221120237041090560
            v37 = (v36 if v35 else v20)
            return v37
        if pc=='b4':
            v38 = 9218868437227405312
            v39 = (v27==v38)
            if v39:
                v41, = v25,
                pc='b5'
                continue
            else:
                v44,v45,v46,v47 = v24,v25,v26,v27
                pc='b6'
                continue
        if pc=='b5':
            return v41
        if pc=='b6':
            v48 = 0
            v49 = (v46==v48)
            v50 = (v47==v48)
            v51 = (v49 and v50)
            if v51:
                v52,v53 = v44,v45
                pc='b7'
                continue
            else:
                v56,v57,v58,v59 = v44,v45,v46,v47
                pc='b8'
                continue
        if pc=='b7':
            v60 = (v52&v53)
            v61 = 9223372036854775808
            v62 = (v60&v61)
            return v62
        if pc=='b8':
            v63 = 0
            v64 = (v58==v63)
            if v64:
                v66, = v57,
                pc='b9'
                continue
            else:
                v69,v70,v71,v72 = v56,v57,v58,v59
                pc='b10'
                continue
        if pc=='b9':
            return v66
        if pc=='b10':
            v73 = 0
            v74 = (v72==v73)
            if v74:
                v75, = v69,
                pc='b11'
                continue
            else:
                v79,v80,v81,v82 = v69,v70,v71,v72
                pc='b12'
                continue
        if pc=='b11':
            return v75
        if pc=='b12':
            v83 = (v81<v82)
            if v83:
                v92,v93 = v80,v79
                pc='b15'
                continue
            else:
                v92,v93 = v79,v80
                pc='b15'
                continue
        if pc=='b15':
            v96 = 9223372036854775808
            v97 = (v92&v96)
            v98 = (v93&v96)
            v99 = 52
            v100 = checked_shr(v92,v99)
            v101 = 2047
            v102 = (v100&v101)
            v103 = checked_shr(v93,v99)
            v104 = (v103&v101)
            v105 = 4503599627370495
            v106 = (v92&v105)
            v107 = (v93&v105)
            v108 = 0
            v109 = (v102!=v108)
            if v109:
                v114,v115,v116,v117,v118,v119 = v97,v98,v102,v104,v106,v107
                pc='b16'
                continue
            else:
                v124,v125,v127,v128,v129 = v97,v98,v104,v106,v107
                pc='b17'
                continue
        if pc=='b16':
            v130 = 4503599627370496
            v131 = (v118|v130)
            v137,v138,v139,v140,v141,v142 = v114,v115,v116,v117,v131,v119
            pc='b18'
            continue
        if pc=='b17':
            v132 = 1
            v137,v138,v139,v140,v141,v142 = v124,v125,v132,v127,v128,v129
            pc='b18'
            continue
        if pc=='b18':
            v143 = 0
            v144 = (v140!=v143)
            if v144:
                v149,v150,v151,v152,v153,v154 = v137,v138,v139,v140,v141,v142
                pc='b19'
                continue
            else:
                v159,v160,v161,v163,v164 = v137,v138,v139,v141,v142
                pc='b20'
                continue
        if pc=='b19':
            v165 = 4503599627370496
            v166 = (v154|v165)
            v172,v173,v174,v175,v176,v177 = v149,v150,v151,v152,v153,v166
            pc='b21'
            continue
        if pc=='b20':
            v167 = 1
            v172,v173,v174,v175,v176,v177 = v159,v160,v161,v167,v163,v164
            pc='b21'
            continue
        if pc=='b21':
            v178 = 3
            v179 = checked_shl(v176,v178)
            v180 = checked_shl(v177,v178)
            v181 = ((v174-v175)&MASK)
            v182 = shrjam(v180,v181)
            v183 = 0
            v184 = (v172==v173)
            if v184:
                v189,v191,v193,v194 = v172,v174,v179,v182
                pc='b22'
                continue
            else:
                v200,v202,v204,v205 = v172,v174,v179,v182
                pc='b23'
                continue
        if pc=='b22':
            v207 = ((v193+v194)&MASK)
            v238,v240,v244 = v189,v191,v207
            pc='b26'
            continue
        if pc=='b23':
            v208 = ((v204-v205)&MASK)
            v209 = 0
            v210 = (v208==v209)
            if v210:
                pc='b24'
                continue
            else:
                v238,v240,v244 = v200,v202,v208
                pc='b26'
                continue
        if pc=='b24':
            v233 = 0
            return v233
        if pc=='b26':
            v245 = 3073
            v246 = ((v240+v245)&MASK)
            v247 = pack64(v238,v246,v244)
            return v247
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def native_elu_exp2_table(index):
    pc='start'
    while True:
        if pc=='start':
            e1 = 4607182418800017408
            e2 = 1
            e3 = (index==e2)
            e4 = 4607281034790536564
            e5 = (e4 if e3 else e1)
            e6 = 2
            e7 = (index==e6)
            e8 = 4607381810190059791
            e9 = (e8 if e7 else e5)
            e10 = 3
            e11 = (index==e10)
            e12 = 4607484792283487057
            e13 = (e12 if e11 else e9)
            e14 = 4
            e15 = (index==e14)
            e16 = 4607590029391122811
            e17 = (e16 if e15 else e13)
            e18 = 5
            e19 = (index==e18)
            e20 = 4607697570891348394
            e21 = (e20 if e19 else e17)
            e22 = 6
            e23 = (index==e22)
            e24 = 4607807467243790904
            e25 = (e24 if e23 else e21)
            e26 = 7
            e27 = (index==e26)
            e28 = 4607919770012999393
            e29 = (e28 if e27 else e25)
            e30 = 8
            e31 = (index==e30)
            e32 = 4608034531892639509
            e33 = (e32 if e31 else e29)
            e34 = 9
            e35 = (index==e34)
            e36 = 4608151806730217931
            e37 = (e36 if e35 else e33)
            e38 = 10
            e39 = (index==e38)
            e40 = 4608271649552348194
            e41 = (e40 if e39 else e37)
            e42 = 11
            e43 = (index==e42)
            e44 = 4608394116590569773
            e45 = (e44 if e43 else e41)
            e46 = 12
            e47 = (index==e46)
            e48 = 4608519265307732519
            e49 = (e48 if e47 else e45)
            e50 = 13
            e51 = (index==e50)
            e52 = 4608647154424958850
            e53 = (e52 if e51 else e49)
            e54 = 14
            e55 = (index==e54)
            e56 = 4608777843949196329
            e57 = (e56 if e55 else e53)
            e58 = 15
            e59 = (index==e58)
            e60 = 4608911395201373573
            e61 = (e60 if e59 else e57)
            e62 = 16
            e63 = (index==e62)
            e64 = 4609047870845172685
            e65 = (e64 if e63 else e61)
            e66 = 17
            e67 = (index==e66)
            e68 = 4609187334916431732
            e69 = (e68 if e67 else e65)
            e70 = 18
            e71 = (index==e70)
            e72 = 4609329852853191047
            e73 = (e72 if e71 else e69)
            e74 = 19
            e75 = (index==e74)
            e76 = 4609475491526397459
            e77 = (e76 if e75 else e73)
            e78 = 20
            e79 = (index==e78)
            e80 = 4609624319271280859
            e81 = (e80 if e79 else e77)
            e82 = 21
            e83 = (index==e82)
            e84 = 4609776405919417829
            e85 = (e84 if e83 else e81)
            e86 = 22
            e87 = (index==e86)
            e88 = 4609931822831497360
            e89 = (e88 if e87 else e85)
            e90 = 23
            e91 = (index==e90)
            e92 = 4610090642930804061
            e93 = (e92 if e91 else e89)
            e94 = 24
            e95 = (index==e94)
            e96 = 4610252940737434541
            e97 = (e96 if e95 else e93)
            e98 = 25
            e99 = (index==e98)
            e100 = 4610418792403263047
            e101 = (e100 if e99 else e97)
            e102 = 26
            e103 = (index==e102)
            e104 = 4610588275747672732
            e105 = (e104 if e103 else e101)
            e106 = 27
            e107 = (index==e106)
            e108 = 4610761470294069353
            e109 = (e108 if e107 else e105)
            e110 = 28
            e111 = (index==e110)
            e112 = 4610938457307194503
            e113 = (e112 if e111 else e109)
            e114 = 29
            e115 = (index==e114)
            e116 = 4611119319831255903
            e117 = (e116 if e115 else e113)
            e118 = 30
            e119 = (index==e118)
            e120 = 4611304142728892634
            e121 = (e120 if e119 else e117)
            e122 = 31
            e123 = (index==e122)
            e124 = 4611493012720993600
            e125 = (e124 if e123 else e121)
            return e125
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def sub64(v0,v1):
    pc='b0'
    while True:
        if pc=='b0':
            v2 = 9223372036854775808
            v3 = (v1^v2)
            v4 = add64(v0,v3)
            return v4
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def opt_in_round_rne_word(word,dtype):
    pc='integer'
    while True:
        if pc=='integer':
            two = 2
            is_integer = (dtype==two)
            if is_integer:
                wu, = word,
                pc='unchanged'
                continue
            else:
                w3,d3 = word,dtype
                pc='float32'
                continue
        if pc=='unchanged':
            return wu
        if pc=='float32':
            zero3 = 0
            selected3 = (d3==zero3)
            if selected3:
                w32, = w3,
                pc='format32'
                continue
            else:
                w6,d6 = w3,d3
                pc='float64'
                continue
        if pc=='format32':
            f32 = 23
            b32 = 127
            e32 = 255
            s32 = 2147483648
            n32 = 0
            r32 = opt_in_round_rne_binary(w32,f32,b32,e32,s32,n32)
            return r32
        if pc=='float64':
            four6 = 4
            selected6 = (d6==four6)
            if selected6:
                w64, = w6,
                pc='format64'
                continue
            else:
                w1,d1 = w6,d6
                pc='float16'
                continue
        if pc=='format64':
            f64 = 52
            b64 = 1023
            e64 = 2047
            s64 = 9223372036854775808
            n64 = 0
            r64 = opt_in_round_rne_binary(w64,f64,b64,e64,s64,n64)
            return r64
        if pc=='float16':
            five1 = 5
            selected1 = (d1==five1)
            if selected1:
                w16, = w1,
                pc='format16'
                continue
            else:
                wb, = w1,
                pc='bfloat16'
                continue
        if pc=='format16':
            f16 = 10
            b16 = 15
            e16 = 31
            s16 = 32768
            n16 = 0
            r16 = opt_in_round_rne_binary(w16,f16,b16,e16,s16,n16)
            return r16
        if pc=='bfloat16':
            fb = 7
            bb = 127
            eb = 255
            sb = 32768
            nb = 65535
            rb = opt_in_round_rne_binary(wb,fb,bb,eb,sb,nb)
            return rb
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def opt_in_round_rne_binary(word,fraction,bias,exponent_all,signmask,nan_encoding):
    pc='inspect'
    while True:
        if pc=='inspect':
            one = 1
            magnitude_mask = ((signmask-one)&MASK)
            magnitude = (word&magnitude_mask)
            infinity = checked_shl(exponent_all,fraction)
            nan = (magnitude>infinity)
            if nan:
                wq,fq,nq = word,fraction,nan_encoding
                pc='quiet'
                continue
            else:
                wf,ff,bf,sf,mf = word,fraction,bias,signmask,magnitude
                pc='finite'
                continue
        if pc=='quiet':
            oneq = 1
            zeroq = 0
            quiet_at = ((fq-oneq)&MASK)
            quiet_mask = checked_shl(oneq,quiet_at)
            payload_preserved = (wq|quiet_mask)
            canonical = (nq!=zeroq)
            quieted = (nq if canonical else payload_preserved)
            return quieted
        if pc=='finite':
            integral_exp = ((bf+ff)&MASK)
            integral_at = checked_shl(integral_exp,ff)
            integral = (mf>=integral_at)
            if integral:
                wu, = wf,
                pc='unchanged'
                continue
            else:
                ws,fs,bs,ss,ms = wf,ff,bf,sf,mf
                pc='small'
                continue
        if pc=='unchanged':
            return wu
        if pc=='small':
            ones = 1
            half_exp = ((bs-ones)&MASK)
            half = checked_shl(half_exp,fs)
            at_most_half = (ms<=half)
            sign = (ws&ss)
            if at_most_half:
                zero_word, = sign,
                pc='signed_zero'
                continue
            else:
                wb,fb,bb,mb,sb = ws,fs,bs,ms,sign
                pc='below_one'
                continue
        if pc=='signed_zero':
            return zero_word
        if pc=='below_one':
            one_word = checked_shl(bb,fb)
            under = (mb<one_word)
            signed_one = (sb|one_word)
            if under:
                wu, = signed_one,
                pc='unchanged'
                continue
            else:
                wm,fm,bm,mm = wb,fb,bb,mb
                pc='fraction_bits'
                continue
        if pc=='fraction_bits':
            exponent = checked_shr(mm,fm)
            boundary = ((bm+fm)&MASK)
            discarded_bits = ((boundary-exponent)&MASK)
            onem = 1
            unit = checked_shl(onem,discarded_bits)
            discarded_mask = ((unit-onem)&MASK)
            all_ones = 18446744073709551615
            keep = (discarded_mask^all_ones)
            chopped = (wm&keep)
            remainder = (mm&discarded_mask)
            halfway = checked_shr(unit,onem)
            greater = (remainder>halfway)
            tie = (remainder==halfway)
            integer = checked_shr(mm,discarded_bits)
            parity = (integer&onem)
            odd = (parity==onem)
            round_tie = (tie and odd)
            advance = (greater or round_tie)
            rounded_up = ((chopped+unit)&MASK)
            rounded = (rounded_up if advance else chopped)
            return rounded
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def widen32(v0):
    pc='b0'
    while True:
        if pc=='b0':
            v1 = 2147483648
            v2 = (v0&v1)
            v3 = 32
            v4 = checked_shl(v2,v3)
            v5 = 23
            v6 = checked_shr(v0,v5)
            v7 = 255
            v8 = (v6&v7)
            v9 = 8388607
            v10 = (v0&v9)
            v11 = (v8==v7)
            if v11:
                v13,v15 = v4,v10
                pc='b1'
                continue
            else:
                v17,v18,v19 = v4,v8,v10
                pc='b2'
                continue
        if pc=='b1':
            v20 = 0
            v21 = (v15!=v20)
            if v21:
                v23,v25 = v13,v15
                pc='b3'
                continue
            else:
                v27, = v13,
                pc='b4'
                continue
        if pc=='b2':
            v37 = 0
            v38 = (v18!=v37)
            if v38:
                v40,v41,v42 = v17,v18,v19
                pc='b5'
                continue
            else:
                v44,v46 = v17,v19
                pc='b6'
                continue
        if pc=='b3':
            v30 = 9221120237041090560
            v31 = (v23|v30)
            v32 = 29
            v33 = checked_shl(v25,v32)
            v34 = (v31|v33)
            return v34
        if pc=='b4':
            v35 = 9218868437227405312
            v36 = (v27|v35)
            return v36
        if pc=='b5':
            v47 = 896
            v48 = ((v41+v47)&MASK)
            v49 = 52
            v50 = checked_shl(v48,v49)
            v51 = (v40|v50)
            v52 = 29
            v53 = checked_shl(v42,v52)
            v54 = (v51|v53)
            return v54
        if pc=='b6':
            v55 = 0
            v56 = (v46==v55)
            if v56:
                v58, = v44,
                pc='b7'
                continue
            else:
                v62,v64 = v44,v46
                pc='b8'
                continue
        if pc=='b7':
            return v58
        if pc=='b8':
            v65 = 897
            v67,v68,v69 = v62,v65,v64
            pc='b9'
            continue
        if pc=='b9':
            v70 = 8388608
            v71 = (v69<v70)
            if v71:
                v73,v74,v75 = v67,v68,v69
                pc='b10'
                continue
            else:
                v77,v78,v79 = v67,v68,v69
                pc='b11'
                continue
        if pc=='b10':
            v80 = 1
            v81 = checked_shl(v75,v80)
            v82 = ((v74-v80)&MASK)
            v67,v68,v69 = v73,v82,v81
            pc='b9'
            continue
        if pc=='b11':
            v83 = 52
            v84 = checked_shl(v78,v83)
            v85 = (v77|v84)
            v86 = 8388607
            v87 = (v79&v86)
            v88 = 29
            v89 = checked_shl(v87,v88)
            v90 = (v85|v89)
            return v90
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def native_elu_vector_exp_negative(x):
    pc='start'
    while True:
        if pc=='start':
            e1 = 3268411392
            e2 = ltf(x,e1)
            e3 = 0
            e4 = (e2!=e3)
            if e4:
                pc='zero'
                continue
            else:
                e6, = x,
                pc='calculate'
                continue
        if pc=='zero':
            e5 = 0
            return e5
        if pc=='calculate':
            e7 = 1069066811
            e8 = mulf(e6,e7)
            e9 = 0
            e10 = opt_in_round_rne_word(e8,e9)
            e11 = round_magnitude(e10)
            e12 = fromu(e11)
            e13 = 2147483648
            e14 = (e12^e13)
            e15 = 0
            e16 = (e11==e15)
            e17 = 0
            e18 = (e17 if e16 else e14)
            e19 = 3207688704
            e20 = fmaf(e18,e19,e6)
            e21 = 3049242254
            e22 = fmaf(e18,e21,e20)
            e23 = 961555418
            e24 = 985044681
            e25 = fmaf(e23,e22,e24)
            e26 = 1007192230
            e27 = fmaf(e25,e22,e26)
            e28 = 1026206330
            e29 = fmaf(e27,e22,e28)
            e30 = 1042983595
            e31 = fmaf(e29,e22,e30)
            e32 = 1056964608
            e33 = fmaf(e31,e22,e32)
            e34 = 1065353216
            e35 = mulf(e22,e22)
            e36 = fmaf(e35,e33,e22)
            e37 = addf(e34,e36)
            e38 = native_elu_negative_scale(e37,e11)
            return e38
        raise AssertionError(pc)
@lru_cache(maxsize=None)
def native_elu_negative_scale(word,magnitude):
    pc='start'
    while True:
        if pc=='start':
            e1 = 1
            e2 = checked_shr(magnitude,e1)
            e3 = ((magnitude-e2)&MASK)
            e4 = 127
            e5 = ((e4-e3)&MASK)
            e6 = 127
            e7 = ((e6-e2)&MASK)
            e8 = 23
            e9 = checked_shl(e5,e8)
            e10 = 23
            e11 = checked_shl(e7,e10)
            e12 = mulf(word,e9)
            e13 = mulf(e12,e11)
            return e13
        raise AssertionError(pc)
