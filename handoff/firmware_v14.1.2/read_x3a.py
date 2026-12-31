"""Read a saved monitor file only. No hardware access."""
import sys,json
from pathlib import Path
def status(rc,flags):
    if rc!=1:return {0:'未记录失败',4:'发送失败',5:'应答超时',6:'同命令坏帧后未收到有效帧'}.get(rc,'交换结果 '+str(rc))
    labels=[]
    if not flags&1:labels.append('未使能')
    if flags&4:labels.append('堵转状态')
    if flags&8:labels.append('堵转保护')
    if not labels:labels.append('状态检查通过')
    labels.append('驱动到位' if flags&2 else '到位位为0')
    return '0x%02X '%flags+'、'.join(labels)
def report(path):
    rows={}
    with Path(path).open(encoding='utf-8-sig') as f:
        for line in f:
            r=json.loads(line)
            a=r.get('g_ring_x3a')
            if not a or not a['action'] or not a['attempts']:continue
            if a['attempts']>=rows.get(a['action'],{}).get('attempts',0):rows[a['action']]=a
    if not rows:print('没有 V14.1 色环 0x3A 查询记录，旧日志无法补出原始状态。')
    for i,a in sorted(rows.items()):
        print('\n第%d次色环动作  环%d  已观测通过%d/%d  目标%.3f mm  最近%.3f mm'%(i,a['ring'],a['ok'],a['attempts'],a['target'],a['last_x']))
        for k,title in [('first','首次失败'),('last','最近查询')]:
            if a[k+'_rc']:print(title,a[k+'_ms'],'ms',status(a[k+'_rc'],a[k+'_flags']),'X %.3f mm'%a[k+'_x'])
        print('发送失败 {tx_fail}  无应答 {timeout}  坏帧后未成功 {malformed}  坏帧总数 {bad_frames}  其他帧 {other_frames}'.format(**a))
        print('未使能 {disabled}  堵转位 {stall}  保护位 {protection}  末次合格 {last_ok_ms} ms'.format(**a))
    print('按动作保留观测到的最大计数。动作切换可能漏采，状态通过不代表已经放爪。')
if __name__=='__main__':
    report(sys.argv[1] if len(sys.argv)>1 else input('把单个 jsonl 文件拖入窗口并回车 ').strip().strip('"'))
