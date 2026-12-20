    required = [["scalar_binary","divf"],["scalar_previous_back_binary","divf"],["scalar_previous_back_binary","mulf"],["scalar_previous_back_binary","negf"],["scalar_previous_back_binary","incoming_gadd_first"],["scalar_previous_back_binary","incoming_gadd_second"],["incoming_gadd_first","incoming_gadd"],["incoming_gadd_second","incoming_gadd"],["divf","packf"],["packf","shrjam"],["record_body","saved_create"],["binary_saved_bind","binary_saved_retain_one"],["binary_saved_retain_one","node_retain"],["release_backward_saved","dtype_mask_release"],["dtype_mask_release","binary_saved_release"],["binary_saved_release","node_release"],["release_backward_saved_body","saved_release"]]
    for caller, callee in required:
        c.need(callee in bodies[caller]["callees"], "complete original Div arithmetic/Saved ownership edge")
    for key in ("division_kernel", "saved_create", "saved_parent", "saved_release", "saved_storage", "backward_controller"):
        for caller, callee in zip(routes[key], routes[key][1:]):
            c.need(caller in bodies and callee in bodies and callee in bodies[caller]["callees"],
                   "complete additional Div source route: " + caller + " -> " + callee)
    c.need('v30:u64 = call(v27,v28) {"function":"divf"}' in bodies["scalar_binary"]["body"]
           and 'v168:u64 = call(v151,v167) {"function":"divf"}' in bodies["scalar_previous_back_binary"]["body"]
           and "  v348:u64 = call(v346,v347) {\"function\":\"divf\"}\n  v349:u64 = call(v348,v347) {\"function\":\"divf\"}\n  v350:u64 = call(v330,v349) {\"function\":\"mulf\"}\n  v351:u64 = call(v350) {\"function\":\"negf\"}" in bodies["scalar_previous_back_binary"]["body"],
           "public2/4 forward and exact two-division right derivative rounding order")
    c.need("block b26(v245:mutbuf,v246:u64,v247:u64,v248:u64,v249:u64,v250:u64,v251:u64,v252:u64,v253:u64,v254:u64,v255:u64)\n  v256:u64 = const() {\"value\":4}\n  v257:bool = compare.eq(v247,v256)\n  branch v257 b27(v245,v246,v247,v248,v249,v250,v251,v252,v255) b29(v245,v246,v247,v248,v249,v250,v251,v252,v253,v254,v255)\nblock b27(v258:mutbuf,v259:u64,v260:u64,v261:u64,v262:u64,v263:u64,v264:u64,v265:u64,v268:u64)\n  v280:u64 = bit.or(v264,v265)\n  jump b29(v258,v259,v260,v261,v262,v263,v264,v265,v265,v280,v268)\n" in bodies["record_body"]["body"]
           and "block b4(v29:mutbuf,v30:u64,v31:u64,v32:u64)\n  v35:u64 = const() {\"value\":0}\n  v36:bool = compare.eq(v31,v35)\n  branch v36 b5(v29,v30) b6(v29,v30,v32)\nblock b5(v37:mutbuf,v38:u64)\n  v45:u64 = const() {\"value\":80}\n  v46:u64 = int.add.wrap(v38,v45)\n  v47:u64 = call(v37,v46) {\"function\":\"getw\"}\n  ret(v47)\nblock b6(v41:mutbuf,v42:u64,v44:u64)\n  v48:u64 = const() {\"value\":4}\n  v49:bool = compare.eq(v44,v48)\n  branch v49 b7(v41,v42) b8(v41,v42)\nblock b7(v50:mutbuf,v51:u64)\n  v58:u64 = const() {\"value\":72}\n  v59:u64 = int.add.wrap(v51,v58)\n  v60:u64 = call(v50,v59) {\"function\":\"getw\"}\n  v61:u64 = const() {\"value\":80}\n  v62:u64 = int.add.wrap(v51,v61)\n  v63:u64 = call(v50,v62) {\"function\":\"getw\"}\n  v64:u64 = bit.or(v60,v63)\n  ret(v64)\nblock b8(v54:mutbuf,v55:u64)\n  v65:u64 = const() {\"value\":72}\n  v66:u64 = int.add.wrap(v55,v65)\n  v67:u64 = call(v54,v66) {\"function\":\"getw\"}\n  ret(v67)\n" in bodies["binary_saved_needed"]["body"],
           "kind4 saves left only for right grad and right for either grad; original Saved metadata")
    c.need('v169:u64 = call(v144,v152,v148) {"function":"put4"}' in bodies["incoming_gadd"]["body"]
           and 'v181:u64 = call(v180,v174) {"function":"addf"}' in bodies["incoming_gadd"]["body"]
           and 'v8:u64 = const() {"value":25}' in bodies["main3692dag_ranknf32dag_selected"]["body"]
           and all(name in bodies for name in ("halfclone2806_selected", "halfmmad2962_selected",
               "unifiedhalf2876_selected", "ranknf64suffix_chain", "ranknf64prefix_previous_ranknf64suffix_chain",
               "ranknf64prefix_chain", "ranknf64suffix_local", "dtype_backward_admit")),
           "verbatim initial gradient words and original complete canonical/selector source boundaries")
    c.need('v5:u64 = bit.xor(v3,v4)' in bodies["divf"]["body"]
           and 'v25:u64 = const() {"value":2143289344}' in bodies["divf"]["body"]
           and 'v59:bool = compare.eq(v54,v57)' in bodies["packf"]["body"]
           and hia["scope"]["nonfinite_runtime_equivalence"] is False
           and extension["nonfinite_runtime_or_Torch_equivalence_qualified"] is False,
           "whole original zero/NaN/nearest-even implementation retained; nonfinite actual equivalence HOLD")
