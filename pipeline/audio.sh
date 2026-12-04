set -e
cd /home/claude/build
ffmpeg -v error -y -i vo.mp3 -af "atempo=1.07" -ar 48000 -ac 2 vof.wav
ffmpeg -v error -y -i vof.wav -af "atrim=0:21.215,asetpts=N/SR/TB" b1.wav
ffmpeg -v error -y -i vof.wav -af "atrim=21.215:36.075,asetpts=N/SR/TB" b2.wav
ffmpeg -v error -y -i vof.wav -af "atrim=36.075,asetpts=N/SR/TB" b3.wav
ffmpeg -v error -y -f lavfi -i anullsrc=r=48000:cl=stereo -t 4.00 h1.wav
ffmpeg -v error -y -f lavfi -i anullsrc=r=48000:cl=stereo -t 4.70 h2.wav
ffmpeg -v error -y -f lavfi -i anullsrc=r=48000:cl=stereo -t 4.20 h3.wav
printf "file b1.wav\nfile h1.wav\nfile b2.wav\nfile h2.wav\nfile b3.wav\nfile h3.wav\n" > cat2.txt
ffmpeg -v error -y -f concat -safe 0 -i cat2.txt -c copy vot2.wav
PAF="highpass=f=320,lowpass=f=3400,acompressor=threshold=-18dB:ratio=6,volume=3.0,aecho=0.8:0.6:40:0.25"
ffmpeg -v error -y -i pa.mp3 -af "atrim=0:3.90,asetpts=N/SR/TB,${PAF},adelay=21400|21400" -ar 48000 -ac 2 pA.wav
ffmpeg -v error -y -i pa.mp3 -af "atrim=5.40,asetpts=N/SR/TB,${PAF},adelay=39910|39910" -ar 48000 -ac 2 pB.wav
ffmpeg -v error -y -f lavfi -t 90.4 -i "anoisesrc=r=48000:c=brown:a=0.45" -af "lowpass=f=110,afade=t=in:st=69.0:d=2.2,volume=0:eval=frame:enable='between(t,0,69.0)'" -ac 2 rum2.wav
ffmpeg -v error -y -f lavfi -t 90.4 -i "anoisesrc=r=48000:c=brown:a=0.30" -af "lowpass=f=70,volume=0.18" -ac 2 bed.wav
ffmpeg -v error -y -i vot2.wav -i pA.wav -i pB.wav -i rum2.wav -i bed.wav -filter_complex \
 "[0:a]volume=1.0[v];[1:a]volume=0.85[a];[2:a]volume=0.85[b];[3:a]volume=0.34[r];[4:a]volume=0.5[d];[v][a][b][r][d]amix=inputs=5:duration=longest:normalize=0,alimiter=limit=0.95,atrim=0:90.4,afade=t=out:st=89.4:d=1.0" -ar 48000 -ac 2 mix2.wav
ffprobe -v error -show_entries format=duration -of csv=p=0 mix2.wav
