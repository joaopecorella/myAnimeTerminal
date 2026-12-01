"""Genre/studio boxes, the search box and the result tables (Treeviews)."""

import logging
import tkinter as tk
from tkinter import ttk

import pandas as pd
from fuzzywuzzy import process

logger = logging.getLogger(__name__)


class BrowseMixin:
    """Methods mixed into AnimeApp (see main_window.py). `self` is the Tk window."""

    def cbox(self, text:str, row:int, exploration:callable):
        """
        Creates a combobox for a given string in the main aplication window. Updates the
        GUI directly. Binds the returned value to a callback event

        Args:
            text (tk.StringVar | str): The text to be displayed.
            row (int): The row of which the combobox will be displayed.
            exploration (function): Callback event.

        """

        # variables.
        y = row * 28
        n = tk.StringVar()
        font_and_size = ("Flexi IBM VGA True", 13)

        # purposly conflicted with the style class to enforce matching width with other widgets.
        label_choosen = ttk.Combobox(self, width = 13, textvariable = n, font = font_and_size)
        label_choosen.place(x = 1140, y = y + 52)
        label_choosen['values'] = text
        label_choosen.current(0)

        # The popdown string values cannot be configured using the style class.

        self.option_add("*TCombobox*Listbox*Background", "#000000")
        self.option_add('*TCombobox*Listbox.foreground', '#39FF14')
        label_choosen.option_add('*TCombobox*Listbox.font', font_and_size)

        label_choosen.bind("<<ComboboxSelected>>", lambda _ : exploration(label_choosen.get()))

    def threeview_window(self, value:tk.StringVar):

        """
        Callback event binded to cbox. Uses the user returned string to create a ttk.Treeview displaying a sorted DataFrame based on the inputted value and diplays API widgets feature.
        Binds the new returned user value of this widget to a recursive_event.

        Args:
            value (ttk.Combobox.get| tk.StringVar): The string selected from combobox.
        """
        # variables
        selected = str(value)
        data = self.state["anime_info"]
        logger.info("Combobox selected: %s", selected)

        # container
        window = tk.Frame(master = self, borderwidth= 0.0)
        window.place(x = 456, y = 460)
        window._tag = "delete_me"

        if selected in self.state["genres"]:

            filtered_data = data[data["Genres"].str.contains(selected, na=False)]
            sorted_data = filtered_data.sort_values("Completed_count", ascending = False)
            sorted_data_dropped = sorted_data.drop(["Unnamed: 0", "Anime_id", "Completed_count", "Genres"], axis = 1)
            logger.debug("Genre %s: %d titles", selected, len(sorted_data_dropped))

            sorted_by_status = self.typewritter_effect(text = f"> SYSTEM:: {selected.upper()}", font_size = 28, break_line= 38, speed = "slow", width_int= 49, height_int= 1, x_loc= 462, y_loc= 388, home_screen_return= True)

            tree = ttk.Treeview(window, columns=list(sorted_data_dropped.columns), show="headings")
            tree._tag = "delete_me"

            for column in sorted_data_dropped.columns:
                tree.heading(column, text=column)
            for _, row in sorted_data_dropped.iterrows():
                tree.insert("", "end", values=list(row))

            tree.pack(expand=True, fill='both')

            tree.bind("<Double-1>", lambda event: self.recursive_event(tree.item(tree.identify_row(event.y))["values"][0]), add='+')
            tree.bind("<Double-1>", lambda event: self.jikan_api(tree.item(tree.identify_row(event.y))["values"][0]), add='+')
            tree.bind("<Button-3>", lambda event: self.file_favorite_treatment(tree.item(tree.identify_row(event.y))["values"][0]), add='+') # New.

        elif selected in self.state["studios"]:

            filtered_data = data[data["Studios"].str.contains(selected, na=False)]
            sorted_data = filtered_data.sort_values("Completed_count", ascending = False)
            sorted_data_dropped = sorted_data.drop(["Unnamed: 0", "Anime_id", "Completed_count", "Genres"], axis = 1)
            logger.debug("Studio %s: %d titles", selected, len(sorted_data_dropped))

            sorted_by_status = self.typewritter_effect(text = f"> SYSTEM:: {selected.upper()}", font_size = 28, break_line= 38, speed = "slow", width_int= 49, height_int= 1, x_loc= 462, y_loc= 388, home_screen_return = True)

            tree = ttk.Treeview(window, columns=list(sorted_data_dropped.columns), show="headings")
            tree._tag = "delete_me"

            for column in sorted_data_dropped.columns:
                tree.heading(column, text=column)
            for _, row in sorted_data_dropped.iterrows():
                tree.insert("", "end", values=list(row))

            tree.pack(expand=True, fill='both')

            tree.bind("<Double-1>", lambda event: self.recursive_event(tree.item(tree.identify_row(event.y))["values"][0]), add='+')
            tree.bind("<Double-1>", lambda event: self.jikan_api(tree.item(tree.identify_row(event.y))["values"][0]), add='+')
            tree.bind("<Button-3>", lambda event: self.file_favorite_treatment(tree.item(tree.identify_row(event.y))["values"][0]), add='+') # New.

        else:
            logger.warning("Selection %r is neither a configured genre nor a studio", selected)

    def recursive_event(self, event:tk.StringVar):
        """
        Callback event binded to threeview_window. Uses the user returned value to diplay a ttk.Treeview recomendation three. Binds the inputted value and diplays API widgets feature.

        Args:
            value (ttk.Combobox.get| tk.StringVar): The string selected from threeview_window.

        """

        # variables.
        selected = event
        data = self.state["anime_info"]
        user_recomendations = self.state["users_recomendations"]
        logger.info("Looking up recommendations for: %s", selected)


        if (data["Title"] == selected).any():

            filtered_data = data[data['Title'] == selected]['Anime_id'].iloc[0]
            grouped_data = user_recomendations[user_recomendations['Animea'] == filtered_data].groupby('Num_recommenders').first()
            index_data_sorted = grouped_data.sort_values(by = ['Num_recommenders'], ascending = False)
            recomendation_data = data[data['Anime_id'].isin(index_data_sorted['Animeb'].values)]

            user_data = recomendation_data.copy()
            user_data.drop(["Unnamed: 0", "Anime_id", "Completed_count", "Genres"], axis = 1, inplace = True)
            logger.debug("%d recommendations for %s", len(user_data), selected)

            similar_to_statues = self.typewritter_effect(text = f"> SYSTEM:: LIKE, {selected}", font_size = 28, break_line= 38, speed = "slow", width_int= 49, height_int= 1, x_loc= 462, y_loc= 388, home_screen_return = True)


            window = tk.Frame(master = self, borderwidth= 0.0)
            window.place(x = 456, y = 460)
            window._tag = "delete_me"

            tree = ttk.Treeview(window, columns=list(user_data.columns), show="headings")
            tree._tag = "delete_me"

            for column in user_data.columns:
                tree.heading(column, text=column)
            for _, row in user_data.iterrows():
                tree.insert("", "end", values=list(row))

            tree.pack( expand=True, fill='both')

            tree.bind("<Double-1>", lambda event: self.jikan_api(tree.item(tree.identify_row(event.y))["values"][0]))
            tree.bind("<Button-3>", lambda event: self.file_favorite_treatment(tree.item(tree.identify_row(event.y))["values"][0]), add='+') # New.

        else: # Always if the search bar has found nothing.

            # variables.
            user_query = selected
            choices = data["Title"]

            what_did_you_mean_status = self.typewritter_effect(text = f"> SYSTEM:: BEST MATCHES", font_size = 28, break_line= 38, speed = "slow", width_int= 49, height_int= 1, x_loc= 462, y_loc= 388, home_screen_return= True)

            best_match = process.extract(user_query, choices)
            temp_names = []

            if best_match:
                for i in best_match:
                    temp_names.append(*i[0:1])
            logger.debug("No exact title %r, best matches: %s", user_query, temp_names)

            user_data_did_you_mean = pd.DataFrame({"Title": temp_names})

            window = tk.Frame(master = self, borderwidth= 0.0)
            window.place(x = 456, y = 460)
            window._tag = "delete_me"

            tree = ttk.Treeview(window, columns=list(user_data_did_you_mean.columns), show="headings")
            tree._tag = "delete_me"

            tree.column("Title", width=800, stretch=False) # This makes sure that the spanwed tree fits the aplication.

            for column in user_data_did_you_mean.columns:
                tree.heading(column, text=column)
            for _, row in user_data_did_you_mean.iterrows():
                tree.insert("", "end", values=list(row))

            tree.pack( expand=True, fill='both' )

            tree.bind("<Button-3>", lambda event: self.file_favorite_treatment(tree.item(tree.identify_row(event.y))["values"][0]), add='+')

            """
            NOTE:

            If the first condition is False, a tree will be spawn to display alternatives using the levenshtein distance in reference to the inputted value.

            Also, this tree will also be binded to recursive_event, which will call upon itself, and then, the first condition will be True. Given the is drawn uppon the very same Database, won't be a dismatch.

            More on Levenshtein distance: https://en.wikipedia.org/wiki/Levenshtein_distance
            """

            tree.bind("<Double-1>", lambda event: self.recursive_event(tree.item(tree.identify_row(event.y))["values"][0]), add='+')
            tree.bind("<Double-1>", lambda event: self.jikan_api(tree.item(tree.identify_row(event.y))["values"][0]), add='+')

    def search_box(self):

        """
        Creates a search box for a given string in the main aplication window. Capitalizes the returned string for a better matching. Updates the GUI directly. Binds the returned inputted value to recursive_event.

        """
        # variable.
        _ = tk.StringVar()
        font_and_size = ("Flexi IBM VGA True", 13)

        search_entry = tk.Entry(self, textvariable = _ , background="#39FF14", foreground="#080B08", font= font_and_size, width= 15)
        search_entry.place(x = 1140, y = 146)

        def capitalize_after_space(text:str):
            """
            Capitalizes strings after space (internally).

            Args:
                text (str) = A string to be processed.
            """
            words = text.split(' ')
            capitalized_words = [word.capitalize() for word in words]
            return ' '.join(capitalized_words)


        search_entry.bind("<Return>", lambda event: (self.recursive_event(capitalize_after_space((search_entry.get()))),
                                                    search_entry.delete(0, "end")))
