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

# Light top panel (like a normal desktop) via panel CSS
cat > "$HOME/.config/gtk-3.0/gtk.css" <<'CSS'
.xfce4-panel { background: rgba(255,255,255,.9); color: #222; }
.xfce4-panel button { color: #222; }
CSS

# Dock pinned to bottom with smaller icons (fully on screen)
mkdir -p "$HOME/.config/plank/dock1"
cat > "$HOME/.config/plank/dock1/settings" <<'PLANK'
[PlankDockPreferences]
Position=3
IconSize=40
ZoomEnabled=false
HideMode=0
PLANK

# XFCE channel settings written directly as XML (xfconfd is not running yet
# during post-create, so xfconf-query cannot set these reliably):
# - compositing OFF (on = black screen in VNC)
# - screensaver + lock OFF (on = black locked screen after idle)
# - wallpaper on the TigerVNC monitor (monitorVNC-0, workspaces 0-3)
XMLDIR="$HOME/.config/xfce4/xfconf/xfce-perchannel-xml"
mkdir -p "$XMLDIR"
cat > "$XMLDIR/xfwm4.xml" <<'XML'
<?xml version="1.0" encoding="UTF-8"?>
<channel name="xfwm4" version="1.0">
  <property name="general" type="empty">
    <property name="use_compositing" type="bool" value="false"/>
  </property>
</channel>
XML
cat > "$XMLDIR/xfce4-screensaver.xml" <<'XML'
<?xml version="1.0" encoding="UTF-8"?>
<channel name="xfce4-screensaver" version="1.0">
  <property name="saver" type="empty">
    <property name="enabled" type="bool" value="false"/>
    <property name="lock-enabled" type="bool" value="false"/>
  </property>
</channel>
XML
cat > "$XMLDIR/xfce4-desktop.xml" <<'XML'
<?xml version="1.0" encoding="UTF-8"?>
<channel name="xfce4-desktop" version="1.0">
  <property name="backdrop" type="empty">
    <property name="screen0" type="empty">
      <property name="monitorVNC-0" type="empty">
        <property name="workspace0" type="empty">
          <property name="last-image" type="string" value="/usr/share/backgrounds/custom-wallpaper.jpg"/>
          <property name="show-desktop-icons" type="bool" value="false"/>
        </property>
        <property name="workspace1" type="empty">
          <property name="last-image" type="string" value="/usr/share/backgrounds/custom-wallpaper.jpg"/>
        </property>
        <property name="workspace2" type="empty">
          <property name="last-image" type="string" value="/usr/share/backgrounds/custom-wallpaper.jpg"/>
        </property>
        <property name="workspace3" type="empty">
          <property name="last-image" type="string" value="/usr/share/backgrounds/custom-wallpaper.jpg"/>
        </property>
      </property>
    </property>
  </property>
</channel>
XML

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
Exec=sh -c "sleep 5; thunar ~"
Hidden=false
NoDisplay=false
X-GNOME-Autostart-enabled=true
EOF

echo "XFCE desktop setup complete."
exit 0
