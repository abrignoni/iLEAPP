""" The header in the LEAPPs App's color """

import tkinter as tk
import webbrowser

from leapp_functions import leapp
from leapp_functions.app.gui import images
from leapp_functions.app.gui.scale import FACTOR, px


GEAR_SIZE = px(32)
LOGO_HEIGHT = px(51)


class Gear(tk.Label):
    """ The icon that opens the Settings window. It sits on the header band: header_icon at rest,
    header_icon_hover under the pointer. """

    def __init__(self, parent, app):
        colors = app.colors
        self.pictures = {bright: images.load_icon("settings", GEAR_SIZE, color)
                         for bright, color in ((False, colors.header_icon),
                                               (True, colors.header_icon_hover))}
        super().__init__(parent, image=self.pictures[False], bg=colors.header_bg, borderwidth=0)
        self.app = app
        self.bind("<Enter>", lambda _event: self.show(True))
        self.bind("<Motion>", lambda _event: self.show(True))
        self.bind("<Leave>", lambda _event: self.show(False))
        self.bind("<ButtonRelease-1>", self.on_release)

    def show(self, bright):
        """ The icon as it is under the pointer, or at rest. """
        self.configure(image=self.pictures[bright])

    def on_release(self, event):
        """ Opened when the button is released over the icon, as a button does. """
        if self.winfo_containing(event.x_root, event.y_root) is self:
            self.show(False)
            # The main window opens it: see settings.SettingsControl
            self.app.event_generate("<<OpenSettings>>")


class Header(tk.Frame):
    """ Header of the main window """
    def __init__(self, parent, app):
        colors = self.colors = app.colors
        super().__init__(parent, bg=colors.header_bg)

        if FACTOR > 1:  # the report's banner is the same picture, large enough to stay sharp
            self.leapp_logo = images.load(f"{leapp.name}_banner.png", LOGO_HEIGHT, images.ELEMENTS)
        else:
            self.leapp_logo = images.load(f"{leapp.name}_logo.png")
        self.leapps_logo = images.load("leapps_logo.png", height=LOGO_HEIGHT)

        tk.Label(self, image=self.leapp_logo, bg=colors.header_bg).pack(
            side="left", padx=px(16), pady=px(8))
        tk.Frame(self, bg=colors.header_bg).pack(side="left", expand=True)
        leapps_link = tk.Label(self, image=self.leapps_logo, bg=colors.header_bg, cursor="target")
        leapps_link.pack(side="left", padx=(px(16), px(8)), pady=px(8))
        leapps_link.bind('<Button-1>', lambda _event: webbrowser.open_new_tab('https://leapps.org'))
        Gear(self, app).pack(side="left", padx=(0, px(16)), pady=px(8))
