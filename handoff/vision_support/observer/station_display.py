"""Display-only full-map labels; never admits a vision frame or sends UART."""
from PIL import Image, ImageDraw
import cv2
import numpy as np
from source_cycle_dashboard_20261115 import font

MODES={1:'原料区',2:'粗加工区',3:'暂存区 · 平放',4:'暂存区 · 码垛'}


def station_context(station, fresh, status=None):
    if not fresh:
        return ('等待主控工位状态' if station is None else '状态过期 · 识别暂停',
                '等待新鲜配对状态；不沿用旧工位动作')
    if station.mode==0:
        return '行驶 / 待机','等待下一工位；主控未提供目的地或完赛状态'
    name=MODES.get(station.mode,'未知工位')
    value=(lambda key:status.get(key)) if isinstance(status,dict) else (lambda key:getattr(status,key,None))
    details=[f'批次 {station.batch}',f'任务 {station.request}']
    for key,label in (('state','状态'),('item','item'),('phase','阶段'),('done','完成')):
        v=value(key)
        if v is not None:details.append(f'{label} {v}')
    state=value('state')
    source_states={0:'等待启动',1:'机构准备',2:'视觉对位',3:'底盘微调',4:'对位收尾',5:'对位完成',6:'物料观察',7:'抓取与放料',8:'本批软件动作完成',9:'主控任务已停止'}
    station_states={0:'等待启动',1:'机构准备',2:'视觉对位',3:'底盘微调',4:'对位后准备',5:'工位动作执行',6:'本批软件动作完成',7:'等待机械配置',9:'主控任务已停止'}
    label=(source_states if station.mode==1 else station_states).get(state)
    if label:name+=' · '+label
    return name,' · '.join(details)


def neutral(frame):
    canvas=np.full((400,960,3),(32,28,25),dtype=np.uint8)
    height,width=frame.shape[:2]
    scale=min(936/width,250/height)
    w,h=max(1,round(width*scale)),max(1,round(height*scale))
    x,y=12+(936-w)//2,92+(250-h)//2
    canvas[y:y+h,x:x+w]=cv2.resize(frame,(w,h),interpolation=cv2.INTER_AREA)
    return canvas


def decorate(views,title,detail):
    if views.shape[:2]!=(400,960):views=neutral(views)
    image=Image.fromarray(cv2.cvtColor(views.copy(),cv2.COLOR_BGR2RGB))
    draw=ImageDraw.Draw(image)
    draw.rectangle((0,0,959,79),fill=(25,28,32))
    draw.text((15,8),title,font=font(22),fill=(235,239,245))
    draw.text((15,45),detail,font=font(15),fill=(160,190,200))
    return cv2.cvtColor(np.asarray(image),cv2.COLOR_RGB2BGR)
