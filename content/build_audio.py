"""Generează ascultările de engleză cu Piper (local, pe Pi), din server/audio_manifest.json (scris de build_english.py).
Cere Docker și vocile Piper în PIPER_VOICES (implicit /opt/docker/piper/voices). Imaginea local/piper:2 se construiește
din tools/piper/Dockerfile dacă lipsește. Ascultările deja generate nu se refac (numele = hash-ul textului și al vocii).
Fișierele MP3 nu intră în git (server/static/audio/); se refac cu:  python3 content/build_audio.py"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
VOICES = os.environ.get('PIPER_VOICES', '/opt/docker/piper/voices')
IMG = 'local/piper:2'
if not os.path.isdir(VOICES):
    sys.exit(f'Lipsesc vocile Piper în {VOICES} (descarcă-le cu: docker run --rm -v {VOICES}:/v {IMG} python -m piper.download_voices --download-dir /v <voce>)')
if subprocess.run(['docker', 'image', 'inspect', IMG], capture_output=True).returncode:
    subprocess.run(['docker', 'build', '-q', '-t', IMG, os.path.join(ROOT, 'tools', 'piper')], check=True)
srv = os.path.join(ROOT, 'server')
subprocess.run(['docker', 'run', '--rm', '--user', f'{os.getuid()}:{os.getgid()}', '-e', 'HOME=/tmp',
                '-v', f'{srv}:/srv', '-v', f'{VOICES}:/voices:ro', '-v', f'{os.path.join(ROOT, "tools", "piper")}:/tool:ro',
                IMG, 'python', '/tool/render.py', '/srv', '/voices'], check=True)
