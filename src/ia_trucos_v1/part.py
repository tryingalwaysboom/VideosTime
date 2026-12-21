import sys,subprocess
from motion import *
a,b,name=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','17','-g','30','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',name]
pr=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for i in range(a,b): pr.stdin.write(frame(i/FPS).tobytes())
pr.stdin.close(); pr.wait()
