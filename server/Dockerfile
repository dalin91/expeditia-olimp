FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 DATA_DIR=/data PORT=8080 TZ=Europe/Bucharest
WORKDIR /app
RUN useradd --uid 10001 --create-home olimp && mkdir -p /data && chown olimp:olimp /data
COPY --chown=olimp:olimp server.py robo.json answers.json english_answers.json placement_en.json /app/
COPY --chown=olimp:olimp static /app/static
USER olimp
EXPOSE 8080
HEALTHCHECK --interval=60s --timeout=5s --retries=3 CMD python -c "import urllib.request,sys; urllib.request.urlopen('http://127.0.0.1:8080/healthz',timeout=4)" || exit 1
CMD ["python", "server.py"]
