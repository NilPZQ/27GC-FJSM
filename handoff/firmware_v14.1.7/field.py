"""Offline field checks and Keil rebuild. Python 3.9+ standard library only."""
import datetime, hashlib, os, re, shutil, subprocess, sys
from pathlib import Path
root=Path(__file__).resolve().parent
pr=root/'3.stm32f407工程'
user=pr/'USER'
def require(ok,msg):
    if not ok: raise ValueError(msg)
def clean(f):
    s=f.read_text('utf-8-sig')
    return re.sub(r'/\*.*?\*/|//[^\n]*','',s,flags=re.S)
def scalar(s):
    s=s.strip().strip('()').rstrip('uUfF')
    require(re.fullmatch(r'-?(?:\d+(?:\.\d*)?|\.\d+)',s),'请使用普通十进制数字 '+s)
    return float(s)
def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()
def check_script(src,name):
    print('检查路线',name)
    m=re.search(r'\b'+name+r'\s*\([^)]*\)\s*\{([^{}]*)\}',src,re.S)
    require(m,'找不到 '+name)
    batch,loaded,rough,n,home=0,False,False,0,False
    for line in m[1].strip().splitlines():
        line=line.strip()
        if not line:continue
        require(not home,'回程后不能再追加动作')
        call=re.fullmatch(r'(\w+)\s*\(([^()]*)\)\s*;',line)
        require(call,'每行只写一个调用，检查分号和括号 '+line)
        k=call[1]
        args=[scalar(v) for v in call[2].split(',')] if call[2].strip() else []
        require(len(args)=={'dipan_Sudu':2,'dipan_Weizhi':3,'dipan_Gongwei':1,'dipan_Pingyi':2,'dipan_Zhuanxiang':1}.get(k,0),'参数数量错误 '+line)
        if k=='dipan_Sudu':
            v,a=args
            require(0<v<=200 and 0<a<=30000,'速度范围或加速度输入错误 '+line)
            print('    请求 %.1f cm/s，%.1f cm/s²，底层仍会限幅'%(v,a))
            continue
        n+=1
        if k=='jixiebi_yuanliaoqu':
            require(not loaded and batch<2 and (batch or n==1),'先清空载台，第一批须从扫码取料开始')
            batch+=1
            loaded,rough=True,False
        elif k=='jixiebi_cujiagongqu':
            require(loaded and not rough,'粗加工需要一批尚未加工的物料')
            rough=True
        elif k in ['jixiebi_zancunqu','jixiebi_maduo']:
            require(loaded and batch==(1 if k=='jixiebi_zancunqu' else 2),'第一批平放、第二批码垛，禁止空放')
            loaded=False
        elif k=='dipan_Weizhi':
            x,y,z=args
            require(z in [-180,-90,0,90,180],'控制器支持直角朝向')
            a,b=val('VEHICLE_BODY_LENGTH_MM')/2,val('VEHICLE_BODY_WIDTH_MM')/2
            if abs(z)==90:a,b=b,a
            require(a<=x<=2400-a and b<=y<=2400-b,'点位车身越界 '+line)
        elif k=='dipan_Pingyi':
            require(any(args) and max(map(abs,args))<2400,'平移量不能为零或越过整个场地 '+line)
        elif k=='dipan_Zhuanxiang':
            require(args[0] in (-90,90),'单次转角只能是 90 或 -90 '+line)
        elif k=='dipan_Gongwei':
            require(args[0] in (10,14,22),'工位号应为 10、14、22')
        elif k=='dipan_Huicheng':
            require(not loaded and n>1,'禁止空流程或仍载料就回程')
            home=True
        else:raise ValueError('未知动作 '+k)
        print('%02d  %s'%(n,line))
    require(home and n<=255,'末行应为 dipan_Huicheng(); 且动作总数不超过 255')
def val(k):
    return scalar(defs[k])
