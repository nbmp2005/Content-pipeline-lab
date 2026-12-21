FROM python:3.12-slim

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1

COPY requirements.txt ./
RUN python -m pip install --no-cache-dir -r requirements.txt

COPY main.py ./
COPY src/ ./src/

ENTRYPOINT ["python", "-u", "main.py"]
CMD ["--sync", "--deployment", "--state-dir", "/data/state", "--output-dir", "/data/articles"]
