#include <fcntl.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <unistd.h>

static int check(const char *path, int hd) {
    struct stat st;
    int fd=open(path,O_RDONLY);
    if(fd<0||fstat(fd,&st)||st.st_size!=(hd?465408:429568))return 1;
    unsigned char *p=mmap(NULL,st.st_size,PROT_READ|PROT_EXEC,MAP_PRIVATE,fd,0);
    close(fd);
    if(p==MAP_FAILED){perror("map");return 1;}
    int (*absolute)(int)=(void*)(p+(hd?0x40aec:0x39c20)-4096);
    int (*length)(const uint16_t*)=(void*)(p+(hd?0x4dc44:0x3a384)-4096);
    int (*compare)(const uint16_t*,const uint16_t*)=(void*)(p+(hd?0x4dae0:0x3a200)-4096);
    int (*narrow)(const char*)=(void*)(p+(hd?0x4bce4:0x49554)-4096);
    uint16_t msg[256]={0},other[256]={0};
    char str[256]={0};
    for(int i=0;i<240;i++){
        if(absolute(-i)!=i||length(msg)!=i||narrow(str)!=i||compare(msg,other))return 2;
        msg[i]=0x263a;
        if(compare(msg,other)<=0||compare(other,msg)>=0)return 3;
        other[i]=msg[i];
        str[i]='z';
    }
    printf("%s coredll.dll: abs, strlen, wcslen, wcscmp passed 240 cases each\n",hd?"Zune HD":"Zune 30");
    munmap(p,st.st_size);
    return 0;
}
int main(void) {
    int a=check("classic.text",0),b=check("hd.text",1);
    printf("Classic=%d HD=%d\n",a,b);
    return a||b;
}
