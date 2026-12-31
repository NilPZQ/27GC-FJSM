"""Exercise the actual C selectors with deliberately different per-station targets."""
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil,subprocess
p=Path(__file__).resolve().parents[1]/'3.stm32f407工程'
u=p/'CHASSIS/USER'
s=(u/'stage3_cycle.inc').read_text('latin1')
def cut(a,b):return s[s.index(a):s.index(b,s.index(a))]
program="""
#include <stdint.h>
#include <assert.h>
#include <stdio.h>
#include "02_jixiebi.h"
#define VEHICLE_STAGE3_PROFILE_PRESET_ENABLE 1
unsigned s3_module_run=1;
float g_stage3_observe_yaw=180;
float g_stage3_target_yaw[3]=VEHICLE_STAGE3_STANDALONE_RING_YAW_DEG;
float g_stage3_target_x[3]=VEHICLE_STAGE3_STANDALONE_RING_X_MM;
float g_stage3_target_depth[3]=VEHICLE_STAGE3_STANDALONE_PLACE_PULSES;
float s3_recovery_depth[3]=VEHICLE_STAGE3_STANDALONE_RECOVER_PULSES;
float s3_yaw[3],s3_x[3];
"""
program+=cut('static const float s3_storage_yaw','#endif')
program+=cut('static float S3_ObserveYaw','static float S3_CarrierPickDepth')
program+='void recovery(void){'+cut('    if(s3_module_run){\n     uint32_t k;','    if(s3_low_handoff!=2U)')+'}\n'
program+="""
int main(void){
 for(unsigned i=0;i<3;i++){
   assert(S3_TargetX(i,1,0)==1+i && S3_TargetYaw(i,1,0)==101+i && S3_PlaceDepth(i,1,0)==(150+i)*400);
   assert(S3_RecoveryValid(i) && S3_PickYaw(i)==111+i && s3_recovery_depth[i]==(160+i)*400);
   assert(S3_TargetX(i,0,1)==21+i && S3_TargetYaw(i,0,1)==121+i && S3_PlaceDepth(i,0,1)==(170+i)*400);
   assert(S3_TargetX(i,2,1)==31+i && S3_TargetYaw(i,2,1)==131+i && S3_PlaceDepth(i,2,1)==(90+i)*400);
 }
 recovery();
 for(unsigned i=0;i<3;i++)assert(s3_yaw[i]==111+i && s3_x[i]==11+i);
 assert(S3_ObserveYaw(1)==180 && S3_ObserveYaw(0)==180);
 puts("PASS 4 profiles x 3 rings x yaw/X/Z plus handoff and recovery");
}
"""
with TemporaryDirectory() as tmp:
 t=Path(tmp);q=t/p.name;h=q/'USER';h.mkdir(parents=True)
 for f in (p/'USER').glob('*.h'):shutil.copy2(f,h)
 for f in [h/'05_cujiagong.h',h/'06_zancun.h']:
  lines=f.read_text('utf8').splitlines()
  for i,k in enumerate(['CU_FANG','CU_HUI','PING','DUI']):
   for suffix,val in [('YAW',101+10*i),('X_MM',1+10*i),('Z_MM',[150,160,170,90][i])]:
    key='#define SITE_'+k+'_'+suffix+' '
    vals=','.join(str(val+n) for n in range(3))
    for j,line in enumerate(lines):
     if line.startswith(key):lines[j]=key+(vals if suffix=='Z_MM' else '{'+vals+'}')
  f.write_text('\n'.join(lines)+'\n','utf8')
 f=t/'station.c';f.write_text(program,'utf8')
 subprocess.run(['gcc','-std=c99','-I'+str(h),f,'-o',f.with_suffix('.exe')],check=True)
 subprocess.run([f.with_suffix('.exe')],check=True)
 a=h/'04_yuanliao.h'
 a.write_text(a.read_text('utf8').replace('SITE_RAW_1_Z_MM 74.25f','SITE_RAW_1_Z_MM 72.25f'),'utf8')
 dst=q/'CHASSIS/USER';dst.mkdir(parents=True)
 for name in ['source_parallel_flow.c','source_parallel_flow.h','pzq_commit_overlap.inc','vehicle_source_parallel.inc']:
  shutil.copy2(u/name,dst/name)
 check=t/'validation';check.mkdir()
 code=Path(__file__).with_name('depth.py').read_text('utf8').replace('i==2?31700:29700','i==2?31700:(i==1?28900:29700)').replace('29700/29700/31700','29700/28900/31700')
 import sys
 (check/'depth.py').write_text(code,'utf8')
 subprocess.run([sys.executable,'-B',check/'depth.py'],check=True)
