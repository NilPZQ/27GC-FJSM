"""One960px-wide window for the1024x768 Orange Pi desktop and laptop VNC."""
from functools import lru_cache
from pathlib import Path
import cv2
import numpy as np
from PIL import Image,ImageDraw,ImageFont

LABELS={0:'等待按键启动',1:'机构准备中',2:'视觉纠偏中',3:'底盘微调中',4:'纠偏收尾中',
        5:'纠偏完成',6:'观察物料',7:'抓取与放料中',8:'本轮动作完成',9:'已停止'}
COLOR_NAMES={1:'红',2:'黄',3:'蓝',4:'绿',5:'黑',6:'浅蓝'}
COLOR_BGR={1:(60,60,240),2:(0,225,255),3:(245,130,50),4:(80,220,80),5:(210,210,210),6:(255,220,110)}

def draw_pickup_geometry(frame,detection,config):
    """Geometry/colour only; legacy detector motion/ready is never rendered."""
    for name in ('workspace','left','right','down'):
        box=config.get('regions',{}).get(name)
        if not box:continue
        x,y,w,h=(int(box[k]) for k in ('x','y','width','height'))
        cv2.rectangle(frame,(x,y),(x+w,y+h),(135,155,165),2)
        cv2.putText(frame,name.upper(),(x+5,y+24),cv2.FONT_HERSHEY_SIMPLEX,.65,(200,210,220),2)
    for item in detection.get('regions',[]):
        colour=COLOR_BGR.get(item.get('color_id'),(220,220,220))
        box=item.get('bounding_box')
        if box:
            x,y,w,h=map(int,box);cv2.rectangle(frame,(x,y),(x+w,y+h),colour,3)
        x,y=int(item['center_x_px']),int(item['center_y_px'])
        cv2.drawMarker(frame,(x,y),colour,cv2.MARKER_CROSS,20,2)
        cv2.putText(frame,'C'+str(item.get('color_id','?')),(x+12,y-12),cv2.FONT_HERSHEY_SIMPLEX,.75,colour,2)
    return frame

def pickup_text(status,window,trigger,candidate):
    """Read actual current owner diagnostics; frame count alone is not ready."""
    state=status.get('state',0);item=status.get('item',0)
    colors=status.get('colors',[]);target=colors[item] if item<len(colors) else 0
    target_text=COLOR_NAMES.get(target,'—')
    rotation=(window or {}).get('first_rotation',{})
    first=rotation.get('rotation_gate_enabled',item==0)
    angle=(f"首件净角估计 {abs(rotation.get('observed_net_deg',0)):.0f}/{rotation.get('required_deg',0):g}°" if first else '后件无需转角')
    stable=(window or {}).get('stable_frames',0);needed=(trigger or {}).get('required_frames',3)
    threshold=(trigger or {}).get('near_stop_speed_px_s',25)
    if state==7:action='主控执行中，识别已暂停'
    elif state==8:action='本轮三件完成'
    elif state==6 and candidate is not None:
        action=('已见转动后提前停稳，可抓' if candidate.get('release_reason')==
                'observed_motion_stopped_before_45_three_fresh_frames' else '抓取观测条件满足')
    elif state in (2,4,5):action='提前观察中，尚不发抓取观测'
    elif state==6 and rotation.get('wait_new_motion'):action='本次停转超过1.5秒，等待下一次转动'
    elif state==6 and first:action=f"连续稳定 {(window or {}).get('continuous_stable_ms',0)}/1000ms，或蜂鸣前转满30°后停稳"
    elif state==6:action='等待有效连续停稳图像'
    else:action=LABELS.get(state,'等待机器人')
    if state in (7,8):return f'目标 {target_text} · {action}',''
    witness=('已见转动' if rotation.get('observed_motion') else '尚未见转动') if first else '后件'
    return f'目标 {target_text} · {angle}',f'{witness} · 停稳 {stable}/{needed}帧 · {action}'

@lru_cache(maxsize=4)
def font(size):
    for path in ('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
                 '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc','C:/Windows/Fonts/msyh.ttc'):
        if Path(path).is_file():return ImageFont.truetype(path,size)
    return ImageFont.load_default()

def compose(alignment,pickup,status,*,active,body=None,observe_motion=False,learning=False,preview_only=False,initial_rotation=None,pickup_window=None,trigger_info=None,candidate=None):
    canvas=np.full((400,960,3),(32,28,25),dtype=np.uint8)
    for x,image in ((12,alignment),(486,pickup)):
        canvas[82:342,x:x+462]=cv2.resize(image,(462,260),interpolation=cv2.INTER_AREA)
    image=Image.fromarray(cv2.cvtColor(canvas,cv2.COLOR_BGR2RGB));draw=ImageDraw.Draw(image)
    white=(235,239,245);muted=(160,175,190);accent=(86,205,190)
    title=LABELS.get(status['state'],'等待机器人') if active else '等待机器人连接'
    if learning:title='学习转盘运动：先观察一圈'
    if active and status.get('scheduled'):title='等待物料进入抓取时刻'
    if body is not None and body.get('observation_valid') is False:title='等待有效盘缘图像'
    if active and status['state']==2 and body is None:title='正在重新寻找真实外圆'
    if active and status['state']==6 and initial_rotation and initial_rotation.get('rotation_gate_enabled',True):
        if not initial_rotation.get('observed_motion'):
            title=f"等待首件实际转动 · 观察目标 {initial_rotation['required_deg']:g}°"
        elif not initial_rotation['ready']:
            title='首件已见转动，3帧停稳可抓' if candidate is not None else '首件已见转动，等待3帧停稳'
    if preview_only:title='盘缘诊断预览：未发送纠偏量'
    draw.text((15,10),title,font=font(23),fill=white)
    draw.text((16,49),'视觉纠偏',font=font(20),fill=accent)
    draw.text((490,49),'物料抓取',font=font(20),fill=accent)
    progress=f"动作进度 {status['item']}/3" if active else '动作尚未启动'
    draw.text((700,15),progress,font=font(18),fill=muted)
    error=f"纠偏误差 {body['error_norm_mm']:.1f} / 5.0 mm" if body else '底盘按原料盘边缘定位'
    if body is not None and body.get('observation_valid') is False:error=f"无效拟合：{body['fit_rms_px']:.1f} px，等待新图"
    draw.text((16,356),error,font=font(17),fill=muted)
    detail,trigger_line=pickup_text(status or {},pickup_window,trigger_info,candidate)
    if not active:detail='等待新鲜主控状态';trigger_line='当前抓取状态未知'
    if observe_motion:trigger_line='仅采集转盘运动，不发送抓取观测'
    if preview_only:trigger_line='预览模式，不发送纠偏或抓取观测'
    draw.text((490,350),detail,font=font(16),fill=white)
    draw.text((490,375),trigger_line,font=font(13),fill=muted)
    return cv2.cvtColor(np.asarray(image),cv2.COLOR_RGB2BGR)
