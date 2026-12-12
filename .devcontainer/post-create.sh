#!/bin/bash
# Free Desktop (XFCE) - one-time setup when the computer is first created.
# Cosmetic/preference steps must never fail creation.
set +e

# Standard home folders (shown in the Files sidebar, like the screenshot)
mkdir -p "$HOME/Desktop" "$HOME/Documents" "$HOME/Downloads" "$HOME/Music" \
         "$HOME/Pictures" "$HOME/Public" "$HOME/Templates" "$HOME/Videos"

# VNC password for the web desktop viewer (noVNC asks once, browser remembers)
mkdir -p "$HOME/.vnc"
if [ ! -f "$HOME/.vnc/passwd" ]; then
  printf 'password\npassword\nn\n' | vncpasswd >/dev/null 2>&1 || true
fi

# Light GTK theme + modern flat icons (screenshot-like white windows)
mkdir -p "$HOME/.config/gtk-3.0"
cat > "$HOME/.config/gtk-3.0/settings.ini" <<'GTK'
[Settings]
gtk-theme-name=Arc
gtk-icon-theme-name=Papirus
gtk-font-name=Sans 11
GTK

# Wallpaper via xfconf for the common virtual monitor names (best effort;
# the Dockerfile also overwrote XFCE's default wallpaper file)
for mon in Virtual-1 Virtual1 monitorVirtual1 virtual1; do
  xfconf-query -c xfce4-desktop -p "/backdrop/screen0/$mon/workspace0/background-image" \
    -s /usr/share/backgrounds/custom-wallpaper.jpg >/dev/null 2>&1 || true
  xfconf-query -c xfce4-desktop -p "/backdrop/screen0/$mon/workspace0/last-image" \
    -s /usr/share/backgrounds/custom-wallpaper.jpg >/dev/null 2>&1 || true
done
mkdir -p "$HOME/Pictures"
cp /usr/share/backgrounds/custom-wallpaper.jpg "$HOME/Pictures/wallpaper.jpg" 2>/dev/null || true

# Plank dock (bottom-centre pill dock) launchers
mkdir -p "$HOME/.config/plank/dock1/launchers"
i=1
for app in firefox org.xfce.thunar xfce4-terminal code mousepad ristretto; do
  f="/usr/share/applications/${app}.desktop"
  [ -f "$f" ] || continue
  printf '[PlankDockItemPreferences]\nLauncher=file://%s\n' "$f" > "$HOME/.config/plank/dock1/launchers/dockitem-${i}.dockitem"
  i=$((i+1))
done

# Autostart: dock + Files window open on Home (matches the screenshot)
mkdir -p "$HOME/.config/autostart"
cat > "$HOME/.config/autostart/plank.desktop" <<'EOF'
[Desktop Entry]
Type=Application
Name=Dock
Exec=plank
Hidden=false
NoDisplay=false
X-GNOME-Autostart-enabled=true
EOF
cat > "$HOME/.config/autostart/files-home.desktop" <<'EOF'
[Desktop Entry]
Type=Application
Name=Files
Exec=sh -c "sleep 2; thunar ~"
Hidden=false
NoDisplay=false
X-GNOME-Autostart-enabled=true
EOF

echo "XFCE desktop setup complete."
exit 0
