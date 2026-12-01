"""Baut das Poltergeist-Demo-Video (1920x1080, 30 fps) aus echten Aufnahmen + Pauls Stimme.

Pro Szene (scenes.json): Stimme voice/NN.wav, dazu eine Liste von Clips aus clips/.
Die Szenenlänge = Stimme + Luft; die Clips teilen sich diese Zeit nach Gewicht.
Jede Szene wird EINMAL kodiert (Bild + Ton, gleiche Einstellungen), danach concat mit -c copy.
Aufruf: python build.py [--no-voice]   (ohne Stimme: Platzhalter-Stille mit Schätzlänge)
"""
import json, os, shutil, subprocess, sys, wave
from pathlib import Path

HERE = Path(__file__).parent
CLIPS, VOICE, OUT = HERE / 'clips', HERE.parent / 'docs' / 'voiceover', HERE / 'out'
OUT.mkdir(exist_ok=True)
FPS, W, H = 30, 1920, 1080
FFMPEG = shutil.which('ffmpeg') or 'ffmpeg'
VENC = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', str(FPS)]
AENC = ['-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2']
LEAD, TAIL = 0.35, 0.65  # Luft vor/nach dem Sprechen


def wav_len(p: Path) -> float:
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()


def clip_len(p: Path) -> float:
    meta = p.with_suffix('.json')
    if meta.exists():
        return json.loads(meta.read_text())['duration']
    out = subprocess.run([FFMPEG, '-i', str(p)], capture_output=True, text=True).stderr
    h, m, s = out.split('Duration: ')[1].split(',')[0].split(':')
    return int(h) * 3600 + int(m) * 60 + float(s)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(r.stderr[-2000:])


def scene(i: int, sc: dict, no_voice: bool) -> Path:
    num = f'{i + 1:02d}'
    wav = VOICE / f'{num}.wav'
    speech = wav_len(wav) if (wav.exists() and not no_voice) else sc['estimate']
    total = LEAD + speech + TAIL
    weights = [c.get('w', 1) for c in sc['clips']]
    inputs, parts = [], []
    for k, c in enumerate(sc['clips']):
        src = CLIPS / c['file']
        d = total * weights[k] / sum(weights)
        start = c.get('start', 0.0)
        avail = clip_len(src) - start
        speed = c.get('speed', 1.0)
        inputs += ['-ss', f'{start:.2f}', '-i', str(src)]
        pad = max(0.0, d - avail / speed)
        parts.append(f'[{k}:v]setpts=PTS/{speed},fps={FPS},scale={W}:{H}:flags=lanczos,setsar=1,'
                     f'tpad=stop_mode=clone:stop_duration={pad + 0.1:.2f},trim=duration={d:.3f},setpts=PTS-STARTPTS[v{k}]')
    n = len(sc['clips'])
    fade = f',fade=t=in:st=0:d=0.25,fade=t=out:st={total - 0.3:.3f}:d=0.3'
    graph = ';'.join(parts) + ';' + ''.join(f'[v{k}]' for k in range(n)) + f'concat=n={n}:v=1:a=0{fade}[v]'
    if wav.exists() and not no_voice:
        inputs += ['-i', str(wav)]
        graph += f';[{n}:a]aresample=48000,adelay={int(LEAD * 1000)}:all=1,apad,atrim=duration={total:.3f}[a]'
    else:
        inputs += ['-f', 'lavfi', '-t', f'{total:.3f}', '-i', 'anullsrc=r=48000:cl=stereo']
        graph += f';[{n}:a]anull[a]'
    tmp, final = OUT / f'_tmp_{num}.mp4', OUT / f'scene{num}.mp4'
    run([FFMPEG, '-y', *inputs, '-filter_complex', graph, '-map', '[v]', '-map', '[a]', *VENC, *AENC, '-t', f'{total:.3f}', str(tmp)])
    tmp.replace(final)
    print(f'scene {num}: {total:5.1f}s  ({", ".join(c["file"] for c in sc["clips"])})')
    return final


def main():
    no_voice = '--no-voice' in sys.argv
    scenes = json.loads((HERE / 'scenes.json').read_text(encoding='utf-8'))
    files = [scene(i, sc, no_voice) for i, sc in enumerate(scenes)]
    lst = OUT / 'list.txt'
    lst.write_text(''.join(f"file '{f.name}'\n" for f in files), encoding='utf-8')
    tmp, final = OUT / '_tmp_poltergeist-demo.mp4', OUT / 'poltergeist-demo.mp4'
    run([FFMPEG, '-y', '-f', 'concat', '-safe', '0', '-i', str(lst), '-c', 'copy', '-movflags', '+faststart', str(tmp)])
    tmp.replace(final)
    print('->', final, f'{sum(clip_len(f) for f in files):.1f}s')


if __name__ == '__main__':
    main()
