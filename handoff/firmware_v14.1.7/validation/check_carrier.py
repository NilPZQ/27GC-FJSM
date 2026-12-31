from pathlib import Path
import subprocess,tempfile
s=Path('3.stm32f407工程/HARDWARE/CARRIER/carrier_pwm.c').read_text('utf8')
code="""#include <stdint.h>
#include <assert.h>
#define CARRIER_PULSE_MIN_US 500U
#define CARRIER_PULSE_MAX_US 2500U
#define TIM_SetCompare4(t,p) (out=(p))
#define TIM_Cmd(t,v) ((void)0)
#define TIM_GenerateEvent(t,v) ((void)0)
#define CarrierPwm_PinMode(v) ((void)0)
float g_carrier_offset_deg;
unsigned out;
"""+s[s.index('static uint32_t s_ready'):s.index('static void CarrierPwm_PinMode')]+s[s.index('uint32_t CarrierPwm_Write'):]+"""
int main(void){
unsigned slots[]={500,1389,2278},travel[]={944,1833,1833};
s_ready=1;
for(int t=0;t<=300;t++){
 g_carrier_offset_deg=t/10.0f;
 unsigned off=(t*20+13)/27;
 for(int i=0;i<3;i++){
 assert(CarrierPwm_Write(slots[i]) && out==slots[i]+off);
 for(int j=0;j<3;j++){
 assert(CarrierPwm_SetTravel(1)&&out==travel[i]+off);
 assert(CarrierPwm_Write(slots[i])&&out==travel[i]+off);
 assert(CarrierPwm_SetTravel(0)&&out==slots[i]+off);
 }
 CarrierPwm_Off();assert(out==0);
 }
}
assert(!CarrierPwm_Write(499)&&!CarrierPwm_Write(2501)&&!CarrierPwm_Write(2500));
}
"""
with tempfile.TemporaryDirectory() as d:
 f=Path(d)/'slot.c'
 f.write_text(code,encoding='utf8')
 subprocess.run(['gcc','-Wall','-Werror',str(f),'-o',str(f.with_suffix('.exe'))],check=True)
 subprocess.run([str(f.with_suffix('.exe'))],check=True)
print('PASS 301 offsets x 3 slots, repeated travel/restore, write in travel, off, limits')
for t in ['Vehicle_Integrated','Vehicle_Offline']:
 name=t+'-v14.1.5'
 data=bytearray()
 for line in Path(name+'.hex').read_text().splitlines():
  b=bytes.fromhex(line[1:])
  assert sum(b)%256==0
  if b[3]==4:base=int.from_bytes(b[4:6],'big')<<16
  if b[3]==0:
   assert base+int.from_bytes(b[1:3],'big')==0x8000000+len(data)
   data.extend(b[4:-1])
 assert data==Path(name+'.bin').read_bytes()
 print('PASS',name,len(data))
