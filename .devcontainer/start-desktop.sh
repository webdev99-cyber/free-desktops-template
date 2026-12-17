#!/bin/bash
# Start desktop services and exit cleanly. A foreground websockify process in
# postStartCommand leaves Codespaces stuck on “Setting up your codespace”.
set -eu

# Clear leftovers from a previous start.
pkill -x websockify >/dev/null 2>&1 || true
vncserver -kill :1 >/dev/null 2>&1 || true
pkill -x Xtigervnc >/dev/null 2>&1 || true
sleep 1
rm -f /tmp/.X11-unix/X1 /tmp/.X1-lock

# XFCE session over TigerVNC (password is set during post-create).
vncserver :1 -xstartup xfce4-session -geometry 1920x1080 -depth 24 -rfbport 5901 -localhost >/tmp/vnc.log 2>&1

# Run noVNC on the forwarded Codespaces port, without blocking the lifecycle hook.
nohup websockify --web=/usr/share/novnc/ 127.0.0.1:6080 localhost:5901 >/tmp/novnc.log 2>&1 </dev/null &
echo $! >/tmp/novnc.pid

# Verify the forwarded HTTP endpoint before reporting the Codespace as ready.
for attempt in $(seq 1 20); do
  if curl --silent --fail http://127.0.0.1:6080/vnc.html >/dev/null; then
    echo "Desktop ready on port 6080."
    exit 0
  fi
  if ! kill -0 "$(cat /tmp/novnc.pid)" 2>/dev/null; then
    cat /tmp/novnc.log
    exit 1
  fi
  sleep 1
done
cat /tmp/novnc.log
exit 1
