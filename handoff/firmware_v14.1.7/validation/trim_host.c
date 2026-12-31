#include <stdio.h>
#include <stdlib.h>
#include <assert.h>
#include "schedule_test.inc"
#include "zone2_motion_reference.h"
#include "field_map.h"
bool RadarObserver_GetMap(uint32_t id,RadarObserverMap *m){abort();}
void RadarObserver_Cancel(void){}
void RadarObserver_GetStatus(RadarObserverStatus *s){abort();}
#include "key_test.inc"
static const FusionConfig cfg={
 .position_budget_mm=5,.heading_budget_deg=1,.position_tolerance_mm=5,.max_error_mm=5,
 .stop_speed_mm_s=2,.stop_omega_deg_s=1.5f,.acceleration_hint_mm_s2=2500,.cross_gain_s=1,
 .lateral_cap_mm_s=40,.preview_s=.05f,.wheel_limit_rpm=640,.heading_reserve_rpm=20,
 .speed_state_margin_mm_s=5,.max_age_ms=160
};
int main(int argc,char **argv){
 key_checks();
 for(scenario=0;scenario<=12;scenario++)for(int z=1;z<=2;z++){
  printf("case %d ",scenario);
  clear_map();selected=z;AppZone2_RequestStart();assert(s_start_request && v9_locked && v9_revision==1 && !v9_committed);
  Zone2NavSchedule t={0}; FusionObservation o={0}; Zone2MotionReference traj={0};
  unsigned sess=0;
  if((scenario>=5 && scenario<8) || scenario==10 || scenario==11){
   assert(!Zone2NavSchedule_Start(&t,1,z,2,1,&cfg,2000));puts("bad sequence rejected");continue;
  }
  assert(Zone2NavSchedule_Start(&t,1,z,2,1,&cfg,2000));
  o.identity=(FusionIdentity){1,z,1,2,1,0};o.valid=1;o.stopped=1;o.feedback_source=FUSION_MEASURED_FEEDBACK;
  o.heading_deg=z==1?90:0;o.sample_ms=100;
  assert(Zone2NavPath_Station(z==1?4:0,&o.position));
  for(int i=0;i<260 && t.phase!=ZONE2_SCHEDULE_DONE;i++){
   Zone2SchedulePhase st=Zone2NavSchedule_Poll(&t,&o,100);
   if(st==ZONE2_SCHEDULE_REQUEST)continue;
   printf("z%d step%u leg%u at(%.1f,%.1f) state%d err%d ",z,t.site_step,t.leg,o.position.x_mm,o.position.y_mm,st,t.error);
   if((scenario==8 || scenario==9) && st==ZONE2_SCHEDULE_FAILED && t.error==ZONE2_NAV_GEOMETRY){puts("unsafe point rejected");break;}
   if(st!=ZONE2_SCHEDULE_READY)return 1;
   if(scenario==1 && t.site_step==2){assert(t.route.completed_legs==0 && t.plan.input.speed_mm_s[0]==800 && site_acceleration==1000);}
   if(!Zone2MotionReference_PrepareRoute(&t.plan,&traj,&t.route)){puts("MOTION-FAIL");return 2;}
   if(t.route.qr_edge){
    FusionPoint goal=t.route.reference.points[t.route.qr_edge];
    float best=1e9f, speed=0;
    int found=0;
    for(unsigned j=0;j+1<traj.section_count;j++){
     FusionMotionVector e,next;
     assert(Zone2MotionReference_Sample(&traj,j,traj.sections[j].duration_ms,&e));
     assert(Zone2MotionReference_Sample(&traj,j+1,0,&next));
     if(fabsf(e.x-goal.x_mm)<.001f && fabsf(e.y-goal.y_mm)<.001f &&
        fabsf(next.x-e.x)<.001f && fabsf(next.y-e.y)<.001f)found=1;
    }
    if(t.route.qr_stop)assert(found);
    for(unsigned sec=0;sec<traj.section_count;sec++){
     for(int ms=5;ms+5<=traj.sections[sec].duration_ms;ms++){
      FusionMotionVector m,l,r;
      Zone2MotionReference_Sample(&traj,sec,ms,&m);
      float ds=hypotf(m.x-goal.x_mm,m.y-goal.y_mm);
      if(ds<best){
       best=ds;
       Zone2MotionReference_Sample(&traj,sec,ms-5,&l);
       Zone2MotionReference_Sample(&traj,sec,ms+5,&r);
       speed=hypotf(l.x-r.x,l.y-r.y)*100;
      }
     }
    }
    printf("QR zone=%d stop=%u gap=%.3f mm sampled=%.3f mm/s\n",z,t.route.qr_stop,best,speed);
   }
   assert(Zone2NavPath_ReturnStopValid(&t.route,&t.plan));
   if(t.leg>=2U && !t.route.visited_mask)
     assert(Zone2MotionReference_PrepareDeparture(&t.plan,&traj,o.position,o.heading_deg,o.heading_deg));
   FusionMotionVector end;int k=traj.section_count-1;
   assert(k>=0 && Zone2MotionReference_Sample(&traj,k,traj.sections[k].duration_ms,&end));
   if(t.leg+1U==ZONE2_NAV_LEGS){
    {
     FusionInput in=t.plan.input;
     FusionPlan test;
     Zone2MotionReference tr;
     Zone2NavRoute route={0};
     FusionMotionVector e;
     in.count=2;in.identity.path_id=8;
     in.config.start_heading_deg=in.config.goal_heading_deg=180;
     in.points[0]=(FusionPoint){1200,1200};
     in.points[1]=(FusionPoint){z==1?2200:200,1200};
     route.visited_mask=1;route.reference=in;
     assert(FusionReference_PrepareRadar(&test,&in,0,0));
     assert(Zone2MotionReference_PrepareRoute(&test,&tr,&route));
     assert(Zone2MotionReference_Sample(&tr,tr.section_count-1,tr.sections[tr.section_count-1].duration_ms,&e));
     assert(fabsf(e.x-(z==1?2180:220))<0.01f);
     printf("synthetic 1000 mm longitudinal trim OK ");
    }
    float x=z==1?FIELD_RETURN1_X_MM:FIELD_RETURN2_X_MM;
    float y=z==1?FIELD_RETURN1_Y_MM:FIELD_RETURN2_Y_MM;
    float offset=hypotf(end.x-x,end.y-y);
    printf("home offset %.3f mm ",offset);
    assert(offset<.01f || fabsf(offset-20)<.01f);
   }
   if(t.plan.input.count==1){
     assert(traj.section_count==1 && traj.sections[0].terminal && !t.route.completed_legs);
     assert(fabsf(end.x-o.position.x_mm)<.001f && fabsf(end.y-o.position.y_mm)<.001f);
     assert(fabsf(remainderf(end.yaw*57.29578f-t.plan.input.config.goal_heading_deg,360))<.01f);
   }
   printf("to (%.1f,%.1f) %.1fdeg %.0fmm/s %.0fmm/s2\n",end.x,end.y,end.yaw*57.29578,t.plan.input.speed_mm_s[0],site_acceleration);
   o.identity=t.plan.input.identity;
   assert(Zone2NavSchedule_BeginLeg(&t,&o.identity,++sess,100));
   o.position=(FusionPoint){end.x,end.y};o.heading_deg=end.yaw*57.29578f;
   o.stopped=0;assert(!Zone2NavSchedule_Arrive(&t,sess,1,&o,100));
   o.stopped=1;assert(Zone2NavSchedule_Arrive(&t,sess,1,&o,100));
  }
  if(scenario==8 || scenario==9){assert(t.phase==ZONE2_SCHEDULE_FAILED);continue;}
  assert(t.phase==ZONE2_SCHEDULE_DONE);
  printf("DONE %d sessions %d\n",z,sess);
 }
 return 0;
}
