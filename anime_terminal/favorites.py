"""The SAVED and DEL buttons, and the saved_titles.csv favorites file."""

import csv
import logging
import tkinter as tk
from tkinter import ttk

import pandas as pd

from .paths import FAVORITES_FILE

logger = logging.getLogger(__name__)


class FavoritesMixin:
    """Methods mixed into AnimeApp (see main_window.py). `self` is the Tk window."""

    def file_favorite_treatment(self, value:tk.StringVar):
        """
        Callback event. Informs the user if a title have been added into the favorites. Creates a CSV file with the user favorite animes. Updates the GUI directly.
        """
        # variables.
        selected = str(value)
        filepath = FAVORITES_FILE
        saved_files = []

        if selected:

            favorite_status = self.typewritter_effect(text = f"> SYSTEM: {selected} ++", font_size = 28, break_line= 38, speed = "slow", width_int= 49, height_int= 1, x_loc= 462, y_loc= 388, home_screen_return= True)
            favorite_status.after(1200, favorite_status.destroy)

            if not filepath.is_file():
                with open(file = filepath, mode = "w", newline = "", encoding = "utf-8") as file:
                    writer = csv.writer(file)
                    writer.writerow(["Title"])
                    writer.writerow([selected])
                logger.info("Created %s with favorite: %s", filepath.name, selected)
            else:
                with open(filepath, "r", newline="", encoding = "utf-8") as file:
                    reader = csv.reader(file)
                    for row in reader:
                        if row:
                            saved_files.append(row[0])

                if selected not in saved_files:
                    with open(filepath, "a", newline="", encoding = "utf-8") as file:
                        writer = csv.writer(file)
                        writer.writerow([selected])
                    logger.info("Added favorite: %s", selected)
                else:
                    logger.debug("Already a favorite: %s", selected)

    def favorites_button(self):

            """
            Callback event. Creates a button and commands a ttk.three to spawn containing the user favorite titles. Updates GUI directly.
            """

            # variables.
            filepath = FAVORITES_FILE

            def favorite_tree():

                if filepath.is_file():

                    window = tk.Frame(master = self, borderwidth= 0.0)
                    window.place(x = 456, y = 460)
                    window._tag = "delete_me"

                    sorted = pd.read_csv(filepath)

                    sorted.reset_index(drop=True, inplace=True)

                    sorted.columns = ["Favorites"]
                    logger.info("Showing %d favorite(s)", len(sorted))

                    tree = ttk.Treeview(window,columns=list(sorted.columns),show="headings")

                    tree.column("#0", width=0, stretch=False)
                    tree.column("Favorites", width=798, stretch=False)

                    for column in sorted.columns:
                        tree.heading(column, text=column)

                    for row in sorted.itertuples(index=False):
                        tree.insert("", "end", values=row)

                    tree.pack(expand=True, fill='both')

                    tree.bind("<Double-1>", lambda event: self.recursive_event(tree.item(tree.identify_row(event.y))["values"][0]), add='+')
                    tree.bind("<Double-1>", lambda event: self.jikan_api(tree.item(tree.identify_row(event.y))["values"][0]), add='+')

                else:
                    logger.info("SAVED pressed, but there are no favorites yet")
                    favorite_status = self.typewritter_effect(text = f"> SYSTEM:: NO FAVORITES", font_size = 28, break_line= 50, speed = "slow", width_int= 49, height_int= 1, x_loc= 462, y_loc= 388, home_screen_return= True)
                    favorite_status.after(550, favorite_status.destroy)


            close_window_frame = tk.Label(self, borderwidth= 0 )
            close_window_frame.place(x = 1178, y = 28)


            button = tk.Button(close_window_frame,
                               text = "SAVED",
                               command = lambda: favorite_tree(),
                               background="#39FF14",
                               foreground="#000000",
                               font=("Flexi IBM VGA True", 11)
                            )

            button.pack()

    def delete_favorites_button(self):

        """
        Deletes file containing user favorites. Informs the user about the operation.
        """
        # variables.
        filepath = FAVORITES_FILE

        def favorite_deletion():
            if filepath.is_file():
                filepath.unlink()
                logger.info("Deleted favorites file %s", filepath)
            else:
                favorite_status = self.typewritter_effect(text = f"> SYSTEM:: NO FAVORITES", font_size = 28, break_line= 50, speed = "slow", width_int= 49, height_int= 1, x_loc= 462, y_loc= 388, home_screen_return= True)
                favorite_status.after(550, favorite_status.destroy)

        close_window_frame = tk.Label(self, borderwidth= 0 )
        close_window_frame.place(x = 1148, y = 28)



        button = tk.Button(close_window_frame,
                               text = "DEL",
                               command = lambda: favorite_deletion(),
                               background="#39FF14",
                               foreground="#000000",
                               font=("Flexi IBM VGA True", 11)
                            )

        button.pack()
