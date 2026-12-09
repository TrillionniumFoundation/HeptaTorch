
/home/qq/heptatorch-cbbf7222-20261208/hard-activations-libcpu-research-v2/disassembly/hardsigmoid_forward.code.bin:     file format binary


Disassembly of section .data:

0000000007d64850 <.data>:
 7d64850:	55                   	push   rbp
 7d64851:	48 89 f8             	mov    rax,rdi
 7d64854:	48 89 e5             	mov    rbp,rsp
 7d64857:	41 57                	push   r15
 7d64859:	41 56                	push   r14
 7d6485b:	49 89 ce             	mov    r14,rcx
 7d6485e:	41 55                	push   r13
 7d64860:	41 54                	push   r12
 7d64862:	49 89 d4             	mov    r12,rdx
 7d64865:	53                   	push   rbx
 7d64866:	48 83 e4 e0          	and    rsp,0xffffffffffffffe0
 7d6486a:	48 83 ec 68          	sub    rsp,0x68
 7d6486e:	4c 89 44 24 60       	mov    QWORD PTR [rsp+0x60],r8
 7d64873:	48 8b 52 08          	mov    rdx,QWORD PTR [rdx+0x8]
 7d64877:	4c 8b 06             	mov    r8,QWORD PTR [rsi]
 7d6487a:	48 8b 7e 08          	mov    rdi,QWORD PTR [rsi+0x8]
 7d6487e:	48 83 fa 04          	cmp    rdx,0x4
 7d64882:	0f 84 68 04 00 00    	je     0x7d64cf0
 7d64888:	48 85 d2             	test   rdx,rdx
 7d6488b:	75 0b                	jne    0x7d64898
 7d6488d:	49 83 3c 24 04       	cmp    QWORD PTR [r12],0x4
 7d64892:	0f 84 80 07 00 00    	je     0x7d65018
 7d64898:	48 83 7c 24 60 00    	cmp    QWORD PTR [rsp+0x60],0x0
 7d6489e:	7f 10                	jg     0x7d648b0
 7d648a0:	48 8d 65 d8          	lea    rsp,[rbp-0x28]
 7d648a4:	5b                   	pop    rbx
 7d648a5:	41 5c                	pop    r12
 7d648a7:	41 5d                	pop    r13
 7d648a9:	41 5e                	pop    r14
 7d648ab:	41 5f                	pop    r15
 7d648ad:	5d                   	pop    rbp
 7d648ae:	c3                   	ret
 7d648af:	90                   	nop
 7d648b0:	49 8b 74 24 10       	mov    rsi,QWORD PTR [r12+0x10]
 7d648b5:	49 8b 0c 24          	mov    rcx,QWORD PTR [r12]
 7d648b9:	48 89 74 24 38       	mov    QWORD PTR [rsp+0x38],rsi
 7d648be:	49 8b 74 24 18       	mov    rsi,QWORD PTR [r12+0x18]
 7d648c3:	48 89 74 24 30       	mov    QWORD PTR [rsp+0x30],rsi
 7d648c8:	4d 85 f6             	test   r14,r14
 7d648cb:	7e d3                	jle    0x7d648a0
 7d648cd:	4d 8d 7e ff          	lea    r15,[r14-0x1]
 7d648d1:	4c 8b 48 08          	mov    r9,QWORD PTR [rax+0x8]
 7d648d5:	4c 89 c6             	mov    rsi,r8
 7d648d8:	4c 8b 40 10          	mov    r8,QWORD PTR [rax+0x10]
 7d648dc:	4d 89 fb             	mov    r11,r15
 7d648df:	48 8b 00             	mov    rax,QWORD PTR [rax]
 7d648e2:	45 31 d2             	xor    r10d,r10d
 7d648e5:	4c 89 7c 24 48       	mov    QWORD PTR [rsp+0x48],r15
 7d648ea:	48 c7 44 24 50 00 00 	mov    QWORD PTR [rsp+0x50],0x0
 7d648f1:	00 00 
 7d648f3:	4c 0f af d9          	imul   r11,rcx
 7d648f7:	48 85 c9             	test   rcx,rcx
 7d648fa:	48 8d 58 03          	lea    rbx,[rax+0x3]
 7d648fe:	48 89 5c 24 10       	mov    QWORD PTR [rsp+0x10],rbx
 7d64903:	4c 89 d3             	mov    rbx,r10
 7d64906:	49 0f 48 db          	cmovs  rbx,r11
 7d6490a:	49 83 c3 03          	add    r11,0x3
 7d6490e:	48 85 c9             	test   rcx,rcx
 7d64911:	48 89 5c 24 08       	mov    QWORD PTR [rsp+0x8],rbx
 7d64916:	bb 03 00 00 00       	mov    ebx,0x3
 7d6491b:	4c 0f 48 db          	cmovs  r11,rbx
 7d6491f:	4c 0f af fa          	imul   r15,rdx
 7d64923:	48 85 d2             	test   rdx,rdx
 7d64926:	4c 89 1c 24          	mov    QWORD PTR [rsp],r11
 7d6492a:	4d 8d 59 03          	lea    r11,[r9+0x3]
 7d6492e:	4d 8d 67 03          	lea    r12,[r15+0x3]
 7d64932:	4d 0f 48 d7          	cmovs  r10,r15
 7d64936:	4c 89 5c 24 f8       	mov    QWORD PTR [rsp-0x8],r11
 7d6493b:	4d 8d 58 03          	lea    r11,[r8+0x3]
 7d6493f:	49 0f 49 dc          	cmovns rbx,r12
 7d64943:	4c 89 5c 24 f0       	mov    QWORD PTR [rsp-0x10],r11
 7d64948:	4c 8d 3c 52          	lea    r15,[rdx+rdx*2]
 7d6494c:	4c 89 54 24 a0       	mov    QWORD PTR [rsp-0x60],r10
 7d64951:	48 89 5c 24 a8       	mov    QWORD PTR [rsp-0x58],rbx
 7d64956:	4c 89 f3             	mov    rbx,r14
 7d64959:	48 c1 eb 03          	shr    rbx,0x3
 7d6495d:	48 89 5c 24 58       	mov    QWORD PTR [rsp+0x58],rbx
 7d64962:	48 8d 1c d5 00 00 00 	lea    rbx,[rdx*8+0x0]
 7d64969:	00 
 7d6496a:	48 89 5c 24 d0       	mov    QWORD PTR [rsp-0x30],rbx
 7d6496f:	48 8d 1c cd 00 00 00 	lea    rbx,[rcx*8+0x0]
 7d64976:	00 
 7d64977:	48 89 5c 24 c8       	mov    QWORD PTR [rsp-0x38],rbx
 7d6497c:	48 8d 1c 95 00 00 00 	lea    rbx,[rdx*4+0x0]
 7d64983:	00 
 7d64984:	48 89 5c 24 e0       	mov    QWORD PTR [rsp-0x20],rbx
 7d64989:	48 8d 1c 8d 00 00 00 	lea    rbx,[rcx*4+0x0]
 7d64990:	00 
 7d64991:	48 89 5c 24 d8       	mov    QWORD PTR [rsp-0x28],rbx
 7d64996:	48 8d 1c 49          	lea    rbx,[rcx+rcx*2]
 7d6499a:	48 89 5c 24 c0       	mov    QWORD PTR [rsp-0x40],rbx
 7d6499f:	4c 89 f3             	mov    rbx,r14
 7d649a2:	48 83 e3 f8          	and    rbx,0xfffffffffffffff8
 7d649a6:	48 89 5c 24 e8       	mov    QWORD PTR [rsp-0x18],rbx
 7d649ab:	4c 89 f3             	mov    rbx,r14
 7d649ae:	83 e3 07             	and    ebx,0x7
 7d649b1:	48 89 5c 24 b8       	mov    QWORD PTR [rsp-0x48],rbx
 7d649b6:	48 83 eb 01          	sub    rbx,0x1
 7d649ba:	48 89 5c 24 b0       	mov    QWORD PTR [rsp-0x50],rbx
 7d649bf:	48 83 7c 24 48 02    	cmp    QWORD PTR [rsp+0x48],0x2
 7d649c5:	0f 86 45 07 00 00    	jbe    0x7d65110
 7d649cb:	4c 8b 14 24          	mov    r10,QWORD PTR [rsp]
 7d649cf:	48 8b 5c 24 08       	mov    rbx,QWORD PTR [rsp+0x8]
 7d649d4:	4e 8d 1c 16          	lea    r11,[rsi+r10*1]
 7d649d8:	48 01 f3             	add    rbx,rsi
 7d649db:	48 39 5c 24 10       	cmp    QWORD PTR [rsp+0x10],rbx
 7d649e0:	41 0f 92 c4          	setb   r12b
 7d649e4:	49 39 c3             	cmp    r11,rax
 7d649e7:	41 0f 92 c2          	setb   r10b
 7d649eb:	45 09 d4             	or     r12d,r10d
 7d649ee:	48 39 5c 24 f8       	cmp    QWORD PTR [rsp-0x8],rbx
 7d649f3:	41 0f 92 c2          	setb   r10b
 7d649f7:	4d 39 cb             	cmp    r11,r9
 7d649fa:	41 0f 92 c5          	setb   r13b
 7d649fe:	45 09 ea             	or     r10d,r13d
 7d64a01:	45 21 e2             	and    r10d,r12d
 7d64a04:	48 39 5c 24 f0       	cmp    QWORD PTR [rsp-0x10],rbx
 7d64a09:	41 0f 92 c4          	setb   r12b
 7d64a0d:	4d 39 c3             	cmp    r11,r8
 7d64a10:	41 0f 92 c5          	setb   r13b
 7d64a14:	45 09 ec             	or     r12d,r13d
 7d64a17:	45 84 e2             	test   r10b,r12b
 7d64a1a:	0f 84 f0 06 00 00    	je     0x7d65110
 7d64a20:	4c 8b 54 24 a8       	mov    r10,QWORD PTR [rsp-0x58]
 7d64a25:	49 01 fa             	add    r10,rdi
 7d64a28:	49 39 da             	cmp    r10,rbx
 7d64a2b:	48 8b 5c 24 a0       	mov    rbx,QWORD PTR [rsp-0x60]
 7d64a30:	41 0f 92 c2          	setb   r10b
 7d64a34:	48 01 fb             	add    rbx,rdi
 7d64a37:	49 39 db             	cmp    r11,rbx
 7d64a3a:	41 0f 92 c3          	setb   r11b
 7d64a3e:	45 08 d3             	or     r11b,r10b
 7d64a41:	0f 84 c9 06 00 00    	je     0x7d65110
 7d64a47:	48 83 7c 24 48 06    	cmp    QWORD PTR [rsp+0x48],0x6
 7d64a4d:	0f 86 3f 07 00 00    	jbe    0x7d65192
 7d64a53:	48 8b 5c 24 e0       	mov    rbx,QWORD PTR [rsp-0x20]
 7d64a58:	48 89 74 24 18       	mov    QWORD PTR [rsp+0x18],rsi
 7d64a5d:	49 89 fa             	mov    r10,rdi
 7d64a60:	49 89 f3             	mov    r11,rsi
 7d64a63:	4c 89 4c 24 40       	mov    QWORD PTR [rsp+0x40],r9
 7d64a68:	c4 e2 7d 18 20       	vbroadcastss ymm4,DWORD PTR [rax]
 7d64a6d:	45 31 ed             	xor    r13d,r13d
 7d64a70:	4c 8d 24 3b          	lea    r12,[rbx+rdi*1]
 7d64a74:	48 8b 5c 24 d8       	mov    rbx,QWORD PTR [rsp-0x28]
 7d64a79:	4c 89 44 24 28       	mov    QWORD PTR [rsp+0x28],r8
 7d64a7e:	c4 c2 7d 18 19       	vbroadcastss ymm3,DWORD PTR [r9]
 7d64a83:	48 89 7c 24 20       	mov    QWORD PTR [rsp+0x20],rdi
 7d64a88:	49 89 c1             	mov    r9,rax
 7d64a8b:	c4 c2 7d 18 10       	vbroadcastss ymm2,DWORD PTR [r8]
 7d64a90:	48 8b 44 24 d0       	mov    rax,QWORD PTR [rsp-0x30]
 7d64a95:	48 01 f3             	add    rbx,rsi
 7d64a98:	48 8b 7c 24 c8       	mov    rdi,QWORD PTR [rsp-0x38]
 7d64a9d:	4c 8b 44 24 c0       	mov    r8,QWORD PTR [rsp-0x40]
 7d64aa2:	c4 c1 7a 10 04 54    	vmovss xmm0,DWORD PTR [r12+rdx*2]
 7d64aa8:	c4 c1 7a 10 0c 24    	vmovss xmm1,DWORD PTR [r12]
 7d64aae:	49 83 c5 01          	add    r13,0x1
 7d64ab2:	c4 83 79 21 04 3c 10 	vinsertps xmm0,xmm0,DWORD PTR [r12+r15*1],0x10
 7d64ab9:	c4 c3 71 21 0c 14 10 	vinsertps xmm1,xmm1,DWORD PTR [r12+rdx*1],0x10
 7d64ac0:	49 01 c4             	add    r12,rax
 7d64ac3:	48 8b 74 24 58       	mov    rsi,QWORD PTR [rsp+0x58]
 7d64ac8:	c5 f0 16 c8          	vmovlhps xmm1,xmm1,xmm0
 7d64acc:	c4 c1 7a 10 04 52    	vmovss xmm0,DWORD PTR [r10+rdx*2]
 7d64ad2:	c4 83 79 21 2c 3a 10 	vinsertps xmm5,xmm0,DWORD PTR [r10+r15*1],0x10
 7d64ad9:	c4 c1 7a 10 02       	vmovss xmm0,DWORD PTR [r10]
 7d64ade:	c4 c3 79 21 04 12 10 	vinsertps xmm0,xmm0,DWORD PTR [r10+rdx*1],0x10
 7d64ae5:	49 01 c2             	add    r10,rax
 7d64ae8:	c5 f8 16 c5          	vmovlhps xmm0,xmm0,xmm5
 7d64aec:	c4 e3 7d 18 c1 01    	vinsertf128 ymm0,ymm0,xmm1,0x1
 7d64af2:	c5 fc 58 c4          	vaddps ymm0,ymm0,ymm4
 7d64af6:	c5 e4 5f c0          	vmaxps ymm0,ymm3,ymm0
 7d64afa:	c5 ec 5d c0          	vminps ymm0,ymm2,ymm0
 7d64afe:	c5 fc 5e c2          	vdivps ymm0,ymm0,ymm2
 7d64b02:	c4 c1 7a 11 03       	vmovss DWORD PTR [r11],xmm0
 7d64b07:	c4 c3 79 17 04 0b 01 	vextractps DWORD PTR [r11+rcx*1],xmm0,0x1
 7d64b0e:	c4 c3 79 17 04 4b 02 	vextractps DWORD PTR [r11+rcx*2],xmm0,0x2
 7d64b15:	c4 83 79 17 04 03 03 	vextractps DWORD PTR [r11+r8*1],xmm0,0x3
 7d64b1c:	c4 e3 7d 19 c0 01    	vextractf128 xmm0,ymm0,0x1
 7d64b22:	49 01 fb             	add    r11,rdi
 7d64b25:	c5 fa 11 03          	vmovss DWORD PTR [rbx],xmm0
 7d64b29:	c4 e3 79 17 04 0b 01 	vextractps DWORD PTR [rbx+rcx*1],xmm0,0x1
 7d64b30:	c4 e3 79 17 04 4b 02 	vextractps DWORD PTR [rbx+rcx*2],xmm0,0x2
 7d64b37:	c4 a3 79 17 04 03 03 	vextractps DWORD PTR [rbx+r8*1],xmm0,0x3
 7d64b3e:	48 01 fb             	add    rbx,rdi
 7d64b41:	49 39 f5             	cmp    r13,rsi
 7d64b44:	0f 85 58 ff ff ff    	jne    0x7d64aa2
 7d64b4a:	48 8b 5c 24 e8       	mov    rbx,QWORD PTR [rsp-0x18]
 7d64b4f:	4c 89 c8             	mov    rax,r9
 7d64b52:	4c 8b 44 24 28       	mov    r8,QWORD PTR [rsp+0x28]
 7d64b57:	4c 8b 4c 24 40       	mov    r9,QWORD PTR [rsp+0x40]
 7d64b5c:	48 8b 7c 24 20       	mov    rdi,QWORD PTR [rsp+0x20]
 7d64b61:	48 8b 74 24 18       	mov    rsi,QWORD PTR [rsp+0x18]
 7d64b66:	49 39 de             	cmp    r14,rbx
 7d64b69:	0f 84 3e 01 00 00    	je     0x7d64cad
 7d64b6f:	48 83 7c 24 b0 02    	cmp    QWORD PTR [rsp-0x50],0x2
 7d64b75:	4c 8b 54 24 b8       	mov    r10,QWORD PTR [rsp-0x48]
 7d64b7a:	0f 86 26 06 00 00    	jbe    0x7d651a6
 7d64b80:	48 89 5c 24 40       	mov    QWORD PTR [rsp+0x40],rbx
 7d64b85:	49 89 db             	mov    r11,rbx
 7d64b88:	4c 89 db             	mov    rbx,r11
 7d64b8b:	c4 c2 79 18 01       	vbroadcastss xmm0,DWORD PTR [r9]
 7d64b90:	c4 c2 79 18 18       	vbroadcastss xmm3,DWORD PTR [r8]
 7d64b95:	4c 0f af d9          	imul   r11,rcx
 7d64b99:	48 0f af da          	imul   rbx,rdx
 7d64b9d:	4e 8d 24 1e          	lea    r12,[rsi+r11*1]
 7d64ba1:	48 01 fb             	add    rbx,rdi
 7d64ba4:	4c 8d 2c 13          	lea    r13,[rbx+rdx*1]
 7d64ba8:	c5 fa 10 13          	vmovss xmm2,DWORD PTR [rbx]
 7d64bac:	c4 c1 7a 10 4c 15 00 	vmovss xmm1,DWORD PTR [r13+rdx*1+0x0]
 7d64bb3:	c4 c3 69 21 55 00 10 	vinsertps xmm2,xmm2,DWORD PTR [r13+0x0],0x10
 7d64bba:	c4 c3 71 21 4c 55 00 	vinsertps xmm1,xmm1,DWORD PTR [r13+rdx*2+0x0],0x10
 7d64bc1:	10 
 7d64bc2:	c5 e8 16 c9          	vmovlhps xmm1,xmm2,xmm1
 7d64bc6:	c4 e2 79 18 10       	vbroadcastss xmm2,DWORD PTR [rax]
 7d64bcb:	c5 f0 58 ca          	vaddps xmm1,xmm1,xmm2
 7d64bcf:	c5 f8 5f c1          	vmaxps xmm0,xmm0,xmm1
 7d64bd3:	c5 e0 5d c0          	vminps xmm0,xmm3,xmm0
 7d64bd7:	c5 f8 5e c3          	vdivps xmm0,xmm0,xmm3
 7d64bdb:	c4 a1 7a 11 04 1e    	vmovss DWORD PTR [rsi+r11*1],xmm0
 7d64be1:	4d 8d 1c 4c          	lea    r11,[r12+rcx*2]
 7d64be5:	c4 c3 79 17 04 0c 01 	vextractps DWORD PTR [r12+rcx*1],xmm0,0x1
 7d64bec:	c4 c3 79 17 04 4c 02 	vextractps DWORD PTR [r12+rcx*2],xmm0,0x2
 7d64bf3:	c4 c3 79 17 04 0b 03 	vextractps DWORD PTR [r11+rcx*1],xmm0,0x3
 7d64bfa:	41 f6 c2 03          	test   r10b,0x3
 7d64bfe:	0f 84 a9 00 00 00    	je     0x7d64cad
 7d64c04:	48 8b 5c 24 40       	mov    rbx,QWORD PTR [rsp+0x40]
 7d64c09:	49 83 e2 fc          	and    r10,0xfffffffffffffffc
 7d64c0d:	49 01 da             	add    r10,rbx
 7d64c10:	48 89 d3             	mov    rbx,rdx
 7d64c13:	c4 c1 7a 10 01       	vmovss xmm0,DWORD PTR [r9]
 7d64c18:	49 89 cb             	mov    r11,rcx
 7d64c1b:	4d 8d 62 01          	lea    r12,[r10+0x1]
 7d64c1f:	49 0f af da          	imul   rbx,r10
 7d64c23:	4d 0f af da          	imul   r11,r10
 7d64c27:	c5 fa 10 0c 1f       	vmovss xmm1,DWORD PTR [rdi+rbx*1]
 7d64c2c:	c5 f2 58 08          	vaddss xmm1,xmm1,DWORD PTR [rax]
 7d64c30:	c5 fa 5f c1          	vmaxss xmm0,xmm0,xmm1
 7d64c34:	c4 c1 7a 10 08       	vmovss xmm1,DWORD PTR [r8]
 7d64c39:	c5 f2 5d c0          	vminss xmm0,xmm1,xmm0
 7d64c3d:	c5 fa 5e c1          	vdivss xmm0,xmm0,xmm1
 7d64c41:	c4 a1 7a 11 04 1e    	vmovss DWORD PTR [rsi+r11*1],xmm0
 7d64c47:	4d 39 e6             	cmp    r14,r12
 7d64c4a:	7e 61                	jle    0x7d64cad
 7d64c4c:	48 01 d3             	add    rbx,rdx
 7d64c4f:	c4 c1 7a 10 01       	vmovss xmm0,DWORD PTR [r9]
 7d64c54:	49 01 cb             	add    r11,rcx
 7d64c57:	49 83 c2 02          	add    r10,0x2
 7d64c5b:	c5 fa 10 0c 1f       	vmovss xmm1,DWORD PTR [rdi+rbx*1]
 7d64c60:	c5 f2 58 08          	vaddss xmm1,xmm1,DWORD PTR [rax]
 7d64c64:	c5 fa 5f c1          	vmaxss xmm0,xmm0,xmm1
 7d64c68:	c4 c1 7a 10 08       	vmovss xmm1,DWORD PTR [r8]
 7d64c6d:	c5 f2 5d c0          	vminss xmm0,xmm1,xmm0
 7d64c71:	c5 fa 5e c1          	vdivss xmm0,xmm0,xmm1
 7d64c75:	c4 a1 7a 11 04 1e    	vmovss DWORD PTR [rsi+r11*1],xmm0
 7d64c7b:	4d 39 d6             	cmp    r14,r10
 7d64c7e:	7e 2d                	jle    0x7d64cad
 7d64c80:	4c 8d 14 17          	lea    r10,[rdi+rdx*1]
 7d64c84:	c4 c1 7a 10 01       	vmovss xmm0,DWORD PTR [r9]
 7d64c89:	49 01 cb             	add    r11,rcx
 7d64c8c:	c4 c1 7a 10 0c 1a    	vmovss xmm1,DWORD PTR [r10+rbx*1]
 7d64c92:	c5 f2 58 08          	vaddss xmm1,xmm1,DWORD PTR [rax]
 7d64c96:	c5 fa 5f c1          	vmaxss xmm0,xmm0,xmm1
 7d64c9a:	c4 c1 7a 10 08       	vmovss xmm1,DWORD PTR [r8]
 7d64c9f:	c5 f2 5d c0          	vminss xmm0,xmm1,xmm0
 7d64ca3:	c5 fa 5e c1          	vdivss xmm0,xmm0,xmm1
 7d64ca7:	c4 a1 7a 11 04 1e    	vmovss DWORD PTR [rsi+r11*1],xmm0
 7d64cad:	4c 8b 54 24 30       	mov    r10,QWORD PTR [rsp+0x30]
 7d64cb2:	48 83 44 24 50 01    	add    QWORD PTR [rsp+0x50],0x1
 7d64cb8:	48 8b 5c 24 50       	mov    rbx,QWORD PTR [rsp+0x50]
 7d64cbd:	4c 01 d7             	add    rdi,r10
 7d64cc0:	4c 8b 54 24 38       	mov    r10,QWORD PTR [rsp+0x38]
 7d64cc5:	4c 01 d6             	add    rsi,r10
 7d64cc8:	4c 8b 54 24 60       	mov    r10,QWORD PTR [rsp+0x60]
 7d64ccd:	4c 39 d3             	cmp    rbx,r10
 7d64cd0:	0f 85 e9 fc ff ff    	jne    0x7d649bf
 7d64cd6:	c5 f8 77             	vzeroupper
 7d64cd9:	48 8d 65 d8          	lea    rsp,[rbp-0x28]
 7d64cdd:	5b                   	pop    rbx
 7d64cde:	41 5c                	pop    r12
 7d64ce0:	41 5d                	pop    r13
 7d64ce2:	41 5e                	pop    r14
 7d64ce4:	41 5f                	pop    r15
 7d64ce6:	5d                   	pop    rbp
 7d64ce7:	c3                   	ret
 7d64ce8:	0f 1f 84 00 00 00 00 	nop    DWORD PTR [rax+rax*1+0x0]
 7d64cef:	00 
 7d64cf0:	49 83 3c 24 04       	cmp    QWORD PTR [r12],0x4
 7d64cf5:	0f 85 9d fb ff ff    	jne    0x7d64898
 7d64cfb:	48 83 7c 24 60 00    	cmp    QWORD PTR [rsp+0x60],0x0
 7d64d01:	0f 8e 99 fb ff ff    	jle    0x7d648a0
 7d64d07:	48 8d 51 f0          	lea    rdx,[rcx-0x10]
 7d64d0b:	49 89 fb             	mov    r11,rdi
 7d64d0e:	4c 8d 69 f1          	lea    r13,[rcx-0xf]
 7d64d12:	4d 89 c7             	mov    r15,r8
 7d64d15:	48 c7 44 24 58 00 00 	mov    QWORD PTR [rsp+0x58],0x0
 7d64d1c:	00 00 
 7d64d1e:	48 83 e2 f0          	and    rdx,0xfffffffffffffff0
 7d64d22:	4c 89 e3             	mov    rbx,r12
 7d64d25:	48 8d 7a 10          	lea    rdi,[rdx+0x10]
 7d64d29:	48 89 7c 24 48       	mov    QWORD PTR [rsp+0x48],rdi
 7d64d2e:	49 83 fe 0f          	cmp    r14,0xf
 7d64d32:	0f 8e 86 04 00 00    	jle    0x7d651be
 7d64d38:	31 d2                	xor    edx,edx
 7d64d3a:	66 0f 1f 44 00 00    	nop    WORD PTR [rax+rax*1+0x0]
 7d64d40:	48 8b 48 18          	mov    rcx,QWORD PTR [rax+0x18]
 7d64d44:	c5 fc 28 01          	vmovaps ymm0,YMMWORD PTR [rcx]
 7d64d48:	48 8b 48 20          	mov    rcx,QWORD PTR [rax+0x20]
 7d64d4c:	c4 c1 7c 58 0c 93    	vaddps ymm1,ymm0,YMMWORD PTR [r11+rdx*4]
 7d64d52:	c4 c1 7c 58 44 93 20 	vaddps ymm0,ymm0,YMMWORD PTR [r11+rdx*4+0x20]
 7d64d59:	c5 fc 28 21          	vmovaps ymm4,YMMWORD PTR [rcx]
 7d64d5d:	48 8b 48 28          	mov    rcx,QWORD PTR [rax+0x28]
 7d64d61:	c5 f4 5f d4          	vmaxps ymm2,ymm1,ymm4
 7d64d65:	c5 f4 c2 cc 03       	vcmpunordps ymm1,ymm1,ymm4
 7d64d6a:	c5 ec 56 d1          	vorps  ymm2,ymm2,ymm1
 7d64d6e:	c5 fc 28 09          	vmovaps ymm1,YMMWORD PTR [rcx]
 7d64d72:	c5 ec 5d d9          	vminps ymm3,ymm2,ymm1
 7d64d76:	c5 ec c2 d1 03       	vcmpunordps ymm2,ymm2,ymm1
 7d64d7b:	c5 e4 56 da          	vorps  ymm3,ymm3,ymm2
 7d64d7f:	c5 fc 5f d4          	vmaxps ymm2,ymm0,ymm4
 7d64d83:	c5 fc c2 c4 03       	vcmpunordps ymm0,ymm0,ymm4
 7d64d88:	c5 ec 56 c0          	vorps  ymm0,ymm2,ymm0
 7d64d8c:	c5 fc 5d d1          	vminps ymm2,ymm0,ymm1
 7d64d90:	c5 fc c2 c1 03       	vcmpunordps ymm0,ymm0,ymm1
 7d64d95:	c5 ec 56 c0          	vorps  ymm0,ymm2,ymm0
 7d64d99:	c5 fc 5e c1          	vdivps ymm0,ymm0,ymm1
 7d64d9d:	c5 e4 5e d1          	vdivps ymm2,ymm3,ymm1
 7d64da1:	c4 c1 7c 11 44 97 20 	vmovups YMMWORD PTR [r15+rdx*4+0x20],ymm0
 7d64da8:	c4 c1 7c 11 14 97    	vmovups YMMWORD PTR [r15+rdx*4],ymm2
 7d64dae:	48 83 c2 10          	add    rdx,0x10
 7d64db2:	4c 39 ea             	cmp    rdx,r13
 7d64db5:	7c 89                	jl     0x7d64d40
 7d64db7:	48 8b 7c 24 48       	mov    rdi,QWORD PTR [rsp+0x48]
 7d64dbc:	48 89 fa             	mov    rdx,rdi
 7d64dbf:	49 39 fe             	cmp    r14,rdi
 7d64dc2:	0f 8e 28 02 00 00    	jle    0x7d64ff0
 7d64dc8:	4d 89 f0             	mov    r8,r14
 7d64dcb:	48 8b 48 10          	mov    rcx,QWORD PTR [rax+0x10]
 7d64dcf:	48 8b 70 08          	mov    rsi,QWORD PTR [rax+0x8]
 7d64dd3:	48 89 54 24 38       	mov    QWORD PTR [rsp+0x38],rdx
 7d64dd8:	49 29 d0             	sub    r8,rdx
 7d64ddb:	48 8b 38             	mov    rdi,QWORD PTR [rax]
 7d64dde:	4d 8d 48 ff          	lea    r9,[r8-0x1]
 7d64de2:	4c 89 4c 24 30       	mov    QWORD PTR [rsp+0x30],r9
 7d64de7:	49 83 f9 02          	cmp    r9,0x2
 7d64deb:	0f 86 6f 03 00 00    	jbe    0x7d65160
 7d64df1:	49 39 d6             	cmp    r14,rdx
 7d64df4:	0f 8e 66 03 00 00    	jle    0x7d65160
 7d64dfa:	4c 8d 0c 95 00 00 00 	lea    r9,[rdx*4+0x0]
 7d64e01:	00 
 7d64e02:	4f 8d 14 b7          	lea    r10,[r15+r14*4]
 7d64e06:	4f 8d 24 0f          	lea    r12,[r15+r9*1]
 7d64e0a:	4c 89 4c 24 40       	mov    QWORD PTR [rsp+0x40],r9
 7d64e0f:	4c 8d 4e 04          	lea    r9,[rsi+0x4]
 7d64e13:	4c 89 64 24 50       	mov    QWORD PTR [rsp+0x50],r12
 7d64e18:	4d 89 d4             	mov    r12,r10
 7d64e1b:	4c 39 4c 24 50       	cmp    QWORD PTR [rsp+0x50],r9
 7d64e20:	41 0f 93 c2          	setae  r10b
 7d64e24:	4c 39 e6             	cmp    rsi,r12
 7d64e27:	4c 89 64 24 20       	mov    QWORD PTR [rsp+0x20],r12
 7d64e2c:	41 0f 93 c1          	setae  r9b
 7d64e30:	45 09 ca             	or     r10d,r9d
 7d64e33:	4c 8d 49 04          	lea    r9,[rcx+0x4]
 7d64e37:	4c 39 4c 24 50       	cmp    QWORD PTR [rsp+0x50],r9
 7d64e3c:	41 0f 93 c1          	setae  r9b
 7d64e40:	4c 39 e1             	cmp    rcx,r12
 7d64e43:	0f 93 44 24 28       	setae  BYTE PTR [rsp+0x28]
 7d64e48:	44 0f b6 64 24 28    	movzx  r12d,BYTE PTR [rsp+0x28]
 7d64e4e:	45 09 e1             	or     r9d,r12d
 7d64e51:	4c 8b 64 24 50       	mov    r12,QWORD PTR [rsp+0x50]
 7d64e56:	45 21 d1             	and    r9d,r10d
 7d64e59:	4c 8b 54 24 40       	mov    r10,QWORD PTR [rsp+0x40]
 7d64e5e:	4f 8d 54 13 04       	lea    r10,[r11+r10*1+0x4]
 7d64e63:	4d 29 d4             	sub    r12,r10
 7d64e66:	49 83 fc 18          	cmp    r12,0x18
 7d64e6a:	41 0f 97 c2          	seta   r10b
 7d64e6e:	45 84 d1             	test   r9b,r10b
 7d64e71:	0f 84 e9 02 00 00    	je     0x7d65160
 7d64e77:	4c 8b 64 24 20       	mov    r12,QWORD PTR [rsp+0x20]
 7d64e7c:	4c 8d 4f 04          	lea    r9,[rdi+0x4]
 7d64e80:	4c 39 4c 24 50       	cmp    QWORD PTR [rsp+0x50],r9
 7d64e85:	41 0f 93 c1          	setae  r9b
 7d64e89:	4c 39 e7             	cmp    rdi,r12
 7d64e8c:	41 0f 93 c2          	setae  r10b
 7d64e90:	45 08 ca             	or     r10b,r9b
 7d64e93:	0f 84 c7 02 00 00    	je     0x7d65160
 7d64e99:	48 83 7c 24 30 06    	cmp    QWORD PTR [rsp+0x30],0x6
 7d64e9f:	0f 86 29 03 00 00    	jbe    0x7d651ce
 7d64ea5:	4c 8b 4c 24 40       	mov    r9,QWORD PTR [rsp+0x40]
 7d64eaa:	c4 e2 7d 18 1f       	vbroadcastss ymm3,DWORD PTR [rdi]
 7d64eaf:	4d 89 c2             	mov    r10,r8
 7d64eb2:	c4 e2 7d 18 0e       	vbroadcastss ymm1,DWORD PTR [rsi]
 7d64eb7:	c4 e2 7d 18 11       	vbroadcastss ymm2,DWORD PTR [rcx]
 7d64ebc:	49 c1 ea 03          	shr    r10,0x3
 7d64ec0:	4d 01 d9             	add    r9,r11
 7d64ec3:	4c 8b 64 24 50       	mov    r12,QWORD PTR [rsp+0x50]
 7d64ec8:	c4 c1 64 58 01       	vaddps ymm0,ymm3,YMMWORD PTR [r9]
 7d64ecd:	c5 f4 5f c0          	vmaxps ymm0,ymm1,ymm0
 7d64ed1:	c5 ec 5d c0          	vminps ymm0,ymm2,ymm0
 7d64ed5:	c5 fc 5e c2          	vdivps ymm0,ymm0,ymm2
 7d64ed9:	c4 c1 7c 11 04 24    	vmovups YMMWORD PTR [r12],ymm0
 7d64edf:	49 83 fa 01          	cmp    r10,0x1
 7d64ee3:	74 19                	je     0x7d64efe
 7d64ee5:	c4 c1 64 58 59 20    	vaddps ymm3,ymm3,YMMWORD PTR [r9+0x20]
 7d64eeb:	c5 f4 5f c3          	vmaxps ymm0,ymm1,ymm3
 7d64eef:	c5 ec 5d c0          	vminps ymm0,ymm2,ymm0
 7d64ef3:	c5 fc 5e c2          	vdivps ymm0,ymm0,ymm2
 7d64ef7:	c4 c1 7c 11 44 24 20 	vmovups YMMWORD PTR [r12+0x20],ymm0
 7d64efe:	4d 89 c1             	mov    r9,r8
 7d64f01:	49 83 e1 f8          	and    r9,0xfffffffffffffff8
 7d64f05:	4c 01 ca             	add    rdx,r9
 7d64f08:	41 f6 c0 07          	test   r8b,0x7
 7d64f0c:	0f 84 de 00 00 00    	je     0x7d64ff0
 7d64f12:	4d 29 c8             	sub    r8,r9
 7d64f15:	4d 8d 50 ff          	lea    r10,[r8-0x1]
 7d64f19:	49 83 fa 02          	cmp    r10,0x2
 7d64f1d:	76 43                	jbe    0x7d64f62
 7d64f1f:	4c 8b 54 24 38       	mov    r10,QWORD PTR [rsp+0x38]
 7d64f24:	c4 e2 79 18 0f       	vbroadcastss xmm1,DWORD PTR [rdi]
 7d64f29:	c4 e2 79 18 06       	vbroadcastss xmm0,DWORD PTR [rsi]
 7d64f2e:	c4 e2 79 18 11       	vbroadcastss xmm2,DWORD PTR [rcx]
 7d64f33:	4d 01 ca             	add    r10,r9
 7d64f36:	4d 89 c1             	mov    r9,r8
 7d64f39:	c4 81 70 58 0c 93    	vaddps xmm1,xmm1,XMMWORD PTR [r11+r10*4]
 7d64f3f:	49 83 e1 fc          	and    r9,0xfffffffffffffffc
 7d64f43:	4c 01 ca             	add    rdx,r9
 7d64f46:	41 83 e0 03          	and    r8d,0x3
 7d64f4a:	c5 f8 5f c1          	vmaxps xmm0,xmm0,xmm1
 7d64f4e:	c5 e8 5d c0          	vminps xmm0,xmm2,xmm0
 7d64f52:	c5 f8 5e c2          	vdivps xmm0,xmm0,xmm2
 7d64f56:	c4 81 78 11 04 97    	vmovups XMMWORD PTR [r15+r10*4],xmm0
 7d64f5c:	0f 84 8e 00 00 00    	je     0x7d64ff0
 7d64f62:	c4 c1 7a 10 0c 93    	vmovss xmm1,DWORD PTR [r11+rdx*4]
 7d64f68:	c5 f2 58 0f          	vaddss xmm1,xmm1,DWORD PTR [rdi]
 7d64f6c:	4c 8d 04 95 00 00 00 	lea    r8,[rdx*4+0x0]
 7d64f73:	00 
 7d64f74:	c5 fa 10 06          	vmovss xmm0,DWORD PTR [rsi]
 7d64f78:	4c 8d 4a 01          	lea    r9,[rdx+0x1]
 7d64f7c:	c5 fa 5f c1          	vmaxss xmm0,xmm0,xmm1
 7d64f80:	c5 fa 10 09          	vmovss xmm1,DWORD PTR [rcx]
 7d64f84:	c5 f2 5d c0          	vminss xmm0,xmm1,xmm0
 7d64f88:	c5 fa 5e c1          	vdivss xmm0,xmm0,xmm1
 7d64f8c:	c4 81 7a 11 04 07    	vmovss DWORD PTR [r15+r8*1],xmm0
 7d64f92:	4d 39 ce             	cmp    r14,r9
 7d64f95:	7e 59                	jle    0x7d64ff0
 7d64f97:	c4 81 7a 10 4c 03 04 	vmovss xmm1,DWORD PTR [r11+r8*1+0x4]
 7d64f9e:	c5 f2 58 0f          	vaddss xmm1,xmm1,DWORD PTR [rdi]
 7d64fa2:	48 83 c2 02          	add    rdx,0x2
 7d64fa6:	c5 fa 10 06          	vmovss xmm0,DWORD PTR [rsi]
 7d64faa:	c5 fa 5f c1          	vmaxss xmm0,xmm0,xmm1
 7d64fae:	c5 fa 10 09          	vmovss xmm1,DWORD PTR [rcx]
 7d64fb2:	c5 f2 5d c0          	vminss xmm0,xmm1,xmm0
 7d64fb6:	c5 fa 5e c1          	vdivss xmm0,xmm0,xmm1
 7d64fba:	c4 81 7a 11 44 07 04 	vmovss DWORD PTR [r15+r8*1+0x4],xmm0
 7d64fc1:	49 39 d6             	cmp    r14,rdx
 7d64fc4:	7e 2a                	jle    0x7d64ff0
 7d64fc6:	c4 81 7a 10 4c 03 08 	vmovss xmm1,DWORD PTR [r11+r8*1+0x8]
 7d64fcd:	c5 f2 58 0f          	vaddss xmm1,xmm1,DWORD PTR [rdi]
 7d64fd1:	c5 fa 10 06          	vmovss xmm0,DWORD PTR [rsi]
 7d64fd5:	c5 fa 5f c1          	vmaxss xmm0,xmm0,xmm1
 7d64fd9:	c5 fa 10 09          	vmovss xmm1,DWORD PTR [rcx]
 7d64fdd:	c5 f2 5d c0          	vminss xmm0,xmm1,xmm0
 7d64fe1:	c5 fa 5e c1          	vdivss xmm0,xmm0,xmm1
 7d64fe5:	c4 81 7a 11 44 07 08 	vmovss DWORD PTR [r15+r8*1+0x8],xmm0
 7d64fec:	0f 1f 40 00          	nop    DWORD PTR [rax+0x0]
 7d64ff0:	48 83 44 24 58 01    	add    QWORD PTR [rsp+0x58],0x1
 7d64ff6:	4c 03 7b 10          	add    r15,QWORD PTR [rbx+0x10]
 7d64ffa:	48 8b 7c 24 58       	mov    rdi,QWORD PTR [rsp+0x58]
 7d64fff:	4c 03 5b 18          	add    r11,QWORD PTR [rbx+0x18]
 7d65003:	48 39 7c 24 60       	cmp    QWORD PTR [rsp+0x60],rdi
 7d65008:	0f 84 c8 fc ff ff    	je     0x7d64cd6
 7d6500e:	e9 1b fd ff ff       	jmp    0x7d64d2e
 7d65013:	0f 1f 44 00 00       	nop    DWORD PTR [rax+rax*1+0x0]
 7d65018:	48 83 7c 24 60 00    	cmp    QWORD PTR [rsp+0x60],0x0
 7d6501e:	0f 8e 7c f8 ff ff    	jle    0x7d648a0
 7d65024:	49 8d 56 f0          	lea    rdx,[r14-0x10]
 7d65028:	48 8b 5c 24 60       	mov    rbx,QWORD PTR [rsp+0x60]
 7d6502d:	48 8d 49 f1          	lea    rcx,[rcx-0xf]
 7d65031:	4c 89 c6             	mov    rsi,r8
 7d65034:	48 83 e2 f0          	and    rdx,0xfffffffffffffff0
 7d65038:	45 31 db             	xor    r11d,r11d
 7d6503b:	4c 8d 52 10          	lea    r10,[rdx+0x10]
 7d6503f:	c5 fa 10 0f          	vmovss xmm1,DWORD PTR [rdi]
 7d65043:	c4 e2 7d 18 d9       	vbroadcastss ymm3,xmm1
 7d65048:	49 83 fe 0f          	cmp    r14,0xf
 7d6504c:	0f 8e 5c 01 00 00    	jle    0x7d651ae
 7d65052:	31 d2                	xor    edx,edx
 7d65054:	0f 1f 40 00          	nop    DWORD PTR [rax+0x0]
 7d65058:	4c 8b 40 18          	mov    r8,QWORD PTR [rax+0x18]
 7d6505c:	c4 c1 64 58 00       	vaddps ymm0,ymm3,YMMWORD PTR [r8]
 7d65061:	4c 8b 40 20          	mov    r8,QWORD PTR [rax+0x20]
 7d65065:	c4 c1 7c 28 10       	vmovaps ymm2,YMMWORD PTR [r8]
 7d6506a:	4c 8b 40 28          	mov    r8,QWORD PTR [rax+0x28]
 7d6506e:	c5 fc 5f ca          	vmaxps ymm1,ymm0,ymm2
 7d65072:	c5 fc c2 c2 03       	vcmpunordps ymm0,ymm0,ymm2
 7d65077:	c4 c1 7c 28 10       	vmovaps ymm2,YMMWORD PTR [r8]
 7d6507c:	c5 f4 56 c8          	vorps  ymm1,ymm1,ymm0
 7d65080:	c5 f4 5d c2          	vminps ymm0,ymm1,ymm2
 7d65084:	c5 f4 c2 ca 03       	vcmpunordps ymm1,ymm1,ymm2
 7d65089:	c5 fc 56 c1          	vorps  ymm0,ymm0,ymm1
 7d6508d:	c5 fc 5e c2          	vdivps ymm0,ymm0,ymm2
 7d65091:	c5 fc 11 04 96       	vmovups YMMWORD PTR [rsi+rdx*4],ymm0
 7d65096:	c5 fc 11 44 96 20    	vmovups YMMWORD PTR [rsi+rdx*4+0x20],ymm0
 7d6509c:	48 83 c2 10          	add    rdx,0x10
 7d650a0:	48 39 ca             	cmp    rdx,rcx
 7d650a3:	7c b3                	jl     0x7d65058
 7d650a5:	4d 39 d6             	cmp    r14,r10
 7d650a8:	7e 44                	jle    0x7d650ee
 7d650aa:	c5 fa 10 0f          	vmovss xmm1,DWORD PTR [rdi]
 7d650ae:	4c 89 d2             	mov    rdx,r10
 7d650b1:	4c 8b 68 10          	mov    r13,QWORD PTR [rax+0x10]
 7d650b5:	4c 8b 48 08          	mov    r9,QWORD PTR [rax+0x8]
 7d650b9:	4c 8b 00             	mov    r8,QWORD PTR [rax]
 7d650bc:	eb 06                	jmp    0x7d650c4
 7d650be:	66 90                	xchg   ax,ax
 7d650c0:	c5 fa 10 0f          	vmovss xmm1,DWORD PTR [rdi]
 7d650c4:	c4 c1 72 58 08       	vaddss xmm1,xmm1,DWORD PTR [r8]
 7d650c9:	c4 c1 7a 10 01       	vmovss xmm0,DWORD PTR [r9]
 7d650ce:	c5 fa 5f c1          	vmaxss xmm0,xmm0,xmm1
 7d650d2:	c4 c1 7a 10 4d 00    	vmovss xmm1,DWORD PTR [r13+0x0]
 7d650d8:	c5 f2 5d c0          	vminss xmm0,xmm1,xmm0
 7d650dc:	c5 fa 5e c1          	vdivss xmm0,xmm0,xmm1
 7d650e0:	c5 fa 11 04 96       	vmovss DWORD PTR [rsi+rdx*4],xmm0
 7d650e5:	48 83 c2 01          	add    rdx,0x1
 7d650e9:	49 39 d6             	cmp    r14,rdx
 7d650ec:	7f d2                	jg     0x7d650c0
 7d650ee:	49 83 c3 01          	add    r11,0x1
 7d650f2:	49 03 74 24 10       	add    rsi,QWORD PTR [r12+0x10]
 7d650f7:	49 03 7c 24 18       	add    rdi,QWORD PTR [r12+0x18]
 7d650fc:	4c 39 db             	cmp    rbx,r11
 7d650ff:	0f 84 d1 fb ff ff    	je     0x7d64cd6
 7d65105:	e9 35 ff ff ff       	jmp    0x7d6503f
 7d6510a:	66 0f 1f 44 00 00    	nop    WORD PTR [rax+rax*1+0x0]
 7d65110:	48 89 f3             	mov    rbx,rsi
 7d65113:	49 89 fb             	mov    r11,rdi
 7d65116:	45 31 d2             	xor    r10d,r10d
 7d65119:	0f 1f 80 00 00 00 00 	nop    DWORD PTR [rax+0x0]
 7d65120:	c5 fa 10 08          	vmovss xmm1,DWORD PTR [rax]
 7d65124:	c4 c1 72 58 0b       	vaddss xmm1,xmm1,DWORD PTR [r11]
 7d65129:	49 83 c2 01          	add    r10,0x1
 7d6512d:	49 01 d3             	add    r11,rdx
 7d65130:	c4 c1 7a 10 01       	vmovss xmm0,DWORD PTR [r9]
 7d65135:	c5 fa 5f c1          	vmaxss xmm0,xmm0,xmm1
 7d65139:	c4 c1 7a 10 08       	vmovss xmm1,DWORD PTR [r8]
 7d6513e:	c5 f2 5d c0          	vminss xmm0,xmm1,xmm0
 7d65142:	c5 fa 5e c1          	vdivss xmm0,xmm0,xmm1
 7d65146:	c5 fa 11 03          	vmovss DWORD PTR [rbx],xmm0
 7d6514a:	48 01 cb             	add    rbx,rcx
 7d6514d:	4d 39 d6             	cmp    r14,r10
 7d65150:	75 ce                	jne    0x7d65120
 7d65152:	e9 56 fb ff ff       	jmp    0x7d64cad
 7d65157:	66 0f 1f 84 00 00 00 	nop    WORD PTR [rax+rax*1+0x0]
 7d6515e:	00 00 
 7d65160:	c5 fa 10 0f          	vmovss xmm1,DWORD PTR [rdi]
 7d65164:	c4 c1 72 58 0c 93    	vaddss xmm1,xmm1,DWORD PTR [r11+rdx*4]
 7d6516a:	c5 fa 10 06          	vmovss xmm0,DWORD PTR [rsi]
 7d6516e:	c5 fa 5f c1          	vmaxss xmm0,xmm0,xmm1
 7d65172:	c5 fa 10 09          	vmovss xmm1,DWORD PTR [rcx]
 7d65176:	c5 f2 5d c0          	vminss xmm0,xmm1,xmm0
 7d6517a:	c5 fa 5e c1          	vdivss xmm0,xmm0,xmm1
 7d6517e:	c4 c1 7a 11 04 97    	vmovss DWORD PTR [r15+rdx*4],xmm0
 7d65184:	48 83 c2 01          	add    rdx,0x1
 7d65188:	49 39 d6             	cmp    r14,rdx
 7d6518b:	7f d3                	jg     0x7d65160
 7d6518d:	e9 5e fe ff ff       	jmp    0x7d64ff0
 7d65192:	48 c7 44 24 40 00 00 	mov    QWORD PTR [rsp+0x40],0x0
 7d65199:	00 00 
 7d6519b:	4d 89 f2             	mov    r10,r14
 7d6519e:	45 31 db             	xor    r11d,r11d
 7d651a1:	e9 e2 f9 ff ff       	jmp    0x7d64b88
 7d651a6:	49 89 da             	mov    r10,rbx
 7d651a9:	e9 62 fa ff ff       	jmp    0x7d64c10
 7d651ae:	4d 85 f6             	test   r14,r14
 7d651b1:	0f 8e 37 ff ff ff    	jle    0x7d650ee
 7d651b7:	31 d2                	xor    edx,edx
 7d651b9:	e9 f3 fe ff ff       	jmp    0x7d650b1
 7d651be:	4d 85 f6             	test   r14,r14
 7d651c1:	0f 8e 29 fe ff ff    	jle    0x7d64ff0
 7d651c7:	31 d2                	xor    edx,edx
 7d651c9:	e9 fa fb ff ff       	jmp    0x7d64dc8
 7d651ce:	45 31 c9             	xor    r9d,r9d
 7d651d1:	e9 49 fd ff ff       	jmp    0x7d64f1f
