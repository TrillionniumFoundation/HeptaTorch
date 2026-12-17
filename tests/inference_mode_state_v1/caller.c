#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <dlfcn.h>
#include <inttypes.h>
#include <limits.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include "heptatorch_inference_mode_state.h"

typedef uint64_t (*F0)(void);
typedef uint64_t (*F1)(uint64_t);
typedef uint64_t (*F2)(uint64_t,uint64_t);
typedef uint64_t (*F3)(uint64_t,uint64_t,uint64_t);
struct Library {void* handle;F0 initial;F2 get;F3 set;F3 enter;F2 leave;F3 validate;F3 word;F2 restore;F1 constant;};
static const char* symbols[9]={"heptatorch_autograd_state_default","heptatorch_autograd_state_get",
 "heptatorch_autograd_state_set","heptatorch_autograd_guard_open","heptatorch_autograd_guard_close",
 "heptatorch_inference_mode_validate","heptatorch_inference_mode_word",
 "heptatorch_inference_mode_restore","heptatorch_inference_mode_constant"};
#ifdef __cplusplus
#include <type_traits>
static_assert(std::is_same<decltype(&heptatorch_autograd_state_default),F0>::value,"whole C++17 declaration heptatorch_autograd_state_default");
static_assert(std::is_same<decltype(&heptatorch_autograd_state_get),F2>::value,"whole C++17 declaration heptatorch_autograd_state_get");
static_assert(std::is_same<decltype(&heptatorch_autograd_state_set),F3>::value,"whole C++17 declaration heptatorch_autograd_state_set");
static_assert(std::is_same<decltype(&heptatorch_autograd_guard_open),F3>::value,"whole C++17 declaration heptatorch_autograd_guard_open");
static_assert(std::is_same<decltype(&heptatorch_autograd_guard_close),F2>::value,"whole C++17 declaration heptatorch_autograd_guard_close");
static_assert(std::is_same<decltype(&heptatorch_inference_mode_validate),F3>::value,"whole C++17 declaration heptatorch_inference_mode_validate");
static_assert(std::is_same<decltype(&heptatorch_inference_mode_word),F3>::value,"whole C++17 declaration heptatorch_inference_mode_word");
static_assert(std::is_same<decltype(&heptatorch_inference_mode_restore),F2>::value,"whole C++17 declaration heptatorch_inference_mode_restore");
static_assert(std::is_same<decltype(&heptatorch_inference_mode_constant),F1>::value,"whole C++17 declaration heptatorch_inference_mode_constant");
#else
_Static_assert(_Generic(&heptatorch_autograd_state_default,F0:1,default:0),"whole C11 declaration heptatorch_autograd_state_default");
_Static_assert(_Generic(&heptatorch_autograd_state_get,F2:1,default:0),"whole C11 declaration heptatorch_autograd_state_get");
_Static_assert(_Generic(&heptatorch_autograd_state_set,F3:1,default:0),"whole C11 declaration heptatorch_autograd_state_set");
_Static_assert(_Generic(&heptatorch_autograd_guard_open,F3:1,default:0),"whole C11 declaration heptatorch_autograd_guard_open");
_Static_assert(_Generic(&heptatorch_autograd_guard_close,F2:1,default:0),"whole C11 declaration heptatorch_autograd_guard_close");
_Static_assert(_Generic(&heptatorch_inference_mode_validate,F3:1,default:0),"whole C11 declaration heptatorch_inference_mode_validate");
_Static_assert(_Generic(&heptatorch_inference_mode_word,F3:1,default:0),"whole C11 declaration heptatorch_inference_mode_word");
_Static_assert(_Generic(&heptatorch_inference_mode_restore,F2:1,default:0),"whole C11 declaration heptatorch_inference_mode_restore");
_Static_assert(_Generic(&heptatorch_inference_mode_constant,F1:1,default:0),"whole C11 declaration heptatorch_inference_mode_constant");
#endif
static void fail(const char* message){fprintf(stderr,"%s\n",message);exit(1);}
static void joined_path(char* path,size_t capacity,const char* directory,const char* name) {
    size_t directory_length=strlen(directory),name_length=strlen(name);
    if(capacity<2||directory_length>=capacity-1||name_length>capacity-directory_length-2)
        fail("output path");
    memcpy(path,directory,directory_length);path[directory_length]='/';
    memcpy(path+directory_length+1,name,name_length+1);
}
static FILE* fresh(const char* directory,const char* name) {
    char path[PATH_MAX];joined_path(path,sizeof path,directory,name);
    FILE* file=fopen(path,"wbx");if(!file)fail("fresh output file");return file;
}
static void copy_maps(const char* directory,const char* name) {
    FILE* in=fopen("/proc/self/maps","rb");if(!in)fail("actual maps open");
    FILE* out=fresh(directory,name);unsigned char block[16384];size_t n;
    while((n=fread(block,1,sizeof block,in))!=0)if(fwrite(block,1,n,out)!=n)fail("complete maps write");
    if(ferror(in)||fclose(in)!=0||fclose(out)!=0)fail("complete maps close");
}
static uint64_t read_word(const unsigned char* raw) {
    uint64_t value=0;unsigned k;
    for(k=0;k<8;k++)value|=((uint64_t)raw[k])<<(8*k);return value;
}
static void write_word(FILE* out,uint64_t value) {
    unsigned char bytes[8];unsigned k;
    for(k=0;k<8;k++)bytes[k]=(unsigned char)(value>>(8*k));
    if(fwrite(bytes,1,8,out)!=8)fail("complete native response write");
}
static void load_library(struct Library* api,const char* library,FILE* report) {
    void* values[9];unsigned i;
    api->handle=dlopen(library,RTLD_NOW|RTLD_LOCAL);if(!api->handle)fail(dlerror());
    fprintf(report,"{\"symbols\":[");
    for(i=0;i<9;i++) {
        Dl_info info;char resolved[PATH_MAX];const char* error;
        dlerror();values[i]=dlsym(api->handle,symbols[i]);error=dlerror();
        if(error||!values[i])fail("whole native symbol lookup");
        if(!dladdr(values[i],&info)||!info.dli_fname||!info.dli_fbase||!realpath(info.dli_fname,resolved)
           ||strcmp(resolved,library)!=0)fail("actual symbol resolves to exact HIA library");
        if(i)fputc(',',report);
        fprintf(report,"{\"name\":\"%s\",\"relative_address\":%" PRIu64 "}",symbols[i],
                (uint64_t)((uintptr_t)values[i]-(uintptr_t)info.dli_fbase));
    }
    if(sizeof api->initial!=sizeof values[0]||sizeof api->get!=sizeof values[1]
       ||sizeof api->set!=sizeof values[2]||sizeof api->enter!=sizeof values[3]
       ||sizeof api->leave!=sizeof values[4])fail("POSIX function-pointer representation");
    memcpy(&api->initial,&values[0],sizeof api->initial);
    memcpy(&api->get,&values[1],sizeof api->get);
    memcpy(&api->set,&values[2],sizeof api->set);
    memcpy(&api->enter,&values[3],sizeof api->enter);
    memcpy(&api->leave,&values[4],sizeof api->leave);
    if(sizeof api->validate!=sizeof values[5]||sizeof api->word!=sizeof values[6]
       ||sizeof api->restore!=sizeof values[7]||sizeof api->constant!=sizeof values[8])
        fail("POSIX inference function-pointer representation");
    memcpy(&api->validate,&values[5],sizeof api->validate);
    memcpy(&api->word,&values[6],sizeof api->word);
    memcpy(&api->restore,&values[7],sizeof api->restore);
    memcpy(&api->constant,&values[8],sizeof api->constant);
    fprintf(report,"]");
}
static unsigned evaluate(struct Library* api,const uint64_t row[4],uint64_t result[6],uint64_t* calls) {
    const uint64_t op=row[0],a=row[1],b=row[2],c=row[3];
    if(op<5) {
        ++*calls;
        if(op==0)result[0]=api->initial();
        else if(op==1)result[0]=api->get(a,b);
        else if(op==2)result[0]=api->set(a,b,c);
        else if(op==3)result[0]=api->enter(a,b,c);
        else result[0]=api->leave(a,b);
        return 1;
    }
    if((op==5||op==6)&&a<64&&b<6&&c<24) {
        const uint64_t inner=c/4,outer_enabled=c%2,inner_enabled=(c/2)%2;
        uint64_t changed=0,outer,inside,state=a;
        while(changed==b||changed==inner)++changed;
        result[0]=state;
        outer=api->enter(state,b,outer_enabled);state=outer&63;result[1]=state;
        inside=api->enter(state,inner,inner_enabled);state=inside&63;result[2]=state;
        state=api->set(state,changed,1);result[3]=state;
        state=api->leave(state,inside);result[4]=state;
        state=api->leave(state,outer);result[5]=state;
        *calls+=5;return 6;
    }
    fail("complete native input operation");return 0;
}
static void inference_enter(struct Library* api,uint64_t state[3],uint64_t enabled,uint64_t* calls) {
    uint64_t next[3];unsigned j;
    if(api->validate(state[0],enabled,0)!=0)fail("complete nested input admitted before native commit");
    ++*calls;
    for(j=0;j<3;j++){next[j]=api->word(state[j],enabled,j);++*calls;}
    memcpy(state,next,sizeof next);
}
static void inference_leave(struct Library* api,uint64_t state[3],const uint64_t saved[3],uint64_t* calls) {
    unsigned j;for(j=0;j<3;j++){state[j]=api->restore(saved[j],j);++*calls;}
}
static unsigned evaluate_inference(struct Library* api,const uint64_t row[8],uint64_t result[18],uint64_t* calls) {
    const uint64_t op=row[0],a=row[1],b=row[2],c=row[3],d=row[4],e=row[5],f=row[6],g=row[7];
    if(op>=7&&op<=10) {
        ++*calls;
        if(op==7)result[0]=api->constant(a);
        else if(op==8)result[0]=api->word(a,b,c);
        else if(op==9)result[0]=api->restore(a,b);
        else result[0]=api->validate(a,b,c);
        return 1;
    }
    if(op==11) {
        uint64_t state[3]={a,b,c},saved[3]={a,b,c},next[3];unsigned j;
        result[0]=api->validate(a,d,e);++*calls;
        if(result[0]==0) {
            for(j=0;j<3;j++){next[j]=api->word(state[j],d,j);++*calls;}
            memcpy(state,next,sizeof state);
        }
        else if(result[0]!=UINT64_MAX)fail("exact native status domain");
        memcpy(result+1,state,sizeof state);
        if(result[0]==0)inference_leave(api,state,saved,calls);
        memcpy(result+4,state,sizeof state);
        if(result[0]!=0&&memcmp(state,saved,sizeof state)!=0)fail("full invalid transaction remains unchanged");
        return 7;
    }
    if((op==12||op==13)&&a<64&&d<2&&e<2&&f<64) {
        uint64_t state[3]={a,b,c},outer[3],inner[3];
        memcpy(outer,state,sizeof state);memcpy(result,state,sizeof state);
        inference_enter(api,state,d,calls);memcpy(result+3,state,sizeof state);
        memcpy(inner,state,sizeof state);
        inference_enter(api,state,e,calls);memcpy(result+6,state,sizeof state);
        state[0]=f;state[1]=b^g;state[2]=c^~g;memcpy(result+9,state,sizeof state);
        inference_leave(api,state,inner,calls);memcpy(result+12,state,sizeof state);
        inference_leave(api,state,outer,calls);memcpy(result+15,state,sizeof state);
        return 18;
    }
    fail("complete native inference input operation");return 0;
}

