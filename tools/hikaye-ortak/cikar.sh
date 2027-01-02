# kullanım: cikar.sh ad ; seslendirme + efekt + kareler -> ad.mp4 ve ad_kapak.jpg
set -e; python3 sfx.py; N=$(cat N); H=$((N/2)); rm -f a.mp4 b.mp4; python3 yap.py video 0 $H a.mp4 & p=$!; python3 yap.py video $H $N b.mp4; wait $p
printf "file a.mp4\nfile b.mp4\n" > l.txt; ffmpeg -y -v error -f concat -i l.txt -c copy v.mp4
ffmpeg -y -v error -i v.mp4 -i ses.mp3 -i sfx.wav -filter_complex "[1]aresample=48000,aformat=channel_layouts=mono,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,volume=1.6dB,apad[v];[2]aformat=channel_layouts=mono[s];[v][s]amix=2:duration=shortest:normalize=0,alimiter=limit=0.8:level=0[o]" -map 0:v -map "[o]" -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart $1.mp4
python3 yap.py kare kapak; cp k_kapak.jpg $1_kapak.jpg
ffprobe -v error -show_entries format=duration:stream=nb_frames -of compact $1.mp4; ffmpeg -hide_banner -i $1.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E " I:|Peak:" | tail -2
ffmpeg -y -v error -i $1.mp4 -vf "fps=1/2.05,scale=210:-1,tile=12x2" -frames:v 1 son.jpg
