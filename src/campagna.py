"""Folded volcanic ridges and dry meadows behind the city."""
from stone import *
def contours(g):
    rng=np.random.default_rng(2160)
    count=3456
    a=np.linspace(0,tau,count,endpoint=False)
    grid=np.arange(count,dtype='f')/count
    def noise(n):
        var=rng.normal(0,1,n)
        t=grid*n;j=np.floor(t).astype(int);t=t-j;t=t*t*(3-2*t)
        return var[j%n]*(1-t)+var[(j+1)%n]*t
    def hill(az,sigma):
        return np.exp(-2.*(np.sin((a-radians(az))*.5)/radians(sigma))**2)
    for k in range(4):
        radi=(1068,1381,1798,2234)[k]
        # Distinct shoulder lines. One broad saddle leaves daylight above
        # the small temple at the western end of the camera move.
        crown=(78,117,139,181)[k]+24*np.sin(a*7+k*1.67)+14*np.sin(a*11+k+1)+18*np.cos(a*4-k+.49)
        mass=noise(36)*8.138+noise(68)*4.91+noise(114)*1.99
        grain=noise(166)*1.629+noise(247)*1.379+noise(562)*.826+noise(1037)*.529+noise(1649)*.317
        crest=np.maximum(15.,crown+1.141*mass+1.128*grain)
        valley=noise(17)*31+noise(48)*14+noise(93)*6
        folds=noise(34)*7.3+noise(86)*4.3+noise(153)*2.46+noise(301)*1.741
        erosion=abs(noise(77)+.49*noise(174)+.21*noise(318))
        # Separate residual seeds for each band.
        rng.normal(0,1,(25,901))
        if k==0:
            crest+=19*hill(127,10)+23*hill(144,8)+15*hill(110,6)
        elif k==1:
            crest+=18*hill(126,8)+14*hill(137,4)-32*hill(149,5)-46*hill(97,10)
        elif k==2:
            crest+=37*hill(98,3.8)+18*hill(112,6)-55*hill(147,3.56)-23*hill(126,4)-31*hill(137,3.)
        else:
            crest+=68*hill(99.9,5.1)+85*hill(94.6,2.4)-52*hill(147.,4.51)-27*hill(125,2.41)-34*hill(112,2.71)
        sr=np.random.default_rng(692827+k*1733)
        def field(nx,ny,U,V):
            buf=sr.normal(0,1,(ny+2,nx))
            px=nx*U;py=ny*V
            ix=np.floor(px).astype(np.int32);iy=np.floor(py).astype(np.int32)
            x=px-ix;y=py-iy
            x=x*x*(3-2*x);y=y*y*(3-2*y)
            q=buf[iy,ix%nx]*(1-x)+buf[iy,(ix+1)%nx]*x
            t=buf[iy+1,ix%nx]*(1-x)+buf[iy+1,(ix+1)%nx]*x
            return q*(1-y)+t*y
        v=np.linspace(0.,1.,51)[:,None]
        u=grid[None,:]
        bend=field(48,3,u,v)*.002317+field(99,4,u,v)*.000683
        lines=u+(1-v)*folds[None,:]*.000247+bend
        drainage=field(49,2,lines,v)+.421*field(132,4,lines,v)+.184*field(286,11,lines,v)
        upper=field(117,4,lines,v)*.43+field(220,8,lines,v)*.289+field(437,17,lines,v)*.148
        fans=field(23,3,u,v)*.66+field(55,4,lines,v)*.391
        # Sharpen only small parts of each drainage divide. Short, crooked
        # gullies merge as the bare high slopes give way to lower fans.
        channel=1.36-np.sqrt(.08+drainage**2)
        crags=np.clip(.53+field(26,3,u,v)*.359,.07,.921)
        rubble=field(677,32,lines,v)*.668+field(1482,47,lines,v)*.539
        relief=fans*9.176+channel*(10.93+12.379*crags)+upper*(6.767+7.884*crags)+1.426*rubble
        arc=np.sin(pi*v)
        radius=radi-472.*(1.-v)+valley[None,:]+arc*folds[None,:]
        gradient=v*.572+(.5-.5*np.cos(pi*v))*.428
        z=-18+(crest[None,:]+18)*gradient
        z+=np.maximum(0.,arc)**.74*(relief-erosion[None,:]*2.93)
        z+=v*(upper*4.881+channel*3.822+fans*5.849+rubble*1.124)
        # Rock strata run across the flank at different inclinations.
        altitude=z+.341*field(52,1,lines,v)
        ledge=np.sin(altitude*.339+field(27,3,lines,v))*crags
        z+=ledge*1.846*arc
        rings=np.stack((radius*np.cos(a),radius*np.sin(a),z),axis=-1).tolist()
        g.patch(rings,('Alban slopes','Alban slopes','High pasture','High pasture')[k],True,False,True,True)
def vegetation():
    from pigments import material,node,setv,rgbmix,calc
    from daylight import ramp
    plans=[
        ('Valley meadow','77753D',(.049,.086,.029),(.129,.197,.053),(.296,.249,.081),(.246,.219,.138),.0141),
        ('Alban slopes','6C7943',(.04,.065,.037),(.113,.154,.047),(.246,.188,.072),(.232,.211,.125),.00981),
        ('High pasture','69624B',(.067,.084,.05),(.145,.173,.086),(.261,.218,.12),(.296,.265,.174),.00672)]
    for key,base,c1,c2,c3,c4,q in plans:
        mat=material(key,base,.941)
        t=mat.node_tree
        src=node(t,'ShaderNodeNewGeometry',-1901,451,'Terrain')
        def noise(pos,scale,rough,d,y):
            n=node(t,'ShaderNodeTexNoise',-1540,y)
            n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=d
            n.inputs['Roughness'].default_value=rough
            setv(t,n.inputs['Vector'],pos)
            return n.outputs[0]
        big=noise(src.outputs['Position'],q,.581,5.4,877)
        mid=noise(src.outputs['Position'],q*7.9,.644,4.71,409)
        fine=noise(src.outputs['Position'],q*31.481,.686,3.63,-103)
        ground=calc(t,'ADD',calc(t,'MULTIPLY',big,.726,-1277,823),calc(t,'MULTIPLY',mid,.274,-1277,537),-1016,747)
        patch=ramp(t,ground,[(.391,c1),(.48,c2),(.547,c3),(.605,c4)],-697,942)
        norm=node(t,'ShaderNodeSeparateXYZ',-1162,56)
        setv(t,norm.inputs[0],src.outputs['Normal'])
        eroded=calc(t,'ADD',norm.outputs['Z'],calc(t,'MULTIPLY',fine,.157,-1185,-165),-783,154)
        # Crumbling pale limestone breaks through on the steeper slopes.
        exposed=ramp(t,eroded,[(.659,(.541,)*3),(.852,(.263,)*3),(1.,(0.,)*3)],-504,151)
        grass=rgbmix(t,'MIX',patch,c4+(1.,),exposed,-204,713)
        fibre=ramp(t,fine,[(.225,(.196,.177,.118)),(.474,(.684,.711,.483)),(.712,(1.197,1.215,1.028))],-688,-351)
        color=rgbmix(t,'MULTIPLY',grass,fibre,.722,87,706)
        bs=t.nodes['Principled BSDF']
        bump=node(t,'ShaderNodeBump',-53,-121)
        bump.inputs['Strength'].default_value=.436
        bump.inputs['Distance'].default_value=.812
        setv(t,bump.inputs['Height'],fine)
        setv(t,bs.inputs['Normal'],bump.outputs[0])
        setv(t,bs.inputs['Base Color'],color)
