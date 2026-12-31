/* Read the same side-effect-free script for validation and for one requested step.
 * No RTOS sleeps, dynamic allocation, actuator access or nested control loop. */
typedef struct {
    unsigned want, count, loaded, rough, batch, ended, invalid, last_raw;
    int previous;
    float speed, accel;
    struct {
        unsigned kind, leg, from_raw;
        int start_angle, angle;
        float x,y,speed,accel;
    } step;
} SiteReader;
enum {SITE_POINT=1,SITE_RAW,SITE_ROUGH,SITE_BASE,SITE_STACK,SITE_HOME,SITE_VISIT,SITE_SHIFT,SITE_TURN};
static void site_speed(SiteReader *r,float speed,float accel)
{
    if(r->ended || !(speed>0 && speed<=200 && accel>0 && accel<=30000)) r->invalid=1;
    r->speed=10*speed;
    r->accel=10*accel;
}
static void site_add(SiteReader *r,unsigned kind,float x,float y,float angle)
{
    unsigned leg=3;
    if(r->ended || ++r->count>255){r->invalid=1;return;}
    switch(kind){
    case SITE_POINT:
        if(!(x>=0 && x<FIELD_SIZE_MM && y>=0 && y<FIELD_SIZE_MM &&
            (angle==0 || angle==90 || angle==-90 || angle==180 || angle==-180))) r->invalid=1;
        break;
    case SITE_SHIFT:
        if(!(fabsf(x)<FIELD_SIZE_MM && fabsf(y)<FIELD_SIZE_MM && (x!=0 || y!=0)))r->invalid=1;
        angle=(float)r->previous;
        break;
    case SITE_TURN:
        if(angle!=90 && angle!=-90){r->invalid=1;return;}
        angle+=(float)r->previous;
        if(angle>180)angle-=360;
        if(angle< -180)angle+=360;
        break;
    case SITE_VISIT:
        if(x==14)angle=90;
        else if(x==10)angle=-90;
        else if(x==22)angle=180;
        else r->invalid=1;
        break;
    case SITE_RAW:
        if(r->loaded || r->batch>=2 || (!r->batch && r->count!=1))r->invalid=1;
        r->batch++;r->rough=0;r->loaded=1;
        leg=r->batch==1?1:4;angle=90;
        break;
    case SITE_ROUGH:
        if(!r->loaded || r->rough)r->invalid=1;
        r->rough=1;leg=r->batch==1?2:5;angle=-90;
        break;
    case SITE_BASE:
    case SITE_STACK:
        if(!r->loaded || r->batch!=(kind==SITE_BASE?1U:2U))r->invalid=1;
        leg=r->batch==1?3:6;r->loaded=0;angle=180;
        break;
    case SITE_HOME:
        if(r->loaded || r->count<2)r->invalid=1;
        r->ended=1;leg=7;angle=(float)r->previous;
        break;
    default:r->invalid=1;return;
    }
    if(r->count==r->want){
        r->step.kind=kind;r->step.leg=leg;r->step.from_raw=r->last_raw;
        r->step.start_angle=r->previous;r->step.angle=(int)angle;
        r->step.x=x;r->step.y=y;r->step.speed=r->speed;r->step.accel=r->accel;
    }
    r->previous=(int)angle;r->last_raw=kind==SITE_RAW;
}
#define dipan_Sudu(v,a) site_speed(r,(v),(a))
#define dipan_Weizhi(x,y,z) site_add(r,SITE_POINT,(x),(y),(z))
#define dipan_Pingyi(dx,dy) site_add(r,SITE_SHIFT,(dx),(dy),0)
#define dipan_Zhuanxiang(delta) site_add(r,SITE_TURN,0,0,(delta))
#define dipan_Gongwei(id) site_add(r,SITE_VISIT,(id),0,0)
#define jixiebi_yuanliaoqu() site_add(r,SITE_RAW,0,0,0)
#define jixiebi_cujiagongqu() site_add(r,SITE_ROUGH,0,0,0)
#define jixiebi_zancunqu() site_add(r,SITE_BASE,0,0,0)
#define jixiebi_maduo() site_add(r,SITE_STACK,0,0,0)
#define dipan_Huicheng() site_add(r,SITE_HOME,0,0,0)
#define SITE_READ_PROGRAM
#include "../../USER/03_bianpai.h"
static int site_read(SiteReader *r,unsigned want,unsigned zone)
{
    memset(r,0,sizeof(*r));r->want=want;r->previous=zone==1?90:0;
    r->speed=2000;r->accel=REF_ACCEL;
#if SITE_SPLIT_START
    if(zone==1U)bisai_Qidian1(r);else bisai_Qidian2(r);
#else
    bisai_Liucheng(r);
#endif
    return !r->invalid && r->ended && r->step.kind!=0;
}
