# ffmpeg cookbook (advanced recipes)

For things the project format doesn't cover. Recipes marked ✅ were run on ffmpeg 9 (macOS, Homebrew) during
validation. Replace file names; keep the user's originals untouched. Add `-c:v libx264 -crf 19 -pix_fmt yuv420p
-c:a aac -movflags +faststart` for delivery files.

## Green screen / chroma key ✅
```
ffmpeg -i background.mp4 -i greenscreen.mp4 -filter_complex "[1:v]chromakey=0x00ff00:0.15:0.05[k];[0:v][k]overlay=shortest=1[v]" -map "[v]" -map "0:a?" out.mp4
```
Tune `similarity` (0.15) up if green remains, `blend` (0.05) for softer edges. Blue screen: `0x0000ff`.

## Split screen (top/bottom for vertical) ✅
```
ffmpeg -i top.mp4 -i bottom.mp4 -filter_complex "[0:v]scale=1080:960:force_original_aspect_ratio=increase,crop=1080:960[a];[1:v]scale=1080:960:force_original_aspect_ratio=increase,crop=1080:960[b];[a][b]vstack[v]" -map "[v]" -map 0:a out.mp4
```
Side by side: `hstack` with 960x1080 halves. 2×2 grid ✅: `xstack=inputs=4:layout=0_0|w0_0|0_h0|w0_h0`.

## Picture-in-picture ✅
Project overlay: `{"video": "cam.mp4", "start": 0, "position": "bottom-right", "width": 0.33}`. Raw:
`[1:v]scale=360:-2[p];[0:v][p]overlay=W-w-30:H-h-30:shortest=1`.

## Freeze frame ✅ (hold frame at 1.0 s for 1.5 s)
```
ffmpeg -i in.mp4 -filter_complex "[0:v]trim=0:1,setpts=PTS-STARTPTS[a];[0:v]trim=1:1.04,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=1.5[f];[0:v]trim=1,setpts=PTS-STARTPTS[c];[a][f][c]concat=n=3:v=1:a=0[v]" -map "[v]" out.mp4
```
Pair with effect `flash` + sfx `shutter` for a "photo" moment. (Audio: mute or add a sfx during the freeze.)

## Reverse ✅ (short clips only — loads the clip in memory)
`ffmpeg -i in.mp4 -t 5 -vf reverse -af areverse out.mp4`

## Speed ramp (slow → fast)
Split the moment into clips in the project with different `speed` values (e.g. 1.0 → 0.4 → 2.0) and `cut`
transitions; add `whoosh` at the speed-up. Smooth slow motion from 30 fps footage ✅:
`-vf "minterpolate=fps=60:mi_mode=blend"` (fast) or `mi_mode=mci` (better, much slower).

## Audio waveform for podcasts ✅
```
ffmpeg -i in.mp4 -filter_complex "[0:a]showwaves=s=1080x300:mode=cline:colors=white,format=rgba,colorkey=black:0.1[w];[0:v][w]overlay=0:H-h[v]" -map "[v]" -map 0:a out.mp4
```

## Stabilization ✅ (quick)
Effect `stabilize` (ffmpeg `deshake`). Stronger two-pass (needs ffmpeg with libvidstab, `vidstabdetect` in
`vstudio doctor`): `ffmpeg -i in.mp4 -vf vidstabdetect=shakiness=6 -f null -` then
`ffmpeg -i in.mp4 -vf vidstabtransform=smoothing=20,unsharp=5:5:0.8 out.mp4`.

## HDR (iPhone HLG / PQ) → SDR <a id="hdr"></a>
Check: `ffprobe -v error -select_streams v:0 -show_entries stream=color_transfer -of csv=p=0 in.mov` →
`arib-std-b67` (HLG) or `smpte2084` (PQ) means HDR.
- Best (ffmpeg with libplacebo): `-vf "libplacebo=tonemapping=bt.2390:colorspace=bt709:color_primaries=bt709:color_trc=bt709:format=yuv420p"`
- Good (ffmpeg with zscale): `-vf "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"`
- Fallback ✅ (any ffmpeg, less accurate): `-vf "colorspace=all=bt709:iall=bt2020:fast=1"` then look `natural-pop`.
Do this once to an intermediate file, then edit that file.

## Text without the browser (only if ffmpeg has `drawtext`)
`-vf "drawtext=text='Olá':fontfile=/path/font.ttf:fontsize=72:fontcolor=white:borderw=4:x=(w-tw)/2:y=h*0.7"`
Homebrew's default ffmpeg lacks drawtext — prefer motion templates (better looking anyway).

## Audio
- Replace audio: `ffmpeg -i video.mp4 -i new.wav -map 0:v -map 1:a -c:v copy -shortest out.mp4`
- Extract audio: `ffmpeg -i in.mp4 -vn -c:a libmp3lame -q:a 2 out.mp3`
- Neural voice denoise with an RNNoise model file (`arnndn`): `-af arnndn=m=/path/model.rnnn` (models from
  github.com/GregorR/rnnoise-models — no license file; download at runtime, don't redistribute).
- Remove a hum at 60 Hz: `-af "bandreject=f=60:width_type=q:w=4,bandreject=f=120:width_type=q:w=4"`

## Join without re-encoding (same codec/size only)
Create `list.txt` with lines `file 'a.mp4'` then `ffmpeg -f concat -safe 0 -i list.txt -c copy out.mp4`.
