from pathlib import Path
import subprocess,re,tempfile
v=Path(__file__).resolve().parent
u=v.parent/'3.stm32f407工程/CHASSIS/USER'
s,i,z=[(u/(k+'.inc')).read_text('latin1') for k in ['stage3_cycle','integration10_complete','vehicle_source_parallel']]
h=(u.parent.parent/'USER/vehicle_parameters.h').read_text('latin1')+'\n'+(u.parent.parent/'USER/02_jixiebi.h').read_text('latin1')
def part(text,start,end):
 a=text.index(start);return text[a:text.index(end,a)]
def fun(text,name):
 a=text.index('static uint32_t '+name+'(')
 return text[a:text.index('\n}',a)+2]+'\n'
assert 's3_tray_wait' not in s+i and 'S3_TRAY_BEFORE_GRIP_MS' not in s+i
assert 'stage3_carry && (!S3_TrayGripElapsed()' in i
assert 'if(!S3_TrayGripElapsed())break;' in s
c=r'''
#include <stdint.h>
#include <math.h>
#include <assert.h>
#include <stdio.h>
#define SPF_LIFT 4U
#define SPF_EXT 2U
#define SPF_DM 1U
#define SPF_POLL_POSITION_WINDOW 7
enum{SPF_CMD_TRANSFER,SPF_CMD_STAGE3_CARRY_PLACE,SPF_CMD_STAGE3_FAST_TRANSFER};
typedef struct{unsigned kind,axes_mask,sequence;} SPF_Command;
typedef struct{SPF_Command command;unsigned done;} SPF_Group;
static SPF_Group vsp_group;
#define it_command vsp_group.command
#define S3_SYNC_PLACE_PHASE 9
unsigned s3_module_run=1,s3_cycle_mode,s3_round_trip=1,g_stage3_state=5,g_stage3_phase=5,g_stage3_locked_run=1,g_stage3_run=1,g_stage3_fault,g_low_wheel_hold_ready=1,s3_pending=3;
#define g_stage3_cycle_mode s3_cycle_mode
unsigned g_source_parallel_done_mask,g_source_parallel_started_mask=4,g_source_parallel_state=2;
volatile uint16_t g_tray_last_fail_ms[12][5];
unsigned s3_tray_grip_sent,s3_tray_grip_tick,g_tray_pick_count,g_tray_pick_ms[12][2];
unsigned now,stop,denied,sent,age,speed,status,latency,dir,fail,active=1;
unsigned vsp_tray_descent,vsp_z_start_ms,vsp_x_start_ms,vsp_yaw_start_ms,g_low_return_sync_ms,vsp_pick_sync,g_source_parallel_sync_tick;
unsigned g_rough_z_pick_estimate_ms,g_rough_z_pick_arrival_ms,g_rough_z_place_estimate_ms,g_rough_z_place_arrival_ms;
struct {unsigned Data[8];}s_rx;
unsigned xTaskGetTickCount(void){return now;}
int Stage3_Owns(void){return active;}
int Stage3_PositionChainActive(void){return active && g_stage3_state==5 && !g_stage3_fault;}
int Stage3_FastTransferStopPending(void){return stop;}
int SingleTeach_ReferencesReady(void){return 1;}
int jiazhua(float angle){assert(angle==56);sent++;return !denied;}
int VehicleArm_Stage3LiftDepthFresh(unsigned a,float*b){return 0;}
int it_stage3_tray_depth_ready(float a){return 0;}
int it_stage3_tray_x_ready(void){return 0;}
int VSP_SourceReturn(const SPF_Command*c){return 0;}
int VSP_Send(void*r,unsigned b,const SPF_Command*c){return 1;}
'''
for name,src in [('VEHICLE_GRIP_CLOSE_DEG',h),('S3_TRAY_CLAMP_DEG',s),('VEHICLE_PICKUP_CLAMP_TO_LIFT_MS',h),('VEHICLE_LIFT_DOWN_SIGN',h),('VSP_TRAY_DESCENT_LIMIT_MS',h)]:
 c+=re.search('#define '+name+r' \S+',src).group()+'\n'
