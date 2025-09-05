#/bin/bash

# Send the logs to the server.
curl -i -X POST -H "Content-Type: media" -F "data=@log.log" http://localhost:8000/gstlog

# Send the video to the server.
curl -i -X POST -H "Content-Type: media" -F "data=@out.avi" http://localhost:8000/video

# Remove first and last lines.
tail -n +5 video_1757103821048.avi > test.avi
head -n -1 test.avi > test2.avi

# test2.avi contains the correct video (it should).