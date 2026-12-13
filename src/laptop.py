"""Write a second edit copy with a light solid viewport. All F12 meshes stay intact."""
from pathlib import Path
import bpy,sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from stone import G,materials,layer,s,log,pi,tau,cos,sin
view=bpy.context.view_layer
GUIDES='90   Vorschau • nur im Viewport'
SKIP=('10','11','15','17')
HIDDEN=('Wild pasture • hardy scrub','Orchards and groves • tree clusters','Planted terraces and grass verges','Hearths • wind over rooftops')
PREFIX='Vorschau • '
def is_statue(o):return o.name.startswith('Marble figure  ')
def swatch(*prefixes):
    for p in prefixes:
        names=sorted(k for k in materials if k.startswith(p))
        if names:return names[0]
    raise ValueError(prefixes)
def xyz(mesh):
    a=np.empty(3*len(mesh.vertices),dtype='f')
    mesh.vertices.foreach_get('co',a)
    return a.reshape(-1,3)
def garden(ob):
    # Fit the outline of each real crown to eight angular sectors at six heights.
    me=ob.data
    p=xyz(me)
    pine=ob.name.startswith('Pinus')
    g=G()
    base=float(np.min(p[:,2]))
    top=float(np.max(p[:,2]))
    z0=base+(top-base)*(.431 if pine else .081)
    g.cyl(0,0,base,.31 if pine else .205,(top-base)*.819,swatch('Fissured bark','Pale bark'),6,.096)
    m=swatch('Stone pine mature' if pine else 'Cypress mature','Cypress','Pine')
    limits=[0,.14,.378,.667,.849,.941,1.]
    levels=z0+np.asarray(limits)*(top-z0)
    n=9 if pine else 7
    radii=np.linalg.norm(p[:,:2],axis=1)
    angle=((np.arctan2(p[:,1],p[:,0])/tau*n+.5)%n).astype(int)
    rings=[]
    for j in range(len(levels)-1):
        inside=(p[:,2]>=levels[j])&(p[:,2]<=levels[j+1])
        radius=[]
        for k in range(n):
            sel=radii[inside&(angle==k)]
            if sel.size:
                d=np.partition(sel,int(.91*(sel.size-1)))[int(.91*(sel.size-1))]
            else:d=.41
            radius.append(float(d))
        z=float(levels[j]*.5+levels[j+1]*.5)
        rings.append([(r*cos(i*tau/n),r*sin(i*tau/n),z) for i,r in enumerate(radius)])
    rings.append([(x*.16,y*.16,top) for x,y,z in rings[-1]])
    g.patch(rings,m,True,True,True)
    return g
def statue(ob):
    pos=xyz(ob.data)
    h=float(np.quantile(pos[:,2],.94))
    g=G();stone=swatch('Open air • Marble','Marble')
    g.lathe(0,0,0,[(0,.202),(.16*h,.221),(.56*h,.194),(.79*h,.268),(.872*h,.225),(.897*h,.074)],stone,8)
    g.ball(0,-.021,.949*h,.124,.121,.158,stone,7,5)
    return g
def block(ob):
    # Include roof pitch, colour, eaves, base and the principal rows of windows.
    g=G();me=ob.data
    a,b=me['Roof footprint']
    floors=me['Storeys']
    a-=.48;b-=.48
    pos=xyz(me)
    top=float(pos[:,2].max())
    flat=me['Roof type'].startswith('terrace')
    h=top-.439 if flat else min(top-.5,3.459*floors+.39)
    h=max(top-4.34,h)
    wall=next((m.name for m in me.materials if m.name.startswith('Limewash')),swatch('Limewash'))
    tile=next((m.name for m in me.materials if 'Tile' in m.name),swatch('Open air • Tile'))
    eave=swatch('Lime trim','Open air • Lime')
    shade=swatch('Aperture')
    g.box(0,0,(h-5)*.5,2*a,2*b,h+5,wall)
    g.box(0,0,h-.081,2*a+.41,2*b+.41,.216,eave)
    if not flat:
        ridge=max(.26,a-.66*b)
        for k in (-1,1):
            g.poly([(k*(a+.19),-b-.19,h),(k*(a+.19),b+.19,h),(k*ridge,0,top-.28)][::k],tile)
            g.poly([(-a-.19,k*(b+.19),h),(a+.19,k*(b+.19),h),(ridge,0,top-.28),(-ridge,0,top-.28)][::-k],tile)
    for i in range(4):
        start=len(g.v);w,d=(b,a) if i%2 else (a,b)
        count=max(1,int(2*w/3.25))
        for f in range(floors):
            z=h*(f+.556)/floors
            for j in range(count):
                x=w*((j+.5)*2/count-1)
                g.poly([(x-.483,-d-.014,z-.75),(x+.483,-d-.014,z-.75),(x+.483,-d-.014,z+.75),(x-.483,-d-.014,z+.75)],shade)
        if i:g.transform(start,yaw=i*pi*.5)
    return g
def category(ob):
    if is_statue(ob):return 'Figur',statue
    if ob.type=='MESH' and ob.data.name.startswith('Insula '):return 'Haus',block
    if ob.type=='MESH' and ob.data.get('Planting'):return 'Baum',garden
    return None,None
