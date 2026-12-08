
/home/qq/heptatorch-cbbf7222-20261208/oracle/lib/python3.12/site-packages/torch/lib/libtorch_cpu.so:     file format elf64-x86-64


Disassembly of section .text:

0000000006ff6960 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_22InnerSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll>:
     6ff6960:	push   rbp
     6ff6961:	mov    rbp,rsp
     6ff6964:	push   r15
     6ff6966:	push   r14
     6ff6968:	push   r13
     6ff696a:	push   r12
     6ff696c:	push   rbx
     6ff696d:	and    rsp,0xffffffffffffffe0
     6ff6971:	sub    rsp,0x8
     6ff6975:	mov    QWORD PTR [rsp-0x8],rdx
     6ff697a:	test   r8,r8
     6ff697d:	jg     6ff698e <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_22InnerSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x2e>
     6ff697f:	lea    rsp,[rbp-0x28]
     6ff6983:	pop    rbx
     6ff6984:	pop    r12
     6ff6986:	pop    r13
     6ff6988:	pop    r14
     6ff698a:	pop    r15
     6ff698c:	pop    rbp
     6ff698d:	ret
     6ff698e:	test   rcx,rcx
     6ff6991:	lea    rdx,[rcx+0x7]
     6ff6995:	lea    r10,[rcx+0x1f]
     6ff6999:	mov    rax,r8
     6ff699c:	cmovns rdx,rcx
     6ff69a0:	mov    r8,QWORD PTR [rdi+0x8]
     6ff69a4:	mov    r9,rcx
     6ff69a7:	mov    r14,QWORD PTR [rdi]
     6ff69aa:	mov    r12,rsi
     6ff69ad:	mov    QWORD PTR [rsp],0x0
     6ff69b5:	sar    rdx,0x3
     6ff69b9:	test   rcx,rcx
     6ff69bc:	mov    QWORD PTR [rsp-0x10],r8
     6ff69c1:	cmovns r10,rcx
     6ff69c5:	mov    rbx,rdx
     6ff69c8:	mov    QWORD PTR [rsp-0x30],rdx
     6ff69cd:	shl    rbx,0x5
     6ff69d1:	sar    r10,0x5
     6ff69d5:	add    rbx,r8
     6ff69d8:	mov    r11,r10
     6ff69db:	lea    rcx,[r10*4+0x0]
     6ff69e3:	shl    r11,0x7
     6ff69e7:	mov    QWORD PTR [rsp-0x28],rcx
     6ff69ec:	add    r11,r8
     6ff69ef:	cmp    rdx,rcx
     6ff69f2:	cmovge rcx,rdx
     6ff69f6:	mov    rdx,r9
     6ff69f9:	lea    rdi,[rcx*8+0x0]
     6ff6a01:	shl    rcx,0x5
     6ff6a05:	sub    rdx,rdi
     6ff6a08:	mov    QWORD PTR [rsp-0x48],rcx
     6ff6a0d:	mov    rcx,rdx
     6ff6a10:	lea    rsi,[rdx-0x1]
     6ff6a14:	mov    QWORD PTR [rsp-0x18],rdi
     6ff6a19:	shr    rcx,0x3
     6ff6a1d:	mov    QWORD PTR [rsp-0x50],rsi
     6ff6a22:	shl    rcx,0x5
     6ff6a26:	mov    QWORD PTR [rsp-0x40],rcx
     6ff6a2b:	mov    rcx,rdx
     6ff6a2e:	and    edx,0x7
     6ff6a31:	and    rcx,0xfffffffffffffff8
     6ff6a35:	mov    QWORD PTR [rsp-0x58],rdx
     6ff6a3a:	mov    rdx,r14
     6ff6a3d:	add    rdi,rcx
     6ff6a40:	mov    QWORD PTR [rsp-0x60],rdi
     6ff6a45:	mov    rsi,QWORD PTR [rsp-0x10]
     6ff6a4a:	mov    rdi,r8
     6ff6a4d:	sub    rdi,rsi
     6ff6a50:	mov    QWORD PTR [rsp-0x20],rdi
     6ff6a55:	cmp    r9,0x5f
     6ff6a59:	jle    6ff6dd7 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_22InnerSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x477>
     6ff6a5f:	lea    rcx,[r10-0x1]
     6ff6a63:	bsr    rcx,rcx
     6ff6a67:	add    ecx,0x1
     6ff6a6a:	cmp    ecx,0x13
     6ff6a6d:	jle    6ff6e16 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_22InnerSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x4b6>
     6ff6a73:	movsxd rsi,ecx
     6ff6a76:	mov    edi,0x1
     6ff6a7b:	sar    rsi,0x2
     6ff6a7f:	mov    ecx,esi
     6ff6a81:	mov    r14d,esi
     6ff6a84:	shl    edi,cl
     6ff6a86:	movsxd rdi,edi
     6ff6a89:	lea    r13,[rdi-0x1]
     6ff6a8d:	cmp    r10,rdi
     6ff6a90:	jl     6ff6e5b <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_22InnerSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x4fb>
     6ff6a96:	mov    ecx,r14d
     6ff6a99:	mov    r15,r13
     6ff6a9c:	mov    QWORD PTR [rsp-0x38],rbx
     6ff6aa1:	vxorps xmm12,xmm12,xmm12
     6ff6aa6:	vmovaps ymm13,ymm12
     6ff6aab:	shl    r15,cl
     6ff6aae:	lea    rcx,[rsi+rsi*1]
     6ff6ab2:	vmovaps ymm14,ymm12
     6ff6ab7:	mov    r14,r15
     6ff6aba:	mov    r15,rdi
     6ff6abd:	shl    r13,cl
     6ff6ac0:	vmovaps ymm15,ymm12
     6ff6ac5:	shl    r15,0x7
     6ff6ac9:	vmovaps ymm8,ymm12
     6ff6ace:	vmovaps ymm11,ymm12
     6ff6ad3:	xor    ecx,ecx
     6ff6ad5:	lea    rsi,[r8+r15*1]
     6ff6ad9:	vmovaps ymm10,ymm12
     6ff6ade:	vmovaps ymm9,ymm12
     6ff6ae3:	vmovaps ymm7,ymm12
     6ff6ae7:	vmovaps ymm4,ymm12
     6ff6aeb:	vmovaps ymm5,ymm12
     6ff6aef:	vmovaps ymm6,ymm12
     6ff6af3:	nop    DWORD PTR [rax+rax*1+0x0]
     6ff6af8:	mov    rbx,rcx
     6ff6afb:	vxorps xmm3,xmm3,xmm3
     6ff6aff:	vmovaps ymm2,ymm3
     6ff6b03:	shl    rbx,0x7
     6ff6b07:	vmovaps ymm1,ymm3
     6ff6b0b:	vmovaps ymm0,ymm3
     6ff6b0f:	add    rbx,r8
     6ff6b12:	nop    WORD PTR [rax+rax*1+0x0]
     6ff6b18:	vaddps ymm0,ymm0,YMMWORD PTR [rbx]
     6ff6b1c:	vaddps ymm1,ymm1,YMMWORD PTR [rbx+0x20]
     6ff6b21:	sub    rbx,0xffffffffffffff80
     6ff6b25:	vaddps ymm2,ymm2,YMMWORD PTR [rbx-0x40]
     6ff6b2a:	vaddps ymm3,ymm3,YMMWORD PTR [rbx-0x20]
     6ff6b2f:	cmp    rbx,rsi
     6ff6b32:	jne    6ff6b18 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_22InnerSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x1b8>
     6ff6b34:	lea    rbx,[rcx+rdi*1]
     6ff6b38:	vaddps ymm6,ymm6,ymm0
     6ff6b3c:	vaddps ymm5,ymm5,ymm1
     6ff6b40:	vaddps ymm4,ymm4,ymm2
     6ff6b44:	mov    rcx,rbx
     6ff6b47:	vaddps ymm7,ymm7,ymm3
     6ff6b4b:	test   r14,rbx
     6ff6b4e:	jne    6ff6ba1 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_22InnerSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x241>
     6ff6b50:	vaddps ymm9,ymm9,ymm6
     6ff6b54:	vaddps ymm10,ymm10,ymm5
     6ff6b58:	vaddps ymm11,ymm11,ymm4
     6ff6b5c:	vaddps ymm8,ymm8,ymm7
     6ff6b60:	test   r13,rbx
     6ff6b63:	jne    6ff6dc2 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_22InnerSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x462>
     6ff6b69:	vaddps ymm12,ymm12,ymm8
     6ff6b6e:	vxorps xmm8,xmm8,xmm8
     6ff6b73:	vaddps ymm15,ymm15,ymm9
     6ff6b78:	vaddps ymm14,ymm14,ymm10
     6ff6b7d:	vaddps ymm13,ymm13,ymm11
     6ff6b82:	vmovaps ymm10,ymm8
     6ff6b87:	vmovaps ymm11,ymm8
     6ff6b8c:	vmovaps ymm9,ymm8
     6ff6b91:	vmovaps ymm7,ymm8
     6ff6b95:	vmovaps ymm4,ymm8
     6ff6b99:	vmovaps ymm5,ymm8
     6ff6b9d:	vmovaps ymm6,ymm8
     6ff6ba1:	add    rbx,rdi
     6ff6ba4:	add    rsi,r15
     6ff6ba7:	cmp    r10,rbx
     6ff6baa:	jge    6ff6af8 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_22InnerSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x198>
     6ff6bb0:	mov    rbx,QWORD PTR [rsp-0x38]
     6ff6bb5:	cmp    r10,rcx
     6ff6bb8:	jle    6ff6e3a <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_22InnerSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x4da>
     6ff6bbe:	vxorps xmm1,xmm1,xmm1
     6ff6bc2:	shl    rcx,0x7
     6ff6bc6:	vmovaps ymm3,ymm1
     6ff6bca:	vmovaps ymm2,ymm1
     6ff6bce:	vmovaps ymm0,ymm1
     6ff6bd2:	add    rcx,r8
     6ff6bd5:	nop    DWORD PTR [rax]
     6ff6bd8:	vaddps ymm0,ymm0,YMMWORD PTR [rcx]
     6ff6bdc:	vaddps ymm2,ymm2,YMMWORD PTR [rcx+0x20]
     6ff6be1:	sub    rcx,0xffffffffffffff80
     6ff6be5:	vaddps ymm3,ymm3,YMMWORD PTR [rcx-0x40]
     6ff6bea:	vaddps ymm1,ymm1,YMMWORD PTR [rcx-0x20]
     6ff6bef:	cmp    r11,rcx
     6ff6bf2:	jne    6ff6bd8 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_22InnerSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x278>
     6ff6bf4:	vaddps ymm0,ymm0,ymm6
     6ff6bf8:	vaddps ymm2,ymm5,ymm2
     6ff6bfc:	mov    rsi,QWORD PTR [rsp-0x28]
     6ff6c01:	mov    rcx,r11
     6ff6c04:	vaddps ymm3,ymm4,ymm3
     6ff6c08:	vaddps ymm1,ymm1,ymm7
     6ff6c0c:	vaddps ymm0,ymm0,ymm9
     6ff6c11:	vaddps ymm2,ymm2,ymm10
     6ff6c16:	vaddps ymm3,ymm3,ymm11
     6ff6c1b:	vaddps ymm1,ymm1,ymm8
     6ff6c20:	vaddps ymm0,ymm0,ymm15
     6ff6c25:	vaddps ymm2,ymm2,ymm14
     6ff6c2a:	vaddps ymm3,ymm3,ymm13
     6ff6c2f:	vaddps ymm1,ymm1,ymm12
     6ff6c34:	cmp    QWORD PTR [rsp-0x30],rsi
     6ff6c39:	jle    6ff6c4d <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_22InnerSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x2ed>
     6ff6c3b:	nop    DWORD PTR [rax+rax*1+0x0]
     6ff6c40:	vaddps ymm0,ymm0,YMMWORD PTR [rcx]
     6ff6c44:	add    rcx,0x20
     6ff6c48:	cmp    rbx,rcx
     6ff6c4b:	jne    6ff6c40 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_22InnerSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x2e0>
     6ff6c4d:	vaddps ymm0,ymm0,ymm2
     6ff6c51:	mov    rdi,QWORD PTR [rsp-0x18]
     6ff6c56:	vaddps ymm0,ymm0,ymm3
     6ff6c5a:	vaddps ymm1,ymm0,ymm1
     6ff6c5e:	cmp    r9,rdi
     6ff6c61:	jle    6ff6e31 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_22InnerSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x4d1>
     6ff6c67:	cmp    QWORD PTR [rsp-0x50],0x6
     6ff6c6d:	jbe    6ff6e4f <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_22InnerSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x4ef>
     6ff6c73:	mov    rdi,QWORD PTR [rsp-0x48]
     6ff6c78:	mov    rcx,QWORD PTR [rsp-0x20]
     6ff6c7d:	vxorps xmm0,xmm0,xmm0
     6ff6c81:	add    rcx,rdi
     6ff6c84:	mov    rdi,QWORD PTR [rsp-0x10]
     6ff6c89:	add    rcx,rdi
     6ff6c8c:	mov    rdi,QWORD PTR [rsp-0x40]
     6ff6c91:	lea    rsi,[rcx+rdi*1]
     6ff6c95:	nop    DWORD PTR [rax]
     6ff6c98:	vaddss xmm0,xmm0,DWORD PTR [rcx]
     6ff6c9c:	add    rcx,0x20
     6ff6ca0:	vaddss xmm0,xmm0,DWORD PTR [rcx-0x1c]
     6ff6ca5:	vaddss xmm0,xmm0,DWORD PTR [rcx-0x18]
     6ff6caa:	vaddss xmm0,xmm0,DWORD PTR [rcx-0x14]
     6ff6caf:	vaddss xmm0,xmm0,DWORD PTR [rcx-0x10]
     6ff6cb4:	vaddss xmm0,xmm0,DWORD PTR [rcx-0xc]
     6ff6cb9:	vaddss xmm0,xmm0,DWORD PTR [rcx-0x8]
     6ff6cbe:	vaddss xmm0,xmm0,DWORD PTR [rcx-0x4]
     6ff6cc3:	cmp    rcx,rsi
     6ff6cc6:	jne    6ff6c98 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_22InnerSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x338>
     6ff6cc8:	cmp    QWORD PTR [rsp-0x58],0x0
     6ff6cce:	je     6ff6d43 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_22InnerSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x3e3>
     6ff6cd0:	mov    rcx,QWORD PTR [rsp-0x60]
     6ff6cd5:	lea    rdi,[rcx+0x1]
     6ff6cd9:	vaddss xmm0,xmm0,DWORD PTR [r8+rcx*4]
     6ff6cdf:	lea    rsi,[rcx*4+0x0]
     6ff6ce7:	cmp    r9,rdi
     6ff6cea:	jle    6ff6d43 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_22InnerSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x3e3>
     6ff6cec:	lea    rdi,[rcx+0x2]
     6ff6cf0:	vaddss xmm0,xmm0,DWORD PTR [r8+rsi*1+0x4]
     6ff6cf7:	cmp    r9,rdi
     6ff6cfa:	jle    6ff6d43 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_22InnerSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x3e3>
     6ff6cfc:	lea    rdi,[rcx+0x3]
     6ff6d00:	vaddss xmm0,xmm0,DWORD PTR [r8+rsi*1+0x8]
     6ff6d07:	cmp    r9,rdi
     6ff6d0a:	jle    6ff6d43 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_22InnerSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x3e3>
     6ff6d0c:	lea    rdi,[rcx+0x4]
     6ff6d10:	vaddss xmm0,xmm0,DWORD PTR [r8+rsi*1+0xc]
     6ff6d17:	cmp    r9,rdi
     6ff6d1a:	jle    6ff6d43 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_22InnerSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x3e3>
     6ff6d1c:	lea    rdi,[rcx+0x5]
     6ff6d20:	vaddss xmm0,xmm0,DWORD PTR [r8+rsi*1+0x10]
     6ff6d27:	cmp    r9,rdi
     6ff6d2a:	jle    6ff6d43 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_22InnerSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x3e3>
     6ff6d2c:	add    rcx,0x6
     6ff6d30:	vaddss xmm0,xmm0,DWORD PTR [r8+rsi*1+0x14]
     6ff6d37:	cmp    r9,rcx
     6ff6d3a:	jle    6ff6d43 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_22InnerSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x3e3>
     6ff6d3c:	vaddss xmm0,xmm0,DWORD PTR [r8+rsi*1+0x18]
     6ff6d43:	vaddss xmm0,xmm1,xmm0
     6ff6d47:	vshufps xmm3,xmm1,xmm1,0x55
     6ff6d4c:	add    r8,r12
     6ff6d4f:	add    r11,r12
     6ff6d52:	vshufps xmm2,xmm1,xmm1,0xff
     6ff6d57:	add    QWORD PTR [rsp],0x1
     6ff6d5c:	mov    rsi,QWORD PTR [rsp-0x8]
     6ff6d61:	add    rbx,r12
     6ff6d64:	mov    rdi,QWORD PTR [rsp]
     6ff6d68:	vaddss xmm3,xmm3,xmm0
     6ff6d6c:	vunpckhps xmm0,xmm1,xmm1
     6ff6d70:	vaddss xmm0,xmm0,xmm3
     6ff6d74:	vaddss xmm2,xmm2,xmm0
     6ff6d78:	vextractf128 xmm0,ymm1,0x1
     6ff6d7e:	vaddss xmm1,xmm0,xmm2
     6ff6d82:	vshufps xmm2,xmm0,xmm0,0x55
     6ff6d87:	vaddss xmm2,xmm2,xmm1
     6ff6d8b:	vunpckhps xmm1,xmm0,xmm0
     6ff6d8f:	vshufps xmm0,xmm0,xmm0,0xff
     6ff6d94:	vaddss xmm1,xmm1,xmm2
     6ff6d98:	vaddss xmm0,xmm0,xmm1
     6ff6d9c:	vaddss xmm0,xmm0,DWORD PTR [rdx]
     6ff6da0:	vmovss DWORD PTR [rdx],xmm0
     6ff6da4:	add    rdx,rsi
     6ff6da7:	cmp    rax,rdi
     6ff6daa:	jne    6ff6a45 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_22InnerSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0xe5>
     6ff6db0:	vzeroupper
     6ff6db3:	lea    rsp,[rbp-0x28]
     6ff6db7:	pop    rbx
     6ff6db8:	pop    r12
     6ff6dba:	pop    r13
     6ff6dbc:	pop    r14
     6ff6dbe:	pop    r15
     6ff6dc0:	pop    rbp
     6ff6dc1:	ret
     6ff6dc2:	vxorps xmm7,xmm7,xmm7
     6ff6dc6:	vmovaps ymm4,ymm7
     6ff6dca:	vmovaps ymm5,ymm7
     6ff6dce:	vmovaps ymm6,ymm7
     6ff6dd2:	jmp    6ff6ba1 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_22InnerSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x241>
     6ff6dd7:	vxorps xmm12,xmm12,xmm12
     6ff6ddc:	xor    ecx,ecx
     6ff6dde:	vmovaps ymm13,ymm12
     6ff6de3:	vmovaps ymm14,ymm12
     6ff6de8:	vmovaps ymm15,ymm12
     6ff6ded:	vmovaps ymm8,ymm12
     6ff6df2:	vmovaps ymm11,ymm12
     6ff6df7:	vmovaps ymm10,ymm12
     6ff6dfc:	vmovaps ymm9,ymm12
     6ff6e01:	vmovaps ymm7,ymm12
     6ff6e05:	vmovaps ymm4,ymm12
     6ff6e09:	vmovaps ymm5,ymm12
     6ff6e0d:	vmovaps ymm6,ymm12
     6ff6e11:	jmp    6ff6bb5 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_22InnerSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x255>
     6ff6e16:	mov    r13d,0xf
     6ff6e1c:	mov    edi,0x10
     6ff6e21:	mov    r14d,0x4
     6ff6e27:	mov    esi,0x4
     6ff6e2c:	jmp    6ff6a8d <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_22InnerSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x12d>
     6ff6e31:	vxorps xmm0,xmm0,xmm0
     6ff6e35:	jmp    6ff6d43 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_22InnerSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x3e3>
     6ff6e3a:	vxorps xmm1,xmm1,xmm1
     6ff6e3e:	vmovaps ymm3,ymm1
     6ff6e42:	vmovaps ymm2,ymm1
     6ff6e46:	vmovaps ymm0,ymm1
     6ff6e4a:	jmp    6ff6bf4 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_22InnerSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x294>
     6ff6e4f:	mov    rcx,rdi
     6ff6e52:	vxorps xmm0,xmm0,xmm0
     6ff6e56:	jmp    6ff6cd5 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_22InnerSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x375>
     6ff6e5b:	vxorps xmm11,xmm11,xmm11
     6ff6e60:	xor    ecx,ecx
     6ff6e62:	vmovaps ymm10,ymm11
     6ff6e67:	vmovaps ymm14,ymm11
     6ff6e6c:	vmovaps ymm7,ymm11
     6ff6e70:	vmovaps ymm9,ymm11
     6ff6e75:	vmovaps ymm6,ymm11
     6ff6e79:	vmovaps ymm13,ymm11
     6ff6e7e:	vmovaps ymm12,ymm11
     6ff6e83:	vmovaps ymm5,ymm11
     6ff6e87:	vmovaps ymm4,ymm11
     6ff6e8b:	vmovaps ymm15,ymm11
     6ff6e90:	vmovaps ymm8,ymm11
     6ff6e95:	jmp    6ff6bbe <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_22InnerSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x25e>
     6ff6e9a:	nop    WORD PTR [rax+rax*1+0x0]

