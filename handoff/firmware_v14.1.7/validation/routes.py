from pathlib import Path
import re, tempfile,subprocess,sys,shutil
v=Path(__file__).resolve().parent
d=v.parent
p=d/'3.stm32f407工程'
sys.path.insert(0,str(d/'pi'))
import route9
default='--default' in sys.argv or not (p/'USER/03_bianpai.h').exists()
with tempfile.TemporaryDirectory() as temp:
 t=Path(temp)
 u=t/'CHASSIS/USER'
 u.mkdir(parents=True);(t/'USER').mkdir()
 src=p/'CHASSIS/USER'
 for fn in ('zone2_nav_path.c','zone2_motion_reference.c','fusion_reference.c','field_map.c','chassis_kinematics.c','fusion_motion.c','site_prepare.inc'):
  if fn!="site_prepare.inc" or not default:shutil.copyfile(src/fn,u/fn)
 for f in list(src.glob('*.h'))+list((p/'USER').glob('*.h')):
  shutil.copyfile(f,t/f.relative_to(p))
 if not default:
  f=t/'USER/03_bianpai.h'
  config=f.read_text('utf8').replace('SITE_USE_SCRIPT 0','SITE_USE_SCRIPT 1')
  if '--split' in sys.argv:config=config.replace('SITE_SPLIT_START 0','SITE_SPLIT_START 1')
  f.write_text(config,'utf8')
 m=(src/'v9_map.inc').read_text('latin1')
 app=(src/'app_zone2.c').read_text('latin1')
 def part(s,x,y):return s[s.index(x):s.index(y,s.index(x))]
 key=part(m,'#define V9_FIXED','static uint32_t v9_cell')+part(m,'static int v9_col','static int v9_push')+part(m,'uint32_t V9_MapReady','static void v9_commit')+part(m,'static int v9_parse_paths','static int v9_decode_paths')+part(m,'int V9_Path','static int v9_submit_pc')+part(app,'static int v9_prepare_empty_key','uint32_t AppZone2_CanPermit')
 for zone in (1,2):assert '.'.join(''.join(chr(65+i) for i in s) for s in route9.legs(zone,[])) in key
 (u/'key_test.inc').write_text((v/'key_test.in').read_text('utf8').replace('/* INSERT */',key),'latin1')
 (u/'schedule_test.inc').write_bytes((src/'zone2_nav_schedule.c').read_bytes())
 if not default:
  engine=(src/'site_program.inc').read_text('utf8')
  if '--current' not in sys.argv and '--split' not in sys.argv:engine=engine.replace('    bisai_Liucheng(r);','''
     switch(scenario){
     case 0:bisai_Liucheng(r);break;
     case 1:jixiebi_yuanliaoqu();dipan_Sudu(80,100);dipan_Weizhi(1200,1200,90);jixiebi_cujiagongqu();jixiebi_zancunqu();dipan_Huicheng();break;
     case 2:jixiebi_yuanliaoqu();jixiebi_zancunqu();dipan_Huicheng();break;
     case 3:dipan_Gongwei(22);dipan_Gongwei(10);dipan_Gongwei(14);dipan_Huicheng();break;
     case 4:dipan_Weizhi(1200,300,r->previous);dipan_Huicheng();break;
     case 5:jixiebi_yuanliaoqu();jixiebi_maduo();dipan_Huicheng();break;
     case 6:jixiebi_yuanliaoqu();dipan_Huicheng();break;
     case 7:jixiebi_cujiagongqu();dipan_Huicheng();break;
     case 8:dipan_Weizhi(2000,0,0);dipan_Huicheng();break;
     case 9:dipan_Zhuanxiang(90);dipan_Huicheng();break;
     case 10:dipan_Zhuanxiang(45);dipan_Huicheng();break;
     case 11:dipan_Pingyi(0,0);dipan_Huicheng();break;
     case 12:dipan_Weizhi(1200,300,r->previous);dipan_Zhuanxiang(90);dipan_Zhuanxiang(90);dipan_Huicheng();break;
     }
  ''')
  (u/'site_program.inc').write_text('static int scenario;\n'+engine,'utf8')
 host=(v/'host.c').read_text('utf8')
 if default:
  host=host.replace('int main(', 'static int scenario;\nint main(').replace('t.site_step','0U').replace('site_acceleration','2500.0f')
 if default or '--current' in sys.argv or '--split' in sys.argv:
  host=host.replace('scenario<=12','scenario<=0')
 (u/'host.c').write_text(host,'utf8')
 flags='-std=c99 -O1 -ffunction-sections -fdata-sections -Wl,--gc-sections -I. -DAPP_CONTINUOUS_MAP_ENABLE=1 -DAPP_MAP_NAV_RESIDUAL_ENABLE=1 -DAPP_ZONE2_NAV_ENABLE=1 -DAPP_ZONE2_NAV_MOTION_ENABLE=1 -DAPP_ZONE2_RADAR_NAV_ENABLE=1 -DAPP_ZONE2_MISSION_ENABLE=1 -DAPP_ZONE2_CHASSIS_ONLY=0 -DAPP_ZONE2_LOCAL_ASTAR=1 -DAPP_MOTOR_OFFLINE_ONLY=0'.split()
 subprocess.run(['gcc',*flags,'-I'+str(p/'CHASSIS/HARDWARE/RADAR_V6'),*[f.name for f in u.glob('*.c')],'-o','host.exe'],cwd=u,check=True)
 subprocess.run([u/'host.exe'],cwd=u,check=True)