def build():
    assert not bpy.data.collections.get(GUIDES)
    materials.update({m.name:m for m in bpy.data.materials})
    s.frame_set(39)
    view.update()
    refs=list(s.objects)
    proxy=layer(GUIDES)
    proxy.hide_render=True
    proxy.hide_select=True
    n={'Haus':0,'Baum':0,'Figur':0}
    parts={}
    cost=alt=0
    for ob in refs:
        key,shape=category(ob)
        if key is None:continue
        n[key]+=1
        if key=='Figur':ob.hide_set(True,view_layer=view)
        if ob.data not in parts:
            simplified=shape(ob)
            parts[ob.data]=simplified.mesh(PREFIX+key+' %03d'%len(parts))
        me=parts[ob.data]
        cost+=len(ob.data.vertices);alt+=len(me.vertices)
        ghost=bpy.data.objects.new(PREFIX+key,me)
        proxy.objects.link(ghost)
        ghost.matrix_world=ob.matrix_world.copy()
        ghost.hide_render=True
        ghost.hide_select=True
    log('Viewport guides',n,alt,'vs',cost)
    assert n=={'Haus':2660,'Baum':1433,'Figur':160}
    assert alt<cost*.018
    # Eye controls leave the full camera and render visibility untouched.
    for name in HIDDEN:bpy.data.objects[name].hide_set(True,view_layer=view)
    for c in view.layer_collection.children:
        if c.name[:2] in SKIP:c.hide_viewport=True
    view.update()
    s.render.threads_mode='FIXED'
    s.render.threads=1
    s.render.use_persistent_data=False
    s['Viewport vertices']=alt
    s['Original vertices in replaced instances']=cost
    s['Viewport']='Vorschau im Editor. F12 rendert die vollständige Szene. Hinweise im Texteditor.'
    note=bpy.data.texts.new('ROMA · Lies mich')
    note.write("""ROMA      /      Das flavische Amphitheater

Du bist in der Laptop-Fassung. Im Editor siehst du einfache Formen für Häuser,
Statuen und Bäume. Zuschauer, Fußgänger, Gärten und Rauch sind ausgeblendet.
F12 rendert das vollständige Modell auf einem CPU-Thread, ohne den Farblook
und den Sound aus der Vorschau. Die Sammlung 90 ist nie im Render enthalten.

Für die Arbeit an einzelnen Häusern, Statuen oder Bäumen kannst du die
Sammlung 90 im Outliner ausblenden und die Augen der Originale einschalten.
Die Statuen liegen in 03, die Häuser in 15 und die Bäume in 17. Die Menschen
sind in 10 und 11. Die große Fassung ROMA.blend öffnet alle Details direkt.

Die Kamera wechselt an den Markern auf der Zeitleiste. Die Ziffern oben sind
Bildnummern. Numpad 0 schaltet zwischen Kamera und freier Ansicht um.

   1    Die Stadt am Morgen          121    Die Fassade
 201    Der Durchgang                281    Die Arena
 441    Die Standarte                521    Die Musiker
 641    Das Sonnensegel              761    Draufsicht
 881    Rom am Abend

Die Stadt ist frei rekonstruiert. Die Geometrie, Materialien und Bewegungen
sind eigens für diese Szene entstanden. Quellen stehen in Credits.md.
""")
    for screen in bpy.data.screens:
        for a in screen.areas:
            if a.type=='VIEW_3D':
                space=a.spaces.active
                space.shading.type='SOLID'
                space.shading.color_type='MATERIAL'
                space.shading.light='STUDIO'
                space.shading.show_shadows=False
                space.shading.show_cavity=False
                space.shading.show_specular_highlight=True
            if a.type=='TEXT_EDITOR':a.spaces.active.text=note
    return alt,cost
def validate():
    guides=bpy.data.collections[GUIDES]
    assert guides.hide_render and len(guides.objects)==4253
    assert all(o.hide_render and o.hide_select for o in guides.objects)
    assert len({o.data for o in guides.objects})==s['District elevations']+23+12
    assert s.render.threads==1 and not s.render.use_persistent_data
    hidden=[c for c in view.layer_collection.children if c.hide_viewport]
    assert {c.name[:2] for c in hidden}==set(SKIP)
    assert all(not c.collection.hide_render and not c.exclude for c in hidden)
    assert not view.layer_collection.children[GUIDES].hide_viewport
    assert s.frame_current==(62 if s.render.fps==40 else 39)
    for name in HIDDEN:
        ob=bpy.data.objects[name]
        assert ob.hide_get(view_layer=view) and not ob.hide_render
    assert len([ob for ob in s.objects if is_statue(ob) and ob.hide_get(view_layer=view)])==160
    assert not [ob.name for ob in s.objects if category(ob)[0] and ob.visible_get(view_layer=view)]
    assert not [ob.name for ob in guides.objects if not ob.visible_get(view_layer=view)]
    log('All',len(guides.objects),'edit guides are visible and disabled in final renders.')
    log('Viewport',s['Viewport vertices'],'vs',s['Original vertices in replaced instances'])
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    if args[0]=='test':validate()
    else:
        dest=Path(args[0]).resolve()
        assert dest.suffix=='.blend' and Path(bpy.data.filepath).resolve()!=dest
        build()
        validate()
        bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
