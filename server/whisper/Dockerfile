# Transcriere locală pentru proba de vorbire (whisper.cpp, compilat pe Pi 5 / arm64). Modelul stă în ./models (nu în git).
FROM debian:bookworm-slim AS build
RUN apt-get update && apt-get install -y --no-install-recommends build-essential cmake git ca-certificates && rm -rf /var/lib/apt/lists/*
RUN git clone --depth 1 --branch v1.9.5 https://github.com/ggml-org/whisper.cpp /src
WORKDIR /src
RUN cmake -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=OFF -DGGML_NATIVE=ON -DWHISPER_BUILD_TESTS=OFF \
 && cmake --build build -j4 --target whisper-server
FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg ca-certificates && rm -rf /var/lib/apt/lists/*
COPY --from=build /src/build/bin/whisper-server /usr/local/bin/whisper-server
EXPOSE 8080
CMD ["whisper-server", "-m", "/models/ggml-small.en-q5_1.bin", "--host", "0.0.0.0", "--port", "8080", "--convert", "-t", "4", "-l", "en"]
