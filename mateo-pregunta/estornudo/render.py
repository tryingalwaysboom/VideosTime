import json,br,sys,subprocess,base64,os,time
k,n=int(sys.argv[1]),int(sys.argv[2]);only=[int(a) for a in sys.argv[3:]]
b,g=br.start('main.js');c=[round(x*30) for x in g.evaluate('M.cuts')]+[json.load(open('words.json'))['T']*30];os.makedirs('seg',exist_ok=True)
t0=time.time();d=0
L=only or sorted(range(len(c)-1),key=lambda i:-(c[i+1]-c[i]))
for i in L:
    f=f'seg/{i:02d}.mp4';lk=f'seg/{i:02d}.lock'
    if not only:
        try:os.close(os.open(lk,os.O_CREAT|os.O_EXCL))
        except FileExistsError:continue
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-vf','scale=in_range=full:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','16','-threads','1','-video_track_timescale','15360','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'seg/t{i:02d}.mp4'],stdin=subprocess.PIPE)
    for q in range(c[i],c[i+1]):
        p.stdin.write(base64.b64decode(g.evaluate(f'M.frame({q/30+.0005})').split(',')[1]));d+=1
    p.stdin.close()
    if p.wait()==0:os.rename(f'seg/t{i:02d}.mp4',f)
    print(i,c[i+1]-c[i],round((time.time()-t0)/max(d,1),2),flush=True)
b.close();print('FIN',flush=True)
