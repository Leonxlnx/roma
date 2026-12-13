"""Pedestrian routes along the paving, with room for friends to walk abreast.
Use two shape keys to compensate the difference between the two ellipse axes."""
from romans import *

# Each flow has its own speed and keeps clear of stairs and the cippi.
BANDS=((3.51,6.23,.944),(6.994,9.851,-.889),
       (10.61,13.61,1.076),(14.36,17.32,-.746),
       (19.281,21.831,-1.099),(22.58,25.294,.814))

def ellipse_motion(ob,angles,speed):
    regular=ob.shape_key_add(name='Paving',from_mix=False)
    m=np.asarray([v.co[:] for v in ob.data.vertices],dtype='f')
    a=np.asarray(angles)
    sn=np.sin(a);cs=np.cos(a)
    for k,(x,y) in enumerate(((sn,cs),(cs,-sn))):
        q=ob.shape_key_add(name=('Advance','Compensate')[k],from_mix=False)
        q.slider_min=-1;q.slider_max=1
        data=m.copy();data[:,0]-=(A-B)*x;data[:,1]-=(A-B)*y
        q.data.foreach_set('co',data.ravel())
    keys=ob.data.shape_keys.key_blocks
    # Extra keys on both ends keep the shutter open smoothly through the cuts.
    for f in range(-39,1062,20):
        d=(f-1)*speed/25
        ob.rotation_euler.z=d
        ob.keyframe_insert(data_path='rotation_euler',index=2,frame=f)
        for k,r in enumerate((sin(d)*cos(d),sin(d)**2)):
            q=keys[k+1];q.value=r;q.keyframe_insert(data_path='value',frame=f)

def streetcrowd():
    random.seed(818)
    col=bank('Actors • avenue',[29],True)
    # Keep the stage's wardrobe, counts and family groups. Only redirect their route.
    rng=random.Random(631)
    count=0;total=[[[],[]] for _ in BANDS]
    cells={}
    for i in range(12):
        band=i%6
        low,high,vel=BANDS[band]
        radius=(i%3)*6+5
        points,angles=total[band]
        for j in range(39):
            a=R()*tau
            d=radius+U(0,5.75)
            row=low+(high-low)*(.136+.728*(d-radius)/5.75)
            for k in range(I(2,7)):
                t=a+U(-.019,.019)
                r=clamp(row+U(-1.3,1.3)*.827,low,high)
                # Resolve neighbours in arc length at the narrow end of each oval.
                # A margin absorbs the small shear between the tangent and radial.
                for trial in range(150):
                    if trial:
                        t=a+rng.uniform(-1,1)*(.023+.00198*trial)
                        r=rng.uniform(low,high)
                    cell=math.floor((t%tau)*375/tau)
                    hit=False
                    for k0 in ((cell-1)%375,cell,(cell+1)%375):
                        for t2,r2 in cells.get((band,k0),[]):
                            if (r-r2)**2+(2*(B+low)*sin((t-t2)*.5))**2<.778**2:
                                hit=True;break
                        if hit:break
                    if not hit:break
                assert not hit
                cells.setdefault((band,cell),[]).append((t,r))
                p=offset(t,-.777,r)
                yaw=tangent(t,A+r,B+r)+pi*.5+(pi if vel<0 else 0)+U(-.211,.211)
                v=U(.887,1.085)
                points.append((p,(0,0,yaw),(v,v,v),I(0,28)))
                angles.append(t)
        U(.56,1.071)
    for k,(points,angles) in enumerate(total):
        ob=scatter('Platea pedestrians '+str(k+1),STREET,col,points)
        low,high,vel=BANDS[k]
        ellipse_motion(ob,angles,vel/((A+B+low+high)*.5))
        count+=len(points)
    s['Platea']=count
    s['Walkways']='Six elliptical paths around the cippi with distinct directions and walking speeds.'
    log(count,'pedestrians in six clear flows')
