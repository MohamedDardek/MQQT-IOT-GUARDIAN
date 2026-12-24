FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY monitor_detect.py .
CMD ["python", "-u", "monitor_detect.py"]
