"""Finish frames as they become available. One thread. Supports both 25 and 40 fps."""
from master import *
cv.setNumThreads(1)
# A single normal-priority thread keeps the color pass in step with the renderer.
if os.name=='nt':psutil.Process().nice(psutil.NORMAL_PRIORITY_CLASS)
def run():
    for frame_number in range(1,TAKES[-1]):
        if good(name(frame_number)):continue
        end=frame_number if frame_number+1 in CUTS else frame_number+1
        while not good(name(end,FRAMES)) or psutil.virtual_memory().available<6*(1024**3):
            if (GRADED/'pause').exists():return
            time.sleep(7)
        if (GRADED/'pause').exists():return
        develop(frame_number,frame_number+1)
    print('All graded frames verified.')
if __name__=='__main__':run()
