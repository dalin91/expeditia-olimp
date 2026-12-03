"""Rulează ÎN containerul local/piper: generează ascultările lipsă din server/audio_manifest.json.
Fiecare replică e citită de vocea ei (Piper), replicile se lipesc cu o pauză, volumul se egalizează (loudnorm),
rezultatul e MP3 mono 64 kbit/s în server/static/audio/<hash>.mp3. Fișierele care nu mai sunt în manifest se șterg."""
import json, os, subprocess, sys, tempfile
SRV, VOICES = sys.argv[1], sys.argv[2]
OUT = os.path.join(SRV, 'static', 'audio'); os.makedirs(OUT, exist_ok=True)
man = json.load(open(os.path.join(SRV, 'audio_manifest.json'), encoding='utf-8'))
made = 0
for h, spec in man.items():
    dst = os.path.join(OUT, h + '.mp3')
    if os.path.exists(dst):
        continue
    t = spec['tts']
    with tempfile.TemporaryDirectory() as tmp:
        parts = []
        for k, (voice, text) in enumerate(spec['turns']):
            raw = os.path.join(tmp, f'{k}.wav')
            subprocess.run(['python', '-m', 'piper', '-m', os.path.join(VOICES, voice + '.onnx'), '-f', raw,
                            '--length-scale', str(t['length_scale']), '--sentence-silence', str(t['sentence_silence'])],
                           input=text.encode(), check=True, capture_output=True)
            norm = os.path.join(tmp, f'{k}n.wav')   # aceeași rată pentru toate vocile, ca să se poată lipi
            subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', raw, '-ar', '22050', '-ac', '1', norm], check=True)
            parts.append(norm)
        gap = os.path.join(tmp, 'gap.wav')
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=22050:cl=mono', '-t', str(t['turn_gap']), gap], check=True)
        lst = os.path.join(tmp, 'list.txt')
        with open(lst, 'w') as f:
            for k, pth in enumerate(parts):
                f.write(f"file '{pth}'\n")
                if k < len(parts) - 1:
                    f.write(f"file '{gap}'\n")
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst,
                        '-af', 'loudnorm=I=-18:TP=-2', '-ar', '22050', '-ac', '1', '-c:a', 'libmp3lame', '-b:a', '64k', dst + '.tmp.mp3'], check=True)
        os.replace(dst + '.tmp.mp3', dst)
    made += 1
gone = 0
for fn in os.listdir(OUT):
    if fn.endswith('.mp3') and fn[:-4] not in man:
        os.remove(os.path.join(OUT, fn)); gone += 1
print(f'ascultări: {made} generate, {len(man) - made} existau, {gone} vechi șterse')
