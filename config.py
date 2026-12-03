# Copyright (c) 2010 Aldo Cortesi
# Copyright (c) 2010, 2014 dequis
# Copyright (c) 2012 Randall Ma
# Copyright (c) 2012-2014 Tycho Andersen
# Copyright (c) 2012 Craig Barnes
# Copyright (c) 2013 horsik
# Copyright (c) 2013 Tao Sauvage
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in
# all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

import os
import subprocess
from libqtile import bar, extension, hook, layout, qtile, widget
from libqtile.config import Click, Drag, Group, Key, KeyChord, Match, Screen
from libqtile.lazy import lazy
import colors as qtile_colors

# X11 es el entorno gráfico por defecto

mod = "mod4"              # Sets mod key to SUPER/WINDOWS
myTerm = "wezterm"      # My terminal of choice
myBrowser = "brave-origin-beta"       # My browser of choice
myEmacs = "emacsclient -c -a 'emacs' " # The space at the end is IMPORTANT!

# Allows you to input a name when adding treetab section.
@lazy.layout.function
def add_treetab_section(layout):
    prompt = qtile.widgets_map["prompt"]
    prompt.start_input("Section name: ", layout.cmd_add_section)

# A function for hide/show all the windows in a group
@lazy.function
def minimize_all(qtile):
    for win in qtile.current_group.windows:
        if hasattr(win, "toggle_minimize"):
            win.toggle_minimize()

