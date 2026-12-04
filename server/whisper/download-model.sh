#!/bin/sh
# Descarcă modelul Whisper folosit pentru vorbire și pronunție (~182 MB; prea mare pentru GitHub, de aceea nu e în depozit).
set -e
cd "$(dirname "$0")/models" 2>/dev/null || { mkdir -p "$(dirname "$0")/models"; cd "$(dirname "$0")/models"; }
[ -f ggml-small.en-q5_1.bin ] && { echo "modelul există deja"; exit 0; }
curl -fL -o ggml-small.en-q5_1.bin.part https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-small.en-q5_1.bin
mv ggml-small.en-q5_1.bin.part ggml-small.en-q5_1.bin
echo "gata: $(du -h ggml-small.en-q5_1.bin | cut -f1)"
