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
#include "heptatorch_autograd_boolean_state.h"

typedef uint64_t (*F0)(void);
typedef uint64_t (*F2)(uint64_t,uint64_t);
typedef uint64_t (*F3)(uint64_t,uint64_t,uint64_t);
struct Library {void* handle;F0 initial;F2 get;F3 set;F3 enter;F2 leave;};
static const char* symbols[5]={"heptatorch_autograd_state_default","heptatorch_autograd_state_get",
 "heptatorch_autograd_state_set","heptatorch_autograd_guard_open","heptatorch_autograd_guard_close"};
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
    void* values[5];unsigned i;
    api->handle=dlopen(library,RTLD_NOW|RTLD_LOCAL);if(!api->handle)fail(dlerror());
    fprintf(report,"{\"symbols\":[");
    for(i=0;i<5;i++) {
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
int main(int argc,char** argv) {
    char library[PATH_MAX],requested[PATH_MAX],output[PATH_MAX],name[128],report_path[PATH_MAX];
    size_t size=272389ULL*32,at;unsigned phase,k;unsigned char* raw;FILE* input;FILE* report;
    if(argc!=4||!realpath(argv[1],library)||!realpath(argv[2],requested)||!realpath(argv[3],output))
        fail("exact canonical library requests and output directory");
    input=fopen(requested,"rb");if(!input)fail("complete request open");
    raw=(unsigned char*)malloc(size);if(!raw)fail("request storage");
    if(fread(raw,1,size,input)!=size||fgetc(input)!=EOF||ferror(input)||fclose(input)!=0)
        fail("complete original request population");
    report=fresh(output,"report.json");
    fprintf(report,"{\"schema\":\"heptatorch.autograd-boolean-state.actual-native-caller.v1\","
                   "\"pid\":%ld,\"ppid\":%ld,\"loads\":[",(long)getpid(),(long)getppid());
    for(phase=0;phase<2;phase++) {
        struct Library api;uint64_t calls=0,words=0,requests=0;FILE* answers;
        memset(&api,0,sizeof api);if(phase)fputc(',',report);
        load_library(&api,library,report);
        snprintf(name,sizeof name,"maps-%u-before.txt",phase);copy_maps(output,name);
        snprintf(name,sizeof name,"answers-%u.bin",phase);answers=fresh(output,name);
        for(at=0;at<size;at+=32) {
            uint64_t row[4],result[6];unsigned count;
            for(k=0;k<4;k++)row[k]=read_word(raw+at+8*k);
            if(row[0]>6||(row[0]==0&&at!=0)||(at==0&&row[0]!=0))fail("complete native operation order");
            count=evaluate(&api,row,result,&calls);
            for(k=0;k<count;k++)write_word(answers,result[k]);
            words+=count;++requests;
        }
        if(fclose(answers)!=0||requests!=272389||words!=364549||calls!=346117)
            fail("complete actual native response and call population");
        snprintf(name,sizeof name,"maps-%u-after.txt",phase);copy_maps(output,name);
        fprintf(report,",\"phase\":%u,\"requests\":%" PRIu64 ",\"response_words\":%" PRIu64
                       ",\"native_export_calls\":%" PRIu64 "}",phase,requests,words,calls);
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
