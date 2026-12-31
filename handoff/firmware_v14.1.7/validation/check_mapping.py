from pathlib import Path
import tempfile,subprocess
s=Path('3.stm32f407工程/HARDWARE/GRIPPER/gripper.c').read_text('utf8')
body=s[s.index('uint8_t jiazhua'):s.index('    TIM_SetCompare1(TIM11, pulse_us);')]
code="""#include <stdint.h>
#include <assert.h>
#include <math.h>
#define JIAZHUA_ANGLE_MIN_DEG 0.0f
#define JIAZHUA_ANGLE_MAX_DEG 180.0f
#define JIAZHUA_SERVO_RANGE_DEG 180.0f
#define JIAZHUA_PULSE_MIN_US 500U
#define JIAZHUA_PULSE_MAX_US 2500U
int s_ready=1, result;
float GRIPPER_HOME_DEG,GRIPPER_OPEN_DEG;
"""+body+"""
result=pulse_us;return 1;}
int main(void){
float pairs[][2]={{73,143},{110,60},{90,140},{90,175},{100,15},{10,80},{170,100},{93.5,51.5}};
int a[]={73,143,78,56,85,133,85,85};
for(int i=0;i<8;i++){
float h=GRIPPER_HOME_DEG=pairs[i][0],o=GRIPPER_OPEN_DEG=pairs[i][1];
for(int j=0;j<8;j++){
double expected=h+(a[j]-73)*(o-h)/70.0;
int ok=jiazhua(a[j]);assert(ok==(expected>=0&&expected<=180));
if(ok)assert(fabs(result-(500+expected*2000/180))<0.501);
}
assert(!jiazhua(NAN)&&!jiazhua(-1)&&!jiazhua(181));
}
}
"""
with tempfile.TemporaryDirectory() as d:
 f=Path(d)/'test.c'
 f.write_text(code,encoding='utf8')
 subprocess.run(['gcc','-Wall','-Werror',str(f),'-o',str(f.with_suffix('.exe'))],check=True)
 subprocess.run([str(f.with_suffix('.exe'))],check=True)
print('PASS actual jiazhua C through PWM calculation, 64 commands and invalid inputs')
for t in ['Vehicle_Integrated','Vehicle_Offline']:
 p=Path(t+'-v14.1.5')
 data=bytearray()
 for line in Path(str(p)+'.hex').read_text().splitlines():
  b=bytes.fromhex(line[1:])
  assert sum(b)%256==0
  if b[3]==4:base=int.from_bytes(b[4:6],'big')<<16
  if b[3]==0:
   assert base+int.from_bytes(b[1:3],'big')==0x8000000+len(data)
   data.extend(b[4:-1])
 assert data==Path(str(p)+'.bin').read_bytes()
 print('PASS',t,len(data))
