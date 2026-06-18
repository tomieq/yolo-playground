#!/bin/bash

# This script mixes two RTSP streams to create a picture-in-picture video
# Main stream fills the view
# Secondary stream placed in bottom-right corner with 1/3 height of main

MAIN_STREAM="rtsp://admin:kamerka@192.168.88.123:554/11"
SECOND_STREAM="rtsp://admin:admin@192.168.88.122:554/main"

ffmpeg \
  -rtsp_transport tcp -i "$MAIN_STREAM" \
  -rtsp_transport tcp -i "$SECOND_STREAM" \
  -filter_complex "[0:v]scale=1280:720[main];[1:v]scale=-1:240[overlay];[main][overlay]overlay=main_w-overlay_w-10:main_h-overlay_h-10" \
  -c:v libx264 \
  -preset veryfast \
  -tune zerolatency \
  -pix_fmt yuv420p \
  -profile:v main \
  -level 3.1 \
  -g 50 \
  -keyint_min 50 \
  -sc_threshold 0 \
  -b:v 2000k \
  -maxrate 2000k \
  -bufsize 4000k \
  -c:a aac -b:a 128k -ar 44100 \
  -f flv \
	"rtmp://x.rtmp.youtube.com/live2/vq17-htm3-8pbu-yb66-19j0"

# Explanation:
# - scale main stream to 1280x720
# - scale overlay stream height to 240 (1/3 of 720), width auto to keep aspect ratio
# - place overlay 10 pixels left and 10 pixels above bottom-right corner
