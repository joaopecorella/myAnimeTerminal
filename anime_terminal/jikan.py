"""Requests to the Jikan (MyAnimeList) API and the widgets that show the answers."""

import logging
import queue
import threading
import time
import tkinter as tk

from jikanpy import Jikan

logger = logging.getLogger(__name__)


class JikanMixin:
    """Methods mixed into AnimeApp (see main_window.py). `self` is the Tk window."""

    def jikan_api(self, event:tk.StringVar):
        """
        Callback event binded to threeview_window and recursive_event. Uses Jikanpy-V4 API to request two JSON files about the user inputted value.

        Args:
            value (ttk.Combobox.get| tk.StringVar): The string selected from threeview_window and recursive_event.

        See more on: https://jikanpy.readthedocs.io/en/latest/
        """
        # Variables

        value = event
        raw_data = self.state["anime_info"]
        anime_id = int(raw_data[raw_data["Title"] == value]["Anime_id"].values[0])
        logger.info("Requesting Jikan data for %s (id %d)", value, anime_id)

        # Queue for thread results
        result_queue = queue.Queue()

        def worker():
            try:
                j = Jikan()
                data_info = j.anime(anime_id)
                data_reviews = j.anime(anime_id, extension="reviews")
                time.sleep(1)
                result_queue.put(("ok", data_info, data_reviews))
                logger.debug("Jikan request for id %d finished", anime_id)
            except Exception as e:
                # The full traceback goes to the log; the screen still shows the short message.
                logger.exception("Jikan request for id %d failed", anime_id)
                result_queue.put(("error", str(e)))

        # Launch thread
        threading.Thread(target=worker, daemon=True, name=f"jikan-{anime_id}").start()

        # Poll the queue without blocking UI
        def check_queue():
            try:
                status, *payload = result_queue.get_nowait()
            except queue.Empty:
                self.after(20, check_queue)
                return

            if status == "ok":
                data_info, data_reviews = payload
                self.load_api_widgets(data_info)
                self.load_api_reviews(data_reviews)
            else:
                error_message = payload[0]
                self.typewritter_effect(
                    text=f"Error: {error_message}",
                    font_size=28,
                    break_line=38,
                    speed="slow",
                    width_int=49,
                    height_int=1,
                    x_loc=462,
                    y_loc=388,
                    home_screen_return=True
                )

        # Start polling
        self.after(100, check_queue)

    def load_api_widgets(self, value:tk.StringVar):

        """
        Callback event binded to jikan_api. Assembles API widgets feature and displays onto the screen. Updates GUI directly.

        Args:
            value (ttk.Combobox.get| tk.StringVar): The string selected from threeview_window and recursive_event.
        """
        request = value

        response_synopsis = request["data"]["synopsis"]
        response_name = request["data"]["title"]
        response_image = request["data"]["images"]["jpg"]["large_image_url"]

        title_widget = self.typewritter_effect(text = response_name, font_size= 28, speed= "slow", break_line = 38, width_int = 25, height_int = 1, x_loc = 27, y_loc = 29, home_screen_return= True)
        image_widget = self.image_loader_url(url = response_image, x_resize = 364, y_resize = 325)
        synopsis_widget = self.typewritter_effect(text = response_synopsis, font_size= 17, speed= "fast", break_line = 38, width_int = 40, height_int = 14, x_loc = 27, y_loc = 102, home_screen_return= True)

    def load_api_reviews(self, value:tk.StringVar):
        """
        Callback event binded to jikan_api. Assembles reviews and displays onto the screen. Updates GUI directly.

         Args:
            value (ttk.Combobox.get| tk.StringVar): The string selected from threeview_window and recursive_event.

        """
        # variables.
        request = value
        text = []

        for review in request.get('data', []):
            text.append(f"User: {review['user']['username'][:3] + '█' * 10}")
            text.append(f"Score: {review['score']}")
            text.append(f"Content: {review['review']}")
            text.append("__" * 72)
        logger.debug("Showing %d review(s)", len(request.get('data', [])))
        reviews_widget = self.typewritter_effect(text = "\n".join(text), font_size = 14, break_line= 152, speed= "fast", width_int= 152, height_int= 5, x_loc= 27, y_loc= 730, home_screen_return= True) # x_loc, y_loc done.
