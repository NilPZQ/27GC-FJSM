/* Use logical leg numbers only for the existing station/trace tables.
 * A transit consumes no station receipt and cannot advance the load ledger. */
static Zone2NavPathResult site_prepare(Zone2NavSchedule *s,const FusionObservation *pose)
{
    SiteReader r;
    Zone2NavLeg leg;
    Zone2NavPathResult status;
    unsigned kind;
    if(!site_read(&r,s->site_step,s->start_id))return ZONE2_NAV_INPUT;
    s->leg=r.step.leg;
    s->site_from_raw=(uint8_t)r.step.from_raw;
    kind=r.step.kind;
    s->geometry.actual=pose->position;
    s->geometry.config.start_heading_deg=(float)r.step.start_angle;
    s->geometry.config.goal_heading_deg=(float)r.step.angle;
    s->geometry.speed_mm_s=r.step.speed;
    site_acceleration=fminf(r.step.accel,REF_ACCEL);
    /* Relative to the measured centre, in FIELD axes. A turn has one point,
     * no artificial leg or nominal translation. */
    if(kind==SITE_TURN || kind==SITE_SHIFT){
        s->geometry.terminal=(FusionPoint){pose->position.x_mm+r.step.x,pose->position.y_mm+r.step.y};
        return Site_Direct(&s->map,&s->geometry,&s->route,&s->plan,s->site_step,kind==SITE_TURN);
    }
    if(kind==SITE_POINT){
        s->geometry.terminal=(FusionPoint){r.step.x,r.step.y};
        return Site_Direct(&s->map,&s->geometry,&s->route,&s->plan,s->site_step,0U);
    }
    if(!Zone2NavPath_Leg(s->start_id,s->leg,&leg))return ZONE2_NAV_INPUT;
    if(kind==SITE_VISIT)leg.goal=(uint8_t)r.step.x;
    if(!Zone2NavPath_Station(leg.goal,&s->geometry.terminal))return ZONE2_NAV_TERMINAL;
    if(kind==SITE_HOME)s->geometry.terminal=return_target(s->start_id);
    leg.start=Site_Cell(pose->position);
    leg.start_heading_deg=(float)r.step.start_angle;
    leg.goal_heading_deg=(float)r.step.angle;
    if(leg.start==leg.goal){
        status=Site_Direct(&s->map,&s->geometry,&s->route,&s->plan,s->site_step,0U);
        if(status==ZONE2_NAV_OK && kind!=SITE_VISIT)s->route.completed_legs=1;
        return status;
    }
    status=Zone2NavPath_Search(s->map.occupied_mask,leg.start,leg.goal,&s->path);
    if(status!=ZONE2_NAV_OK)return status;
    status=Zone2NavPath_PrepareGridLeg(&s->map,&leg,s->leg+1U,&s->path,
        &s->geometry,&s->route,&s->plan);
    if(status==ZONE2_NAV_OK && kind==SITE_VISIT)s->route.completed_legs=0;
    return status;
}
