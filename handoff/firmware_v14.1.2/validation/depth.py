from pathlib import Path
import subprocess,tempfile
v=Path(__file__).resolve().parent
u=v.parent/'3.stm32f407工程/CHASSIS/USER'
c='''#include "source_parallel_flow.h"
#include <assert.h>
#include <stdio.h>
static unsigned low_mission_piece;
'''
for filename,signature in [('pzq_commit_overlap.inc','static float Low_CommandPickDepth('),('vehicle_source_parallel.inc','static uint32_t VSP_PickZAcceptHeight(')]:
 s=(u/filename).read_text('latin1')
 start=s.index(signature)
 c+=s[start:s.index('\n}',start)+2]+'\n'
c+='''
unsigned sink(void*a,unsigned b,const SPF_Command*c){return 1;}
unsigned poll(void*a,unsigned b){return 1;}
unsigned tick(void*a){return 0;}
int main(void){
 SPF_GroupIO io={0,sink,sink,poll,poll,tick};
 SPF_Command c={0};
 c.kind=SPF_CMD_PICK;c.axes_mask=SPF_EXT|SPF_LIFT;c.dm_deg_s=SPF_DM_DEG_S;
 c.lift_limit_pulses=SPF_SOURCE_TASK_MAX_LIFT_PULSES;
 c.extension_rpm=SPF_EXT_RPM;c.lift_rpm=SPF_LIFT_RPM;c.keep_vm_on=1;
 c.stepper_accel_rpm_s=SPF_STEPPER_ACCEL;
 assert(Low_CommandPickDepth(2)==29700);
 low_mission_piece=1;
 for(int pass=0;pass<2;pass++)for(int i=0;i<3;i++){
  SPF_Group g={0};c.goal.lift_pulses=Low_CommandPickDepth(i);
  assert(c.goal.lift_pulses==(i==2?31700:29700));
  assert(SPF_GroupBegin(&g,&c,&io,1,10,0)&&VSP_PickZAcceptHeight(&g));
 }
 SPF_Group g={0};c.goal.lift_pulses=33700;
 assert(!SPF_GroupBegin(&g,&c,&io,1,10,0));
 assert(VEHICLE_GRIP_CLOSE_DEG==56 && VEHICLE_PICKUP_CLAMP_TO_LIFT_MS==100);
 puts("PASS two rounds L/R/lower 29700/29700/31700; group validation and Z acceptance; old depth rejected; clamp 56/100");
}
'''
with tempfile.TemporaryDirectory() as t:
 f=Path(t)/'depth.c';f.write_text(c)
 subprocess.run(['gcc','-std=c99','-I.',f,'source_parallel_flow.c','-o',f.with_suffix('.exe')],cwd=u,check=True)
 subprocess.run([f.with_suffix('.exe')],check=True)
