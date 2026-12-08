
/home/qq/heptatorch-cbbf7222-20261208/oracle/lib/python3.12/site-packages/torch/lib/libtorch_cpu.so:     file format elf64-x86-64


Disassembly of section .text:

0000000006ff0e30 <_ZN2at6native12_GLOBAL__N_113multi_row_sumIfLl4ENS1_14CastLoadPolicyIffEEEESt5arrayIT_XT0_EEPKclll>:
     6ff0e30:	push   rbp
     6ff0e31:	mov    r11,rdi
     6ff0e34:	mov    r10,rcx
     6ff0e37:	mov    rdi,rsi
     6ff0e3a:	mov    rsi,rdx
     6ff0e3d:	mov    rbp,rsp
     6ff0e40:	push   r14
     6ff0e42:	push   r13
     6ff0e44:	push   r12
     6ff0e46:	push   rbx
     6ff0e47:	and    rsp,0xffffffffffffffe0
     6ff0e4b:	cmp    rcx,0x2
     6ff0e4f:	jle    6ff1085 <_ZN2at6native12_GLOBAL__N_113multi_row_sumIfLl4ENS1_14CastLoadPolicyIffEEEESt5arrayIT_XT0_EEPKclll+0x255>
     6ff0e55:	lea    rax,[rcx-0x1]
     6ff0e59:	bsr    rax,rax
     6ff0e5d:	add    eax,0x1
     6ff0e60:	cmp    eax,0x13
     6ff0e63:	jle    6ff106b <_ZN2at6native12_GLOBAL__N_113multi_row_sumIfLl4ENS1_14CastLoadPolicyIffEEEESt5arrayIT_XT0_EEPKclll+0x23b>
     6ff0e69:	cdqe
     6ff0e6b:	mov    r8d,0x1
     6ff0e71:	sar    rax,0x2
     6ff0e75:	mov    ecx,eax
     6ff0e77:	mov    edx,eax
     6ff0e79:	shl    r8d,cl
     6ff0e7c:	movsxd r8,r8d
     6ff0e7f:	lea    rbx,[r8-0x1]
     6ff0e83:	vpxor  xmm0,xmm0,xmm0
     6ff0e87:	vmovdqa XMMWORD PTR [rsp-0x40],xmm0
     6ff0e8d:	vmovdqa XMMWORD PTR [rsp-0x30],xmm0
     6ff0e93:	vmovdqa XMMWORD PTR [rsp-0x20],xmm0
     6ff0e99:	vmovdqa XMMWORD PTR [rsp-0x10],xmm0
     6ff0e9f:	cmp    r10,r8
     6ff0ea2:	jl     6ff10b5 <_ZN2at6native12_GLOBAL__N_113multi_row_sumIfLl4ENS1_14CastLoadPolicyIffEEEESt5arrayIT_XT0_EEPKclll+0x285>
     6ff0ea8:	mov    r13,rbx
     6ff0eab:	mov    ecx,edx
     6ff0ead:	vxorps xmm11,xmm11,xmm11
     6ff0eb2:	xor    r12d,r12d
     6ff0eb5:	shl    r13,cl
     6ff0eb8:	lea    rcx,[rax+rax*1]
     6ff0ebc:	lea    r9,[rsi+rsi*2]
     6ff0ec0:	xor    r14d,r14d
     6ff0ec3:	vxorps xmm3,xmm3,xmm3
     6ff0ec7:	shl    rbx,cl
     6ff0eca:	vmovaps xmm10,xmm11
     6ff0ecf:	vmovaps xmm9,xmm11
     6ff0ed4:	vmovaps xmm8,xmm11
     6ff0ed9:	vmovaps xmm7,xmm11
     6ff0edd:	vmovaps xmm6,xmm11
     6ff0ee1:	xor    ecx,ecx
     6ff0ee3:	vmovaps xmm5,xmm11
     6ff0ee7:	vmovaps xmm4,xmm11
     6ff0eeb:	nop    DWORD PTR [rax+rax*1+0x0]
     6ff0ef0:	mov    rax,rdi
     6ff0ef3:	vxorps xmm2,xmm2,xmm2
     6ff0ef7:	xor    edx,edx
     6ff0ef9:	imul   rax,rcx
     6ff0efd:	add    rax,r11
     6ff0f00:	vmovss xmm0,DWORD PTR [rax+rsi*2]
     6ff0f05:	vinsertps xmm1,xmm0,DWORD PTR [rax+r9*1],0x10
     6ff0f0c:	add    rdx,0x1
     6ff0f10:	vmovss xmm0,DWORD PTR [rax]
     6ff0f14:	vinsertps xmm0,xmm0,DWORD PTR [rax+rsi*1],0x10
     6ff0f1b:	add    rax,rdi
     6ff0f1e:	vmovlhps xmm0,xmm0,xmm1
     6ff0f22:	vaddps xmm2,xmm2,xmm0
     6ff0f26:	cmp    rdx,r8
     6ff0f29:	jne    6ff0f00 <_ZN2at6native12_GLOBAL__N_113multi_row_sumIfLl4ENS1_14CastLoadPolicyIffEEEESt5arrayIT_XT0_EEPKclll+0xd0>
     6ff0f2b:	vaddps xmm3,xmm3,xmm2
     6ff0f2f:	lea    rax,[rcx+r8*1]
     6ff0f33:	mov    rcx,rax
     6ff0f36:	vunpckhps xmm1,xmm3,xmm3
     6ff0f3a:	vshufps xmm0,xmm3,xmm3,0xff
     6ff0f3f:	vshufps xmm2,xmm3,xmm3,0x55
     6ff0f44:	test   r13,rax
     6ff0f47:	jne    6ff0f92 <_ZN2at6native12_GLOBAL__N_113multi_row_sumIfLl4ENS1_14CastLoadPolicyIffEEEESt5arrayIT_XT0_EEPKclll+0x162>
     6ff0f49:	vaddss xmm4,xmm4,xmm3
     6ff0f4d:	vaddss xmm5,xmm5,xmm2
     6ff0f51:	vaddss xmm6,xmm6,xmm1
     6ff0f55:	vaddss xmm7,xmm7,xmm0
     6ff0f59:	test   rbx,rax
     6ff0f5c:	jne    6ff105c <_ZN2at6native12_GLOBAL__N_113multi_row_sumIfLl4ENS1_14CastLoadPolicyIffEEEESt5arrayIT_XT0_EEPKclll+0x22c>
     6ff0f62:	vaddss xmm11,xmm11,xmm7
     6ff0f66:	vxorps xmm7,xmm7,xmm7
     6ff0f6a:	vaddss xmm8,xmm8,xmm4
     6ff0f6e:	mov    r12d,0x1
     6ff0f74:	vaddss xmm9,xmm9,xmm5
     6ff0f78:	vaddss xmm10,xmm10,xmm6
     6ff0f7c:	vxorps xmm3,xmm3,xmm3
     6ff0f80:	mov    r14d,0x1
     6ff0f86:	vmovaps xmm6,xmm7
     6ff0f8a:	vmovaps xmm5,xmm7
     6ff0f8e:	vmovaps xmm4,xmm7
     6ff0f92:	add    rax,r8
     6ff0f95:	cmp    r10,rax
     6ff0f98:	jge    6ff0ef0 <_ZN2at6native12_GLOBAL__N_113multi_row_sumIfLl4ENS1_14CastLoadPolicyIffEEEESt5arrayIT_XT0_EEPKclll+0xc0>
     6ff0f9e:	vmovaps XMMWORD PTR [rsp-0x30],xmm3
     6ff0fa4:	test   r12b,r12b
     6ff0fa7:	je     6ff0fc1 <_ZN2at6native12_GLOBAL__N_113multi_row_sumIfLl4ENS1_14CastLoadPolicyIffEEEESt5arrayIT_XT0_EEPKclll+0x191>
     6ff0fa9:	vmovss DWORD PTR [rsp-0x4],xmm11
     6ff0faf:	vmovss DWORD PTR [rsp-0x8],xmm10
     6ff0fb5:	vmovss DWORD PTR [rsp-0xc],xmm9
     6ff0fbb:	vmovss DWORD PTR [rsp-0x10],xmm8
     6ff0fc1:	test   r14b,r14b
     6ff0fc4:	je     6ff0fde <_ZN2at6native12_GLOBAL__N_113multi_row_sumIfLl4ENS1_14CastLoadPolicyIffEEEESt5arrayIT_XT0_EEPKclll+0x1ae>
     6ff0fc6:	vmovss DWORD PTR [rsp-0x14],xmm7
     6ff0fcc:	vmovss DWORD PTR [rsp-0x18],xmm6
     6ff0fd2:	vmovss DWORD PTR [rsp-0x1c],xmm5
     6ff0fd8:	vmovss DWORD PTR [rsp-0x20],xmm4
     6ff0fde:	cmp    rcx,r10
     6ff0fe1:	jge    6ff10ac <_ZN2at6native12_GLOBAL__N_113multi_row_sumIfLl4ENS1_14CastLoadPolicyIffEEEESt5arrayIT_XT0_EEPKclll+0x27c>
     6ff0fe7:	mov    rax,rdi
     6ff0fea:	lea    rdx,[rsi+rsi*2]
     6ff0fee:	vxorps xmm2,xmm2,xmm2
     6ff0ff2:	imul   rax,rcx
     6ff0ff6:	add    rax,r11
     6ff0ff9:	nop    DWORD PTR [rax+0x0]
     6ff1000:	vmovss xmm0,DWORD PTR [rax+rsi*2]
     6ff1005:	vinsertps xmm1,xmm0,DWORD PTR [rax+rdx*1],0x10
     6ff100c:	add    rcx,0x1
     6ff1010:	vmovss xmm0,DWORD PTR [rax]
     6ff1014:	vinsertps xmm0,xmm0,DWORD PTR [rax+rsi*1],0x10
     6ff101b:	add    rax,rdi
     6ff101e:	vmovlhps xmm0,xmm0,xmm1
     6ff1022:	vaddps xmm2,xmm2,xmm0
     6ff1026:	cmp    rcx,r10
     6ff1029:	jne    6ff1000 <_ZN2at6native12_GLOBAL__N_113multi_row_sumIfLl4ENS1_14CastLoadPolicyIffEEEESt5arrayIT_XT0_EEPKclll+0x1d0>
     6ff102b:	vaddps xmm0,xmm2,XMMWORD PTR [rsp-0x30]
     6ff1031:	vaddps xmm0,xmm0,XMMWORD PTR [rsp-0x20]
     6ff1037:	vaddps xmm4,xmm0,XMMWORD PTR [rsp-0x10]
     6ff103d:	vmovaps XMMWORD PTR [rsp-0x50],xmm4
     6ff1043:	vmovq  xmm0,QWORD PTR [rsp-0x50]
     6ff1049:	vmovq  xmm1,QWORD PTR [rsp-0x48]
     6ff104f:	lea    rsp,[rbp-0x20]
     6ff1053:	pop    rbx
     6ff1054:	pop    r12
     6ff1056:	pop    r13
     6ff1058:	pop    r14
     6ff105a:	pop    rbp
     6ff105b:	ret
     6ff105c:	vxorps xmm3,xmm3,xmm3
     6ff1060:	mov    r14d,0x1
     6ff1066:	jmp    6ff0f92 <_ZN2at6native12_GLOBAL__N_113multi_row_sumIfLl4ENS1_14CastLoadPolicyIffEEEESt5arrayIT_XT0_EEPKclll+0x162>
     6ff106b:	mov    ebx,0xf
     6ff1070:	mov    r8d,0x10
     6ff1076:	mov    edx,0x4
     6ff107b:	mov    eax,0x4
     6ff1080:	jmp    6ff0e83 <_ZN2at6native12_GLOBAL__N_113multi_row_sumIfLl4ENS1_14CastLoadPolicyIffEEEESt5arrayIT_XT0_EEPKclll+0x53>
     6ff1085:	vpxor  xmm0,xmm0,xmm0
     6ff1089:	xor    ecx,ecx
     6ff108b:	vmovdqa XMMWORD PTR [rsp-0x40],xmm0
     6ff1091:	vmovdqa XMMWORD PTR [rsp-0x30],xmm0
     6ff1097:	vmovdqa XMMWORD PTR [rsp-0x20],xmm0
     6ff109d:	vmovdqa XMMWORD PTR [rsp-0x10],xmm0
     6ff10a3:	cmp    rcx,r10
     6ff10a6:	jl     6ff0fe7 <_ZN2at6native12_GLOBAL__N_113multi_row_sumIfLl4ENS1_14CastLoadPolicyIffEEEESt5arrayIT_XT0_EEPKclll+0x1b7>
     6ff10ac:	vxorps xmm2,xmm2,xmm2
     6ff10b0:	jmp    6ff102b <_ZN2at6native12_GLOBAL__N_113multi_row_sumIfLl4ENS1_14CastLoadPolicyIffEEEESt5arrayIT_XT0_EEPKclll+0x1fb>
     6ff10b5:	xor    ecx,ecx
     6ff10b7:	jmp    6ff0fe7 <_ZN2at6native12_GLOBAL__N_113multi_row_sumIfLl4ENS1_14CastLoadPolicyIffEEEESt5arrayIT_XT0_EEPKclll+0x1b7>
     6ff10bc:	nop    DWORD PTR [rax+0x0]
