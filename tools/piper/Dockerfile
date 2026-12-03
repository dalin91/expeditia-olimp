# Voci neurale pentru ascultările de engleză (vezi content/build_audio.py și tools/piper/render.py)
FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir piper-tts==1.3.0
