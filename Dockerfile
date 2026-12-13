FROM python:3.13-slim
WORKDIR /app
ENV PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1
COPY main.py ./main.py
COPY medication/ ./medication/
CMD ["python", "main.py"]
