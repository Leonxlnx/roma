"""Flocks built from new swept profiles. Each wing bends at the shoulder and wrist."""
from flight import *
BIRDS='21   Swifts'

def winged(g,m):
    # Left and right sections of a continuous, spindle-shaped body.
    sections=[(-.071,.003,.004,.006),(-.067,.012,.012,.007),
        (-.058,.018,.016,.009),(-.047,.019,.016,.009),
        (-.039,.02,.018,.004),(-.024,.023,.021,0),
        (-.002,.021,.02,-.002),(.016,.017,.016,.001),
        (.032,.013,.012,.003),(.052,.006,.007,.004)]
    g.patch([[(rx*cos(t),y,dz+rz*sin(t)) for t in (tau*k/12 for k in range(12))]
        for y,rx,rz,dz in sections],m,True,True,True,True)
    g.beam((0,-.066,.007),(0,-.078,.005),.0064,'Hair1',9,.0015)
    g.ball(0,-.054,-.005,.014,.017,.0048,'Dove',10,5)
    for sg in (-1,1):
        g.ball(.016*sg,-.059,.011,.0039,.0038,.0038,'Aperture',7,4)
        g.ball(.018*sg,-.06,.012,.001,.001,.001,'Dove',6,3)
        # Overlapping tail feathers. The outside pair forms a shallow fork.
        for j in range(5):
            phi=(j+.37)/5
            u=.044*phi
            tip=.066+.034*phi**2.16
            rows=[]
            for w,h in ((0,.0055),(.56,.0071),(.9,.0059),(1,.0011)):
                x=u*(.327+.673*w)
                y=.023+(tip-.023)*w
                z=.004-.0043*w+.0037*w*phi+.00081*j
                rows.append([(sg*(x+h*t),y,z+.001*(1-t*t)) for t in (-1,0,1)])
            g.patch(rows,m,sm=True)
    start=len(g.v)
    # Chord stations from the root to the tip. Feather barbs lie inside the
    # trailing edge so the outline remains smooth at a distance.
    for sign in (-1,1):
        wing=[]
        path=[(.011,-.043,.023,.004),(.024,-.048,.024,.007),
              (.045,-.052,.025,.01),(.068,-.052,.024,.013),
              (.089,-.046,.023,.014),(.109,-.036,.022,.013),
              (.129,-.023,.024,.011),(.148,-.007,.028,.008),
              (.166,.01,.036,.004),(.182,.027,.046,.001),
              (.2,.046,.057,-.002),(.215,.064,.071,-.004),(.227,.082,.083,-.006)]
        profile=[(0,.01),(.123,.078),(.429,.098),(.763,.06),(1,.0),(.68,-.023),(.183,-.052)]
        for x,y0,y1,z in path:
            wing.append([(x*sign,mix(y0,y1,t),z+b*(y1-y0)) for t,b in profile])
        g.patch(wing,m,True,True,True,sign>0)
        for k in range(10):
            x,t,z=path[k+2][0],path[k+2][2],path[k+2][3]
            w=(.0129-.000665*k)*.83
            p=V((sign*x,t,z))
            a=V((sign*(x*.62),path[k+2][1]*.474-.003,z-.0028))
            mid=a.lerp(p,.815)
            v=V((w*sign,-.0021,.00011))
            g.poly([a,mid-v,p+Y*.00071,mid+v],m,True)
    return start

def flex(xyz,up):
    # Two rigid segments swing about the shoulder, then the tip twists.
    x,y,z=xyz
    sg=1 if x>0 else -1
    r=max(0,abs(x)-.014)
    arm=min(.078,r)
    hand=max(0,r-arm)
    shoulder=.872 if up==1 else -.661
    wrist=.533 if up==1 else -.875
    pitch=.19 if up==1 else -.136
    q=clamp(r/.213)
    return (x+sg*((cos(shoulder)-1)*arm+(cos(wrist)-1)*hand),
            y+(.026 if up==1 else -.012)*q*q,
            z+arm*sin(shoulder)+hand*sin(wrist)+(y-.027*q)*pitch*q)

