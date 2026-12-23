FROM python:3.12-slim

# Run as a non-root user; the app only needs to read its own file.
RUN useradd --system --no-create-home appuser
WORKDIR /app
COPY app.py ./

USER appuser
ENV HOST=0.0.0.0 PORT=8000
EXPOSE 8000

HEALTHCHECK --interval=10s --timeout=3s --start-period=5s --retries=3 \
  CMD python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"

CMD ["python3", "app.py"]
