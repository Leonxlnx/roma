import sys,os,time,warnings
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
warnings.filterwarnings('ignore',category=DeprecationWarning)
bpy.ops.wm.read_factory_settings(use_empty=True)
from stone import *
from pigments import swatches
from daylight import *
from arcades import exterior
flags=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def flag(f):return f in flags
log('Assembling the Flavian Amphitheatre')
swatches()
from pigments import brocade
brocade()
setup()
import weather,groves
groves.palette()
weather.palette()
import tenements
tenements.palette()
import forumfinish
forumfinish.palette()
weather.offset_forum()
from campagna import vegetation
vegetation()
aerial_perspective()
if not flag('in'):exterior()
if not flag('out') and not flag('sky'):
    from cavea import interior
    interior()
    if flag('sails'):
        from velarium import canopy,standards
        canopy()
        standards()
    if flag('royal'):
        from pulvinar import loggias
        loggias()
    if flag('city'):
        from latium import city,market
        city()
        market()
        from gradus import promenade
        promenade()
        from precinct import meta_sudans
        from siting import plan
        meta_sudans()
        plan()
        tenements.remodel()
        from household import watchers
        watchers()
        forumfinish.flourish()
        from concourses import assemble
        assemble()
        from arbor import reserve
        reserve()
        groves.replant()
        from silva import copses
        copses()
        from hearths import hearths
        hearths()
        from nundinae import market_ring
        market_ring()
        import herbs
        herbs.gardens()
        weather.expose()
    if flag('people'):
        from romans import crowd
        crowd()
        if flag('city'):
            from via import dress_city
            from textores import vendors
            dress_city()
            vendors()
        from tribune import reserve_seats
        reserve_seats()
lookat((137,-189,65),(0,0,22),36)
if flag('out'):
    g=G();g.box(0,0,-1.3,900,900,1,'Road0');g.obj('Schematic ground','04   Platea')
    shoot('plate',960,6)
    lookat((47,-84,6),(26,-69,20),26)
    shoot('carve',1120,8)
    shoot('carveE',1120,16,True)
if flag('sky'):
    lookat((0,0,50),(-1,-1,50.55),16)
    shoot('sky',640,2)
    lookat((0,0,50),(-1,-1,49.45),16)
    shoot('sky2',640,2)
if flag('bowl'):
    lighting(-105,52)
    lookat((-65.5,0,20.23),(0,0,13),19)
    shoot('bowl',960,6)
    lookat((-71.25,0,19.92),(0,0,17),18)
    shoot('passage',928,6)
    lookat((-23,-10,2.1),(8,7,10),21)
    shoot('floor',960,6)
    lookat((105,-148,142),(0,0,28),30)
    shoot('bird',960,6)
if flag('film'):
    from pompa import procession
    from swifts import flight
    from flight import animate
    procession()
    from imprints import footprints
    footprints()
    from stucco import embellish,mote_light
    embellish()
    mote_light()
    from threadwork import tailored_banner
    tailored_banner()
    flight()
    for m in materials.values():m.cycles.emission_sampling='NONE'
    animate()
    s.render.filepath='//frames/ROMA_'
    s.render.threads_mode='FIXED'
    s.render.threads=8
    s.cycles.device='CPU'
    s.render.image_settings.color_depth='8'
    s['Title']='ROMA   /   The Flavian Amphitheatre'
    s['Close-up']='The near standard has raised thread geometry bound to both wind deformations.'
    s['Passage']='Polychrome stucco, hand-modelled urns, palmettes and tessellated marble.'
    s['Procession']='40 participants, 11 drummers, 10 standards. The drummers alternate strikes at 5-frame intervals.'
    s['Statuary']='160 monumental figures in twelve designs, including a lyre player, a reader, an orator, a water carrier and an architect with a miniature temple.'
    s['Note']='An artistic reconstruction of imperial Rome. All geometry and surfaces are made for this production.'
    s['Costume']='40 hems fitted to the stride with sixteen poses apiece, checked against leg geometry, flagpoles and drums.'
    s['Frame rate']='25 fps  •  1000 frames  •  40 seconds'
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'work'/'ROMA.blend'),compress=True)
if flag('save'):
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'work'/'Colosseum.blend'),compress=True)
if flag('rome'):
    lighting(-153,23,6.8,.34)
    lookat((128,-186,101),(0,0,24),36)
    shoot('rome',1024,6)
    lookat((-106,-147,34),(0,0,25),29)
    shoot('roma',1024,6)
    lookat((38,-80,1.53),(68,-60,18),22)
    shoot('gate',960,6)
    lighting(-102,55,7.73)
    lookat((-15,-12,7.119),(0,24,10.5),39)
    shoot('box',960,6)
    lookat((2,-4,248),(0,0,20),37)
    shoot('zenith',960,6)
    lookat((147,193,118),(0,0,26),35)
    lighting(149,22,6.9,.27)
    shoot('west',1024,6)
if flag('grade'):
    lighting(-20,23,7.3,.23)
    lookat((125,-198,86),(0,0,24),33)
    shoot('day',1008,6)
    lookat((131,179,128),(0,0,24),30)
    lighting(163,19,7.3,.49)
    shoot('evening',1008,6)
    lighting(-102,55,7.57)
    lookat((-54.527,-2,21),(0,10,9),19)
    shoot('cavea',1008,6)
    lookat((-17.5,3,1.58),(3,21,10),21)
    shoot('sand',1008,6)
    s.render.use_motion_blur=True;s.render.motion_blur_shutter=.43
    lookat((-32,-14,20),(0,8,12),20)
    s.camera.keyframe_insert('location',frame=1)
    s.camera.location.x+=7
    s.camera.keyframe_insert('location',frame=25)
    for f in [13,14]:
        s.frame_set(f)
        shoot('timing'+str(f),1920,8)
    lighting(-20,23,7.31,.25)
    lookat((125,-198,86),(0,0,24),33)
    s.camera.keyframe_insert('location',frame=35)
    s.camera.location.x+=7
    s.camera.keyframe_insert('location',frame=55)
    s.frame_set(46)
    shoot('timing46',1920,8)
