#!/bin/bash
# Free Desktop (XFCE) - one-time setup when the computer is first created.
# Cosmetic/preference steps must never fail creation.
set +e

DIR=$(cd $(dirname $0) && pwd)
CFG=$DIR/config

# Standard home folders (shown in the Files sidebar)
mkdir -p "$HOME/Desktop" "$HOME/Documents" "$HOME/Downloads" "$HOME/Music" "$HOME/Pictures" "$HOME/Public" "$HOME/Templates" "$HOME/Videos"

# VNC password for the web desktop viewer (noVNC asks once, browser remembers)
mkdir -p "$HOME/.vnc"
if [ ! -f "$HOME/.vnc/passwd" ]; then
  printf "password\npassword\nn\n" | vncpasswd >/dev/null 2>&1 || true
fi

# Desktop appearance and behaviour (verified live config files: WhiteSur
# light theme, traffic-light buttons on the left, minimal top panel,
# gradient wallpaper, compositing off, screensaver/lock off)
mkdir -p "$HOME/.config/xfce4/xfconf/xfce-perchannel-xml"
cp "$CFG/xfconf/"*.xml "$HOME/.config/xfce4/xfconf/xfce-perchannel-xml/"
XMLDIR="$HOME/.config/xfce4/xfconf/xfce-perchannel-xml"
grep -q 'name="theme"' "$XMLDIR/xfwm4.xml" || sed -i 's|<property name="general" type="empty">|<property name="general" type="empty"><property name="theme" type="string" value="WhiteSur-Light-red"/>|' "$XMLDIR/xfwm4.xml"
mkdir -p "$HOME/.config/gtk-3.0"
cp "$CFG/gtk-3.0/gtk.css" "$CFG/gtk-3.0/settings.ini" "$HOME/.config/gtk-3.0/"

# Plank dock (bottom centre) settings and launchers
mkdir -p "$HOME/.config/plank/dock1/launchers"
cp "$CFG/plank-dock1/settings" "$HOME/.config/plank/dock1/"
cp "$CFG/plank-dock1/launchers/"*.dockitem "$HOME/.config/plank/dock1/launchers/"

# Autostart: dock + Files window open on Home
mkdir -p "$HOME/.config/autostart"
cp "$CFG/autostart/plank.desktop" "$CFG/autostart/files-home.desktop" "$HOME/.config/autostart/"

# Wallpaper also in Pictures (desktop config may point here)
cp /usr/share/backgrounds/custom-wallpaper.jpg "$HOME/Pictures/wallpaper.jpg" 2>/dev/null || true

echo "XFCE desktop setup complete."
exit 0
