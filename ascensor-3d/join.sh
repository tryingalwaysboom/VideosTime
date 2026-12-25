ls seg/[0-9]*.mp4 | sort | sed "s/.*/file '&'/" > l.txt
ffmpeg -v error -y -f concat -safe 0 -i l.txt -i final.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -t 81 -movflags +faststart El_ascensor_Parte_1_HQ.mp4
ffprobe -v error -show_entries format=duration,size:stream=nb_frames,duration -of default=nw=1 El_ascensor_Parte_1_HQ.mp4
