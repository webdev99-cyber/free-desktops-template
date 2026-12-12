FROM ubuntu:22.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && \
    apt-get install -y tigervnc-standalone-server xfce4 xfce4-goodies plank novnc \
      python3-websockify python3-gi gir1.2-gtk-3.0 software-properties-common htop git curl sassc \
      fonts-inter gedit eog gnome-calculator gtk2-engines-murrine dbus-x11 x11-utils && \
    (apt-get remove -y firefox || true) && \
    printf "Package: firefox*\nPin: release o=LP-PPA-mozillateam\nPin-Priority: 1001\n" | tee /etc/apt/preferences.d/mozilla-firefox && \
    add-apt-repository -y ppa:mozillateam/ppa && \
    apt-get update && \
    apt-get install -y firefox && \
    apt-get clean && rm -rf /var/lib/apt/lists/*
# Modern Apple-style look: WhiteSur GTK theme (light, red accent) + WhiteSur squircle icons, system-wide
RUN git clone --depth 1 https://github.com/vinceliuice/WhiteSur-gtk-theme.git /tmp/ws-gtk && \
    cd /tmp/ws-gtk && ./install.sh -c light -t red -m -d /usr/share/themes && \
    git clone --depth 1 https://github.com/vinceliuice/WhiteSur-icon-theme.git /tmp/ws-icons && \
    cd /tmp/ws-icons && ./install.sh -d /usr/share/icons && \
    find /usr/share/themes -maxdepth 1 -name "WhiteSur*" ! -name "WhiteSur-Light-red" -exec rm -rf {} + ; \
    find /usr/share/icons -maxdepth 1 -name "WhiteSur-*" -exec rm -rf {} + ; \
    rm -rf /tmp/ws-gtk /tmp/ws-icons
# Our wallpaper, also overwriting XFCE default files so the stock XFCE config displays it regardless of monitor name.
COPY wallpaper.jpg /usr/share/backgrounds/custom-wallpaper.jpg
RUN for f in /usr/share/backgrounds/xfce/xfce-blue.jpg /usr/share/backgrounds/xfce/xfce-vertical.jpg /usr/share/backgrounds/xubuntu_16.04.png; do \
      [ -d "$(dirname "$f")" ] && cp /usr/share/backgrounds/custom-wallpaper.jpg "$f" || true; \
    done; \
    mkdir -p /usr/share/backgrounds/xfce && cp /usr/share/backgrounds/custom-wallpaper.jpg /usr/share/backgrounds/xfce/custom-wallpaper.jpg
COPY store/appstore.py /usr/local/lib/free-desktops/appstore.py
COPY store/appstore.desktop /usr/share/applications/appstore.desktop
