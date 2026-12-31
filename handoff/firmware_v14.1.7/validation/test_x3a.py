"""Host injection of the actual receive loop and the ring checker, no CAN device."""
from pathlib import Path
import subprocess,tempfile
p=Path(__file__).resolve().parents[1]/'3.stm32f407工程/CHASSIS'
can=(p/'SYSTEM/CAN/can.c').read_text('latin1')
ring=(p/'USER/integration10_complete.inc').read_text('utf8')
src=r"""
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
typedef uint32_t TickType_t;
typedef struct{uint32_t ExtId,IDE,RTR,DLC;uint8_t Data[8];} CanTxMsg,CanRxMsg;
typedef struct{unsigned tx_ms,tx_complete,mailbox_accepted,reply_ms;} CAN1_EmmSpeedReceipt;
enum{CAN1,CAN_FIFO0,CAN_Id_Extended,CAN_RTR_Data,CAN_TxStatus_NoMailBox,CAN_TxStatus_Ok,CAN_TxStatus_Failed,CAN1_TIMING_WINDOW,CAN1_NAV_COMPLETION_MS};
enum{CAN1_SINGLE_TX_WAIT_MS=20,CAN1_SINGLE_REPLY_WAIT_MS=30};
static unsigned now,frames,head,tx_count,tx_fail,release,blocks;
static CanRxMsg fifo[5],g_can_ctrl_trace_last_rx,s_rx;
static unsigned s_can1_normal_ready=1,s_can_ctrl_trace_active,g_can_ctrl_trace_flush_count,
g_startup_extension_home_notice,g_can_ctrl_trace_phase,g_can_ctrl_trace_tx_ms,
s_can_ctrl_trace_tick,g_can_ctrl_trace_rx_count,it_ring_row=1,it_ring_since;
#define CAN1_InitMode(x) 1
#define CAN1_SubmitWindow(...) 0
#define CAN1_NowMs() now
#define xTaskGetTickCount() now
#define pdMS_TO_TICKS(x) (x)
#define CAN_MessagePending(a,b) (tx_count && head<frames && (head==0 || now>=release))
#define CAN_Receive(a,b,p) (*(p)=fifo[head++])
#define StartupHome_Capture(p) ((void)0)
#define CAN_Transmit(a,b) (++tx_count,tx_fail?CAN_TxStatus_NoMailBox:0)
#define CAN_TransmitStatus(a,b) CAN_TxStatus_Ok
#define CAN_CancelTransmit(a,b) ((void)0)
#define vTaskDelay(n) (now+=n)
"""
src+=can[can.index('volatile uint8_t g_x3a_bad_frame'):can.index('static uint32_t CAN1_ExchangeSingle(')]
src+=r"""
static unsigned VehicleArm_Exchange(unsigned n,uint8_t*q,unsigned len,unsigned reply,void*dst){
 return CAN1_ExchangeSingleWindow(n,q,len,reply,dst,0,NULL);
}
static void packet(unsigned n,unsigned cmd,unsigned flags,unsigned bad){
 fifo[frames++]=(CanRxMsg){n<<8,CAN_Id_Extended,CAN_RTR_Data,3,{cmd,flags,bad?0x23:0x6b}};
}
static void reset(void){now=frames=head=tx_count=tx_fail=release=0;}
"""
src+=ring[ring.index('extern volatile uint8_t g_x3a_bad_frame'):ring.index('static uint32_t it_stage3_at_target')]
src+=r"""
int main(void){
 uint8_t q[]={0x3a,0x6b};
 assert(sizeof(X3aLog)==44);
 for(unsigned i=0;i<=255;i++){
  reset();packet(6,0x3a,i,0);packet(6,0x3a,3,0);
  assert(it_x3a(4.89f)==((i&13)==1));assert(tx_count==1 && head==1);
  assert(g_ring_x3a.last.result==1 && g_ring_x3a.last.flags==i);
 }
 assert(g_ring_x3a.first.result==1 && g_ring_x3a.first.flags==0);
 assert(g_ring_x3a.stall==128 && g_ring_x3a.protect==128 && g_ring_x3a.disabled==128);
 memset((void*)&g_ring_x3a,0,sizeof g_ring_x3a);
 reset();packet(5,0x3a,1,0);packet(6,0x35,1,0);packet(6,0x3a,3,0);
 assert(it_x3a(1) && now==0 && head==3 && tx_count==1 && g_ring_x3a.other_frames==2);
 reset();packet(6,0x3a,1,1);packet(6,0x3a,3,0);
 assert(it_x3a(1) && now==0 && tx_count==1 && g_ring_x3a.bad_frames==1);
 reset();packet(6,0x3a,1,1);packet(6,0x3a,13,0);packet(6,0x3a,3,0);
 assert(!it_x3a(4.89f) && head==2 && tx_count==1 && g_ring_x3a.first.flags==13);
 reset();packet(6,0x3a,1,0);fifo[0].DLC=2;packet(6,0x3a,3,0);release=29;
 assert(it_x3a(1) && now==29 && tx_count==1 && g_ring_x3a.last_ok_ms==29);
 reset();packet(6,0x3a,1,1);packet(6,0x3a,3,0);release=30;
 assert(!it_x3a(1) && now==30 && tx_count==1 && g_ring_x3a.last.result==6);
 reset();assert(!it_x3a(1) && now==30 && tx_count==1 && g_ring_x3a.last.result==5);
 reset();tx_fail=1;assert(!it_x3a(1) && tx_count==1 && g_ring_x3a.last.result==4);
 assert(g_ring_x3a.first.flags==13 && g_ring_x3a.first.x_mm==4.89f);
 assert(g_ring_x3a.tx_fail==1 && g_ring_x3a.no_reply==1 && g_ring_x3a.malformed==1);
 reset();packet(5,0x3a,1,1);packet(5,0x3a,3,0);
 assert(VehicleArm_Exchange(5,q,2,3,&s_rx)==6 && head==1);
 reset();q[0]=0x35;packet(6,0x35,1,1);packet(6,0x35,3,0);
 assert(VehicleArm_Exchange(6,q,2,5,&s_rx)==6 && head==1);
 puts("PASS actual CAN and stage3 code: 256 masks, burst, corrupted tail/DLC, mixed ID/op, protection first, timeout boundary, mailbox, other commands, first failure retained.");
}
"""
with tempfile.TemporaryDirectory() as t:
 f=Path(t)/'exchange.c'
 f.write_text(src,'utf8')
 subprocess.run(['gcc','-std=c99',f,'-o',f.with_suffix('.exe')],check=True)
 subprocess.run([f.with_suffix('.exe')],check=True)
