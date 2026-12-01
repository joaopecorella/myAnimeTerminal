"""The main window. Puts the pieces from the other modules together."""

import logging
import tkinter as tk

from . import data_loading
from .browse import BrowseMixin
from .effects import EffectsMixin
from .favorites import FavoritesMixin
from .jikan import JikanMixin
from .log_setup import log_tk_callback_exception
from .messages import authors, casey_computer_sequence, casey_computer_name, fugitive
from .paths import ANIME_INFO_FILE, ANIME_REC_FILE, CONFIG_FILE, misc
from .tk_config import style

logger = logging.getLogger(__name__)


class AnimeApp(EffectsMixin, BrowseMixin, JikanMixin, FavoritesMixin, tk.Tk):
    """
    The application window.

    The methods live in mixin classes, one module per feature:
        EffectsMixin   -> effects.py   (typewriter, rolling text, images)
        BrowseMixin    -> browse.py    (comboboxes, search box, result tables)
        JikanMixin     -> jikan.py     (Jikan API requests, synopsis and reviews)
        FavoritesMixin -> favorites.py (SAVED / DEL buttons, saved_titles.csv)
    """

    def __init__(self):
        super().__init__()

        self.title("myAnimeTerminal")
        self.geometry(f"1280x854+200+0")
        self.resizable(True, True)
        self.configure(background= "#000000", borderwidth = 0.0)

        style(self) # still insecure about this line!

        # Shared state
        self.state = {
            "genres": self.load_config(CONFIG_FILE, "genres"),
            "studios": self.load_config(CONFIG_FILE, "studios"),
            "anime_info": self.load_data(ANIME_INFO_FILE),
            "users_recomendations": self.load_data(ANIME_REC_FILE),
            "authors": authors,
            "casey_computer_sequence": casey_computer_sequence,
            "casey_computer_name": casey_computer_name,
            "fugitive": fugitive}

        self.image_loader(filepath = misc("gui_design.png"), x_loc = 0, y_loc = 0)

        self.animation_sequence()

        self.cbox(self.state["genres"], row = 1, exploration = self.threeview_window)
        self.cbox(self.state["studios"], row = 2, exploration = self.threeview_window)

        self.search_box()

        self.favorites_button()
        self.return_to_home()
        self.delete_favorites_button()

        self.update_idletasks()
        logger.info("Main window ready")

    def report_callback_exception(self, exc_type, exc_value, exc_tb):
        """
        Tk calls this when a button, key/mouse binding or after() timer raises.
        By default Tk only prints to the terminal; this also writes it to the log file.
        """
        log_tk_callback_exception(exc_type, exc_value, exc_tb)

    # Kept as methods so the rest of the code can keep calling self.load_config / self.load_data.
    def load_config(self, filepath, index:str):
        return data_loading.load_config(filepath, index)

    def load_data(self, filepath, sep=None):
        return data_loading.load_data(filepath, sep)

    def return_to_home(self):

        """
        Creates button to return to home screen. Widgets to be deleted maped previosly. Updates GUI directly.

        """

        close_window_frame = tk.Label(self, borderwidth= 0 )
        close_window_frame.place(x = 1220, y = 28)


        def delete_widgets():
            logger.info("HOME pressed")
            for w in self.winfo_children():
                if getattr(w, "_tag", "") == "delete_me":
                    w.destroy()

            home_status = self.typewritter_effect(text =  "> SYSTEM:: HOME", font_size = 28, break_line= 38, speed = "slow", width_int= 49, height_int= 1, x_loc= 462, y_loc= 388, home_screen_return = False)
            home_status.after(600, home_status.destroy)


        button = tk.Button(close_window_frame, text = "HOME", command = lambda: delete_widgets(),
                        background="#39FF14",
                        foreground="#000000",
                        font=("Flexi IBM VGA True", 11)
                        )

        button.pack()