int main(int argc,char** argv) {
    char library[PATH_MAX],requested[PATH_MAX],output[PATH_MAX],name[128],report_path[PATH_MAX];
    size_t size=477339ULL*64,at;unsigned phase,k;unsigned char* raw;FILE* input;FILE* report;
    if(argc!=4||!realpath(argv[1],library)||!realpath(argv[2],requested)||!realpath(argv[3],output))
        fail("exact canonical library requests and output directory");
    input=fopen(requested,"rb");if(!input)fail("complete request open");
    raw=(unsigned char*)malloc(size);if(!raw)fail("request storage");
    if(fread(raw,1,size,input)!=size||fgetc(input)!=EOF||ferror(input)||fclose(input)!=0)
        fail("complete original request population");
    report=fresh(output,"report.json");
    fprintf(report,"{\"schema\":\"heptatorch.inference-mode-state.actual-native-caller.v1\","
                   "\"pid\":%ld,\"ppid\":%ld,\"loads\":[",(long)getpid(),(long)getppid());
    for(phase=0;phase<2;phase++) {
        struct Library api;uint64_t calls=0,words=0,requests=0;FILE* answers;
        memset(&api,0,sizeof api);if(phase)fputc(',',report);
        load_library(&api,library,report);
        snprintf(name,sizeof name,"maps-%u-before.txt",phase);copy_maps(output,name);
        snprintf(name,sizeof name,"answers-%u.bin",phase);answers=fresh(output,name);
        for(at=0;at<size;at+=64) {
            uint64_t row[8],result[18];unsigned count;const int original=at<272389ULL*64;
            for(k=0;k<8;k++)row[k]=read_word(raw+at+8*k);
            if(row[0]>13||(original?row[0]>6:row[0]<7)||(row[0]==0&&at!=0)||(at==0&&row[0]!=0))
                fail("complete native operation order");
            if(original&&(row[4]||row[5]||row[6]||row[7]))fail("complete old four-u64 request prefix");
            count=original?evaluate(&api,row,result,&calls):evaluate_inference(&api,row,result,&calls);
            for(k=0;k<count;k++)write_word(answers,result[k]);
            words+=count;++requests;
            if(at+64==272389ULL*64&&(requests!=272389||words!=364549||calls!=346117))
                fail("all original Boolean native requests, response words and five-export calls remain complete");
        }
        if(fclose(answers)!=0||requests!=477339||words!=2055627||calls!=1531359)
            fail("complete actual native response and call population");
        snprintf(name,sizeof name,"maps-%u-after.txt",phase);copy_maps(output,name);
        fprintf(report,",\"phase\":%u,\"requests\":%" PRIu64 ",\"response_words\":%" PRIu64
                       ",\"native_export_calls\":%" PRIu64
                       ",\"complete_original_boolean\":{\"requests\":272389,\"response_words\":364549,\"native_export_calls\":346117}}",phase,requests,words,calls);
        if(dlclose(api.handle)!=0)fail("actual native library unload");
        snprintf(name,sizeof name,"maps-%u-unloaded.txt",phase);copy_maps(output,name);
    }
    fprintf(report,"],\"actual_HIA_exports_executed\":true,\"Torch_linked\":false,"
                   "\"host_scope_unwind_is_explicit\":true,\"production_thread_storage_qualified\":false}\n");
    if(fclose(report)!=0)fail("complete native caller report close");
    joined_path(report_path,sizeof report_path,output,"report.json");
    input=fopen(report_path,"rb");if(!input)fail("native report reopen");
    while((k=(unsigned)fread(raw,1,size,input))!=0)if(fwrite(raw,1,k,stdout)!=k)fail("native report stdout");
    if(ferror(input)||fclose(input)!=0||fflush(stdout)!=0)fail("native report whole stdout close");
    free(raw);return 0;
}
