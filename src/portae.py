"""Street-level camera studies. Changes the camera only in the current session."""
from mathutils import Vector
import bpy
import rooftops
LENSES=(
    ((-88.316,-75.334,4.637),(-85.371,-33.145,13.664),24.816),
    ((-95.63,-68.394,3.83),(-99.451,-19.58,11.346),27.77),
    ((-109.683,-51.267,5.664),(-60.645,-61.929,15.2),24.262),
    ((-39.512,-107.873,4.462),(11.401,-75.282,17.128),25.337),
    ((39.77,-104.036,7.828),(-10.347,-76.141,16.369),22.826),
    ((-22.441,-109.426,5.83),(-31.927,-72.338,16.642),18.986),
)
def place(index):
    prior=rooftops.LENSES
    try:
        rooftops.LENSES=LENSES
        ob=rooftops.place(index)
        ob.data.dof.aperture_fstop=1.86
        return ob
    finally:
        rooftops.LENSES=prior
if __name__=='__main__':
    import sys
    place(int(sys.argv[sys.argv.index('--')+1]))
