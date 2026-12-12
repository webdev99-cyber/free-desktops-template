FROM mcr.microsoft.com/devcontainers/base:ubuntu-22.04
USER root
ENV DEBIAN_FRONTEND=noninteractive

# XFCE desktop (looks like a normal desktop: top panel, file manager, dock)
# + TigerVNC + noVNC web client on port 6080.
# Firefox via Mozilla PPA because Ubuntu's apt firefox is a snap stub
# that cannot run inside a container (same approach as proven XFCE codespaces).
RUN apt-get update && \
    apt-get install -y tigervnc-standalone-server xfce4 xfce4-goodies plank novnc python3-websockify papirus-icon-theme arc-theme software-properties-common htop && \
    (apt-get remove -y firefox || true) && \
    printf 'Package: firefox*\nPin: release o=LP-PPA-mozillateam\nPin-Priority: 1001\n' | tee /etc/apt/preferences.d/mozilla-firefox && \
    add-apt-repository -y ppa:mozillateam/ppa && \
    apt-get update && \
    apt-get install -y firefox && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

# Our wallpaper, also overwriting XFCE's default file so the stock
# XFCE config displays it regardless of monitor name.
COPY wallpaper.jpg /usr/share/backgrounds/custom-wallpaper.jpg
RUN for f in /usr/share/backgrounds/xfce/xfce-blue.jpg /usr/share/backgrounds/xfce/xfce-vertical.jpg /usr/share/backgrounds/xubuntu_16.04.png; do \
      [ -d "$(dirname "$f")" ] && cp /usr/share/backgrounds/custom-wallpaper.jpg "$f" || true; \
    done; \
    mkdir -p /usr/share/backgrounds/xfce && cp /usr/share/backgrounds/custom-wallpaper.jpg /usr/share/backgrounds/xfce/custom-wallpaper.jpg