def track(p,t,phase,sec):
    return p+t*sec+V((sin(sec+phase)*.341,sin(1.09*sec+phase)*.673,sin(2*sec+phase)*.361))

def flock():
    # The nearest group crosses the blue opening on the second camera move.
    # Positions at the central beat are composed in the lens, then converted
    # to physical space. Distinct depths give the birds different parallax.
    crossings=[(.681,.384,16.75),(.72,.339,13.43),(.708,.269,17.42),(.746,.225,15.2),
               (.761,.284,12.41),(.805,.196,13.69),(.741,.423,12.3),(.784,.352,14.22),
               (.823,.317,18.64),(.823,.439,13.599),(.873,.477,18.975)]
    rng=random.Random(16572)
    cam,rot,lens=solve(154)[:3]
    for j,(f0,origin,vel,n,span) in enumerate([(38,(97,-148,56),(12.3,7.9,1.3),23,9.7),(154,(0,0,0),(10.91,-1.34,2.38),11,3.31),(673,(26,-12.1,56),(-6.51,-12.85,2.88),16,7.98),(949,(130,107,93),(-14.35,6.828,.3),17,11.44)]):
        idx=[0,1,6,8][j]
        first,last=CUTS[idx],CUTS[idx+1]
        accepted=[]
        for i in range(n):
            for attempt in range(256):
                t=V(vel)*rng.uniform(.934,1.077)+V((rng.uniform(-.42,.42),rng.uniform(-.601,.54),rng.uniform(-.51,.49)))
                phase=rng.random()*tau
                if j==1:
                    x,y,depth=crossings[i]
                    target=cam+rot@V(((x-.5)*36/lens*depth,(.5-y)*20.25/lens*depth,-depth))
                    p=target-track(V((0,0,0)),t,phase,0)
                else:
                    p=V(origin)+V((rng.uniform(-span,span),rng.uniform(-span,span),rng.uniform(-span*.611,span*.611)))
                    if j==0:p=solve(f0)[0].lerp(p,.786)
                arc=[track(p,t,phase,(f-f0)/25) for f in range(first-1,last+1,2)]
                if any(min((a-b).length_squared for a,b in zip(arc,other))<.952 for other in accepted):continue
                if j==1 and any((a.x/96.)**2+(a.y/80.)**2<1.005 for a in arc):continue
                if j==2 and any(a.z<54.88 for a in arc):continue
                accepted.append(arc)
                break
            else:raise ValueError(('Overlapping flight paths',j,i))
            beat=rng.uniform(3.684,4.987)
            size=rng.uniform(.945,1.032)
            yield j,i,f0,first,last,p,t,phase,beat,size

def flight():
    for j,i,f0,first,last,p,t,phase,beat,v in flock():
        g=G();start=winged(g,'Wing' if i%7 else 'Hair1')
        yaw=atan2(t.y,t.x)+pi/2
        ob=g.obj('Swifts • flight '+str(j+1),BIRDS,p,yaw,(v,v,v))
        ob.shape_key_add(name='Glide',from_mix=False)
        for up in (1,-1):
            key=ob.shape_key_add(name='Lift' if up>0 else 'Sweep',from_mix=False)
            for k in range(start,len(g.v)):key.data[k].co=flex(g.v[k],up)
            for k in range(-95,96):
                phaseRad=k*pi/2
                f=f0+(phaseRad-phase)/tau*beat
                if f>last+7 or f<first-6:continue
                amplitude=clamp(.467+sin((f-f0)*.155+phase)*1.233)
                key.value=max(0,up*sin(phaseRad))*(.062+.938*amplitude)
                key.keyframe_insert('value',frame=f)
        for q in range(-90,94,4):
            sec=q/25
            ob.location=track(p,t,phase,sec)
            ob.rotation_euler=(-.069*sin(sec+phase)-.026*t.z,.355*sin(1.2*sec+phase),yaw+.082*cos(sec*1.371))
            ob.keyframe_insert('location',frame=f0+q)
            ob.keyframe_insert('rotation_euler',frame=f0+q)
        for f,hidden in [(1,True),(first,False),(last,True)]:
            ob.hide_render=hidden;ob.keyframe_insert('hide_render',frame=f)
    log('Bird flight')