c+=next(l for l in z.splitlines() if l.endswith('} VSP_Axis;'))+'\n'
c+=r'''
VSP_Axis vsp_axis[2];
SPF_Group *VSP_StepperGroup(void){return &vsp_group;}
int VSP_Position(unsigned a,VSP_Axis*b){return 0;}
int VSP_PollFailure(SPF_Group*g,unsigned b,unsigned n,unsigned r,VSP_Axis*a,unsigned f){fail=r;return 2;}
'''
for name in ['S3_TrayGripElapsed','S3_AnticipatoryOwned','S3_StationTrayPickupOwned','S3_StationWorkOwned']:c+=fun(s,name)
c+='#define SOURCE_LIFT_PULSES_PER_MM 400.0f\n'+part(z,'/* One history per axis','/* End rest window.')
for name in ['VSP_ZDescending','VSP_AxisMotionMs','VSP_Start']:c+=fun(z,name)
c+=fun(z[z.index('volatile uint32_t g_rough_z_pick_estimate_ms'):],'VSP_RoughZFeedback')
c+='''
int VSP_PollFeedback(void*ctx,unsigned bit){
 SPF_Group*g=&vsp_group;VSP_Axis*a=&vsp_axis[1];
 unsigned rough_feedback=VSP_RoughZFeedback(g);
 if(a->phase==0){a->flags=status;a->phase=1;return 0;}
 if(a->phase==1){a->position_tick=now-age;a->phase=2;return 0;}
 now+=latency;
 s_rx.Data[1]=dir;s_rx.Data[2]=speed>>8;s_rx.Data[3]=speed&255;
'''
c+=part(z,' if(rough_feedback){',' /* Zero retraction must satisfy')+' return 99;}\n'
c+=part(z,'static uint32_t VSP_Poll(void',' if(g->command.kind==SPF_CMD_STAGE3_EMPTY_HANDOFF ||\n    (g->command.kind==SPF_CMD_STAGE3_FAST_TRANSFER && g->delayed_mask==SPF_DM && bit==SPF_LIFT) ||')+' return 88;}\n'
c+=fun(i,'it_stage3_tray_grip')
c+='#define VSP_TRAY_DOWN_RPM 1500.0f\nstatic unsigned limit(SPF_Command*c,float delta){unsigned speed=30000;\n'+part(z,'   if(c->kind==SPF_CMD_TRANSFER && c->axes_mask==SPF_LIFT &&\n      delta','   a->move[2]=a->move[4]=(uint8_t)(VEHICLE_LIFT_ACCEL')+'return speed;}\n'
c+=r'''
/* Drive the real 0 -> 1 -> 2 -> 0 poll sequence around injected readings. */
static unsigned cycle(void){
 assert(vsp_axis[1].phase==0);
 assert(VSP_Poll(0,4)==0 && vsp_axis[1].phase==1);
 assert(VSP_Poll(0,4)==0 && vsp_axis[1].phase==2);
 return VSP_Poll(0,4);
}
int main(void){
 (void)ring_z_rest;(void)ring_x_rest;unsigned modes[]={1,0,1,2};VSP_Axis*a=&vsp_axis[1];a->goal=1200;
 for(int k=0;k<12;k++){
  s3_cycle_mode=modes[k/3];s3_tray_grip_sent=0;g_source_parallel_done_mask=0;
  it_command.kind=SPF_CMD_TRANSFER;it_command.axes_mask=4;
  now=UINT32_MAX-230;assert(VSP_Start(0,4,&it_command)&&vsp_tray_descent);
  assert(limit(&it_command,1)==15000 && limit(&it_command,-1)==30000);now+=200;status=1;a->current=1200;speed=1;
  assert(!cycle()&&it_stage3_tray_grip()==2&&!S3_TrayGripElapsed());
  speed=256;assert(!cycle());speed=0;dir=2;assert(!cycle());dir=1;
  age=151;assert(!cycle());age=150;assert(g_tray_last_fail_ms[k][1]==200&&g_tray_last_fail_ms[k][2]==200);
  a->current=1222.51f;assert(!cycle());a->current=1177.49f;assert(!cycle());
  a->current=k%2?1222.5f:1177.5f;status=9;assert(!cycle());status=0;assert(!cycle());status=3;
  assert(cycle()==1);g_source_parallel_done_mask=4;stop=1;assert(!it_stage3_tray_grip());stop=0;
  denied=1;assert(!it_stage3_tray_grip()&&!S3_TrayGripElapsed());denied=0;
  assert(it_stage3_tray_grip()==1&&it_stage3_tray_grip()==1&&sent==2*(k+1));
  assert(g_tray_pick_count==k+1&&g_tray_pick_ms[k][0]==200);
  now+=99;assert(!S3_TrayGripElapsed());now++;assert(!S3_TrayGripElapsed());now++;assert(S3_TrayGripElapsed());
  now=vsp_z_start_ms+1499;assert(cycle()==1);
  latency=1;assert(cycle()==2&&fail==7);latency=0;assert(VSP_Poll(0,4)==2);
 }
 g_stage3_phase=19;assert(limit(&it_command,1)==30000);VSP_Start(0,4,&it_command);assert(!vsp_tray_descent&&VSP_Poll(0,4)==88);
 g_stage3_phase=5;s3_module_run=0;VSP_Start(0,4,&it_command);assert(!vsp_tray_descent&&VSP_Poll(0,4)==88);
 s3_module_run=1;status=3;speed=30;dir=0;age=latency=0;a->current=1200;
 now=UINT32_MAX-40;assert(VSP_Start(0,4,&it_command));
 assert(!cycle());now+=30;assert(!cycle());now+=30;
 assert(cycle()==1&&g_tray_speed_diag[0][7]==2);
 assert(VSP_Start(0,4,&it_command));assert(!cycle());
 speed=31;now+=30;assert(!cycle()&&!tray_rest.count);
 speed=1;status=1;now+=30;assert(!cycle()&&tray_rest.count==1);
 now+=30;assert(!cycle()&&tray_rest.count==2);
 now+=30;assert(!cycle()&&tray_rest.count==3);
 status=3;now+=30;assert(cycle()==1);
 puts("PASS 12 tray pickups, measured Z/zero speed/status/age, command refusal, stop, repeat, 99/100/101, wrap, 1499/1500, other scopes");
}
'''
with tempfile.TemporaryDirectory() as t:
 f=Path(t)/'tray.c';f.write_text(c,encoding='latin1')
 subprocess.run(['gcc','-std=c99','-Wall','-Werror',f,'-o',f.with_suffix('.exe')],check=True)
 subprocess.run([f.with_suffix('.exe')],check=True)
