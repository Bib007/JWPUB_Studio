"""Finder layout for dmgbuild. All positions are in window coordinates."""
import os

app = os.path.abspath(defines["app"])
background = os.path.abspath(defines["background"])
format = "UDZO"
files = [app]
symlinks = {"Applications": "/Applications"}
icon_locations = {"JWPUB Studio.app": (170, 218), "Applications": (490, 218)}
window_rect = ((150, 150), (660, 400))
icon_size = 100
text_size = 13
default_view = "icon-view"
show_status_bar = False
show_tab_view = False
show_toolbar = False
show_sidebar = False
show_pathbar = False
