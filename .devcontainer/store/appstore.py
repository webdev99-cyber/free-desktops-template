#!/usr/bin/env python3
# Free Desktops App Store - a simple graphical app installer.
import os, subprocess, threading, glob, shutil
import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib, Pango

CATEGORIES = ["All Apps", "Internet", "Office", "Media", "Graphics", "Games", "Development", "Utilities"]
NAVY = {"name":0,"blurb":1,"cat":2,"icon":3,"pkgs":4,"url":5,"pkg":6,"bin":7,"dt":8,"pre":9}

# tuple: (name, blurb, category, icon, apt packages or None, deb url or None, deb pkg name, command, desktop file, preinstalled)
APPS = [
 ("Firefox", "Fast, private web browser", "Internet", "firefox", ["firefox"], None, "firefox", "firefox", "firefox.desktop", True),
 ("Thunderbird", "Email, calendar and contacts", "Internet", "thunderbird", ["thunderbird"], None, "thunderbird", "thunderbird", "thunderbird.desktop", False),
 ("Telegram Desktop", "Fast, free messaging app", "Internet", "telegram", ["telegram-desktop"], None, "telegram-desktop", "telegram", "telegram-desktop.desktop", False),
 ("Discord", "Chat and hangouts with friends", "Internet", "discord", None, "https://discord.com/api/downloads/distributions/app/installers/latest?channel=stable&platform=linux&arch=x64", "discord", "discord", "discord.desktop", False),
 ("Zoom", "Video meetings and calls", "Internet", "zoom", None, "https://zoom.us/client/latest/zoom_amd64.deb", "zoom", "zoom", "zoom.desktop", False),
 ("FileZilla", "Move files to other computers", "Internet", "filezilla", ["filezilla"], None, "filezilla", "filezilla", "filezilla.desktop", False),
 ("Transmission", "Shared downloads (torrent)", "Internet", "transmission", ["transmission-gtk"], None, "transmission-gtk", "transmission-gtk", "transmission-gtk.desktop", False),
 ("qBittorrent", "Advanced shared downloads (torrent)", "Internet", "qbittorrent", ["qbittorrent"], None, "qbittorrent", "qbittorrent", "org.qbittorrent.qBittorrent.desktop", False),
 ("LibreOffice Writer", "Word documents and letters", "Office", "libreoffice-writer", ["libreoffice-writer"], None, "libreoffice-writer", "libreoffice", "libreoffice-writer.desktop", False),
 ("LibreOffice Calc", "Spreadsheets and budgets", "Office", "libreoffice-calc", ["libreoffice-calc"], None, "libreoffice-calc", "libreoffice", "libreoffice-calc.desktop", False),
 ("LibreOffice Impress", "Slideshows and presentations", "Office", "libreoffice-impress", ["libreoffice-impress"], None, "libreoffice-impress", "libreoffice", "libreoffice-impress.desktop", False),
 ("VLC", "Plays almost any video or music", "Media", "vlc", ["vlc"], None, "vlc", "vlc", "vlc.desktop", False),
 ("OBS Studio", "Record your screen, stream live", "Media", "obs", ["obs-studio"], None, "obs-studio", "obs", "com.obsproject.Studio.desktop", False),
 ("Audacity", "Record and edit audio", "Media", "audacity", ["audacity"], None, "audacity", "audacity", "audacity.desktop", False),
 ("HandBrake", "Shrink and convert videos", "Media", "handbrake", ["handbrake"], None, "handbrake", "ghb", "org.gnome.HandBrake.desktop", False),
 ("Shotcut", "Free video editor", "Media", "shotcut", ["shotcut"], None, "shotcut", "shotcut", "org.shotcut.Shotcut.desktop", False),
 ("MPV", "Simple, powerful media player", "Media", "mpv", ["mpv"], None, "mpv", "mpv", "mpv.desktop", False),
 ("GIMP", "Photo editing and digital art", "Graphics", "gimp", ["gimp"], None, "gimp", "gimp", "gimp.desktop", False),
 ("Inkscape", "Draw logos and vector art", "Graphics", "inkscape", ["inkscape"], None, "inkscape", "inkscape", "org.inkscape.Inkscape.desktop", False),
 ("Blender", "3D modelling and animation", "Graphics", "blender", ["blender"], None, "blender", "blender", "blender.desktop", False),
 ("Krita", "Digital painting studio", "Graphics", "krita", ["krita"], None, "krita", "krita", "org.kde.krita.desktop", False),
 ("Darktable", "Edit photos like a professional", "Graphics", "darktable", ["darktable"], None, "darktable", "darktable", "darktable.desktop", False),
 ("Minecraft Launcher", "The official Minecraft launcher", "Games", "minecraft-launcher", None, "https://launcher.mojang.com/download/Minecraft.deb", "minecraft-launcher", "minecraft-launcher", "minecraft-launcher.desktop", False),
 ("SuperTux", "Classic platform adventure game", "Games", "supertux", ["supertux"], None, "supertux", "supertux2", "supertux2.desktop", False),
 ("GNOME Mines", "The classic Minesweeper puzzle", "Games", "gnome-mines", ["gnome-mines"], None, "gnome-mines", "gnome-mines", "org.gnome.Mines.desktop", False),
 ("Solitaire", "Classic card games", "Games", "aisleriot", ["aisleriot"], None, "aisleriot", "sol", "aisleriot.desktop", False),
 ("Visual Studio Code", "Code editor from Microsoft", "Development", "code", None, "https://code.visualstudio.com/sha/download?build=stable&os=linux-deb-x64", "code", "code", "code.desktop", False),
 ("KeePassXC", "All your passwords in one safe place", "Utilities", "keepassxc", ["keepassxc"], None, "keepassxc", "keepassxc", "org.keepassxc.KeePassXC.desktop", False),
 ("BleachBit", "Clean up junk files safely", "Utilities", "bleachbit", ["bleachbit"], None, "bleachbit", "bleachbit", "bleachbit.desktop", False),
 ("Minetest", "Build anything block by block, like Minecraft", "Games", "minetest", ["minetest"], None, "minetest", "minetest", "minetest.desktop", False),
 ("SuperTuxKart", "Kart racing with Tux and friends", "Games", "supertuxkart", ["supertuxkart"], None, "supertuxkart", "supertuxkart", "supertuxkart.desktop", False),
 ("Hedgewars", "Hilarious worms-style artillery battles", "Games", "hedgewars", ["hedgewars"], None, "hedgewars", "hedgewars", "hedgewars.desktop", False),
 ("Sauerbraten", "Fast free 3D shooter, runs super light", "Games", "sauerbraten", ["sauerbraten"], None, "sauerbraten", "sauerbraten", "sauerbraten.desktop", False),
 ("AssaultCube", "Lightweight online team shooter", "Games", "assaultcube", ["assaultcube"], None, "assaultcube", "assaultcube", "assaultcube.desktop", False),
 ("Red Eclipse", "Parkour arena shooter", "Games", "redeclipse", ["redeclipse"], None, "redeclipse", "redeclipse", "redeclipse.desktop", False),
 ("Battle for Wesnoth", "Fantasy turn-based strategy battles", "Games", "wesnoth", ["wesnoth"], None, "wesnoth", "wesnoth", "wesnoth.desktop", False),
 ("0 A.D.", "Empire-building real-time strategy", "Games", "0ad", ["0ad"], None, "0ad", "0ad", "0ad.desktop", False),
 ("TORCS", "Stock-car racing simulator", "Games", "torcs", ["torcs"], None, "torcs", "torcs", "torcs.desktop", False),
 ("Neverball", "Roll a ball through tricky mazes", "Games", "neverball", ["neverball"], None, "neverball", "neverball", "neverball.desktop", False),
 ("Extreme Tux Racer", "Downhill penguin sledding races", "Games", "extremetuxracer", ["extremetuxracer"], None, "extremetuxracer", "etr", "etr.desktop", False),
 ("Pingus", "Guide penguins safely home", "Games", "pingus", ["pingus"], None, "pingus", "pingus", "pingus.desktop", False),
 ("Frozen Bubble", "Pop bubbles with your penguin pal", "Games", "frozen-bubble", ["frozen-bubble"], None, "frozen-bubble", "frozen-bubble", "frozen-bubble.desktop", False),
 ("DOSBox", "Run old-school DOS games", "Games", "dosbox", ["dosbox"], None, "dosbox", "dosbox", "dosbox.desktop", False),
 ("ScummVM", "Classic point-and-click adventures", "Games", "scummvm", ["scummvm"], None, "scummvm", "scummvm", "scummvm.desktop", False),
 ("RetroArch", "Play retro console games (bring your game files)", "Games", "retroarch", ["retroarch"], None, "retroarch", "retroarch", "retroarch.desktop", False),
 ("Chocolate Doom", "The original 1993 Doom shooter", "Games", "chocolate-doom", ["chocolate-doom"], None, "chocolate-doom", "chocolate-doom", "chocolate-doom.desktop", False),
 ("Teeworlds", "Fast 2D online shooter-grappler", "Games", "teeworlds", ["teeworlds"], None, "teeworlds", "teeworlds", "teeworlds.desktop", False),
 ("Steam", "Huge games library - best for tiny games here", "Games", "steam", None, "https://cdn.akamai.steamstatic.com/client/installer/steam.deb", "steam", "steam", "steam.desktop", False),
 ("Kdenlive", "Powerful free video editor", "Media", "kdenlive", ["kdenlive"], None, "kdenlive", "kdenlive", "org.kde.kdenlive.desktop", False),
 ("Calibre", "Your ebook library and reader", "Office", "calibre", ["calibre"], None, "calibre", "calibre", "calibre.desktop", False),
 ("Flameshot", "Easy screenshots with editing tools", "Utilities", "flameshot", ["flameshot"], None, "flameshot", "flameshot", "org.flameshot.Flameshot.desktop", False),
 ("CopyQ", "Clipboard history manager", "Utilities", "copyq", ["copyq"], None, "copyq", "copyq", "com.github.hluk.copyq.desktop", False),
 ("MyPaint", "Natural-feeling painting studio", "Graphics", "mypaint", ["mypaint"], None, "mypaint", "mypaint", "mypaint.desktop", False),
 ("Tux Paint", "Fun drawing for younger kids", "Graphics", "tuxpaint", ["tuxpaint"], None, "tuxpaint", "tuxpaint", "tuxpaint.desktop", False),
 ("Celluloid", "Simple, elegant video player", "Media", "celluloid", ["celluloid"], None, "celluloid", "celluloid", "io.github.celluloid_player.Celluloid.desktop", False),
]

