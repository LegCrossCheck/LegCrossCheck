# CrossCheck video

The local files for this cut are sources_for_demo/tong.m4a, sources_for_demo/kevin.m4a and one demo MOV in that directory. The recordings and MP4 renders are kept outside Git.

Run from the repository root on macOS with the system SF font. Tested with Python 3.9.

```sh
python3 -m venv /tmp/ccvid
source /tmp/ccvid/bin/activate
python -m pip install -r video/requirements.txt
mkdir -p render
python video/tong.py
python video/kevin.py
python video/tong.py render
python video/kevin.py render
python video/demo.py
python video/join.py
```

The first two scripts generate review sheets. The original video/film.py command also opens the Kevin renderer. The next four produce the Tong, Kevin and Yuhao segments and the combined CrossCheck_preview.mp4 at 1920 × 1080, 30 fps. No captions are burned in. The second segment is segment2_kevin.mp4. The recording ends after K7. K8 is a silent title followed by 0.6 seconds of black.

The optional transcribe.py regenerates raw word timings from the original recordings using faster-whisper base.en. These are reference transcripts with recognition errors. Shot changes and animation cues in tong.py and kevin.py are manually selected against these recordings. Recheck them if replacing audio. The app crop comes from the MOV at 30 seconds (480 × 1010 at 1318,56). The circuit is drawn from section 3.2 of docs/video_shots.md. The traces show the magnitude of right ankle acceleration from round 1. The peak frequency is 54 cycles in 10.1 seconds. The two traces in traces.npz illustrate motion only. The earlier session had a hardware fault and is excluded from performance figures. The app uses a two-second window with 0.5 Hz bins, so the report illustrates the nearby 5.5 Hz bin. See [the video summary](../output/acm/video_results.csv) for the one-wearer results. Five hours of battery life is an estimate.

The demonstration uses audio from the original recording at 59.59 and 85.17 seconds for the replacement words. Two synthesized chimes start at 63.30 and 87.90 seconds. The standalone video retains the original 60 fps stream.

[Onshape source](https://cad.onshape.com/documents/e14dc1485c40e3b75e7e6b18/w/135c832718291de32808fd84/e/ec065b53b1ef8ef051103f51). The STEP exports in hardware/enclosure include the explicitly named Case A v9 assembly and the unversioned Case B right foot Part Studio. The Tong and Kevin segments use the cached mesh file parts.npz, the case geometry, the Feather and IMU models and selected solids of the right assembly. The renderer uses an offscreen OpenGL 3.3 context. Mesh colors, small details, spacing and the left sensor arrangement are illustrative. The version sequence repeats the current case silhouette. The section view, legs, light paths and status light overlays are illustrations.

To rebuild parts.npz from the supplied STEP files, use a separate Python 3.11 environment with cadquery-ocp==8.0.1.1.0 and numpy. Run python video/mesh.py from the repository root. Check the solid indices in studio.py after changing any source CAD. To refresh just the Tong timing reference, run python video/transcribe.py tong in the main video environment.

## Kevin animation

The LED driver and the four-wire cable illustrate the circuit. Component positions, lead routing, joint motion, and scaled-down signal timing are illustrative. The PCB and enclosure geometry comes from the project STEP files. The heel movement follows the phase of a 4.5–6.5 Hz filtered copy of the recorded acceleration magnitude. The graph shows the unfiltered magnitude and the frequency plot uses the entire bounce_R segment. The animation does not measure displacement. The moving phone views are excerpts from the demo MOV. The timer sequence replays the bounce notification to explain the five-second setting. No playback progress bar is drawn.

## Review points

| Combined time | Shot |
|---|---|
| 00:50 | Component close-ups |
| 01:03 | Exploded view and sensor layout |
| 01:33 | IR shield section |
| 02:09 | Kevin begins |
| 02:20 | PN2222 driver close-up |
| 03:05 | Pulse width comparison |
| 03:32 | Heel motion and measured acceleration |
| 03:46 | Crossing and the live app |
| 04:55 | Six crossing postures |
| 05:10 | Yuhao begins |
| 05:23 | Patched speech |
| 06:13 and 06:37 | Notification sounds |