0000000006ff6ea0 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_25InnerNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll>:
     6ff6ea0:	push   rbp
     6ff6ea1:	mov    rbp,rsp
     6ff6ea4:	push   r15
     6ff6ea6:	push   r14
     6ff6ea8:	push   r13
     6ff6eaa:	push   r12
     6ff6eac:	push   rbx
     6ff6ead:	and    rsp,0xffffffffffffffe0
     6ff6eb1:	sub    rsp,0x28
     6ff6eb5:	mov    QWORD PTR [rsp-0x40],rsi
     6ff6eba:	mov    QWORD PTR [rsp-0x48],rdx
     6ff6ebf:	test   r8,r8
     6ff6ec2:	jg     6ff6ed3 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_25InnerNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x33>
     6ff6ec4:	lea    rsp,[rbp-0x28]
     6ff6ec8:	pop    rbx
     6ff6ec9:	pop    r12
     6ff6ecb:	pop    r13
     6ff6ecd:	pop    r14
     6ff6ecf:	pop    r15
     6ff6ed1:	pop    rbp
     6ff6ed2:	ret
     6ff6ed3:	test   rcx,rcx
     6ff6ed6:	lea    r10,[rcx+0x7]
     6ff6eda:	lea    rsi,[rcx+0x1f]
     6ff6ede:	mov    rdx,QWORD PTR [rdi]
     6ff6ee1:	cmovns r10,rcx
     6ff6ee5:	mov    r13,QWORD PTR [rdi+0x8]
     6ff6ee9:	mov    r9,rcx
     6ff6eec:	vxorps xmm14,xmm14,xmm14
     6ff6ef1:	mov    QWORD PTR [rsp-0x58],rdx
     6ff6ef6:	vpxor  xmm13,xmm13,xmm13
     6ff6efb:	mov    rdx,r8
     6ff6efe:	sar    r10,0x3
     6ff6f02:	test   rcx,rcx
     6ff6f05:	cmovns rsi,rcx
     6ff6f09:	xor    r12d,r12d
     6ff6f0c:	xor    r14d,r14d
     6ff6f0f:	sar    rsi,0x5
     6ff6f13:	lea    rax,[rsi*4+0x0]
     6ff6f1b:	mov    QWORD PTR [rsp-0x50],rax
     6ff6f20:	xor    eax,eax
     6ff6f22:	lea    r8,[r13+r12*1+0x0]
     6ff6f27:	cmp    r9,0x5f
     6ff6f2b:	jle    6ff7407 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_25InnerNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x567>
     6ff6f31:	lea    rcx,[rsi-0x1]
     6ff6f35:	bsr    rcx,rcx
     6ff6f39:	add    ecx,0x1
     6ff6f3c:	cmp    ecx,0x13
     6ff6f3f:	jle    6ff7444 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_25InnerNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x5a4>
     6ff6f45:	movsxd rdi,ecx
     6ff6f48:	mov    r11d,0x1
     6ff6f4e:	sar    rdi,0x2
     6ff6f52:	mov    ecx,edi
     6ff6f54:	mov    DWORD PTR [rsp+0x8],edi
     6ff6f58:	shl    r11d,cl
     6ff6f5b:	movsxd r11,r11d
     6ff6f5e:	lea    r15,[r11-0x1]
     6ff6f62:	cmp    rsi,r11
     6ff6f65:	jl     6ff748b <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_25InnerNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x5eb>
     6ff6f6b:	movzx  ecx,BYTE PTR [rsp+0x8]
     6ff6f70:	mov    rbx,r15
     6ff6f73:	mov    QWORD PTR [rsp-0x60],r13
     6ff6f78:	vxorps xmm7,xmm7,xmm7
     6ff6f7c:	vmovaps YMMWORD PTR [rsp-0x18],ymm7
     6ff6f82:	vmovaps ymm15,ymm7
     6ff6f86:	vmovaps ymm10,ymm7
     6ff6f8a:	vmovaps ymm12,ymm7
     6ff6f8e:	vmovaps ymm9,ymm7
     6ff6f92:	shl    rbx,cl
     6ff6f95:	lea    rcx,[rdi+rdi*1]
     6ff6f99:	vmovaps ymm11,ymm7
     6ff6f9d:	shl    r15,cl
     6ff6fa0:	vmovaps YMMWORD PTR [rsp-0x38],ymm7
     6ff6fa6:	vmovaps ymm8,ymm7
     6ff6faa:	xor    ecx,ecx
     6ff6fac:	vmovaps YMMWORD PTR [rsp+0x8],ymm7
     6ff6fb2:	vmovaps ymm5,ymm7
     6ff6fb6:	vmovaps ymm6,ymm7
     6ff6fba:	mov    rdi,r11
     6ff6fbd:	nop    DWORD PTR [rax]
     6ff6fc0:	mov    r13,rcx
     6ff6fc3:	vxorps xmm4,xmm4,xmm4
     6ff6fc7:	vmovaps ymm3,ymm4
     6ff6fcb:	shl    r13,0x7
     6ff6fcf:	vmovaps ymm2,ymm4
     6ff6fd3:	vmovaps ymm1,ymm4
     6ff6fd7:	add    r13,r8
     6ff6fda:	nop    WORD PTR [rax+rax*1+0x0]
     6ff6fe0:	vmovups ymm0,YMMWORD PTR [r13+0x0]
     6ff6fe6:	add    rcx,0x1
     6ff6fea:	sub    r13,0xffffffffffffff80
     6ff6fee:	vcmpunordps ymm0,ymm0,ymm14
     6ff6ff4:	vpcmpgtd ymm0,ymm13,ymm0
     6ff6ff8:	vandnps ymm0,ymm0,YMMWORD PTR [r13-0x80]
     6ff6ffe:	vaddps ymm1,ymm1,ymm0
     6ff7002:	vmovups ymm0,YMMWORD PTR [r13-0x60]
     6ff7008:	vcmpunordps ymm0,ymm0,ymm14
     6ff700e:	vpcmpgtd ymm0,ymm13,ymm0
     6ff7012:	vandnps ymm0,ymm0,YMMWORD PTR [r13-0x60]
     6ff7018:	vaddps ymm2,ymm2,ymm0
     6ff701c:	vmovups ymm0,YMMWORD PTR [r13-0x40]
     6ff7022:	vcmpunordps ymm0,ymm0,ymm14
     6ff7028:	vpcmpgtd ymm0,ymm13,ymm0
     6ff702c:	vandnps ymm0,ymm0,YMMWORD PTR [r13-0x40]
     6ff7032:	vaddps ymm3,ymm3,ymm0
     6ff7036:	vmovups ymm0,YMMWORD PTR [r13-0x20]
     6ff703c:	vcmpunordps ymm0,ymm0,ymm14
     6ff7042:	vpcmpgtd ymm0,ymm13,ymm0
     6ff7046:	vandnps ymm0,ymm0,YMMWORD PTR [r13-0x20]
     6ff704c:	vaddps ymm4,ymm4,ymm0
     6ff7050:	cmp    rcx,rdi
     6ff7053:	jne    6ff6fe0 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_25InnerNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x140>
     6ff7055:	vaddps ymm7,ymm7,ymm1
     6ff7059:	vaddps ymm6,ymm6,ymm2
     6ff705d:	vaddps ymm5,ymm5,ymm3
     6ff7061:	vaddps ymm8,ymm8,ymm4
     6ff7065:	test   rcx,rbx
     6ff7068:	jne    6ff70d2 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_25InnerNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x232>
     6ff706a:	vaddps ymm11,ymm11,ymm7
     6ff706e:	vaddps ymm9,ymm9,ymm6
     6ff7072:	vaddps ymm12,ymm12,ymm5
     6ff7076:	vaddps ymm10,ymm10,ymm8
     6ff707b:	test   rcx,r15
     6ff707e:	jne    6ff73f1 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_25InnerNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x551>
     6ff7084:	vaddps ymm6,ymm11,YMMWORD PTR [rsp+0x8]
     6ff708a:	vaddps ymm5,ymm10,YMMWORD PTR [rsp-0x18]
     6ff7090:	vxorps xmm10,xmm10,xmm10
     6ff7095:	vaddps ymm15,ymm15,ymm9
     6ff709a:	vmovaps ymm11,ymm10
     6ff709f:	vmovaps ymm9,ymm10
     6ff70a4:	vmovaps ymm8,ymm10
     6ff70a9:	vmovaps ymm7,ymm10
     6ff70ad:	vmovaps YMMWORD PTR [rsp+0x8],ymm6
     6ff70b3:	vaddps ymm6,ymm12,YMMWORD PTR [rsp-0x38]
     6ff70b9:	vmovaps ymm12,ymm10
     6ff70be:	vmovaps YMMWORD PTR [rsp-0x18],ymm5
     6ff70c4:	vmovaps ymm5,ymm10
     6ff70c8:	vmovaps YMMWORD PTR [rsp-0x38],ymm6
     6ff70ce:	vmovaps ymm6,ymm10
     6ff70d2:	lea    rdi,[rcx+r11*1]
     6ff70d6:	cmp    rsi,rdi
     6ff70d9:	jge    6ff6fc0 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_25InnerNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x120>
     6ff70df:	mov    r13,QWORD PTR [rsp-0x60]
     6ff70e4:	cmp    rsi,rcx
     6ff70e7:	jle    6ff746b <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_25InnerNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x5cb>
     6ff70ed:	mov    rdi,rcx
     6ff70f0:	vxorps xmm2,xmm2,xmm2
     6ff70f4:	vmovaps ymm4,ymm2
     6ff70f8:	shl    rdi,0x7
     6ff70fc:	vmovaps ymm3,ymm2
     6ff7100:	vmovaps ymm1,ymm2
     6ff7104:	add    rdi,r8
     6ff7107:	nop    WORD PTR [rax+rax*1+0x0]
     6ff7110:	vmovups ymm0,YMMWORD PTR [rdi]
     6ff7114:	add    rcx,0x1
     6ff7118:	sub    rdi,0xffffffffffffff80
     6ff711c:	vcmpunordps ymm0,ymm0,ymm14
     6ff7122:	vpcmpgtd ymm0,ymm13,ymm0
     6ff7126:	vandnps ymm0,ymm0,YMMWORD PTR [rdi-0x80]
     6ff712b:	vaddps ymm1,ymm1,ymm0
     6ff712f:	vmovups ymm0,YMMWORD PTR [rdi-0x60]
     6ff7134:	vcmpunordps ymm0,ymm0,ymm14
     6ff713a:	vpcmpgtd ymm0,ymm13,ymm0
     6ff713e:	vandnps ymm0,ymm0,YMMWORD PTR [rdi-0x60]
     6ff7143:	vaddps ymm3,ymm3,ymm0
     6ff7147:	vmovups ymm0,YMMWORD PTR [rdi-0x40]
     6ff714c:	vcmpunordps ymm0,ymm0,ymm14
     6ff7152:	vpcmpgtd ymm0,ymm13,ymm0
     6ff7156:	vandnps ymm0,ymm0,YMMWORD PTR [rdi-0x40]
     6ff715b:	vaddps ymm4,ymm4,ymm0
     6ff715f:	vmovups ymm0,YMMWORD PTR [rdi-0x20]
     6ff7164:	vcmpunordps ymm0,ymm0,ymm14
     6ff716a:	vpcmpgtd ymm0,ymm13,ymm0
     6ff716e:	vandnps ymm0,ymm0,YMMWORD PTR [rdi-0x20]
     6ff7173:	vaddps ymm2,ymm2,ymm0
     6ff7177:	cmp    rsi,rcx
     6ff717a:	jne    6ff7110 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_25InnerNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x270>
     6ff717c:	vaddps ymm3,ymm3,ymm6
     6ff7180:	vaddps ymm0,ymm5,ymm4
     6ff7184:	mov    rbx,QWORD PTR [rsp-0x50]
     6ff7189:	vaddps ymm1,ymm1,ymm7
     6ff718d:	vaddps ymm2,ymm2,ymm8
     6ff7192:	mov    rcx,rbx
     6ff7195:	vaddps ymm3,ymm3,ymm9
     6ff719a:	vaddps ymm0,ymm0,ymm12
     6ff719f:	vaddps ymm1,ymm1,ymm11
     6ff71a4:	vaddps ymm2,ymm2,ymm10
     6ff71a9:	vaddps ymm1,ymm1,YMMWORD PTR [rsp+0x8]
     6ff71af:	vaddps ymm4,ymm0,YMMWORD PTR [rsp-0x38]
     6ff71b5:	vaddps ymm3,ymm3,ymm15
     6ff71ba:	vaddps ymm2,ymm2,YMMWORD PTR [rsp-0x18]
     6ff71c0:	cmp    r10,rbx
     6ff71c3:	jle    6ff71f3 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_25InnerNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x353>
     6ff71c5:	nop    DWORD PTR [rax]
     6ff71c8:	mov    rdi,rcx
     6ff71cb:	add    rcx,0x1
     6ff71cf:	shl    rdi,0x5
     6ff71d3:	vmovups ymm5,YMMWORD PTR [r8+rdi*1]
     6ff71d9:	vcmpunordps ymm0,ymm5,ymm14
     6ff71df:	vpcmpgtd ymm0,ymm13,ymm0
     6ff71e3:	vandnps ymm0,ymm0,ymm5
     6ff71e7:	vaddps ymm1,ymm1,ymm0
     6ff71eb:	cmp    r10,rcx
     6ff71ee:	jne    6ff71c8 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_25InnerNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x328>
     6ff71f0:	mov    rcx,r10
     6ff71f3:	vaddps ymm0,ymm1,ymm3
     6ff71f7:	lea    r11,[rcx*8+0x0]
     6ff71ff:	vaddps ymm0,ymm0,ymm4
     6ff7203:	vaddps ymm2,ymm0,ymm2
     6ff7207:	cmp    r9,r11
     6ff720a:	jle    6ff7462 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_25InnerNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x5c2>
     6ff7210:	mov    rdi,r9
     6ff7213:	mov    rbx,r11
     6ff7216:	sub    rdi,r11
     6ff7219:	lea    r15,[rdi-0x1]
     6ff721d:	cmp    r15,0x6
     6ff7221:	jbe    6ff7480 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_25InnerNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x5e0>
     6ff7227:	shl    rcx,0x5
     6ff722b:	mov    r15,rdi
     6ff722e:	vxorps xmm0,xmm0,xmm0
     6ff7232:	add    rcx,r12
     6ff7235:	shr    r15,0x3
     6ff7239:	add    rcx,r13
     6ff723c:	shl    r15,0x5
     6ff7240:	add    r15,rcx
     6ff7243:	nop    DWORD PTR [rax+rax*1+0x0]
     6ff7248:	vmovups ymm3,YMMWORD PTR [rcx]
     6ff724c:	add    rcx,0x20
     6ff7250:	vcmpunordps ymm1,ymm3,ymm3
     6ff7255:	vandnps ymm1,ymm1,ymm3
     6ff7259:	vaddss xmm0,xmm1,xmm0
     6ff725d:	vshufps xmm4,xmm1,xmm1,0x55
     6ff7262:	vshufps xmm3,xmm1,xmm1,0xff
     6ff7267:	vaddss xmm4,xmm4,xmm0
     6ff726b:	vunpckhps xmm0,xmm1,xmm1
     6ff726f:	vaddss xmm0,xmm0,xmm4
     6ff7273:	vaddss xmm3,xmm3,xmm0
     6ff7277:	vextractf128 xmm0,ymm1,0x1
     6ff727d:	vaddss xmm1,xmm0,xmm3
     6ff7281:	vshufps xmm3,xmm0,xmm0,0x55
     6ff7286:	vaddss xmm3,xmm3,xmm1
     6ff728a:	vunpckhps xmm1,xmm0,xmm0
     6ff728e:	vshufps xmm0,xmm0,xmm0,0xff
     6ff7293:	vaddss xmm1,xmm1,xmm3
     6ff7297:	vaddss xmm0,xmm1,xmm0
     6ff729b:	cmp    rcx,r15
     6ff729e:	jne    6ff7248 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_25InnerNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x3a8>
     6ff72a0:	mov    rcx,rdi
     6ff72a3:	and    rcx,0xfffffffffffffff8
     6ff72a7:	add    r11,rcx
     6ff72aa:	test   dil,0x7
     6ff72ae:	je     6ff736f <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_25InnerNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x4cf>
     6ff72b4:	sub    rdi,rcx
     6ff72b7:	lea    r15,[rdi-0x1]
     6ff72bb:	cmp    r15,0x2
     6ff72bf:	jbe    6ff7303 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_25InnerNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x463>
     6ff72c1:	add    rcx,rbx
     6ff72c4:	lea    rcx,[r13+rcx*4+0x0]
     6ff72c9:	vmovups xmm3,XMMWORD PTR [rcx+r12*1]
     6ff72cf:	vcmpunordps xmm1,xmm3,xmm3
     6ff72d4:	vandnps xmm1,xmm1,xmm3
     6ff72d8:	vaddss xmm0,xmm1,xmm0
     6ff72dc:	vshufps xmm3,xmm1,xmm1,0x55
     6ff72e1:	vaddss xmm3,xmm3,xmm0
     6ff72e5:	vunpckhps xmm0,xmm1,xmm1
     6ff72e9:	vshufps xmm1,xmm1,xmm1,0xff
     6ff72ee:	vaddss xmm0,xmm0,xmm3
     6ff72f2:	vaddss xmm0,xmm0,xmm1
     6ff72f6:	test   dil,0x3
     6ff72fa:	je     6ff736f <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_25InnerNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x4cf>
     6ff72fc:	and    rdi,0xfffffffffffffffc
     6ff7300:	add    r11,rdi
     6ff7303:	vmovss xmm1,DWORD PTR [r8+r11*4]
     6ff7309:	mov    ecx,0x0
     6ff730e:	lea    rdi,[r11*4+0x0]
     6ff7316:	vucomiss xmm1,xmm1
     6ff731a:	vmovd  ebx,xmm1
     6ff731e:	cmovp  ebx,ecx
     6ff7321:	vmovd  xmm1,ebx
     6ff7325:	lea    rbx,[r11+0x1]
     6ff7329:	vaddss xmm0,xmm0,xmm1
     6ff732d:	cmp    r9,rbx
     6ff7330:	jle    6ff736f <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_25InnerNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x4cf>
     6ff7332:	vmovss xmm1,DWORD PTR [r8+rdi*1+0x4]
     6ff7339:	vucomiss xmm1,xmm1
     6ff733d:	vmovd  ebx,xmm1
     6ff7341:	cmovp  ebx,ecx
     6ff7344:	add    r11,0x2
     6ff7348:	vmovd  xmm1,ebx
     6ff734c:	vaddss xmm0,xmm0,xmm1
     6ff7350:	cmp    r9,r11
     6ff7353:	jle    6ff736f <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_25InnerNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x4cf>
     6ff7355:	vmovss xmm1,DWORD PTR [r8+rdi*1+0x8]
     6ff735c:	vucomiss xmm1,xmm1
     6ff7360:	vmovd  ebx,xmm1
     6ff7364:	cmovp  ebx,ecx
     6ff7367:	vmovd  xmm1,ebx
     6ff736b:	vaddss xmm0,xmm0,xmm1
     6ff736f:	vaddss xmm0,xmm2,xmm0
     6ff7373:	vshufps xmm3,xmm2,xmm2,0x55
     6ff7378:	vshufps xmm1,xmm2,xmm2,0xff
     6ff737d:	mov    rbx,QWORD PTR [rsp-0x58]
     6ff7382:	add    rax,0x1
     6ff7386:	lea    rcx,[rbx+r14*1]
     6ff738a:	mov    rbx,QWORD PTR [rsp-0x48]
     6ff738f:	vaddss xmm3,xmm3,xmm0
     6ff7393:	vunpckhps xmm0,xmm2,xmm2
     6ff7397:	add    r14,rbx
     6ff739a:	mov    rbx,QWORD PTR [rsp-0x40]
     6ff739f:	vaddss xmm0,xmm0,xmm3
     6ff73a3:	add    r12,rbx
     6ff73a6:	vaddss xmm1,xmm1,xmm0
     6ff73aa:	vextractf128 xmm0,ymm2,0x1
     6ff73b0:	vshufps xmm2,xmm0,xmm0,0x55
     6ff73b5:	vaddss xmm1,xmm0,xmm1
     6ff73b9:	vaddss xmm2,xmm2,xmm1
     6ff73bd:	vunpckhps xmm1,xmm0,xmm0
     6ff73c1:	vshufps xmm0,xmm0,xmm0,0xff
     6ff73c6:	vaddss xmm1,xmm1,xmm2
     6ff73ca:	vaddss xmm0,xmm0,xmm1
     6ff73ce:	vaddss xmm0,xmm0,DWORD PTR [rcx]
     6ff73d2:	vmovss DWORD PTR [rcx],xmm0
     6ff73d6:	cmp    rdx,rax
     6ff73d9:	jne    6ff6f22 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_25InnerNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x82>
     6ff73df:	vzeroupper
     6ff73e2:	lea    rsp,[rbp-0x28]
     6ff73e6:	pop    rbx
     6ff73e7:	pop    r12
     6ff73e9:	pop    r13
     6ff73eb:	pop    r14
     6ff73ed:	pop    r15
     6ff73ef:	pop    rbp
     6ff73f0:	ret
     6ff73f1:	vxorps xmm8,xmm8,xmm8
     6ff73f6:	vmovaps ymm5,ymm8
     6ff73fa:	vmovaps ymm6,ymm8
     6ff73fe:	vmovaps ymm7,ymm8
     6ff7402:	jmp    6ff70d2 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_25InnerNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x232>
     6ff7407:	vxorps xmm5,xmm5,xmm5
     6ff740b:	xor    ecx,ecx
     6ff740d:	vmovaps YMMWORD PTR [rsp-0x18],ymm5
     6ff7413:	vmovaps ymm15,ymm5
     6ff7417:	vmovaps ymm10,ymm5
     6ff741b:	vmovaps ymm12,ymm5
     6ff741f:	vmovaps YMMWORD PTR [rsp-0x38],ymm5
     6ff7425:	vmovaps ymm9,ymm5
     6ff7429:	vmovaps ymm11,ymm5
     6ff742d:	vmovaps ymm8,ymm5
     6ff7431:	vmovaps YMMWORD PTR [rsp+0x8],ymm5
     6ff7437:	vmovaps ymm6,ymm5
     6ff743b:	vmovaps ymm7,ymm5
     6ff743f:	jmp    6ff70e4 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_25InnerNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x244>
     6ff7444:	mov    DWORD PTR [rsp+0x8],0x4
     6ff744c:	mov    r15d,0xf
     6ff7452:	mov    r11d,0x10
     6ff7458:	mov    edi,0x4
     6ff745d:	jmp    6ff6f62 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_25InnerNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0xc2>
     6ff7462:	vxorps xmm0,xmm0,xmm0
     6ff7466:	jmp    6ff736f <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_25InnerNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x4cf>
     6ff746b:	vxorps xmm2,xmm2,xmm2
     6ff746f:	vmovaps ymm4,ymm2
     6ff7473:	vmovaps ymm3,ymm2
     6ff7477:	vmovaps ymm1,ymm2
     6ff747b:	jmp    6ff717c <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_25InnerNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x2dc>
     6ff7480:	xor    ecx,ecx
     6ff7482:	vxorps xmm0,xmm0,xmm0
     6ff7486:	jmp    6ff72b4 <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_25InnerNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x414>
     6ff748b:	vxorps xmm15,xmm15,xmm15
     6ff7490:	xor    ecx,ecx
     6ff7492:	vmovaps ymm12,ymm15
     6ff7497:	vmovaps ymm11,ymm15
     6ff749c:	vmovaps ymm7,ymm15
     6ff74a0:	vmovaps YMMWORD PTR [rsp-0x38],ymm15
     6ff74a6:	vmovaps ymm8,ymm15
     6ff74ab:	vmovaps ymm5,ymm15
     6ff74af:	vmovaps YMMWORD PTR [rsp-0x18],ymm15
     6ff74b5:	vmovaps ymm6,ymm15
     6ff74b9:	vmovaps YMMWORD PTR [rsp+0x8],ymm15
     6ff74bf:	vmovaps ymm10,ymm15
     6ff74c4:	vmovaps ymm9,ymm15
     6ff74c9:	jmp    6ff70ed <_ZN2at6native12_GLOBAL__N_120vectorized_inner_sumIfNS1_25InnerNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x24d>
     6ff74ce:	xchg   ax,ax
