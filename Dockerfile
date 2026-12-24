FROM python:3.13-slim

WORKDIR /build
COPY pyproject.toml README.md LICENSE ./
COPY sosad ./sosad
COPY discord ./discord
RUN pip install --no-cache-dir . && rm -rf /build

WORKDIR /app
RUN useradd --create-home sosad && chown sosad /app
USER sosad

CMD ["python", "bot.py"]
