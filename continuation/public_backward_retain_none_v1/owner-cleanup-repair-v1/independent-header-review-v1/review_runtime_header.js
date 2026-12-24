const FIXED={
  "aggregate_parts": {
    "path": "continuation/current_core_joint_repairs_v1/aggregate-hosted-readback-v1/parts.json",
    "blob_sha": "b5c08ace733f1ab92cbd057a13f254ab436422a8",
    "bytes": 8821,
    "sha256": "c3042bc779b7b39463da16358f19821fbbb449fb55572c98d9121a00de63b610"
  },
  "ownership": {
    "path": "continuation/f64_normalization_saved24_output_alias_v1/original/SOURCE_PROOF.current4211.json",
    "blob_sha": "02dc8f20a82f34f248270298a7090c14f2583256",
    "bytes": 308262,
    "sha256": "a1ba576beebfd977ac743924f5bf742011ab8544c044e22287197edecc4e8c88"
  },
  "header_index": {
    "path": "continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/original-runtime-header-candidates-v1/index.json",
    "blob_sha": "9a39c40afe47297039395f6eb1f40d026cf84112",
    "bytes": 3240,
    "sha256": "f98ddb147c14cc308f95e572bddb444ca8dcc49cafc1de91eb7b3fd75fe58981"
  },
  "candidate_before": {
    "path": "continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/empty-page-reclaim-v1/before/ua2019_entry.hepta",
    "blob_sha": "afbd0e0e03a736885878aa4f84d3ca1df5415d85",
    "bytes": 22169,
    "sha256": "ae9eaf9b22503c122dcc47ac2c34f8eca60b3a528352711a9a795ac5eed505c0"
  },
  "candidate_after": {
    "path": "continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/empty-page-reclaim-v1/after/ua2019_entry.hepta",
    "blob_sha": "7b7e11a4454263a1baf3c5134dd8f011c6992ca7",
    "bytes": 56722,
    "sha256": "63aedb01fc90ecc9ad9f58df396ae9cab8f75bfdb141e55f0e7cdd7c48190fd2"
  },
  "owner_u64": {
    "path": "continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/independent-actual-decode-v1/complete-original-owner-u64.json",
    "blob_sha": "a2a94d8f208d1ca5ceda9b464f59494b5f79a328",
    "bytes": 219018,
    "sha256": "62d669c769a63a5170cfd6b9f174d6d4286d641ffb4290b2cd6273ed1001fb75"
  },
  "logical_source": {
    "path": "continuation/current_core_joint_repairs_v1/source70/tools/current_runtime/source/runtime.hepta",
    "blob_sha": "6fa07727fc7e885894116b6521361646363eee58",
    "bytes": 14593108,
    "sha256": "fb2ebdcbb20c661ef14749d835cd3b27fcbbf852f3f8ff297baac1fcd7852dbb"
  }
};
const EXPECTED={
  "putw": {
    "owner": "scan3920v1_01",
    "start": 77493,
    "end": 78289,
    "blob_sha": "ddfa2ad8cf7a34bf1012ac84bdb52714f05e2c2a",
    "bytes": 796,
    "sha256": "ad1771458252263f6f203cbf0780f949bba9288de5f367b088b908d6b851ba19"
  },
  "getw": {
    "owner": "scan3920v1_00",
    "start": 76684,
    "end": 77493,
    "blob_sha": "a1f5cee0e5c940cc92fcaa77ca2f68b29742a835",
    "bytes": 809,
    "sha256": "ae8d61616fc02c7358714c3a2cb13e54fc36872f329ddd4fe59fe733799b6a3a"
  },
  "object_address": {
    "owner": "scan3920v1_00",
    "start": 469234,
    "end": 469841,
    "blob_sha": "78f0481ef6d71fa8e6aca006f2ee580a89b949d7",
    "bytes": 607,
    "sha256": "84dcf6bf58740d7859664891ed463c1024a46c75d13c1364d372eef319afd549"
  },
  "so_uput": {
    "owner": "scan3920v1_01",
    "start": 580967,
    "end": 581803,
    "blob_sha": "c71edb62d69f7f3372bb2961dd0dfccbf150f52a",
    "bytes": 836,
    "sha256": "c1c248147a02b37236e5c7e362ab620266f029702156e2b3d31bfd3846c3e4ff"
  },
  "so_uget": {
    "owner": "scan3920v1_00",
    "start": 580140,
    "end": 580967,
    "blob_sha": "2b099dd85dce65ad2f654d2804c3411c760154a6",
    "bytes": 827,
    "sha256": "41ea0dd28fa72487c072b7d43035518a434917acd03543ab613723c4903904cf"
  },
  "init_state": {
    "owner": "scan3920v1_01",
    "start": 475714,
    "end": 476969,
    "blob_sha": "fc0dc8b4cb010823172397dd0228e665653572ca",
    "bytes": 1255,
    "sha256": "4a6e0a3139429ed001322acdff068306e3ced25c5774eff3a67ae332419aaa17"
  },
  "so_slot_lookup": {
    "owner": "scan3920v1_00",
    "start": 587804,
    "end": 590064,
    "blob_sha": "3effd552137043ae39177c1fc02ae15833a965bb",
    "bytes": 2260,
    "sha256": "c46c6cfc8d96d5bf5a33f3504d8a60e4318b2150cc0ea55f11c8fa1e84930ab4"
  },
  "so_slot_new": {
    "owner": "scan3920v1_01",
    "start": 591256,
    "end": 592932,
    "blob_sha": "3aeb90290df62c0c5fd8c9e861d062bcef835eab",
    "bytes": 1676,
    "sha256": "56c6f2eec10f12c6cde54569e436621d4778311b712f768c21917a157710cb7d"
  },
  "so_slot_drop": {
    "owner": "scan3920v1_01",
    "start": 592932,
    "end": 593498,
    "blob_sha": "ed5a657a57a0ad2fc32c8e7ee2d12e8653d2c889",
    "bytes": 566,
    "sha256": "4a10301b3ee28bdb0e9d4e79c6d0ec510fed653e025ce081e3eab21dec8711ec"
  },
  "so_tensor_live": {
    "owner": "scan3920v1_00",
    "start": 613207,
    "end": 619750,
    "blob_sha": "2d3a97affd804ccdba621397393a77edb4197348",
    "bytes": 6543,
    "sha256": "870008810c809a4039bca043f8f07e407109722daaedadd165caf808125ca83b"
  },
  "so_saved_live": {
    "owner": "numeric_capacity_partition_r40_v1",
    "start": 619750,
    "end": 622338,
    "blob_sha": "9c50961a28c6b3651c9e6e2b53f71b0be016cbcb",
    "bytes": 2588,
    "sha256": "e342df09e860491da117568a4a51b0d0f8f02155360e55830d776cfe0b33cd6e"
  },
  "private_hold": {
    "owner": "scan3920v1_00",
    "start": 529124,
    "end": 530727,
    "blob_sha": "b70446b8da9fc2ca382b46a9a0b1642919f693ea",
    "bytes": 1603,
    "sha256": "3f0c4adaf775e3b51ddcfc31612d47f3915b61e5ca7f103834f006fa5d63ed04"
  },
  "public_node": {
    "owner": "f32_f64_fill_joint_partition_r40_v1_extra_1",
    "start": 478399,
    "end": 479617,
    "blob_sha": "9427d582a1e4166214fa9e4c2c11c9dd7d741888",
    "bytes": 1218,
    "sha256": "0ad04da500e1dac5518da6773ef125d0c943809993a2ff769f63bcdafbfe5a77"
  },
  "rankn_previous_public_node": {
    "owner": "scan3920v1_03",
    "start": 4083575,
    "end": 4086180,
    "blob_sha": "9433d4e59ae0d3c2d92e61a41527504701bb5510",
    "bytes": 2605,
    "sha256": "497eb20d430abe5cff6431fad965567e64b004ab06b88bcd3d3ba108b6c92cf6"
  },
  "publicmetadata3604_node": {
    "owner": "scan3920v1_27",
    "start": 11221373,
    "end": 11222151,
    "blob_sha": "e5f8cb4bf11ac6fb4f8e0c3cf1ca530965804f59",
    "bytes": 778,
    "sha256": "ba94b62a03228ee925329bd0b8f4cbdeca42e80d6ffbfcd77f5a16c67d9f8c24"
  },
  "scalar_previous_typed_descriptor": {
    "owner": "scan3920v1_01",
    "start": 2094608,
    "end": 2109406,
    "blob_sha": "97470a57d16d2ea2dccddc7a6a0fb4fe270f856e",
    "bytes": 14798,
    "sha256": "835a48e7d9c3ec75233dbc8138f7a9b1129612098fb9bee2dff740170b8b00ff"
  },
  "publicinspect_typed_body_v1": {
    "owner": "scan3920v1_27",
    "start": 11469846,
    "end": 11531075,
    "blob_sha": "4d78b1262725c07b1e7d3957e1131ca7bd0bb963",
    "bytes": 61229,
    "sha256": "d43480c130df4030689e2f64bc9204801929c507437703715f0719ed592c4722"
  },
  "scalar_previous_command_argument": {
    "owner": "scan3920v1_21",
    "start": 2133546,
    "end": 2135313,
    "blob_sha": "465e897f502511e758a6fc117cd48502d9f84505",
    "bytes": 1767,
    "sha256": "a28b362032766a365071bd37eaa6498e8108e2cc201ebbb4a0a5db8816716fda"
  },
  "command_argument": {
    "owner": "scan3920v1_22",
    "start": 549956,
    "end": 551634,
    "blob_sha": "eb3626599638d99a24f1b71cf170a59285b0d9c7",
    "bytes": 1678,
    "sha256": "8c78eeec5f8051d6036daa13e485b8bdb20941c891a7204224af12b3332ee8f6"
  },
  "resolve_handle": {
    "owner": "scan3920v1_03",
    "start": 480198,
    "end": 481747,
    "blob_sha": "aaaeba798aa05ae6e0177199efbaa764b3d7ef0e",
    "bytes": 1549,
    "sha256": "1b9ac3f07e2c6a0bbe32c759d0ca81b5f1e3957136b538bf1007cb966edbccd8"
  },
  "wire_node": {
    "owner": "scan3920v1_19",
    "start": 479967,
    "end": 480198,
    "blob_sha": "fd7980c59441f8634db6aabce2a54dc10d034c8a",
    "bytes": 231,
    "sha256": "4e7a6b402b99ba90c22e6e7733f535d596290a0abd3b97875bfee5668dc1bf80"
  },
  "scalar": {
    "owner": "scan3920v1_05",
    "start": 19697,
    "end": 23046,
    "blob_sha": "e0e6c4ae2a084433e7116e4ac56326e458a2c01a",
    "bytes": 3349,
    "sha256": "f230e428c51ad0d47e96152a344aae827804f6a9e706a1cb98f84e6de3f9d93c"
  },
  "graph_reset": {
    "owner": "scan3920v1_19",
    "start": 363839,
    "end": 364371,
    "blob_sha": "e0a048e7d9b33358ce889de47d00204847f788cc",
    "bytes": 532,
    "sha256": "c6c743fb66ba9866bec7d3ad801cdf14b0f556219ffb341c5ed9733ae3d58cf8"
  },
  "softmin_protocol_previous_command": {
    "owner": "scan3920v1_22",
    "start": 3758451,
    "end": 3798272,
    "blob_sha": "c9af690835d7a792541c338328a235751b08cff2",
    "bytes": 39821,
    "sha256": "e3c55f505491986f13e8bdaa90986a43e4b4cba378c2fa8a93e937e99b598f3d"
  },
  "runtime_deterministic_mode_command_v1": {
    "owner": "f32_f64_fill_joint_partition_r40_v1_extra_1",
    "start": 13105868,
    "end": 13109953,
    "blob_sha": "03a1cebed988b682174bc49bec3fb20eff987d4b",
    "bytes": 4085,
    "sha256": "bcea1a2b3187d4db9691ee9bf602d91252acd4f16099dd271f571947754bcb21"
  },
  "runtime_saved_failure_command_v1": {
    "owner": "scan3920v1_28",
    "start": 13485392,
    "end": 13513639,
    "blob_sha": "3c6104e6d0edacfa81232c871d52909827d5cad6",
    "bytes": 28247,
    "sha256": "6f2f4b1b526cacb0a4c90a1d07b6cc686298a815c336a337164f7e386906e367"
  },
  "graph_saved_check": {
    "owner": "scan3920v1_03",
    "start": 496189,
    "end": 497212,
    "blob_sha": "30afaf5310edb441488f7017f22703ab6cfb62fd",
    "bytes": 1023,
    "sha256": "af6107a456e149a14932a6099d0aa831907b3c76369d498deb9696f37ab1728c"
  },
  "incoming_construct": {
    "owner": "scan3920v1_14",
    "start": 1066665,
    "end": 1068648,
    "blob_sha": "0352880178e884d208857557a96a66fc58781c0b",
    "bytes": 1983,
    "sha256": "a06c102bb251fdf13ca4bdb02a5c63ff3585980281d460865ca944d5cbcc499c"
  },
  "toggle_previous_incoming_construct": {
    "owner": "scan3920v1_14",
    "start": 1916607,
    "end": 1923504,
    "blob_sha": "d075f9451202f6063870789443840d823a69d257",
    "bytes": 6897,
    "sha256": "8a36e65c1e7281caec1f3d74e75618c623af91be63883a6484c637887b0508dd"
  },
  "dview_previous_incoming_construct": {
    "owner": "scan3920v1_14",
    "start": 1995941,
    "end": 1997095,
    "blob_sha": "e1e3f105b41896b48f2f3d3881d4de01d142a308",
    "bytes": 1154,
    "sha256": "204ea3779df5edd742c493db3edccf2fee4ac6ba26091dee34ca4ecc7f04c99d"
  },
  "incoming_bind": {
    "owner": "scan3920v1_14",
    "start": 1020762,
    "end": 1024182,
    "blob_sha": "29b983031149f219140026d187aece9e293d923b",
    "bytes": 3420,
    "sha256": "16f3f65b228b9a4f0f3a4dcae30cff12b1bcb131df36b065d08547ab8b176617"
  },
  "tanhshrink_previous_incoming_merge_edge": {
    "owner": "scan3920v1_14",
    "start": 3293165,
    "end": 3300410,
    "blob_sha": "31ab2b4c87a6774b501b100596cb0c74edd15d89",
    "bytes": 7245,
    "sha256": "135d29bdba284817c4536ddf27f83218897dd41a2f48fcb7cb908c7874d370d1"
  },
  "silu_inplace_previous_incoming_merge_edge_v1": {
    "owner": "scan3920v1_14",
    "start": 13142572,
    "end": 13150350,
    "blob_sha": "68ea1b9148f1b2522c7ad78cc347edf7b8ea426e",
    "bytes": 7778,
    "sha256": "0a0c353a36e16703760f5ecdb130d370f9c694a7b3511a4490425ca29151bc69"
  },
  "incoming_describe": {
    "owner": "scan3920v1_02",
    "start": 1053609,
    "end": 1056221,
    "blob_sha": "ff00386da72efe17e932fbcd8e815d3b15569ecc",
    "bytes": 2612,
    "sha256": "88f26090893b6a54000b8a1661a3b8f58a87c06b3cfe9e3187c93b635d06a6fb"
  },
  "expm1_previous_incoming_describe": {
    "owner": "scan3920v1_02",
    "start": 1751874,
    "end": 1773968,
    "blob_sha": "cd5f1d6f487bc57a3f70e440e6a309a25ada8594",
    "bytes": 22094,
    "sha256": "c22d643870d6d2a53141891c3ec8860db9a0d994e6d19147a52f4a623fefd2ef"
  },
  "view_previous_incoming_describe": {
    "owner": "scan3920v1_02",
    "start": 1867797,
    "end": 1868922,
    "blob_sha": "f78d8362936e29ad6195fc627bae5a77709bd57d",
    "bytes": 1125,
    "sha256": "c1371c20551d58689b6b219205286cfeb84d94784721ef5d9dcb854480e4ec93"
  },
  "toggle_previous_incoming_describe": {
    "owner": "scan3920v1_02",
    "start": 1923504,
    "end": 1924582,
    "blob_sha": "dbe2483152bf3a9d8930b184bcdd90269255a5fb",
    "bytes": 1078,
    "sha256": "56706141e3d04e7fb8adefd7167165aaa2ce6e0a0be50917bd409890552c765a"
  },
  "dview_previous_incoming_describe": {
    "owner": "scan3920v1_02",
    "start": 1993908,
    "end": 1995941,
    "blob_sha": "bf7d21ed10ea11db84847201015f4467dee6c967",
    "bytes": 2033,
    "sha256": "4f72de807e56e9d6df0a8a6981f906a56162a81a29d6faf2460f1dbe46e285fe"
  },
  "shape_previous_incoming_describe": {
    "owner": "scan3920v1_02",
    "start": 2055517,
    "end": 2061247,
    "blob_sha": "77272d3f677c56b1811368ec129a0fba537a8026",
    "bytes": 5730,
    "sha256": "556815966960cdd6d1043a3df717ba8148d31a34428b06219d4c117cf6def118"
  },
  "scalar_previous_incoming_describe": {
    "owner": "scan3920v1_02",
    "start": 2175776,
    "end": 2177984,
    "blob_sha": "32776e6ee3eb32f42edcbfaf33202f43399008e6",
    "bytes": 2208,
    "sha256": "42094c9b8bc5ab009ef53dd5d423a11be932aece15bef8fb38aa4f05659a1f7e"
  },
  "sd_previous_incoming_describe": {
    "owner": "scan3920v1_02",
    "start": 2212610,
    "end": 2217368,
    "blob_sha": "aa0a2ee8d259dffb3e2f5a07001bd1b67ef6e217",
    "bytes": 4758,
    "sha256": "34a206059037286d4898fdef3aefd84b59fe67b285f82d160a3f539f903a5eef"
  },
  "rsqrt_previous_incoming_describe": {
    "owner": "scan3920v1_02",
    "start": 3607418,
    "end": 3609950,
    "blob_sha": "f7c7a826ff5153792152c8047a7992fc061ecfde",
    "bytes": 2532,
    "sha256": "e9281b22827eab55a9ab9479807a52a9376df804cc4cf5412ca89e65ddcaf529"
  },
  "to_original_incoming_describe": {
    "owner": "scan3920v1_02",
    "start": 3627490,
    "end": 3638150,
    "blob_sha": "2305dc2d15eb9df707ff6d8072e36daaacc62653",
    "bytes": 10660,
    "sha256": "a69966e732bb285a8585409d802cad3ce2785eb11a366bdcdc1b41bd2e2e5488"
  },
  "negative_layout_previous_incoming_describe": {
    "owner": "scan3920v1_02",
    "start": 3858122,
    "end": 3860664,
    "blob_sha": "4b19abd9d3a31992c973ece2a9d21719afac898b",
    "bytes": 2542,
    "sha256": "e4a5e966c054b603f19f5c80650556e3e9fda3efadf40650f9eb7ffefe20f249"
  },
  "classnll3410_previous_incoming_describe": {
    "owner": "scan3920v1_02",
    "start": 10673681,
    "end": 10675553,
    "blob_sha": "92e79fa914c232f41e480a2800c6d9b1e4520a9b",
    "bytes": 1872,
    "sha256": "3113412fea32467d1209b49ea840f5692a289d6fcccba820d67830f43341033a"
  },
  "mse3608_previous_incoming_describe": {
    "owner": "scan3920v1_02",
    "start": 11281618,
    "end": 11283450,
    "blob_sha": "0bccaf839eacb7213b37324c33e9ac14aa06e02a",
    "bytes": 1832,
    "sha256": "ba651180152fe9bfc4149d7aa9faba5b608d543b5bbfe94fd7f7787075fbd97d"
  },
  "scanpartial_v1_previous_incoming_describe": {
    "owner": "scan3920v1_02",
    "start": 12397594,
    "end": 12400709,
    "blob_sha": "6773383c20c0cd03e706a20f6261ec20a482f60e",
    "bytes": 3115,
    "sha256": "d57b2677b84626708e06f6156f71c534ebbbf8efd759c811dda57b9bcfc024cb"
  },
  "f32_grad_fill_previous_incoming_describe_v1": {
    "owner": "scan3920v1_02",
    "start": 13446481,
    "end": 13450507,
    "blob_sha": "eee4948c3b8921944d29c49ada7ffaad73e8c1f9",
    "bytes": 4026,
    "sha256": "a91d003299747ba763fe94c0133f46ec939e6a32bd58c49ec664b854b3344698"
  },
  "r43_copy_ad_incoming_v1": {
    "owner": "scan3920v1_02",
    "start": 13676779,
    "end": 13678881,
    "blob_sha": "02f8ca36b03ac53d3079a8767fae6e70c7140787",
    "bytes": 2102,
    "sha256": "f5ba27427e8db827ad962aab257301ddd0ee81718ae4e9da56bdd6b9307151d6"
  },
  "incoming_describe_alias": {
    "owner": "scan3920v1_02",
    "start": 1044553,
    "end": 1047619,
    "blob_sha": "6713b913daa9e3fb46edce6efa07ea4804d0f766",
    "bytes": 3066,
    "sha256": "60913ca19464c629ef0feba6b4e41c2d70607bffa709aa7d0f10319e15932c0d"
  },
  "incoming_describe_cat": {
    "owner": "scan3920v1_02",
    "start": 1047619,
    "end": 1053609,
    "blob_sha": "b0ab2a68a7ea7051512115ace5c6cf90be44e20c",
    "bytes": 5990,
    "sha256": "a131cab3df9e7a4a686df3d4f7144574895e158f9273c38f54e07c6c96490d6e"
  },
  "native_tanhshrink_merge_layout": {
    "owner": "scan3920v1_02",
    "start": 3287653,
    "end": 3292414,
    "blob_sha": "424e7de96b3153a947d3115c0a29fd6b94bf31ae",
    "bytes": 4761,
    "sha256": "994fd426c0e1557bc7d06573eed9b2e49a2f59f75234ef3133cecdb249fc69c8"
  },
  "f64partial_dispose_r46_v1": {
    "owner": "scan3920v1_13",
    "start": 14310759,
    "end": 14312693,
    "blob_sha": "9f9419e09b5325f38dd9f05189daf12ce629bd29",
    "bytes": 1934,
    "sha256": "f12f316c6eed439bd50a6da9f9b4e0b636c09fb95ac632c76fdff12290a2ef1f"
  },
  "f64partial_dag_step_r46_v1": {
    "owner": "scan3920v1_13",
    "start": 14308235,
    "end": 14310759,
    "blob_sha": "4514e89d9dfd65505b801969bae72880890f088c",
    "bytes": 2524,
    "sha256": "ca99f0c4b20617dc09706a9fb1d6addcee46281d540f1a890dcf9786bb602123"
  },
  "native_gradient_layout_record_v1": {
    "owner": "scan3920v1_08",
    "start": 13226642,
    "end": 13231172,
    "blob_sha": "f58dcd07253506eff2f22738c3d1d90ea28d83ad",
    "bytes": 4530,
    "sha256": "9beeed915c27b0aff7b02b669757e7f4b98902deb0ec1a41e456f74c69c47d9d"
  },
  "runtime_gradient_layout_event_command_v1": {
    "owner": "scan3920v1_28",
    "start": 13244572,
    "end": 13250099,
    "blob_sha": "743ce7d61f73b129a5232aa327fe7cce19cc5236",
    "bytes": 5527,
    "sha256": "3d89600af122c973fb7daa9ba0d56564ca21e3bea236074457a7d4f0eb00e36c"
  },
  "tensor_join": {
    "owner": "scan3920v1_19",
    "start": 394482,
    "end": 401849,
    "blob_sha": "6c4f7ba77b1c141284df54e1970f552c161d6e9a",
    "bytes": 7367,
    "sha256": "a396a061a85931a0b6f5955e4ef1f553184fd318c48a42b13df731a620105c38"
  },
  "index_select_command": {
    "owner": "scan3920v1_19",
    "start": 338508,
    "end": 339182,
    "blob_sha": "b7169fda76cd12a911aa07697e610db26b362d2a",
    "bytes": 674,
    "sha256": "4ba62d00794758821aa89e9dca895bd9fad63564ce960dd73413e770b53fe6b6"
  },
  "gather_command": {
    "owner": "scan3920v1_19",
    "start": 344464,
    "end": 345011,
    "blob_sha": "a7ff4c940e3d2873c1f6300f8d6f7f75b0121c9c",
    "bytes": 547,
    "sha256": "fafd46d1c3b34e2708dfa2157d186a279697137a6fca99b85226502cbae7218a"
  },
  "indexed_add_command": {
    "owner": "scan3920v1_19",
    "start": 411039,
    "end": 412238,
    "blob_sha": "d6339de7dde9aedcaf8adb1892ce3349771b5af4",
    "bytes": 1199,
    "sha256": "333d9e3a84ec514d08b738d9e8db0a0aef5faac5a7e994bae941e8b82ffd6c60"
  },
  "concat_command": {
    "owner": "scan3920v1_19",
    "start": 374888,
    "end": 376191,
    "blob_sha": "c4afce343ebccf22af16ac5dc183588264faf2bb",
    "bytes": 1303,
    "sha256": "634eade80470bdf30a6296357a1809d18df56d8706b41c94d021fd5ddf1e7671"
  },
  "optimizer_command": {
    "owner": "scan3920v1_22",
    "start": 15226,
    "end": 19697,
    "blob_sha": "588c0e3cf92548d4170d43859299e98a15be896e",
    "bytes": 4471,
    "sha256": "96db211b54e136c219e97709fe90794a61863ecdfcf3b828078a76dff7f197b2"
  },
  "dtype_original_inspect_command": {
    "owner": "scan3920v1_22",
    "start": 1398188,
    "end": 1410092,
    "blob_sha": "e16ff653beee96fd345da243e45e200dcca90416",
    "bytes": 11904,
    "sha256": "5c5e78c2651549430efce6c1371e0637ec79d4637327d4e278be48d2a6eb4528"
  },
  "r45_leaf_view_root_basic": {
    "owner": "alpha_view_partition_r40_v1",
    "start": 14138652,
    "end": 14163004,
    "blob_sha": "8cd9650a097318085bf73c281a6c488a4db0882d",
    "bytes": 24352,
    "sha256": "4e0e3b2b134fadd39108a8d4fe09928a68fb3f04fb3559753194d43241d17b7e"
  }
};
function indexWrites(body) {
 const starts=[...body.matchAll(/^block (\w+)\(([^\n]*)\)\n/gm)],rows=[];
 for(let i=0;i<starts.length;i++){
  const m=starts[i],stop=i+1<starts.length?starts[i+1].index:body.length,C=new Map(),O=new Map();
  for(const x of m[2].split(",").filter(Boolean)){const[n,t]=x.trim().split(":");O.set(n,{kind:"block-parameter",name:n,type:t});}
  let pos=m.index;
  for(const line of body.slice(m.index,stop).split("\n")){
   const at=pos;pos+=line.length+1;
   const a=/^  (?:(\w+):([^ ]+)|(_)) = ([^( ]+)\(([^)]*)\)(?: (.*))?$/.exec(line);
   if(!a)continue;
   const name=a[1]||a[3],type=a[2]||"discarded",op=a[4],args=a[5]?a[5].split(",").map(x=>x.trim()):[],attrs=a[6]||"";
   const l=op==="const"?/^\{"value":(-?\d+|true|false)\}$/.exec(attrs):null;
   let v=l?(l[1]==="true"?true:l[1]==="false"?false:BigInt(l[1])):undefined;
   const vs=args.map(x=>C.get(x)),all=args.every(x=>C.has(x)),ints=all&&vs.every(x=>typeof x==="bigint");

   const widths={u8:8,u32:32,u64:64,usize:64,i32:32,i64:64};
   if(ints&&["int.add.wrap","int.sub.wrap","int.mul.wrap","bit.or","bit.and","bit.xor"].includes(op)){
    const z=op==="int.add.wrap"?vs[0]+vs[1]:op==="int.sub.wrap"?vs[0]-vs[1]:op==="int.mul.wrap"?vs[0]*vs[1]:op==="bit.or"?vs[0]|vs[1]:op==="bit.and"?vs[0]&vs[1]:vs[0]^vs[1];
    if(widths[type])v=type.startsWith("i")?BigInt.asIntN(widths[type],z):BigInt.asUintN(widths[type],z);
   }
   if(ints&&op==="int.cast"&&attrs==='{"mode":"wrap"}'&&widths[type])v=type.startsWith("i")?BigInt.asIntN(widths[type],vs[0]):BigInt.asUintN(widths[type],vs[0]);
   if(v!==undefined){C.set(name,v);O.set(name,{kind:l?"literal":"computed-local-constant",value:String(v),type,operation:op,arguments:args});}
   if(op==="call"){
    const call=/^\{"function":"([^"]+)"\}$/.exec(attrs)?.[1];
    if(call==="putw"||call==="so_uput"){
     if(args.length!==3)throw Error("writer arity");
     const row={block:m[1],offset:at,writer:call,line,buffer:args[0],address:args[1],value:args[2],buffer_origin:O.get(args[0])||{kind:"unresolved"},address_origin:O.get(args[1])||{kind:"unresolved"},value_origin:O.get(args[2])||{kind:"unresolved"}};
     if(typeof C.get(args[1])==="bigint"){row.exact_same_block_address=C.get(args[1]).toString();row.within128_4095=C.get(args[1])>=128n&&C.get(args[1])<=4095n;}
     row.memory_domain=call==="so_uput"?"Owner-relative":row.exact_same_block_address?"requires buffer/caller proof":"unresolved computed or cross-block";
     rows.push(row);
    }
    O.set(name,{kind:"call-result",function:call||"unresolved",arguments:args});
   }else if(v===undefined)O.set(name,{kind:"computed",operation:op,arguments:args});

  }
 }
 for(const fn of ["putw","so_uput"])if(rows.filter(x=>x.writer===fn).length!==body.split('{"function":"'+fn+'"}').length-1)throw Error("incomplete "+fn+" scan");
 return rows;
}
function indexReads(body, exactGetters) {
 const starts=[...body.matchAll(/^block (\w+)\(([^\n]*)\)\n/gm)],rows=[];
 for(let i=0;i<starts.length;i++){
  const m=starts[i],stop=i+1<starts.length?starts[i+1].index:body.length,C=new Map(),O=new Map();
  for(const x of m[2].split(",").filter(Boolean)){const[n,t]=x.trim().split(":");O.set(n,{kind:"block-parameter",name:n,type:t});}
  let pos=m.index;
  for(const line of body.slice(m.index,stop).split("\n")){
   const at=pos;pos+=line.length+1;
   const a=/^  (?:(\w+):([^ ]+)|(_)) = ([^( ]+)\(([^)]*)\)(?: (.*))?$/.exec(line);
   if(!a)continue;
   const name=a[1]||a[3],type=a[2]||"discarded",op=a[4],args=a[5]?a[5].split(",").map(x=>x.trim()):[],attrs=a[6]||"";
   const l=op==="const"?/^\{"value":(-?\d+|true|false)\}$/.exec(attrs):null;
   let v=l?(l[1]==="true"?true:l[1]==="false"?false:BigInt(l[1])):undefined;
   const vs=args.map(x=>C.get(x)),all=args.every(x=>C.has(x)),ints=all&&vs.every(x=>typeof x==="bigint");

   const widths={u8:8,u32:32,u64:64,usize:64,i32:32,i64:64};
   if(ints&&["int.add.wrap","int.sub.wrap","int.mul.wrap","bit.or","bit.and","bit.xor"].includes(op)){
    const z=op==="int.add.wrap"?vs[0]+vs[1]:op==="int.sub.wrap"?vs[0]-vs[1]:op==="int.mul.wrap"?vs[0]*vs[1]:op==="bit.or"?vs[0]|vs[1]:op==="bit.and"?vs[0]&vs[1]:vs[0]^vs[1];
    if(widths[type])v=type.startsWith("i")?BigInt.asIntN(widths[type],z):BigInt.asUintN(widths[type],z);
   }
   if(ints&&op==="int.cast"&&attrs==='{"mode":"wrap"}'&&widths[type])v=type.startsWith("i")?BigInt.asIntN(widths[type],vs[0]):BigInt.asUintN(widths[type],vs[0]);
   if(v!==undefined){C.set(name,v);O.set(name,{kind:l?"literal":"computed-local-constant",value:String(v),type,operation:op,arguments:args});}
   if(op==="call"){
    const call=/^\{"function":"([^"]+)"\}$/.exec(attrs)?.[1];
    if(exactGetters.includes(call)||call==="so_uget"){
     if(args.length!==2)throw Error("reader arity");
     const row={block:m[1],offset:at,writer:call,line,buffer:args[0],address:args[1],value:args[2],buffer_origin:O.get(args[0])||{kind:"unresolved"},address_origin:O.get(args[1])||{kind:"unresolved"},value_origin:O.get(args[2])||{kind:"unresolved"}};
     if(typeof C.get(args[1])==="bigint"){row.exact_same_block_address=C.get(args[1]).toString();row.within128_4095=C.get(args[1])>=128n&&C.get(args[1])<=4095n;}
     row.memory_domain=call==="so_uget"?"Owner-relative":row.exact_same_block_address?"requires buffer/caller proof":"unresolved computed or cross-block";
     rows.push(row);
    }
    O.set(name,{kind:"call-result",function:call||"unresolved",arguments:args});
   }else if(v===undefined)O.set(name,{kind:"computed",operation:op,arguments:args});

  }
 }
 for(const fn of ["getw","so_uget"])if(rows.filter(x=>x.writer===fn).length!==body.split('{"function":"'+fn+'"}').length-1)throw Error("incomplete "+fn+" scan");
 return rows;
}
async function runRuntimeHeaderCompatibilityReview(IO,H) {
  const checks=[];
  function need(ok,label){if(!ok)throw Error(label);checks.push(label);}
  function canonical(x){return Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;}
  const encode=x=>JSON.stringify(canonical(x));
  const id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  const same=(a,b,label)=>need(encode(a)===encode(b),label);
  const whole=[];
  async function read(pin){
   const raw=await IO.read(pin);
   same(H.identity(raw),id(pin),"whole identity "+pin.path);
   whole.push(pin);return raw;
  }
  async function batch(pins){
   const out=[];
   for(let n=0;n<pins.length;n+=4){
    const rs=await Promise.allSettled(pins.slice(n,n+4).map(read));
    for(const r of rs){if(r.status!=="fulfilled")throw r.reason;out.push(r.value);}
   }
   return out;
  }
  const top=await batch([FIXED.aggregate_parts,FIXED.ownership,FIXED.header_index,FIXED.candidate_before,FIXED.candidate_after,FIXED.owner_u64]);
  const PM=JSON.parse(top[0]),ownership=JSON.parse(top[1]).ownership,HI=JSON.parse(top[2]),before=top[3],after=top[4],OW=JSON.parse(top[5]);
  same(PM.logical_original,FIXED.logical_source,"fixed logical aggregate");
  need(PM.parts.length===21&&PM.parts_count===21,"complete 21 physical parts");
  const partRaw=await batch(PM.parts.map(x=>x.pin));
  let at=0;
  for(let n=0;n<PM.parts.length;n++){
   same([PM.parts[n].ordinal,PM.parts[n].byte_offset],[n,at],"ordered contiguous part "+n);
   need(/^[\x00-\x7f]*$/.test(partRaw[n]),"ASCII source part "+n);at+=partRaw[n].length;
  }
  const source=partRaw.join("");
  same(H.identity(source),id(FIXED.logical_source),"complete aggregate identity after byte concatenation");
  need(at===14593108,"complete aggregate bytes");
  const matches=[...source.matchAll(/^fn (\w+)\([^\n]*\n[\s\S]*?^end\n/gm)];
  need(matches.length===4211&&new Set(matches.map(m=>m[1])).size===4211,"all 4211 complete unique function bodies");
  const F={};
  for(const m of matches){
   need(typeof ownership[m[1]]==="string","original ownership "+m[1]);
   F[m[1]]={name:m[1],owner:ownership[m[1]],start:m.index,end:m.index+m[0].length,identity:H.identity(m[0]),complete_body:m[0]};
  }
  for(const [name,pin] of Object.entries(EXPECTED)){
   const f=F[name];same({owner:f.owner,start:f.start,end:f.end,...f.identity},pin,"selected complete function "+name);
  }
  same(before,F.ua2019_entry.complete_body,"candidate exact original ua2019_entry");
  same(HI.source,FIXED.logical_source,"header index source");
  need(HI.candidate_count===835&&HI.all_original_functions===4211&&HI.parts.length===8,"header index population");
  const headerRaw=await batch(HI.parts),header=headerRaw.flatMap(x=>JSON.parse(x).functions);
  const selected=Object.values(F).filter(f=>f.complete_body.includes('{"function":"putw"}')||f.complete_body.includes('{"function":"init_state"}')||f.name==="init_state"||f.name.includes("seed"));
  same(header.map(x=>x.name),selected.map(x=>x.name),"all header candidates independently reselected");
  for(const f of header)same(f,F[f.name],"whole original header body "+f.name);
  same(header.reduce((n,f)=>n+f.identity.bytes,0),4660765,"835 full body bytes");
  const writes=[];
  for(const f of Object.values(F))for(const r of indexWrites(f.complete_body))writes.push({function:f.name,owner:f.owner,body_identity:f.identity,...r});
  const put=writes.filter(r=>r.writer==="putw"),so=writes.filter(r=>r.writer==="so_uput");
  const headerWrites=put.filter(r=>r.within128_4095);
  same([put.length,headerWrites.length,put.filter(r=>r.exact_same_block_address!==undefined&&!r.within128_4095).length,put.filter(r=>r.exact_same_block_address===undefined).length],[2669,181,154,2334],"all direct putw local-address classification");
  same([so.length,so.filter(r=>r.exact_same_block_address!==undefined).length,so.filter(r=>r.within128_4095).length],[250,10,0],"so_uput separate Owner-relative domain");
  const normalize=f=>f.complete_body.replace(/^fn \w+/,"fn NAME");
  const exactGetters=Object.values(F).filter(f=>normalize(f)===normalize(F.getw)).map(f=>f.name);
  const exactSetters=Object.values(F).filter(f=>normalize(f)===normalize(F.putw)).map(f=>f.name);
  need(exactGetters.length===39,"39 complete getw copies after sole function-name normalization");
  same(exactSetters,["putw"],"no other exact putw copy");
  const reads=[];
  for(const f of Object.values(F))for(const r of indexReads(f.complete_body,exactGetters))if(r.within128_4095)reads.push({function:f.name,owner:f.owner,body_identity:f.identity,...r});
  need(reads.length===138,"all fixed direct reads using exact getter family and so_uget");
  function blocks(raw){
   const m=[...raw.matchAll(/^block (\w+)\([^\n]*\)\n/gm)];
   return Object.fromEntries(m.map((x,n)=>[x[1],raw.slice(x.index,n+1<m.length?m[n+1].index:raw.lastIndexOf("end\n"))]));
  }
  const b=blocks(before),a=blocks(after);
  same(Object.keys(a).filter(k=>!k.startsWith("eg_")),Object.keys(b),"original block sequence retained");
  for(const k of Object.keys(b))if(k!=="b64")same(a[k],b[k],"original entry block retained "+k);
  need(a.b64.includes("jump eg_frame(")&&b.b64.includes("ret("),"original success return routed through candidate reclaim");
  same(after.slice(0,after.indexOf("block ")),before.slice(0,before.indexOf("block ")),"entry full signature unchanged");
  const candidateHeaderReads=indexReads("fn candidate() -> (u64) effects(read,write,trap) entry(eg_header)\n"+a.eg_header+"end\n",exactGetters);
  same(candidateHeaderReads.map(x=>x.exact_same_block_address),["0","40","48","56","80","88","96","104","112","3968","3976","3984","3992","4000","4008","8","32","4096"],"candidate exact header reads");
  const zeroAddresses=["0","40","48","56","80","88","96","104","112","3968","3976","3984","3992","4000","4008"];
  need(a.eg_header.includes("compare.eq(eg_v73,eg_v29)")&&a.eg_header.includes("branch eg_v90 eg_tables_start("),"candidate conjunction rejects nonzero protected headers");
  const footer=indexWrites("fn candidate() -> (u64) effects(read,write,trap) entry(eg_finish)\n"+a.eg_finish+"end\n");
  same(footer.map(x=>x.exact_same_block_address),["32","8"],"candidate footer writes only reset counter and nextnode");
  need(a.eg_finish.includes("select(eg_v332,eg_v333,eg_v330)")&&a.eg_finish.includes('const() {"value":1}'),"candidate zero-only reset-counter transition");
  const callers=name=>Object.values(F).filter(f=>f.complete_body.includes('{"function":"'+name+'"}')).map(f=>f.name);
  same(callers("incoming_construct"),["tanhshrink_previous_incoming_merge_edge","silu_inplace_previous_incoming_merge_edge_v1"],"complete direct incoming_construct caller set");
  for(const name of callers("incoming_construct")){
   const f=F[name].complete_body;need(f.indexOf('{"function":"incoming_describe"}')<f.indexOf('{"function":"incoming_construct"}'),"describe precedes construct in "+name);
  }
  const describeNames=["incoming_describe","expm1_previous_incoming_describe","view_previous_incoming_describe","toggle_previous_incoming_describe","dview_previous_incoming_describe","shape_previous_incoming_describe","scalar_previous_incoming_describe","sd_previous_incoming_describe","rsqrt_previous_incoming_describe","to_original_incoming_describe","negative_layout_previous_incoming_describe","classnll3410_previous_incoming_describe","mse3608_previous_incoming_describe","scanpartial_v1_previous_incoming_describe","f32_grad_fill_previous_incoming_describe_v1","r43_copy_ad_incoming_v1","incoming_describe_alias"];
  const scratchEvidence=describeNames.map(name=>({
   name,...F[name].identity,
   initialization_or_prior_calls:[...F[name].complete_body.matchAll(/\{"function":"([^"]+)"\}/g)].map(x=>x[1]).filter(x=>x==="memory_fill"||describeNames.includes(x)),
   complete_body_reviewed:true
  }));
  const masks=[1654574268384n,4713447484n,603979776n,268435460n,67141632n];
  const maskOps=masks.map(m=>Array.from({length:64},(_,n)=>n).filter(n=>(m&(1n<<BigInt(n)))!==0n));
  need(maskOps.every(x=>!x.includes(33)),"raw reset boundary is not transformed by scalar argument handle masks");
  for(const value of masks)need(F.scalar_previous_command_argument.complete_body.includes('"value":'+value.toString()+"}"),"exact original argument mask "+value);
  const raw1Kind=((1n>>24n)&255n).toString();
  same(raw1Kind,"0","raw node one has no Tensor kind tag");
  need(F.so_slot_lookup.complete_body.includes('{"value":24}')&&F.so_slot_lookup.complete_body.includes('{"value":255}')&&F.so_slot_lookup.complete_body.includes("compare.ne(v26,v16)"),"original slot kind rejects raw node one for Tensor kind1");
  need(F.so_slot_new.complete_body.includes('{"value":4294967295}')&&F.so_slot_new.complete_body.includes("int.add.wrap(v42,v43)"),"slot generation increment has original non-wrap upper guard");
  need(F.so_slot_drop.complete_body.includes('{"value":8}')&&F.so_slot_drop.complete_body.includes('{"value":56}'),"drop preserves row generation word");
  need(OW.word_bytes===8&&OW.word_count===54610&&OW.words.length===54610&&OW.byte_order==="little-endian","whole original lossless owner word carrier");
  const owner=new Uint8Array(OW.words.length*8);
  for(let i=0;i<OW.words.length;i++){
   const s=OW.words[i];need(typeof s==="string"&&/^(0|[1-9]\d*)$/.test(s),"exact original u64 lexical form "+i);
   const n=BigInt(s);need(n<=18446744073709551615n,"original u64 range "+i);
   for(let j=0;j<8;j++)owner[i*8+j]=Number((n>>BigInt(j*8))&255n);
  }
  same(H.identity(owner),OW.original_owner,"reconstructed full actual Owner identity");
  const word=address=>OW.words[address/8];
  same(zeroAddresses.map(x=>word(Number(x))),zeroAddresses.map(()=>"0"),"actual captured protected header words zero");
  same([word(8),word(32),word(40),word(120),word(4064)],["3","0","0","2","2"],"actual captured nextnode/reset/birth/mode");
  const nonzeroHeader=[];
  for(let n=0;n<4096;n+=8)if(word(n)!=="0")nonzeroHeader.push({byte_address:n,value:word(n)});
  const condensed=r=>({
   function:r.function,owner:r.owner,body_identity:r.body_identity,block:r.block,body_byte_offset:r.offset,
   accessor:r.writer,address_decimal:r.exact_same_block_address,buffer:r.buffer,
   buffer_origin:r.buffer_origin,value:r.value||null,value_origin:r.value_origin,
   line:r.line,memory_domain:r.memory_domain
  });
  const grouped={};
  for(const r of headerWrites){const k=r.exact_same_block_address;(grouped[k]??={writers:[],readers:[]}).writers.push({function:r.function,block:r.block,offset:r.offset});}
  for(const r of reads){const k=r.exact_same_block_address;(grouped[k]??={writers:[],readers:[]}).readers.push({function:r.function,block:r.block,offset:r.offset});}
  const checkCount=checks.length;
  return canonical({
   schema:"heptatorch.owner-empty-page.bounded-header-compatibility-review.v1",
   status:"COMPLETE_BOUNDED_SOURCE_REVIEW_NO_ADDITIONAL_CONCRETE_BLOCKER_IDENTIFIED",
   authority:{hosted_JS_executed:true,actual_CPython_executed:false,actual_HIA_executed:false,native_reclaim_qualified:false,all_computed_addresses_resolved:false,all_extended_protocols_audited:false,refs_written:false,Actions_logs_or_artifacts_requested:false},
   full_input_files:whole.slice().sort((x,y)=>x.path.localeCompare(y.path)),
   full_input_count:whole.length,full_input_bytes:whole.reduce((n,p)=>n+p.bytes,0),structural_assertions:checkCount,
   complete_source:FIXED.logical_source,complete_functions:4211,
   original_header_selection:{functions:835,body_bytes:4660765,exact_reselection_and_full_body_equality:true},
   scanner_scope:{
    fixed_address_proof:"Exact constants and selected integer operations within a single basic block. Block parameters, cross-block values, memory values and unresolved computed addresses remain unresolved.",
    write_scope:"All direct putw and so_uput calls across 4211 functions. so_uput is Owner-relative and never classified as a runtime-header write by its numeric offset alone.",
    read_scope:"All direct calls to getw and 38 complete-body copies of getw after sole function-name normalization, plus so_uget. Other helper-forwarded loads and raw buffer.load paths are not claimed exhaustive.",
    memory_domains:"putw/getw first call object_address; so_uget/so_uput add Owner base 139264. The caller must prove that the mutbuf is the runtime state. Descriptor-derived and other computed offsets are not promoted to fixed runtime addresses.",
    not_covered_by_fixed_index:["interprocedural address propagation","loop range proofs","all buffer.store/buffer.fill_range or memory_fill destinations","every extended opcode raw-argument path"]
   },
   scanner_counts:{direct_putw:2669,fixed_putw128_4095:181,fixed_putw_other:154,unresolved_putw:2334,direct_so_uput:250,fixed_so_uput:10,fixed_so_uput128_4095:0,exact_getw_copies:39,fixed_direct_reads128_4095:138},
   exact_getw_functions:exactGetters.map(name=>({name,...F[name].identity})),
   fixed_write_ledger:headerWrites.map(condensed),fixed_read_ledger:reads.map(condensed),fixed_address_index:grouped,
   selected_complete_functions:EXPECTED,
   candidate:{before:FIXED.candidate_before,after:FIXED.candidate_after,original_blocks_unchanged_except_b64:true,header_zero_guard:zeroAddresses,footer_fixed_writes:["32","8"],global120_and_slot_generations_not_rebased:true},
   original_actual_header:{owner:OW.original_owner,nonzero_words:nonzeroHeader,counts_still_failure:[0,1,0,0,0,1,0,0],original_zero_gate_not_relaxed:true},
   scratch_producer_consumer:{
    addresses:{3808:"alias flag",3816:"Storage token",3824:"Version token",3832:"offset",3840:"internal raw target node",3848:"ownership kind",3856:"four stride words through 3880",3888:"layout mode"},
    construct_direct_callers:callers("incoming_construct"),complete_describe_functions:scratchEvidence,
    source_review:"Both direct incoming_construct callers test the result of the current incoming_describe before construction. Reviewed describe branches either clear the full 88-byte scratch and populate current fields, or call an initializing predecessor first. The base expm1_previous_incoming_describe clears the whole scratch at entry. This identifies no concrete cross-frame stale-scratch path in this call chain.",
    narrow_limit:"This is a source review of the listed complete functions, not a universal machine-checked proof of every computed address or graph extension."
   },
   saved_identity:{
    token_gate:"so_saved_live begins with so_slot_lookup(kind5); private_hold begins with kind6 lookup; publicmetadata3604_node begins with rankn_previous_public_node. Slot generation is retained on drop, incremented on allocation, and exhaustion rejects reuse.",
    public_node_gate:"rankn_previous_public_node calls resolve_handle then so_tensor_live and validates live descriptor, exact descriptor handle and public count. Raw integer1 has type tag0 and is rejected by so_slot_lookup(kind1).",
    saved_failure_header4016:"The stored value is a Saved token. runtime_saved_failure_command_v1 checks so_saved_live before using the corresponding source. The f64partial paths preserve and restore this token, not an unvalidated raw node.",
    public_metadata_identity:"Public node metadata uses node number, descriptor birth at +320, effective history epoch derived from +632 and global birth clock120. That clock is separate from graph_reset counter32.",
    session_word4064:"The original deterministic command exposes deterministic and fill bits at4064. Its initial variable name session_mode_legacy is not evidence of a raw-handle isolation mode."
   },
   raw_protocol_review:{
    exact_scalar_argument_masks:masks.map((m,n)=>({decimal:m.toString(),opcodes:maskOps[n]})),
    covered_paths:["base tensor arithmetic through command_argument/public_node","inspect and public metadata through Tensor token lookup","wire_node used by index/select/gather/concat/indexed_add","opcode14 scalar floating-point bit arithmetic","Saved/Storage/Version/Hold token paths"],
    no_additional_definite_ABA_route_found:true,
    not_a_global_ABA_safety_qualification:true,
    known_observable_changes:["nextnode8 rebases to1 and therefore object statistics change","counter32 becomes1 only when previously0","raw reset boundary1/2 for the captured all-dead graph changes rejection from6 to7; later positive reset boundaries can be rejected by counter32/boundary40 rule"],
    required_actual_validation:"The final candidate still needs native stale-token/reallocation/reset/query regressions and the unchanged eight-zero cleanup gate; this review grants none of those results."
   }
  });
 }
