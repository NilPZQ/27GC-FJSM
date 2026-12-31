from pathlib import Path
from datetime import datetime
import argparse, json, hashlib, time, struct
from elftools.elf.elffile import ELFFile
from pyocd.core.helpers import ConnectHelper
from pyocd.coresight.ap import AccessPort, APv1Address
from pyocd.probe.debug_probe import DebugProbe
from pyocd.core.session import Session
from pyocd.probe.cmsis_dap_probe import CMSISDAPProbe
base=Path(__file__).resolve().parent
base=base.parent.parent
fw=Path(__file__).resolve().parent.parent
parser=argparse.ArgumentParser()
parser.add_argument('--check-only',action='store_true')
parser.add_argument('--snapshot',action='store_true')
parser.add_argument('--untouched',action='store_true')
args=parser.parse_args()
key='Vehicle_Integrated'
files={ext:fw/(key+'-v14.1.2.'+ext) for ext in ['bin','axf']}
for ext,p in files.items():assert hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.name in (fw/'SHA256.txt').read_text(encoding='utf8').splitlines()
image=files['bin'].read_bytes()
fields='g_ring_x_rebound g_source_cycle_due_tick g_source_cycle_piece_ms g_source_cycle_start_lag_ms g_source_cycle_start_delay_ms g_source_cycle_grip_command_ms g_source_cycle_planned_region g_tray_speed_diag g_ring_z_diag g_ring_x_diag g_tray_last_fail_ms g_ring_last_fail_ms sc_valid sc_target_color sc_target_ready sc_continuous sc_frame_age sc_rx_tick sc_frame sc_gate sc_stop_age g_source_cycle_colors g_source_plan_ready g_source_cycle_rejected g_source_cycle_rx_bad sc_colors sc_plan_item sc_plan_run g_source_cycle_run g_low_request g_it_state g_tray_pick_count g_tray_pick_ms g_ring_wait_count g_ring_wait_ms g_ring_wait_timeout g_zone2_return_area_result g_lift_exchange_first_result s_cold_status_retry g_chassis_auto_fault_diagnostic g_can_poll_flags g_can_poll_result g_can_poll_protect_mask g_motion_diag_fault_latched g_motion_auto_stop_state s_guard_grace_tick s_vm_enable_count s_status s_status_tick s_nav s_fault_diagnostic_valid g_motion_auto_stop_cut_vm g_motion_auto_stop_cause g_motion_speed_fresh_mask g_motion_position_fresh_mask g_motion_diag_monitor_armed g_wheel_test_active g_wheel_test_cut_vm s_can_requested s_can_was_ready g_can_guard_bad_nodes s_vm_requested g_vm_test_request g_can_poll_tick g_can_poll_count g_can_poll_valid_mask g_zone2_qr_cross_ms g_zone2_qr_cross_speed_mm_s g_chassis_auto_driver_rpm g_chassis_auto_io_result g_chassis_auto_last_address g_hwt_cal_result g_hwt_cal_state g_hwt_cal_status_raw g_hwt_cal_reply_count g_hwt_cal_status_reply g_hwt_cal_cause g_hwt_cal_mode g_hwt_cal_start_tx_result g_hwt_cal_end_tx_result g_boot_hwt_cal_state g_hwt_valid_mask g_hwt_angle_age_ms g_hwt_rate_age_ms g_hwt_bias_reject g_hwt_wz_dps g_hwt_rate_bias_dps g_reset_flags s_calibration_reused g_hwt_version_result g_pixel_trace g_visual_clearance_conflicts g_ring_review g_chassis_auto_cause g_chassis_auto_state g_can_guard_cause g_chassis_auto_cut_vm g_lift_ruler_state g_x_home_samples g_hwt_bias_ready g_hwt_bias_samples g_hwt_yaw_drift_dps g_group_extension_state g_group_extension_cause g_eh_first_detail g_startup_first_detail g_eh_first_reason g_eh_first_step g_eh_first_command g_eh_first_exchange g_eh_first_tick g_extension_hold_samples g_extension_hold_confirmed g_extension_hold_ready_tick g_startup_group_fault g_startup_axes_state g_lift_ruler_rejected g_eh_speed_rpm v9_zone v9_ready v9_revision v9_committed v9_error v9_count v9_locked v9_last_query v9_head v9_tail v9_page v9_saved_x v9_saved_y v901_drive_batches v901_wait_batches v901_refused v901_last_seq v9_observation v9_cancel v9_cmd g_uart6_rx_errors g_radar_zone_selected s_live_map_heading_deg g_dm_posvel_latched_speed_deg_s g_dm_point_latched_deg g_vehicle_lift_current_deg g_storage_blocked_axis g_storage_short_steps g_storage_clearance_passes g_arm_lift_speed_raw g_stage3_item g_stage3_cycle_mode g_stage3_right_um g_stage3_forward_um g_hold_reason g_hold_address g_hold_flags g_hold_speed_rpm g_hold_retries g_low_wheel_hold_result g_low_wheel_hold_stage g_low_wheel_hold_cycle g_low_wheel_hold_ready g_wheel_diag_attempt_mask g_wheel_diag_ack g_vsp_prepare_nonzero g_vsp_prepare_miss g_source_parallel_sync_tick s_station_sample s_station_body s_station_xy_grade g_source_align_rejected g_zone2_vision_handoff_ms g_stage3_body_steps g_stage3_vision_reason g_source_pick_z_confirm g_zone2_health_first g_radar_zone_ready g_stage3_fast_place_tick g_stage3_fast_recover_tick g_stage3_fast_timing_mask g_stage3_rx g_stage3_yaw_mdeg g_stage3_error_norm_um g_low_pregrip_ms g_low_release_pulse_tick g_zone2_station_remaining_mm g_source_parallel_poll_first g_vsp_watch_fault_sequence s_schedule g_can_guard_ready g_radar_servo_pulse_us g_radar_clear_done_ms g_radar_grid_command_ms g_radar_scan_submit_result g_radar_grid_result competition_scan_attempts link_ready published_status competition_scan_recovery g_hwt_yaw_deg g_odometry_pose_heading_deg g_radar_scan_first_error g_low_return_cache_ms g_low_return_sync_ms g_low_region g_low_grip_command_ms g_low_accepted_sequence g_source_parallel_state g_source_parallel_cause g_source_parallel_started_mask g_source_parallel_done_mask g_dm_jog_first_fault g_vsp_watch_fault xTickCount g_start_key_count g_boot_app_init_done g_safety_ready g_can_test_result g_zone2_phase g_zone2_completed_legs g_zone2_fault g_zone2_first_fault_reason g_zone2_first_fault_ms g_zone2_first_fault_path_error g_zone2_reference_fault_line g_safety_fault g_rtos_fault g_can_ctrl_fault_latched g_chassis_auto_active g_startup_axes_cause g_startup_axes_state g_low_state g_low_phase g_low_fault g_source_cycle_state g_source_cycle_fault g_source_cycle_item g_source_cycle_pose g_source_cycle_rx g_source_parallel_stop_mask g_stage3_state g_stage3_phase g_stage3_fault g_stage3_placed_count g_stage3_recovered_count g_source_body_step_reason g_it_cause g_lift_ruler_cause s_vm_command_active g_source_side_broadcast_failure g_source_side_stage_failed_wheel g_source_side_unsent_stop_mask rm_status g_zone2_mission_trace'.split()
fields=list(dict.fromkeys(fields+'g_pixel_ready_ms pixel_clock_running pixel_clock_ms g_region_approach_turn_ms g_region_prepare_started_ms g_region_x_ready_ms g_region_dispatch_area g_it_action g_it_state g_it_request g_it_dm_deg g_source_cycle_run g_source_cycle_prep g_source_cycle_tx g_stage3_run g_stage3_pose g_stage3_tx rm_observe_ticket rm_observe_stamp rm_preturn g_dm_can2_logical_position_deg g_dm_posvel_holding s_stall_pending s_stall_confirmed g_startup_extension_current_deg g_extension_home_reference_deg g_low_wheel_hold_request'.split()))
fields += 'g_ring_x3a v9_input_seen v9_pc_ready low_pick_depth g_low_actual_pick_depth_pulses'.split()
fields=list(dict.fromkeys(fields))
symbols={}
with files['axf'].open('rb') as f:
 elf=ELFFile(f)
 seg=[s for s in elf.iter_segments() if s['p_type']=='PT_LOAD' and 0x08000000<=s['p_paddr']<0x08100000 and s['p_filesz']]
 assert len(seg)==1 and seg[0]['p_paddr']==0x08000000 and seg[0].data()==image
 for s in elf.get_section_by_name('.symtab').iter_symbols():
  if s.name not in fields or not s['st_size']: continue
  item=(int(s['st_value']),(28 if s.name=='s_schedule' else int(s['st_size'])))
  assert s.name not in symbols or symbols[s.name]==item,s.name
  symbols[s.name]=item
