from pathlib import Path
import subprocess,sys,re,hashlib,json
from elftools.elf.elffile import ELFFile
d=Path(sys.argv[1]);p=d/'3.stm32f407工程'; u=p/'CHASSIS/USER'; w=Path(__file__).parent
s=(u/'integration10_complete.inc').read_text('latin1')
v=(u/'vehicle_source_parallel.inc').read_text('latin1')
h=(p/'USER/01_dipan.h').read_text('latin1')+'\n'+(p/'USER/vehicle_parameters.h').read_text('latin1')+'\n'+(p/'USER/02_jixiebi.h').read_text('latin1')
defines='\n'.join(l.split('/*')[0] for l in h.splitlines() if re.match(r'#define (VEHICLE_RING_|VEHICLE_ROUGH_RECOVERY_GRIP_DELAY_MS|VEHICLE_LIFT_DOWN_SIGN|SOURCE_LIFT_PULSES_PER_MM|VEHICLE_CARRIER_YAW_DONE_DEG)',l))
test=r'''
#include <stdint.h>
#include <math.h>
#include <assert.h>
#include <stdio.h>
#define SPF_STAGE3_MAX_LIFT_PULSES 82000
#define SPF_LIFT 4
enum{SPF_CMD_STAGE3_CARRY_PLACE,SPF_CMD_TRANSFER,SPF_CMD_STAGE3_FAST_TRANSFER};
typedef struct{int lift_limit_pulses,axes_mask;struct{float lift_pulses;}goal;int kind;} SPF_Command;
typedef struct{float goal,before,current;int options,position_raw;unsigned flags,position_tick;}VSP_Axis;
int owner=1,g_stage3_cycle_mode=1,g_stage3_phase=19;
int S3_StationWorkOwned(void){return owner;}
unsigned now,stop,fresh=1,target=1,g_stage3_item,s3_positions[]={2,3,1};
float s3_yaw[]={221,181,142},s3_x[]={6,1,5},s3_depth[]={63200,63200,63200},s3_recovery_depth[]={64000,64000,64000};
float g_dm_can2_logical_position_deg=181,g_dm_can2_velocity_rad_s,depth;
unsigned xTaskGetTickCount(void){return now;}
int Stage3_FastTransferStopPending(void){return stop;}
int it_dm_fresh(void){return fresh;}
#define STARTUP_EXTENSION_EXTEND_SIGN 1
#define VEHICLE_EXTENSION_PULSES_PER_MM (3200.0f/360.0f)
unsigned slow,loss;unsigned g_dm_can2_motor_state=1,s3_locked_top_scale=10,s3_locked_top_raw,block;
float s3_locked_extension_home;
struct {unsigned Data[8];}s_rx;
int VSP_Query(unsigned n,unsigned op,unsigned k){
 s_rx.Data[1]=op==0x3a; s_rx.Data[2]=0;s_rx.Data[3]=0;
 if(slow&&op==0x3a)s_rx.Data[1]=3;
 if(slow&&op==0x35){s_rx.Data[3]=slow;if(loss==n)return 0;}
 if(op==0x1a&&block==3)return 0;
 if(op==0x3a&&block==n+1)s_rx.Data[1]=0;
 if(op==0x35&&block==n+3)s_rx.Data[3]=1;
 return 1;
}
int VSP_Position(unsigned n,VSP_Axis*a){
 a->position_tick=now;a->current=block==4?5:1;
 a->position_raw=(int)(depth*1.125f)+(block==5?2000:0);
 return target;
}
'''
test+="""
#include <string.h>
volatile uint8_t g_x3a_bad_frame,g_x3a_other_frame;
unsigned VehicleArm_Exchange(unsigned n,uint8_t*q,unsigned size,unsigned len,void*dst){
 assert(n==6 && q[0]==0x3a && q[1]==0x6b && size==2 && len==3 && dst==&s_rx);
 return VSP_Query(n,q[0],len);
}
"""
test+=defines+'\n'+v[v.index('static uint32_t VSP_RingProfile'):v.index('static uint32_t VSP_Prepare(void *context')]
test+=v[v.index('/* One history per axis'):v.index('/* End rest window.')]
test+=s[s.index('volatile uint16_t g_ring_last_fail_ms'):s.index('static uint32_t it_stage3_ring_grip(void)')].encode('latin1').decode('utf8')
px=(u/'source_mcu_cycle.inc').read_text('utf8')
cfg=(u/'app_zone2.h').read_text('utf8')
test+='#include <stdlib.h>\n'+(u/'v9.h').read_text().split('typedef struct {')[1].split('} V9Speed;')[0].join(['typedef struct {','} V9Speed;\n'])
test+=cfg[cfg.index('typedef enum {'):cfg.index('} AppZone2StationKind;')+len('} AppZone2StationKind;')]+'\n'
test+='\n'.join(l for l in (cfg+'\n'+h).splitlines() if l.startswith(('#define APP_ZONE2_XY_','#define APP_ZONE2_RING_FINE_XY','#define APP_ZONE2_RING_COARSE_XY','#define VEHICLE_SOURCE_PIXEL_GAIN ','#define SITE_RING_GAIN ','#define SITE_PIXEL_SPEED ')))+'\n'
test+=px[px.index('static float Pixel_Axis'):px.index('static void Pixel_Publish')]
test+=r'''
int main(void){
 SPF_Command c={82000,6,{63200},SPF_CMD_STAGE3_CARRY_PLACE};
 VSP_Axis a={5400,0};
 assert(VSP_FastDown(&c,&a));a.goal=5399;assert(!VSP_FastDown(&c,&a));
 a.goal=-7200;assert(!VSP_FastDown(&c,&a));a.goal=7100;
 c.goal.lift_pulses=38000;assert(!VSP_FastDown(&c,&a));
 c.goal.lift_pulses=64000;c.kind=SPF_CMD_TRANSFER;assert(VSP_FastDown(&c,&a));
 c.lift_limit_pulses=31700;assert(!VSP_FastDown(&c,&a));c.lift_limit_pulses=82000;
 owner=0;assert(!VSP_FastDown(&c,&a));owner=1;
 g_stage3_phase=5;assert(!VSP_FastDown(&c,&a));
 depth=63200;now=99;assert(it_ring_settled(0,0)==2);now=100;assert(it_ring_settled(0,0)==1&&depth==63200);
 depth=64000;now=130;assert(it_ring_settled(0,1)==1&&depth==64000);
 depth=63200;now=160;fresh=0;assert(it_ring_settled(0,1)==2);fresh=1;
 now=190;target=0;assert(it_ring_settled(0,0)==2);target=1;
 now=220;g_dm_can2_velocity_rad_s=-.036f;assert(it_ring_settled(0,0)==2);
 now=250;g_dm_can2_velocity_rad_s=.035f;g_dm_can2_logical_position_deg=182.01f;assert(it_ring_settled(0,0)==2);
 now=280;g_dm_can2_logical_position_deg=180;assert(it_ring_settled(0,0)==1);
 now=310;stop=1;assert(it_ring_settled(0,1)==0);stop=0;
 now=1500;assert(it_ring_settled(0,0)==0&&g_ring_wait_timeout==1);
 now=50;assert(it_ring_settled(UINT32_MAX-49,1)==1);
 assert(g_ring_wait_count==4);
 for(unsigned col=0;col<10;col++){
  unsigned start=10000+col*3000;
  now=start+70;assert(it_ring_settled(start,0)==2);
  now=start+100;block=col;fresh=col!=0;
  g_dm_can2_logical_position_deg=col==1?185:181;
  g_dm_can2_velocity_rad_s=col==2?.04f:0;
  assert(it_ring_settled(start,0)==2&&g_ring_last_fail_ms[g_ring_wait_count%18][col]==100);
  fresh=1;block=0;g_dm_can2_logical_position_deg=181;g_dm_can2_velocity_rad_s=0;
  now+=14;assert(it_ring_settled(start,0)==2);
  now++;assert(it_ring_settled(start,0)==1);
 }
 (void)tray_rest;
 unsigned start=50000;slow=30;
 now=start+100;assert(it_ring_settled(start,0)==2);
 now+=30;assert(it_ring_settled(start,0)==2);
 now+=30;assert(it_ring_settled(start,0)==1);
 assert(g_ring_z_diag[14][7]==2 && g_ring_x_diag[14][7]==2);
 assert(!it_stage3_at_target(181,1,63200));
 start=60000;now=start+100;assert(it_ring_settled(start,0)==2);
 now+=30;loss=6;assert(it_ring_settled(start,0)==2&&g_ring_x_diag[15][0]==1);
 loss=0;now+=30;assert(it_ring_settled(start,0)==2);
 now+=30;assert(it_ring_settled(start,0)==2);
 now+=30;assert(it_ring_settled(start,0)==1);
 VSP_RestWindow t;uint16_t d[16];VSP_Axis z={0};
 for(int k=0;k<12;k++){
  VSP_RestReset(&t,d);now=100;z.position_tick=now;z.current=0;
  s_rx.Data[1]=0;s_rx.Data[2]=0;s_rx.Data[3]=30;
  assert(!VSP_RestSample(&t,d,&z,3,1,1,now,45));
  now+=30;z.position_tick=now;assert(!VSP_RestSample(&t,d,&z,3,1,1,now,45));
  now+=(k==0?29:k==1?51:30);z.position_tick=now;
  if(k==2)z.current=2.251f;
  if(k==3)s_rx.Data[1]=2;
  if(k==4)s_rx.Data[3]=31;
  if(k==5)z.position_tick-=30;
  if(k==6)z.position_tick-=51;
  if(k==11)z.current=2.25f;
  assert(VSP_RestSample(&t,d,&z,k==7?1:k==8?7:3,k!=9,k!=10,now,45)==(k==11));
 }
 VSP_RestReset(&t,d);s_rx.Data[1]=0;s_rx.Data[3]=30;
 for(unsigned i=0;i<4;i++){
  now=100+i*30;z.position_tick=now;z.current=1;
  assert(VSP_RestSample(&t,d,&z,i==3?3:1,1,1,now,45)==(i==3));
 }
 assert(d[8]==100 && d[9]==160 && d[5]==190 && d[14]==160 && d[15]==90 && d[7]==2);
 s_rx.Data[3]=0;assert(VSP_RestSample(&t,d,&z,1,1,1,now,45)&&d[7]==1);
 assert(VEHICLE_RING_X_ACCEL==600U);
 V9Speed px={0};uint32_t f[12]={1,1,1,1,50000,0,0,0,1,2,1,100};
 assert(Pixel_Decode(&px,f,500,1,0)&&px.vx==27000);
 f[4]=200000;assert(Pixel_Decode(&px,f,500,1,0)&&px.vx==55000);
 f[4]=10000;assert(Pixel_Decode(&px,f,500,1,0)&&px.lock);
 f[4]=50000;f[10]=2;assert(Pixel_Decode(&px,f,500,2,0)&&px.vx==34000);
 px.valid=0;f[11]=501;assert(Pixel_Decode(&px,f,600,2,0)&&!px.valid);
 g_ring_x_diag[0][8]=120;s_rx.Data[1]=0;it_record_x(0,1,0,1.0f);
 g_ring_x_diag[0][6]=30;it_record_x(0,1,1,1.2f);assert(!g_ring_x_rebound[0][0]);
 g_ring_x_diag[0][6]=129;s_rx.Data[1]=1;it_record_x(0,1,1,0.92f);
 assert(g_ring_x_rebound[0][0]==-129 && g_ring_x_rebound[0][1]==-8);
 s_rx.Data[1]=0;it_record_x(0,0,1,1.25f);assert(g_ring_x_rebound[0][0]==-129);
 it_record_x(0,1,1,1.25f);assert(g_ring_x_rebound[0][0]==129 && g_ring_x_rebound[0][1]==25);
 puts("PASS source gain, speed cap, other station, stale frame, X rebound signed speed and delta");
 puts("PASS parallel history, late arrival, strict zero and diagnostic fields");
 puts("PASS independent X/Z, frame loss, status, drift, 3 rpm, fresh samples and unchanged carrier release");
 puts("PASS C gate and profile tests, 10 ring blockers, fresh recheck, 14/15 ms");
}
'''
(w/'gate.c').write_text(test,'utf8')
subprocess.run(['gcc','-std=c99','-Wall','-Werror',w/'gate.c','-o',w/'gate.exe'],check=True)
subprocess.run([w/'gate.exe'],check=True)
for x in d.glob('*.hex'):
 data=bytearray()
 for l in x.read_text().splitlines():
  a=bytes.fromhex(l[1:]);assert sum(a)%256==0
  if a[3]==4:base=int.from_bytes(a[4:6],'big')<<16
  if not a[3]:
   assert base+int.from_bytes(a[1:3],'big')==0x08000000+len(data)
   data+=a[4:-1]
 with x.with_suffix('.axf').open('rb') as fi:
  elf=ELFFile(fi)
  assert data==x.with_suffix('.bin').read_bytes()==next(t for t in elf.iter_segments() if t['p_paddr']==0x08000000).data()
  if 'Integrated' in x.name:
   for name in ['g_ring_wait_count','g_ring_wait_ms','g_ring_wait_timeout','g_zone2_return_area_result']:
    assert elf.get_section_by_name('.symtab').get_symbol_by_name(name),name
 print(x.name,len(data),hashlib.sha256(data).hexdigest())

