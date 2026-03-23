FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install flask yt-dlp
EXPOSE 5000
CMD ["python", "downloader.py"]
