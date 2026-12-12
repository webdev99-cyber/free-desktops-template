#!/bin/bash
# Runs on every start/wake: start XFCE over VNC, then serve noVNC on 6080
# in the FOREGROUND (a backgrounded viewer gets killed by Codespaces).
set +e

# Clear leftovers from a previous run in this container
pkill -f websockify >/dev/null 2>&1
vncserver -kill :1 >/dev/null 2>&1
pkill Xtigervnc >/dev/null 2>&1
sleep 1
rm -rf /tmp/.X11-unix/X1 /tmp/.X1-lock 2>/dev/null

# XFCE session over TigerVNC (password set in post-create)
vncserver :1 -xstartup xfce4-session -geometry 1920x1080 -depth 24 -rfbport 5901 >/tmp/vnc.log 2>&1

# Web client: noVNC static files + websockify proxy on port 6080 (foreground)
exec websockify --web=/usr/share/novnc/ 127.0.0.1:6080 localhost:5901