def get_battery_info():
    import subprocess
    import re
    import time
    try:
        acpi_out = subprocess.check_output("acpi -b", shell=True, text=True).strip()
        if not acpi_out:
            return "No Bat"

        # Capturar todas las baterías reportadas por acpi
        matches = re.findall(r"Battery\s+(\d+):\s*([^,]+),\s*(\d+)%", acpi_out)
        if not matches:
            return "Bat State Err"

        # Alternar entre las baterías detectadas cada 30 segundos
        cycle_sec = 30
        idx = (int(time.time()) // cycle_sec) % len(matches)
        bat_num, status, percent_str = matches[idx]
        percent = int(percent_str)
        status = status.strip()

        # Verificar si hay energía externa conectada usando acpi -a
        try:
            ac_out = subprocess.check_output("acpi -a", shell=True, text=True).strip()
            is_charging = "on-line" in ac_out
        except Exception:
            is_charging = any(s.strip() in ("Charging", "Full") for _, s, _ in matches)

        if is_charging:
            icon = '<span foreground="#e5c07b">󱐋</span>'
        else:
            icon = '<span foreground="#5c6370">󱐌</span>'

        # Color según porcentaje
        if percent < 20:
            color = "#e06c75"
        elif percent < 50:
            color = "#d19a66"
        else:
            color = "#98c300"

        # Etiqueta: mostrar "B0: " o "B1: " si hay más de una batería, omitir si solo hay una
        prefix = f"B{bat_num}: " if len(matches) > 1 else ""

        return f"{icon} <span foreground=\"{color}\">{prefix}{percent}%</span>"
    except Exception:
        return "Bat Err"

# A function for toggling between MAX and MONADTALL layouts
@lazy.function
def maximize_by_switching_layout(qtile):
    current_layout_name = qtile.current_group.layout.name
    if current_layout_name == 'monadtall':
        qtile.current_group.layout = 'max'
    elif current_layout_name == 'max':
        qtile.current_group.layout = 'monadtall'

# A function to cycle a single window's state between Tiled, Floating, and Maximized
@lazy.function
def cycle_window_state(qtile):
    win = qtile.current_window
    if not win:
        return
    is_maximized = getattr(win, "maximized", False)
    is_floating = getattr(win, "floating", False)
    if is_maximized:
        win.maximized = False
        win.floating = False
    elif is_floating:
        win.maximized = True
    else:
        win.floating = True

keys = [
    # The essentials
    Key([mod], "Return", lazy.spawn(myTerm), desc="Terminal"),
    # Use 'rofi' as your run launcher.
    # Key([mod, "shift"], "Return", lazy.spawn("rofi -show drun -show-icons"), desc='Run Launcher'),
    # Lanzador de aplicaciones (utiliza frame invisible y lo decora al vuelo)
    Key([mod], "space", lazy.spawn('emacsclient -cF "((name . \\"emacs-run-launcher\\")(visibility . nil))" -e "(dt/emacs-run-launcher)"'), desc='Run Launcher'),
    # Lanzador de capturas de pantalla
    Key([mod], "Print", lazy.spawn('emacsclient -cF "((name . \\"emacs-screenshot-launcher\\")(visibility . nil))" -e "(my/screenshot-launcher)"'), desc='Screenshot Menu'),
    Key([], "Print", lazy.spawn("flameshot gui --path /home/zalo/Pictures/Screenshots/"), desc="Flameshot screenshots"),
    Key([mod], "w", lazy.spawn(myBrowser), desc='Web browser'),
    Key([mod], "b", lazy.hide_show_bar(position='all'), desc="Toggles the bar to show/hide"),
    Key([mod], "Tab", lazy.next_layout(), desc="Toggle between layouts"),
    Key([mod], "q", lazy.window.kill(), desc="Kill focused window"),
    Key([mod, "shift"], "r", lazy.reload_config(), desc="Reload the config"),
    Key([mod, "shift"], "q", lazy.shutdown(), desc="Shutdown Qtile"),
    Key([mod], "r", lazy.spawncmd(), desc="Spawn a command using a prompt widget"),
    Key([mod], "F5", lazy.spawn("brightnessctl set 10%-"), desc="Bajar brillo 10%"),
    Key([mod], "F6", lazy.spawn("brightnessctl set +10%"), desc="Subir brillo 10%"),
    # Switch between windows
    # Some layouts like 'monadtall' only need to use j/k to move
    # through the stack, but other layouts like 'columns' will
    # require all four directions h/j/k/l to move around.
    Key([mod], "h", lazy.layout.left(), desc="Move focus to left"),
    Key([mod], "l", lazy.layout.right(), desc="Move focus to right"),
    Key([mod], "j", lazy.layout.down(), desc="Move focus down"),
    Key([mod], "k", lazy.layout.up(), desc="Move focus up"),
    # Key([mod], "space", lazy.layout.next(), desc="Move window focus to other window"),
    Key([mod], "u", lazy.spawn("/home/zalo/.local/bin/whatrust --toggle"), desc="Toggle WhatRust visibility"),
    # Move windows between left/right columns or move up/down in current stack.
    # Moving out of range in Columns layout will create new column.
    Key([mod, "shift"], "h",
        lazy.layout.shuffle_left(),
        lazy.layout.move_left().when(layout=["treetab"]),
        desc="Move window to the left/move tab left in treetab"),

    Key([mod, "shift"], "l",
        lazy.layout.shuffle_right(),
        lazy.layout.move_right().when(layout=["treetab"]),
        desc="Move window to the right/move tab right in treetab"),

    Key([mod, "shift"], "j",
        lazy.layout.shuffle_down(),
        lazy.layout.section_down().when(layout=["treetab"]),
        desc="Move window down/move down a section in treetab"
    ),
    Key([mod, "shift"], "k",
        lazy.layout.shuffle_up(),
        lazy.layout.section_up().when(layout=["treetab"]),
        desc="Move window downup/move up a section in treetab"
    ),

    # Toggle between split and unsplit sides of stack.
    # Split = all windows displayed
    # Unsplit = 1 window displayed, like Max layout, but still with
    # multiple stack panes
    Key([mod, "shift"], "space", lazy.layout.toggle_split(), desc="Toggle between split and unsplit sides of stack"),

    # Treetab prompt
    Key([mod, "shift"], "a", add_treetab_section, desc='Prompt to add new section in treetab'),

    # Grow/shrink windows left/right.
    # This is mainly for the 'monadtall' and 'monadwide' layouts
    # although it does also work in the 'bsp' and 'columns' layouts.
    Key([mod], "equal",
        lazy.layout.grow_left().when(layout=["bsp", "columns"]),
        lazy.layout.grow().when(layout=["monadtall", "monadwide"]),
        desc="Grow window to the left"
    ),
    Key([mod], "minus",
        lazy.layout.grow_right().when(layout=["bsp", "columns"]),
        lazy.layout.shrink().when(layout=["monadtall", "monadwide"]),
        desc="Grow window to the left"
    ),

    # Grow windows up, down, left, right.  Only works in certain layouts.
    # Works in 'bsp' and 'columns' layout.
    Key([mod, "control"], "h", lazy.layout.grow_left(), desc="Grow window to the left"),
    Key([mod, "control"], "l", lazy.layout.grow_right(), desc="Grow window to the right"),
    Key([mod, "control"], "j", lazy.layout.grow_down(), desc="Grow window down"),
    Key([mod, "control"], "k", lazy.layout.grow_up(), desc="Grow window up"),
    Key([mod], "n", lazy.layout.normalize(), desc="Reset all window sizes"),
    Key([mod], "m", lazy.layout.maximize(), desc='Toggle between min and max sizes'),
    Key([mod], "t", lazy.window.toggle_floating(), desc='toggle floating'),
    Key([mod], "f", maximize_by_switching_layout(), lazy.window.toggle_fullscreen(), desc='toggle fullscreen'),
    Key([mod], "z", cycle_window_state(), desc='Cycle focused window state (Tiled -> Floating -> Maximized)'),
    Key([mod], "Escape", lazy.spawn("slock"), desc="Lock screen with slock"),
    Key([mod, "shift"], "m", minimize_all(), desc="Toggle hide/show all windows on current group"),


    # Programas de Emacs lanzados directamente con SUPER + CTRL + tecla
    Key([mod], "e", lazy.spawn(myEmacs), desc='Emacs Dashboard'),
    # Key([mod, "control"], "a", lazy.spawn(myEmacs + "--eval '(emms-play-directory-tree \"~/Music/\")'"), desc='Emacs EMMS'),
    Key([mod, "control"], "b", lazy.spawn(myEmacs + "--eval '(ibuffer)'"), desc='Emacs Ibuffer'),
    Key([mod, "control"], "d", lazy.spawn(myEmacs + "~"), desc='Emacs Dired'),
    # Key([mod, "control"], "y", lazy.spawn(myEmacs + "--eval '(dt/emacs-run-planner .)'"), desc='Emacs Planner Org-Agenda'),
    Key([mod, "control"], "s", lazy.spawn(myEmacs + "--eval '(eshell)'"), desc='Emacs Eshell'),
    Key([mod, "control"], "e", lazy.spawn(myEmacs + "--eval '(+vterm/here nil)'"), desc='Emacs Vterm'),
    Key([mod, "control"], "w", lazy.spawn(myEmacs + "--eval '(eww \"html.duckduckgo.com\")'"), desc='Emacs EWW'),
    Key([mod, "control"], "F4", lazy.spawn("killall emacs"),
                                lazy.spawn("/usr/bin/emacs --daemon"),
                                desc='Kill/restart the Emacs daemon'),
    # Atajos para herramientas TUI en Wezterm
    Key([mod], "F10", lazy.spawn("wezterm start -- bluetuith"), desc="bluetuith"),
    Key([mod], "F8", lazy.spawn("wezterm start -- impala"), desc="impala"),
    Key([mod], "F3", lazy.spawn("wezterm start -- pulsemixer"), desc="pulsemixer"),
    # Atajos para lanzar aplicaciones específicas en las teclas 6-9
    Key([mod], "6", lazy.spawn(myEmacs), desc="Open Emacsclient"),
    Key([mod], "7", lazy.spawn("keepassxc"), desc="Open KeePassXC"),
    Key([mod], "8", lazy.spawn("flatpak run com.valvesoftware.Steam"), desc="Open Steam"),
    Key([mod], "9", lazy.spawn("wezterm start -- btop"), desc="Open btop in Wezterm"),
    # Navegación rápida de workspaces (estilo XFCE4 con envoltura automática)
    Key(["control", "mod1"], "Right", lazy.screen.next_group(), desc="Switch to next workspace"),
    Key(["control", "mod1"], "Left", lazy.screen.prev_group(), desc="Switch to previous workspace"),
    # Menú de contraseñas con rofi-pass
    # Key([mod], "p", lazy.spawn("keepassxc"), desc="Password menu")
    Key([mod], "period", lazy.spawn("lup --zoom-in")),
    Key([mod], "comma", lazy.spawn("lup --zoom-out")),
]

groups = []
group_names = ["1", "2", "3", "4", "5"]

# Uncomment only one of the following lines
group_labels = ["⬤", "⬤", "⬤", "⬤", "⬤"]
#group_labels = ["1", "2", "3", "4", "5"]
#group_labels = ["DEV", "WWW", "SYS", "DOC", "VBOX"]

# The default layout for each of the 5 workspaces
group_layouts = ["monadtall", "monadtall", "monadtall", "monadtall", "monadtall"]

for i in range(len(group_names)):
    matches = None
    # Asignar Steam al workspace 5 (índice 4 en base 0)
    if group_names[i] == "5":
        matches = [Match(wm_class="steam"), Match(wm_class="Steam")]
        
    groups.append(
        Group(
            name=group_names[i],
            layout=group_layouts[i].lower(),
            label=group_labels[i],
            matches=matches,
        ))
 
for g in groups:
    keys.extend(
        [
            # mod1 + letter of group = switch to group
            Key(
                [mod],
                g.name,
                lazy.group[g.name].toscreen(),
                desc="Switch to group {}".format(g.name),
            ),
            # mod1 + shift + letter of group = move focused window to group
            Key(
                [mod, "shift"],
                g.name,
                lazy.window.togroup(g.name, switch_group=False),
                desc="Move focused window to group {}".format(g.name),
            ),
        ]
    )

colors = qtile_colors.DoomOne

layout_theme = {"border_width": 2,
                "margin": 12,
                "border_focus": colors[8],
                "border_normal": colors[0]
                }

layouts = [
    layout.MonadTall(**layout_theme),
    layout.MonadWide(**layout_theme),
    layout.Tile(**layout_theme),
    layout.Max(**layout_theme),
    #layout.Bsp(**layout_theme),
    #layout.Floating(**layout_theme)
    #layout.RatioTile(**layout_theme),
    #layout.VerticalTile(**layout_theme),
    #layout.Matrix(**layout_theme),
    #layout.Stack(**layout_theme, num_stacks=2),
    #layout.Columns(**layout_theme),
    #layout.TreeTab(
    #     font = "Ubuntu Bold",
    #     fontsize = 11,
    #     border_width = 0,
    #     bg_color = colors[0],
    #     active_bg = colors[8],
    #     active_fg = colors[2],
    #     inactive_bg = colors[1],
    #     inactive_fg = colors[0],
    #     padding_left = 8,
    #     padding_x = 8,
    #     padding_y = 6,
    #     sections = ["ONE", "TWO", "THREE"],
    #     section_fontsize = 10,
    #     section_fg = colors[7],
    #     section_top = 15,
    #     section_bottom = 15,
    #     level_shift = 8,
    #     vspace = 3,
    #     panel_width = 240
    #     ),
    #layout.Zoomy(**layout_theme),
]

widget_defaults = dict(
    font="Ubuntu Bold",
    fontsize = 12,
    padding = 0,
    background=colors[0]
)

extension_defaults = widget_defaults.copy()

def tray_widget():
    return widget.Systray(padding=6)

def init_widgets_list(include_tray=True):
    widgets_list = [
        widget.Spacer(length = 8),
        widget.Image(
                 filename = "~/.config/qtile/icons/cachyos.svg",
                 scale = "False",
                 # scale = "True",
                 ),
        widget.Prompt(
                 font = "Ubuntu Mono",
                 fontsize=14,
                 foreground = colors[1]
        ),
        widget.GroupBox(
                 fontsize = 8,
                 margin_y = 5,
                 margin_x = 10,
                 padding_y = 0,
                 padding_x = 2,
                 borderwidth = 3,
                 active = colors[8],
                 inactive = colors[9],
                 rounded = False,
                 highlight_color = colors[0],
                 highlight_method = "line",
                 this_current_screen_border = colors[7],
                 this_screen_border = colors [4],
                 other_current_screen_border = colors[7],
                 other_screen_border = colors[4],
                 ),
        widget.TextBox(
                 text = '|',
                 font = "Ubuntu Mono",
                 foreground = colors[9],
                 padding = 2,
                 fontsize = 14
                 ),
        widget.LaunchBar(
                 progs = [("🌎", "firefox", "Firefox web browser"),
                          ("🚀", "wezterm", "Wezterm terminal"),
                          ("📁", "pcmanfm", "PCManFM file manager"),
                          ("🔑", "keepassxc", "Password Manager")
                         ],
                 fontsize = 12,
                 padding = 5,
                 foreground = colors[3],
        ),
        widget.TextBox(
                 text = '|',
                 font = "Ubuntu Mono",
                 foreground = colors[9],
                 padding = 2,
                 fontsize = 14
                 ),
        # widget.CurrentLayout(
          #       foreground = colors[1],
          #       padding = 5
          #       ),
        # widget.TextBox(
          #       text = '|',
          #       font = "Ubuntu Mono",
          #       foreground = colors[9],
          #       padding = 2,
          #       fontsize = 14
          #       ),
        widget.WindowName(
                 foreground = colors[6],
                 padding = 8,
                 max_chars = 40
                 ),
        widget.GenPollText(
                 update_interval = 10,
                 func = get_battery_info,
                 padding = 8,
                 markup = True,
                 ),
       # widget.GenPollText(
       #          update_interval = 300,
       #          func = lambda: subprocess.check_output("printf $(uname -r)", s#hell=True, text=True),
       #          foreground = colors[3],
       #          padding = 8,
       #          fmt = '{}',
       #          ),
        widget.CPU(
                 foreground = colors[5],
                 padding = 8,
                 mouse_callbacks = {'Button1': lambda: qtile.cmd_spawn(myTerm + ' -e htop')},
                 format = 'Cpu: {load_percent}%',
                 ),
        widget.Memory(
                 foreground = colors[8],
                 padding = 8,
                 mouse_callbacks = {'Button1': lambda: qtile.cmd_spawn(myTerm + ' -e htop')},
                 format = '{MemUsed: .0f}{mm}',
                 fmt = 'Mem: {}',
                 ),
        widget.DF(
                 update_interval = 60,
                 foreground = colors[7],
                 padding = 8,
                 mouse_callbacks = {'Button1': lambda: qtile.cmd_spawn('notify-disk')},
                 partition = '/',
                 format = '[{p}] {uf:.1f}{m} ({r:.0f}%)',
                 # format = '{uf}{m} free',
                 fmt = 'Disk: {}',
                 visible_on_warn = False,
                 ),
        widget.Volume(
                 foreground = colors[5],
                 padding = 8,
                 fmt = 'Vol: {}',
                 ),
        widget.KeyboardLayout(
          configured_keyboards=['us', 'latam'],
          display_map={'us': 'EN', 'latam': 'ES'},
          foreground=colors[1],
          padding=8,
        ),
        widget.Backlight(
          backlight_name="intel_backlight",
          fmt="Brillo: {}",
          padding = 8,
          change_command="brightnessctl set {0: .0f}%",
          step=10,
        ),
        widget.Clock(
                 foreground = colors[8],
                 padding = 8,
                 mouse_callbacks = {'Button1': lambda: qtile.cmd_spawn('notify-date')},
                 ## Uncomment for date and time
                 format = "%a, %b %d - %H:%M",
                 ## Uncomment for time only
                 # format = "%I:%M %p",
                 ),
    ]

    if include_tray:
        widgets_list.extend([
            tray_widget(),
            widget.Spacer(length=8),
        ])

    return widgets_list

screens = [
    Screen(top=bar.Bar(widgets=init_widgets_list(include_tray=True), margin=[8, 12, 0, 12], size=30))
]

def window_to_prev_group(qtile):
    if qtile.currentWindow is not None:
        i = qtile.groups.index(qtile.currentGroup)
        qtile.currentWindow.togroup(qtile.groups[i - 1].name)

def window_to_next_group(qtile):
    if qtile.currentWindow is not None:
        i = qtile.groups.index(qtile.currentGroup)
        qtile.currentWindow.togroup(qtile.groups[i + 1].name)

mouse = [
    Drag([mod], "Button1", lazy.window.set_position_floating(), start=lazy.window.get_position()),
    Drag([mod], "Button3", lazy.window.set_size_floating(), start=lazy.window.get_size()),
    Click([mod], "Button2", lazy.window.bring_to_front()),
    # Drag(["mod1"], "Button1", lazy.window.set_position_floating(), start=lazy.window.get_position()),
    # Drag(["mod1"], "Button3", lazy.window.set_size_floating(), start=lazy.window.get_size()),
    # Click(["mod1"], "Button2", lazy.window.bring_to_front()),
    Click(["mod1"], "Button2", lazy.widget["keyboardlayout"].next_keyboard()),
    Click([], "Button8", lazy.screen.prev_group()),
    Click([], "Button9", lazy.screen.next_group()),
]

dgroups_key_binder = None
dgroups_app_rules = []  # type: list
follow_mouse_focus = True
bring_front_click = False
cursor_warp = False
floating_layout = layout.Floating(
    border_focus=colors[8],
    border_width=2,
    float_rules=[
        # Run the utility of `xprop` to see the wm class and name of an X client.
        *layout.Floating.default_float_rules,
        Match(wm_class="confirmreset"),    # gitk
        Match(wm_class="dialog"),          # dialog boxes
        Match(wm_class="download"),        # downloads
        Match(wm_class="error"),           # error msgs
        Match(wm_class="file_progress"),   # file progress boxes
        Match(wm_class='kdenlive'),        # kdenlive
        Match(wm_class="makebranch"),      # gitk
        Match(wm_class="maketag"),         # gitk
        Match(wm_class="notification"),    # notifications
        Match(wm_class='pinentry-gtk-2'),  # GPG key password entry
        Match(wm_class="ssh-askpass"),     # ssh-askpass
        Match(wm_class="toolbar"),         # toolbars
        Match(wm_class="Yad"),             # yad boxes
        Match(title="branchdialog"),       # gitk
        Match(title='Confirmation'),       # tastyworks exit box
        Match(title="emacs-run-launcher"), # dt/emacs-run-launcher
        Match(title="emacs-screenshot-launcher"),
        Match(title="emacs-planner"),
        Match(title="pinentry"),           # GPG key password entry
        Match(title='Qalculate!'),         # qalculate-gtk
        Match(title="tastycharts"),        # tastytrade pop-out charts
        Match(title="tastytrade"),         # tastytrade pop-out side gutter
        Match(title="tastytrade - Portfolio Report"), # tastytrade pop-out allocation
        Match(wm_class="tasty.javafx.launcher.LauncherFxApp"), # tastytrade settings
        Match(wm_class="keepassxc"),       # KeePassXC password manager
        Match(wm_class="KeePassXC"),
        Match(wm_class="localsend"),
    ]
)
auto_fullscreen = True
focus_on_window_activation = "focus"
reconfigure_screens = True

# If things like steam games want to auto-minimize themselves when losing
# focus, should we respect this or not?
auto_minimize = True

# wl_input_rules = None

@hook.subscribe.startup_once
def start_once():
    home = os.path.expanduser("~")
    try:
        subprocess.call([home + "/.config/qtile/autostart-x11"])
    except Exception:
        pass
    
@hook.subscribe.client_managed
def center_keepassxc(client):
    wm_class = client.window.get_wm_class()
    if wm_class and any(c.lower() == 'keepassxc' for c in wm_class):
        screen = client.qtile.current_screen
        x = screen.x + (screen.width - client.width) // 2
        y = screen.y + (screen.height - client.height) // 2
        client.place(x, y, client.width, client.height, borderwidth=client.borderwidth, bordercolor=client.bordercolor, above=True)

# XXX: Gasp! We're lying here. In fact, nobody really uses or cares about this
# string besides java UI toolkits; you can see several discussions on the
# mailing lists, GitHub issues, and other WM documentation that suggest setting
# this string if your java app doesn't work correctly. We may as well just lie
# and say that we're a working one by default.
#
# We choose LG3D to maximize irony: it is a 3D non-reparenting WM written in
# java that happens to be on java's whitelist.
# wmname = "LG3D"