def pkg_installed(name):
    try:
        r = subprocess.run(["dpkg", "-s", name], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        return "Status: install ok installed" in r.stdout
    except Exception:
        return False

def app_installed(t):
    if t[5]:
        return pkg_installed(t[6]) or shutil.which(t[7]) is not None
    return all(pkg_installed(p) for p in t[4])

APP_DIRS = ["/usr/share/applications", os.path.expanduser("~/.local/share/applications")]

def find_desktop(t):
    for d in APP_DIRS:
        if os.path.exists(os.path.join(d, t[8])):
            return t[8]
    for d in APP_DIRS:
        for p in sorted(glob.glob(os.path.join(d, "*.desktop"))):
            try:
                f = open(p, errors="ignore")
                for line in f:
                    if line.startswith("Exec="):
                        first = line[5:].strip().split()
                        if first and os.path.basename(first[0]) == t[7]:
                            f.close()
                            return os.path.basename(p)
                f.close()
            except Exception:
                pass
    return None

def run_stream(args, cb):
    env = dict(os.environ)
    env["DEBIAN_FRONTEND"] = "noninteractive"
    proc = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env)
    for line in proc.stdout:
        cb(line.strip())
    return proc.wait()

class Store(Gtk.Window):
    def __init__(self):
        Gtk.Window.__init__(self, title="App Store")
        self.set_default_size(940, 640)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_icon_name("system-software-install")
        self.busy = False
        self.updated = False
        self.category = "All Apps"
        self.query = ""
        self.cards = {}
        self.pairs = []
        header = Gtk.HeaderBar()
        header.set_show_close_button(True)
        header.set_title("App Store")
        header.set_subtitle("Free apps for your computer")
        self.search = Gtk.SearchEntry()
        self.search.set_placeholder_text("Search apps...")
        self.search.connect("search-changed", self.on_search)
        header.pack_end(self.search)
        self.set_titlebar(header)
        body = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=0)
        sidebar = Gtk.ListBox()
        sidebar.set_size_request(175, -1)
        for c in CATEGORIES:
            row = Gtk.ListBoxRow()
            lab = Gtk.Label(xalign=0)
            lab.set_text(c)
            lab.set_margin_top(8)
            lab.set_margin_bottom(8)
            lab.set_margin_start(14)
            row.add(lab)
            sidebar.add(row)
        sidebar.select_row(sidebar.get_row_at_index(0))
        sidebar.connect("row-selected", self.on_category)
        body.pack_start(sidebar, False, False, 0)
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        self.flow = Gtk.FlowBox()
        self.flow.set_selection_mode(Gtk.SelectionMode.NONE)
        self.flow.set_max_children_per_line(3)
        self.flow.set_min_children_per_line(1)
        self.flow.set_homogeneous(True)
        self.flow.set_column_spacing(10)
        self.flow.set_row_spacing(10)
        self.flow.set_margin_top(12)
        self.flow.set_margin_bottom(12)
        self.flow.set_margin_start(12)
        self.flow.set_margin_end(12)
        for t in APPS:
            child = Gtk.FlowBoxChild()
            card = self.make_card(t)
            child.add(card)
            self.flow.add(child)
            self.pairs.append((card, t))
        self.flow.set_filter_func(self.filter_fn)
        scrolled.add(self.flow)
        body.pack_start(scrolled, True, True, 0)
        self.add(body)
        for t in APPS:
            self.refresh_card(t)

    def make_card(self, t):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        box.set_margin_top(12)
        box.set_margin_bottom(12)
        box.set_margin_start(12)
        box.set_margin_end(12)
        box.set_size_request(215, 208)
        theme = Gtk.IconTheme.get_default()
        iname = t[3] if theme.has_icon(t[3]) else "system-software-install"
        try:
            img = Gtk.Image.new_from_pixbuf(theme.load_icon(iname, 56, 0))
        except Exception:
            img = Gtk.Image.new_from_icon_name("system-software-install", Gtk.IconSize.DIALOG)
        img.set_halign(Gtk.Align.CENTER)
        box.pack_start(img, False, False, 0)
        name = Gtk.Label()
        name.set_markup("<b>" + t[0] + "</b>")
        name.set_halign(Gtk.Align.CENTER)
        name.set_ellipsize(Pango.EllipsizeMode.END)
        box.pack_start(name, False, False, 0)
        blurb = Gtk.Label(label=t[1])
        blurb.set_line_wrap(True)
        blurb.set_justify(Gtk.Justification.CENTER)
        blurb.set_max_width_chars(24)
        blurb.set_size_request(-1, 38)
        blurb.get_style_context().add_class("dim-label")
        box.pack_start(blurb, False, False, 0)
        status = Gtk.Label()
        status.set_ellipsize(Pango.EllipsizeMode.END)
        status.set_halign(Gtk.Align.CENTER)
        status.set_size_request(-1, 18)
        box.pack_start(status, False, False, 0)
        spin = Gtk.Spinner()
        spin.set_halign(Gtk.Align.CENTER)
        spin.set_visible(False)
        box.pack_start(spin, False, False, 0)
        acts = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        main_btn = Gtk.Button(label="Install")
        main_btn.get_style_context().add_class("suggested-action")
        main_btn.connect("clicked", self.on_main, t)
        remove_btn = Gtk.Button(label="Remove")
        remove_btn.get_style_context().add_class("destructive-action")
        remove_btn.connect("clicked", self.on_remove, t)
        acts.pack_start(main_btn, True, True, 0)
        acts.pack_start(remove_btn, False, False, 0)
        box.pack_start(acts, False, False, 0)
        self.cards[t[0]] = {"status": status, "spin": spin, "main": main_btn, "remove": remove_btn}
        return box

    def refresh_card(self, t):
        w = self.cards[t[0]]
        if app_installed(t):
            w["main"].set_label("Open")
            w["remove"].set_visible(not t[9])
            w["status"].set_text("Installed")
        else:
            w["main"].set_label("Install")
            w["remove"].set_visible(False)
            w["status"].set_text("")

    def refresh_all(self):
        for t in APPS:
            self.refresh_card(t)
        for w in self.cards.values():
            w["main"].set_sensitive(not self.busy)
            w["remove"].set_sensitive(not self.busy)

    def set_status(self, t, text):
        self.cards[t[0]]["status"].set_text(text[-70:] if text else "")
        return False

    def on_main(self, btn, t):
        if self.busy:
            return
        if app_installed(t):
            self.launch(t)
        else:
            self.start_busy(t, True)

    def on_remove(self, btn, t):
        if not self.busy:
            self.start_busy(t, False)

    def launch(self, t):
        did = find_desktop(t)
        try:
            if did:
                subprocess.Popen(["gtk-launch", did], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
            else:
                subprocess.Popen([t[7]], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        except Exception:
            GLib.idle_add(self.set_status, t, "Could not open this app")

    def start_busy(self, t, installing):
        self.busy = True
        self.refresh_all()
        w = self.cards[t[0]]
        w["spin"].start()
        w["spin"].set_visible(True)
        GLib.idle_add(self.set_status, t, "Starting...")
        threading.Thread(target=self.worker, args=(t, installing), daemon=True).start()

    def line_cb(self, t, line):
        GLib.idle_add(self.set_status, t, line)

    def worker(self, t, installing):
        ok = True
        try:
            if installing and not self.updated:
                GLib.idle_add(self.set_status, t, "Updating the app list (about a minute)...")
                run_stream(["sudo", "-n", "apt-get", "update"], lambda l: self.line_cb(t, l))
                self.updated = True
            if installing:
                if t[5]:
                    deb = "/tmp/fdapp-" + t[6] + ".deb"
                    run_stream(["curl", "-L", "--fail", "-o", deb, t[5]], lambda l: self.line_cb(t, l))
                    rc = run_stream(["sudo", "-n", "apt-get", "install", "-y", deb], lambda l: self.line_cb(t, l))
                else:
                    rc = run_stream(["sudo", "-n", "apt-get", "install", "-y"] + t[4], lambda l: self.line_cb(t, l))
            else:
                pkgs = [t[6]] if t[5] else t[4]
                rc = run_stream(["sudo", "-n", "apt-get", "remove", "-y"] + pkgs, lambda l: self.line_cb(t, l))
            ok = (rc == 0)
        except Exception:
            ok = False
        GLib.idle_add(self.finish, t, ok, installing)

    def finish(self, t, ok, installing):
        self.busy = False
        w = self.cards[t[0]]
        w["spin"].stop()
        w["spin"].set_visible(False)
        self.refresh_all()
        if installing:
            if ok:
                GLib.idle_add(self.set_status, t, "Installed - tap Open")
            else:
                GLib.idle_add(self.set_status, t, "Install failed - try again")
                self.error_dialog("Sorry, " + t[0] + " could not be installed. Check your internet connection and try again.")
        else:
            GLib.idle_add(self.set_status, t, "Removed" if ok else "Could not remove this app")
        return False

    def error_dialog(self, msg):
        dlg = Gtk.MessageDialog(self, 0, Gtk.MessageType.ERROR, Gtk.ButtonsType.OK, msg)
        dlg.set_title("App Store")
        dlg.run()
        dlg.destroy()

    def on_search(self, entry):
        self.query = entry.get_text().strip().lower()
        self.flow.invalidate_filter()

    def on_category(self, listbox, row):
        if row is not None:
            self.category = CATEGORIES[row.get_index()]
            self.flow.invalidate_filter()

    def filter_fn(self, child):
        card = child.get_child()
        t = None
        for c, app in self.pairs:
            if c is card:
                t = app
                break
        if t is None:
            return True
        if self.category != "All Apps" and t[2] != self.category:
            return False
        if self.query and self.query not in (t[0] + " " + t[1]).lower():
            return False
        return True

if __name__ == "__main__":
    win = Store()
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    win.refresh_all()
    Gtk.main()