def check():
    global defs
    defs={}
    files=sorted(user.glob('0[1-6]_*.h'))
    for f in files:
        for k,v in re.findall(r'^#define[ \t]+(\w+)[ \t]+(.+)$',clean(f),re.M):
            require(k not in defs,'重复参数 '+k)
            defs[k]=v.strip()
    require(val('SITE_KEY_EMPTY_MAP') in (0,1),'空场开关应为 0 或 1')
    require(val('ZONE2_QR_STRAIGHT_STOP') in (0,1),'直线扫码开关只填 0 或 1')
    if val('ZONE2_QR_STRAIGHT_STOP'): print('直线到扫码点停车，停稳且任务码有效后继续，弯道和折返按原流程')
    else: print('直线贯穿扫码 %.1f cm/s，公共扫码参考 %.1f cm/s'%(val('ZONE2_QR_STRAIGHT_SPEED_MM_S')/10,val('ZONE2_QR_SPEED_MM_S')/10))
    print('未触屏直接按键  '+('默认空场，有障碍须先录图确认！' if val('SITE_KEY_EMPTY_MAP') else '仍须先提交地图'))
    require(val('VEHICLE_PICKUP_CLAMP_TO_LIFT_MS')==100,'保持闭爪后 100 ms')
    require(val('SOURCE_LIFT_PULSES_PER_MM')==400,'标定变化须另行核验')
    z0,z1,z2=[val('SITE_RAW_'+k+'_Z_MM') for k in ('0','1','LOW')]
    require(10<=min(z0,z1) and max(z0,z1)<=z2<=205,'原料下探需在 10 到 205 mm，且两侧不得深于下部')
    require(8<=val('VEHICLE_STAGE3_STANDALONE_PICK_PULSES')/400+val('SITE_TRAY_OFFSET_MM')<=205,'取槽深度错误')
    for prefix,title in [('CU_FANG','粗加工放置'),('CU_HUI','粗加工回取'),('PING','暂存平放'),('DUI','暂存码垛')]:
        keys=['SITE_'+prefix+'_'+k for k in ('YAW','X_MM','Z_MM')]
        rows=[]
        for j,key in enumerate(keys):
            raw=defs[key]
            require((raw.startswith('{') and raw.endswith('}')) if j!=2 else not ('{' in raw or '}' in raw),key+' 检查大括号，Z 行不加括号')
            row=[scalar(x) for x in raw.strip('{}').split(',')]
            require(len(row)==3 and all([0,0,8][j]<=x<=[270,170,205][j] for x in row),key+' 三列参数有误')
            rows.append(row)
        for n,(yaw,x,z) in enumerate(zip(*rows),1):
            print('%s 环%d  4310 %.4f°  伸出 %.4f mm  下探 %.3f mm'%(title,n,yaw,x,z))
    for k in ['VEHICLE_STAGE3_STANDALONE_OBSERVE_DEG','VEHICLE_STAGE3_STORAGE_OBSERVE_DEG']:
        require(0<=val(k)<=270,k+' 观察角超范围')
    require(val('VEHICLE_RING_SETTLE_LIMIT_MS')==1500,'本版保留色环 1500 ms')
    require(val('SITE_SPLIT_START') in (0,1),'分区开关填 0 或 1')
    require(0<=val('SITE_SLOT_1')<val('SITE_SLOT_2')<val('SITE_SLOT_3')<=270,'槽盘角度或顺序错误')
    for k in ['VEHICLE_GRIP_CLOSE_DEG','VEHICLE_GRIP_OPEN_DEG','SOURCE_PREGRIP_DEG','S3_TASK_RELEASE_DEG','S3_TASK_PRECLOSE_DEG','S3_TASK_OPEN_DEG']:
        require(0<=val(k)<=180,k+' 超出角度范围')
    for k in ['REF_ACCEL','REF_JERK','LONG_LINE_SPEED','VEHICLE_STRAIGHT_LATERAL_MM_S','VEHICLE_STRAIGHT_LONGITUDINAL_MM_S','SITE_PIXEL_SPEED','VEHICLE_SOURCE_PIXEL_GAIN','SITE_RING_GAIN']:
        require(val(k)>0,k+' 必须为正')
    for k,s in defs.items():
        if s.startswith('{'):
            values=[scalar(x) for x in s.strip('{}').split(',')]
            require(len(values)==3,k+' 应为 3 列')
            if 'YAW' in k: require(all(0<=x<=270 for x in values),k+' 角度不在范围内')
            if k in ('SITE_SOURCE_X','VEHICLE_STAGE3_STANDALONE_RING_X_MM'):require(all(0<=x<=170 for x in values),k+' 伸缩超范围')
            if k=='SITE_SOURCE_X':require(values[2]==0,'下部伸缩固定 0 mm')
            if k=='SITE_SOURCE_YAW':require(values[2]==180,'下部偏航固定 180°')
            if k.endswith('PULSES'):require(all(3200<=x<=82000 for x in values),k+' 色环脉冲超范围')
    for k,expected in [('START1',4),('START2',0),('RAW',14),('COARSE',10),('STORAGE',22)]:
        x,y=[val('FIELD_'+k+'_'+axis+'_MM') for axis in 'XY']
        r,c=int(y//480),int(x//480)
        require(0<=x<2400 and 0<=y<2400 and expected==5*r+(4-c if r%2 else c),k+' 停车点跨格')
    for zone in (1,2):
        print('区%d 回程中心 (%.2f, %.2f) mm'%(zone,val('FIELD_RETURN%d_X_MM'%zone),val('FIELD_RETURN%d_Y_MM'%zone)))
    print('原料 0/1/下部 %.3f / %.3f / %.3f mm，取槽 %.3f mm，夹紧 %.1f°，保持 100 ms'%(z0,z1,z2,val('VEHICLE_STAGE3_STANDALONE_PICK_PULSES')/400+val('SITE_TRAY_OFFSET_MM'),val('VEHICLE_GRIP_CLOSE_DEG')))
    require(val('SITE_USE_SCRIPT') in (0,1),'编排开关应为 0 或 1')
    if val('SITE_USE_SCRIPT'):
        names=['bisai_Qidian1','bisai_Qidian2'] if val('SITE_SPLIT_START') else ['bisai_Liucheng']
        for name in names:check_script(clean(user/'03_bianpai.h'),name)
    else: print('V14.1.7 默认自动八段。03 中的手写动作暂不执行。')
    grip=pr/'HARDWARE/GRIPPER/gripper.c'
    cfg=clean(grip)
    home,opened=[scalar(re.search(r'^#define[ \t]+GRIPPER_'+k+r'_DEG[ \t]+(\S+)',cfg,re.M)[1]) for k in ('HOME','OPEN')]
    gain=(opened-home)/70
    print('夹爪收拢 %.2f  原料张开 %.2f  有符号比例 %.4f'%(home,opened,gain))
    if not gain: print('注意：两点相同，无法标定，请勿下载。')
    for label,x in [('上电',73),('原料张开',val('VEHICLE_GRIP_OPEN_DEG')),('原料预夹',val('SOURCE_PREGRIP_DEG')),('统一夹紧',val('VEHICLE_GRIP_CLOSE_DEG')),('入槽松爪',85),('色环张开',val('S3_TASK_OPEN_DEG')),('色环预夹',val('S3_TASK_PRECLOSE_DEG')),('色环松爪',val('S3_TASK_RELEASE_DEG'))]:
        y=home+(x-73)*gain
        print('%s %.2f -> %.2f° %s'%(label,x,y,'' if 0<=y<=180 else '超出驱动范围，请勿下载'))
    carrier=pr/'HARDWARE/CARRIER/carrier_pwm.c'
    offset=scalar(re.search(r'^#define[ \t]+CARRIER_OFFSET_DEG[ \t]+(\S+)',cfg,re.M)[1])
    slots=[val('SITE_SLOT_'+str(i)) for i in (1,2,3)]
    travel=[x+60 if x<=210 else x-60 for x in slots]
    require(0<=offset<=30 and max(slots+travel)+offset<=270,'转盘偏移超出可用范围，核对 gripper.c 和三槽角度')
    print('转盘总偏移 %.2f°，俯视增大逆时针，减小顺时针'%offset)
    for title,angles in [('取放',slots),('行驶',travel)]:
        print(title+'指令角（度） '+' / '.join('%.2f'%(x+offset) for x in angles))
    return files+[grip,carrier]
def build(files):
    keil=Path(os.environ.get('KEIL_ROOT',r'C:\Keil_v5'))
    uv=keil/'UV4/UV4.exe'
    elf=keil/'ARM/ARMCC/bin/fromelf.exe'
    require(uv.is_file() and elf.is_file(),'找不到 Keil ARMCC 5。请设置 KEIL_ROOT 或用 Keil 手工重编。')
    name='Vehicle_Integrated'
    out=root/'field_builds'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    out.mkdir(parents=True)
    for f in files+[user/'vehicle_parameters.h']:shutil.copy2(f,out/f.name)
    print('现场构建目录',out,flush=True)
    log=out/'rebuild.log'
    start=datetime.datetime.now().timestamp()
    code=subprocess.run([uv,'-j0','-r','gongxun-f407.uvprojx','-t',name,'-o',log],cwd=pr,creationflags=subprocess.CREATE_NO_WINDOW).returncode
    axf=pr/'Objects'/name/(name+'.axf')
    require(code==0 and log.exists() and b'0 Error(s), 0 Warning(s)' in log.read_bytes() and axf.is_file() and axf.stat().st_mtime>=start-2,'未得到本次零错误零警告的 AXF，请检查日志，勿用旧 HEX')
    require(all(sha(f)==sha(out/f.name) for f in files+[user/'vehicle_parameters.h']),'编译中参数有变化，请重编')
    shutil.copy2(axf,out/axf.name)
    for ext,flag in [('hex','--i32combined'),('bin','--bin')]:
        subprocess.run([elf,flag,'--output',out/(name+'.'+ext),out/axf.name],check=True)
    (out/'SHA256.txt').write_text(''.join(sha(f)+'  '+f.name+'\n' for f in sorted(out.glob('Vehicle_*'))),'ascii')
    print('仅构建，未下载。新 HEX',out/(name+'.hex'))
    print(sha(out/(name+'.hex')))
if __name__=='__main__':
    try:
        files=check()
        if '--build' in sys.argv:build(files)
        elif '--route' in sys.argv:
            require(shutil.which('gcc'),'路线试算需要事先装好的 MinGW GCC')
            subprocess.run([sys.executable,'-B',root/'validation/routes.py','--current' if val('SITE_USE_SCRIPT') else '--default'],check=True)
    except Exception as exc:
        print('检查或构建未通过',exc)
        sys.exit(1)

