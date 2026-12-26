@echo off
"C:\Users\ahsan\AppData\Local\Programs\Python\Python311\python.exe" -c "import sys, subprocess, imageio_ffmpeg; sys.exit(subprocess.call([imageio_ffmpeg.get_ffmpeg_exe()] + sys.argv[1:]))" %*