print('absent',set(fields)-set(symbols));assert set(fields)==set(symbols),set(fields)-set(symbols)
blocks=[]
for addr,size in sorted(symbols.values()):
 lo,hi=addr&~3,(addr+size+3)&~3
 assert 0x10000000<=lo<hi<=0x10010000 or 0x20000000<=lo<hi<=0x20020000
 if blocks and 0<=lo-blocks[-1][1]<=28 and hi-blocks[-1][0]<512:blocks[-1]=(blocks[-1][0],hi)
 else:blocks.append((lo,hi))
if __import__('os').getenv('SYMBOLS_ONLY'):raise SystemExit
opts={'cmsis_dap.libusb_backend':'libusb_package','cmsis_dap.prefer_v1':True,'no_config':True}
transport_options=Session(None,options=opts)
session=ConnectHelper.session_with_chosen_probe(blocking=False,options=opts,unique_id='2df771c4',target_override='cortex_m',connect_mode='attach',auto_open=False,auto_unlock=False,resume_on_disconnect=False,no_config=True,frequency=1000000)
if session is None: raise RuntimeError('CMSIS-DAP 2df771c4 unavailable')
def emit(tag,value):print(tag+' '+json.dumps(value,ensure_ascii=True),flush=True)
try:
 session.open(init_board=False)
 dp=session.target.dp
 dp.connect(DebugProbe.Protocol.SWD)
 ap=AccessPort.create(dp,APv1Address(0))
 device=ap.read32(0xe0042000)
 if device&0xfff!=0x413 or ap.read32(0xe000edf0)&(1<<17):raise RuntimeError('Unexpected device or halted core')
 observed=hashlib.sha256(); mismatch=None
 for i in range(0,len(image),4096):
  wanted=image[i:i+4096]
  got=bytes(ap.read_memory_block8(0x08000000+i,len(wanted)))
  observed.update(got)
  if mismatch is None and got!=wanted:mismatch=i+next(j for j,pair in enumerate(zip(got,wanted)) if pair[0]!=pair[1])
 if mismatch is not None:raise RuntimeError(f'Flash mismatch at 0x{0x08000000+mismatch:08x}; read SHA256={observed.hexdigest()}')
 emit('FLASH_OK',dict(bytes=len(image),sha256=observed.hexdigest()))
 if args.check_only:raise SystemExit(0)
 path=base/f'run-{datetime.now():%Y%m%d-%H%M%S-%f}.jsonl'
 emit('WATCH_LOG',str(path))
 focus='g_chassis_auto_fault_diagnostic g_can_poll_flags g_can_poll_result g_can_poll_protect_mask g_motion_diag_fault_latched g_motion_auto_stop_state s_guard_grace_tick s_vm_enable_count s_status s_status_tick s_nav s_fault_diagnostic_valid g_motion_auto_stop_cut_vm g_motion_auto_stop_cause g_motion_speed_fresh_mask g_motion_position_fresh_mask g_motion_diag_monitor_armed g_wheel_test_active g_wheel_test_cut_vm s_can_requested s_can_was_ready g_can_guard_bad_nodes s_vm_requested g_vm_test_request g_can_poll_tick g_can_poll_count g_can_poll_valid_mask g_zone2_qr_cross_ms g_zone2_qr_cross_speed_mm_s g_chassis_auto_driver_rpm g_chassis_auto_io_result g_chassis_auto_last_address g_chassis_auto_state g_chassis_auto_cause g_chassis_auto_cut_vm g_chassis_auto_active g_can_guard_ready g_can_guard_cause g_safety_fault g_safety_ready g_rtos_fault g_can_ctrl_fault_latched s_vm_command_active g_zone2_health_first g_start_key_count g_zone2_mission_trace xTickCount g_zone2_phase g_zone2_fault g_zone2_first_fault_ms'.split()
 def scan(fast=False):
  row={'scan_begin':ap.read32(symbols['xTickCount'][0])}
  for lo,hi in blocks:
   if fast and not any(lo<=symbols[n][0]<hi for n in focus):continue
   raw=bytes(ap.read_memory_block8(lo,hi-lo))
   for n,(a,k) in symbols.items():
    if not lo<=a or a+k>hi:continue
    val=raw[a-lo:a-lo+k]
    if n=='g_ring_x3a':
     keys='first_ms first_rc first_flags first_x last_ms last_rc last_flags last_x target attempts ok tx_fail timeout malformed disabled stall protection bad_frames other_frames last_ok_ms action ring'.split()
     row[n]=dict(zip(keys,struct.unpack('<HBBfHBBff11HBB',val)))
    elif n=='g_ring_x_rebound':row[n]=list(struct.iter_unpack('<2h',val))
    elif n in ('g_source_cycle_piece_ms','g_source_cycle_start_delay_ms','g_source_cycle_grip_command_ms'):row[n]=list(struct.unpack('<3I',val))
    elif n in ('g_tray_speed_diag','g_ring_z_diag','g_ring_x_diag'):row[n]=list(struct.iter_unpack('<16H',val))
    elif n=='g_tray_last_fail_ms':row[n]=list(struct.iter_unpack('<5H',val))
    elif n=='g_ring_last_fail_ms':row[n]=list(struct.iter_unpack('<10H',val))
    elif n in ('sc_colors','g_source_cycle_colors'):row[n]=list(struct.unpack('<3I',val))
    elif n=='g_tray_pick_ms':row[n]=list(struct.iter_unpack('<2I',val))
    elif n=='g_ring_wait_ms':row[n]=list(struct.unpack('<18I',val))
    elif n in ('g_pixel_ready_ms','g_visual_clearance_conflicts'):row[n]=list(struct.unpack('<6I',val))
    elif n in ('g_it_dm_deg','g_dm_can2_logical_position_deg','g_startup_extension_current_deg','g_extension_home_reference_deg'):row[n]=struct.unpack('<f',val)[0]
    elif n in ('g_eh_first_detail','g_startup_first_detail','g_startup_group_fault'):row[n]=list(struct.unpack('<'+'I'*(k//4),val))
    elif n in ('g_hwt_yaw_drift_dps','g_hwt_wz_dps','g_hwt_rate_bias_dps'):row[n]=struct.unpack('<f',val)[0]
    elif n=='g_chassis_auto_fault_diagnostic':row[n]=dict(zip('reason state io_result address command_age_ms status_mask speed_mask feedback_age_ms tick_ms target_decirpm measured_decirpm target_ack_ms speed_sample_ms reverse_samples'.split(),struct.unpack('<9I2i3I',val)))
    elif n in ('g_can_poll_flags','g_can_poll_result','g_can_poll_tick','g_can_poll_count','s_status','s_status_tick','g_zone2_qr_cross_ms','g_zone2_health_first','s_nav'):row[n]=list(struct.unpack('<'+'I'*(k//4),val))
    elif n in ('g_chassis_auto_driver_rpm','g_zone2_qr_cross_speed_mm_s'):row[n]=list(struct.unpack('<'+'f'*(k//4),val))
    elif n!='g_zone2_mission_trace' and k>4:row[n]=val.hex()
    elif n=='g_hold_speed_rpm':row[n]=list(struct.unpack('<4f',val))
    elif n in ('g_hold_flags','g_hold_retries','g_low_wheel_hold_result','g_wheel_diag_ack'):
     row[n]=list(struct.unpack('<'+'I'*(k//4),val))
    elif n=='s_station_sample':
     v=struct.unpack('<5I3i8h',val)
     row[n]=dict(tick=v[0],session=v[1],ticket=v[2],yaw_only=v[3],vision_ms=v[4],right_decimm=v[5],forward_decimm=v[6],yaw_centideg=v[7],command_raw=v[8:12],measured_decirpm=v[12:16])
    elif n=='s_station_body':
     v=struct.unpack('<I6f7I4h2I',val)
     row[n]=dict(phase=v[0],target_xy=v[3:5],nominal_yaw=v[5],target_yaw=v[6],stream=v[11],closing=v[12],heading_ready=v[-2],yaw_only=v[-1])
    elif n=='g_zone2_mission_trace':
     row['mission_hex']=val.hex();words=struct.unpack_from('<34I',val)
     row['trace']=dict(zip(('key_ms','scan_start_ms','scan_end_ms','return_ms','page1_ms','failure_ms'),words[:6]))
     row['trace']['navigation']=[list(words[i:i+2]) for i in range(6,22,2)]
     row['trace']['station']=[list(words[i:i+2]) for i in range(22,34,2)]
    elif n=='g_source_pick_z_confirm':
     row[n]=dict(zip(('sequence','first_ms','stop_ack_ms','end_ms','state','first_error_deg','last_error_deg'),struct.unpack('<5I2f',val)))
    elif n=='g_source_parallel_poll_first':
     row[n]=dict(zip('valid sequence run_id item kind axis node reason phase flags options position_tick position_cycle started_mask done_mask dm_state dm_result dm_first_fault dm_stop_result now_ms before current goal reply'.split(),struct.unpack('<20I3f8s',val)))
     row[n]['reply']=row[n]['reply'].hex()
    elif n in ('low_pick_depth','g_low_actual_pick_depth_pulses','s_live_map_heading_deg','g_dm_posvel_latched_speed_deg_s','g_dm_point_latched_deg','g_vehicle_lift_current_deg','g_hwt_yaw_deg','g_odometry_pose_heading_deg','g_zone2_station_remaining_mm'):row[n]=struct.unpack('<f',val)[0]
    elif n in ('g_radar_grid_result','g_radar_scan_first_error'):row[n]=val.hex()
    elif n in ('s_schedule','published_status','g_radar_servo_pulse_us','g_zone2_health_first'):row[n]=list(struct.unpack('<'+'I'*(k//4),val))
    elif n in ('g_stage3_right_um','g_stage3_forward_um'):row[n]=int.from_bytes(val,'little',signed=True)
    else:row[n]=int.from_bytes(val,'little')
  row['pc13']=(ap.read32(0x40020810)>>13)&1
  row['vm_pe2']=(ap.read32(0x40021014)>>2)&1
  row['halted']=bool(ap.read32(0xe000edf0)&(1<<17))
  row['scan_end']=ap.read32(symbols['xTickCount'][0])
  return row
 if args.snapshot:
  emit('BOARD_SNAPSHOT',scan())
  raise SystemExit(0)
 with path.open('x',encoding='utf-8',buffering=1) as f:
  def save(r): f.write(json.dumps(r,separators=(',',':'))+'\n')
  save(dict(type='header',target_writes=False,flash_sha256=observed.hexdigest(),flash_bytes=len(image),device_id=hex(device)))
  first,last,last_tick,last_state,press,finished=None,None,None,None,None,None
  stable=0
  ready=False
  start=time.monotonic()
  while time.monotonic()-start<900:
   wall=time.monotonic()
   r=scan(); save(dict(r,type='sample',time=datetime.now().astimezone().isoformat(),elapsed_s=wall-start))
   tick=r['xTickCount']; advance=(tick-last_tick)&0xffffffff if last_tick is not None else 1
   last_tick=tick
   standby=r['g_hwt_bias_ready'] and ((r['g_radar_zone_selected'] in (1,2) and not any(r[k] for k in ('v9_count','v9_committed','v9_revision','v9_locked','v9_input_seen','v9_pc_ready','v9_ready','v9_error')) and r['v9_head']==r['v9_tail']) if args.untouched else (r['v9_ready'] and r['v9_revision'] and not r['v9_error'] and r['v9_zone']==r['g_radar_zone_selected'])) and 0<advance<0x80000000 and all(r[k]==1 for k in ('pc13','g_boot_app_init_done','g_safety_ready','g_can_test_result','g_radar_zone_ready')) and not any(r[k] for k in ('g_start_key_count','g_zone2_phase','g_zone2_fault','g_safety_fault','g_rtos_fault','g_can_ctrl_fault_latched','g_chassis_auto_active','g_startup_axes_cause','g_it_cause','vm_pe2','s_vm_command_active','halted'))
   standby=standby and not r['g_chassis_auto_cause'] and not r['g_motion_diag_fault_latched'] and r['g_boot_hwt_cal_state']==2 and r['g_hwt_valid_mask']==3
   if not standby or (last is not None and wall-last>.50): first=None;stable=0
   if standby:
    if first is None:first=wall
    stable+=1
    if stable>=12 and wall-first>=2 and not ready:
     emit('WATCH_READY',dict(samples=stable,tick=tick));ready=True
   else:
    if ready and not r['g_start_key_count'] and press is None:emit('READY_LOST',dict(tick=tick))
    ready=False
   last=wall
   if r['g_start_key_count'] and press is None:
    press=r['trace']['key_ms'] or tick
    emit('WATCH_START',dict(tick=press))
   state=tuple(r[k] for k in ('g_start_key_count','g_zone2_phase','g_zone2_completed_legs','g_zone2_fault','g_low_fault','g_stage3_fault','g_boot_app_init_done','g_can_test_result','g_safety_ready','vm_pe2','pc13'))
   state+=tuple(r[k] for k in ('v9_count','v9_revision','v9_committed','v9_zone','v9_ready','v9_error','g_radar_zone_selected'))
   if state!=last_state:
    emit('WATCH_STATE',dict(key=state[0],phase=state[1],legs=state[2],fault=state[3],low_fault=state[4],stage3_fault=state[5],boot=state[6],can=state[7],safety=state[8],vm=state[9],pc13=state[10],tick=tick,manual=state[11:],nav=r['s_schedule'][0]));last_state=state
   if r['g_pixel_ready_ms']!=globals().get('prev_ready'):
    prev_ready=r['g_pixel_ready_ms'];emit('CLOCK',dict(tick=tick,ready=prev_ready,turn=r['g_region_approach_turn_ms'],observe=r['rm_observe_stamp']))
   reason=None
   if press is not None:
    if advance>0x80000000:reason='reset'
    elif r['halted']:reason='halted'
    elif r['g_zone2_fault'] or r['g_zone2_phase']==7:reason='fault'
    elif r['g_safety_fault'] or r['g_rtos_fault'] or r['g_can_ctrl_fault_latched']:reason='first_fault'
    elif r['g_zone2_phase']==13:reason='completed' if r['g_zone2_completed_legs']==8 else 'terminal_incomplete'
   if reason and finished is None:
    press=r['trace']['key_ms'] or press
    finish_tick=(r['trace']['return_ms'] if reason=='completed' else r['g_zone2_first_fault_ms'] or r['trace']['failure_ms']) or tick
    finished=dict(reason=reason,time_ms=(finish_tick-press)&0xffffffff if reason!='reset' else None,trace=r['trace'],phase=r['g_zone2_phase'],legs=r['g_zone2_completed_legs'],fault=r['g_zone2_fault'],first_fault=r['g_zone2_first_fault_reason'],low_fault=r['g_low_fault'],source_fault=r['g_source_cycle_fault'],stage3_fault=r['g_stage3_fault'],fault_line=r['g_zone2_reference_fault_line'])
    stop_at=wall if reason=='reset' else wall+3
    save(dict(finished,type='terminal'));emit('WATCH_TERMINAL',finished)
   if finished is not None and wall>=stop_at:break
   if press is not None and finished is None and 0 < (tick-press)&0xffffffff < 14000:
    for j in range(3):
     q=scan(True)
     save(dict(q,type='focus',time=datetime.now().astimezone().isoformat()))
     if q['g_zone2_fault'] or q['g_chassis_auto_cause'] or q['halted']:break
   time.sleep(max(0,.20-(time.monotonic()-wall)))
  save(dict(type='end',result=finished or dict(reason='timeout',started=press is not None),target_writes=False))
 emit('WATCH_END',finished or dict(reason='timeout',started=press is not None))
finally:
 session.close()









