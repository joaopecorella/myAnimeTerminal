"""Text effects (typewriter, rolling) and image loading for the main window."""

import logging
import re
import tkinter as tk

import numpy as np
import requests
from PIL import Image, ImageTk, ImageSequence, UnidentifiedImageError

from .messages import messages, authors, casey_computer_sequence, casey_computer_name, fugitive, rolling_type_message
from .paths import misc

logger = logging.getLogger(__name__)


class EffectsMixin:
    """Methods mixed into AnimeApp (see main_window.py). `self` is the Tk window."""

    def image_loader(self, filepath, x_loc:int, y_loc:int):

        """

        Loads the image into the main application window. Updates the GUI directly. GIF, PGM, PPM, PNG supported.

        Args:
            filepath (str | Path): Path to the image.
            x_loc (int | tk.Label.place): Represents X location axis of the image.
            y_loc (int | tk.Label.place): Represents Y location axis of the image.

        Returns:
            tk.PhotoImage(): The loaded image.
        """

        try:
            pil_image = Image.open(filepath)
        except Exception:
            logger.exception("Could not open image %s", filepath)
            bg_image = tk.PhotoImage()
            bg_label = tk.Label(self, text = "Image not found. ", borderwidth= 0.0)
            bg_label.place(x = x_loc, y = y_loc)
            return bg_image
        else:
            frames = [ImageTk.PhotoImage(frame.copy()) for frame in ImageSequence.Iterator(pil_image)]
            logger.debug("Loaded image %s (%d frame(s))", filepath, len(frames))
            bg_label = tk.Label(self, image=frames[0], background = "#39FF14", borderwidth= 0.0)
            bg_label.image = frames[0]
            bg_label.place(x = x_loc, y = y_loc)
            if len(frames) > 1:
                def animate(index=0):
                    frame = frames[index]
                    bg_label.configure(image=frame)
                    self.after(85, animate, (index + 1) % len(frames))
                animate()

    def typewritter_effect(self, text:str, font_size:int, break_line:int, speed:str, width_int:int, height_int:int, x_loc:int, y_loc:int, home_screen_return:bool):

        """
        Creates a container and creates a text on the main aplication window, utilizing a typewritter effect. Updates GUI directly or based on a event.

        Args:
            text (str): The string to displayed and effected.
            font_size (int): The size of the font.
            break_line (int): breaks a long string with \\n. Used to be fitted with the width of the container.
            speed (str | "slow", "fast"): speed of typewritter effect.
            width_int (int): The width of the container.
            height_int (int): The height of the container.
            x_loc (int): The x location in perspective of the main aplication window.
            y_loc (int): The y location in perspective of the main aplication window.
            home_screen_return (bool): Tags widget for deletion.
        Raises:
            ValueError: if the argument is improperly determined.
        """
        # variables.
        string_var = tk.StringVar()

        label = tk.Text(self,
            background="#000000",
            foreground="#39FF14",
            borderwidth= 0.0,
            font=("Flexi IBM VGA True", font_size),
            width = width_int,
            height = height_int)
        label.place(x = x_loc, y = y_loc)

        wrapped = re.sub(r"(.{1,%d})(?:\s+|$)" % break_line, r"\1\n", text)

        if speed == "fast":
            for i in wrapped.split(" "):
                j = string_var.get()
                label.insert("end", i + " " + j)
                #self.update()

        elif speed == "slow":
            for i in wrapped:
                j = string_var.get()
                label.insert("end", i + j)
                #self.update()
        else:
            raise ValueError(f"Speed argument is improperly determined.\nUse: 'fast' or 'slow'.\nUsed: {speed}")

        if home_screen_return == True:
            label._tag = "delete_me"

        return label

        # If MacOS, does not use self.update.

    def rolling_effect(self, text:str, font_size:int, width_int:int, height_int:int, x_loc:int, y_loc:int):
            """
            Creates a container and creates a text on the main aplication window, utilizing a rolling effect. Updates GUI directly or based on a event.

            Args:
                text (str): The string to displayed and effected.
                font_size (int): The size of the font.
                width_int (int): The width of the container.
                height_int: The height of the container.
                x_loc (int): The x location in perspective of the main aplication window.
                y_loc (int): The y location in perspective of the main aplication window.
            Raises:
                ValueError: if the argument is improperly determined.
            """

            label = tk.Text(self,
            background="#000000",
            foreground="#39FF14",
            borderwidth= 0.0,
            font=("Flexi IBM VGA True", font_size),
            width = width_int,
            height = height_int)
            label.place(x = x_loc, y = y_loc)

            def animate(i=0):
                if i >= len(text):
                    return

                calc = len(text) - i
                string = " " * calc + text[:i + 1]

                label.delete("1.0", "end")
                label.insert("end", "".join(string))

                label.after(240, animate, i + 1)

            animate()

    def animation_sequence(self):
        """
        Displays a set of effects and images to fill the main window. Uses random messages.

        """

        #variables.
        random_int = np.random.randint(1,3)
        logger.debug("Start-up animation using message set %d", random_int)

        title_animation = self.typewritter_effect(text = casey_computer_name["1"], font_size= 28, speed= "slow", break_line = 38, width_int = 25, height_int = 1, x_loc = 27, y_loc = 29, home_screen_return = False)
        poem_animation = self.typewritter_effect(text = casey_computer_sequence["1"], font_size= 17, speed= "slow", break_line = 38, width_int = 40, height_int = 14, x_loc = 27, y_loc = 102, home_screen_return = False)

        title_animation.after(120, title_animation.destroy)
        poem_animation.after(120, poem_animation.destroy)

        #messages[f"{random_int}"]

        authors_name = self.typewritter_effect(text= authors[f"{random_int}"], font_size= 28, speed= "slow", break_line = 38, width_int = 25, height_int = 1, x_loc = 27, y_loc = 29, home_screen_return= False)
        authors_message = self.typewritter_effect(text = messages[f"{random_int}"],font_size= 17, speed= "fast", break_line = 38, width_int = 40, height_int = 14, x_loc = 27, y_loc = 102, home_screen_return = False)
        human_incomplete_image = self.image_loader(filepath = misc("incomplete_resized.gif"), x_loc= 26, y_loc = 459)
        neon_city_image = self.image_loader(filepath = misc("contender_resized.gif"), x_loc= 456, y_loc = 24)
        map_city_image = self.image_loader(filepath = misc("map_with_effect_resized.png"), x_loc= 457, y_loc= 460)
        fugitive_image = self.image_loader(filepath = misc("kav_effect_resized.png"), x_loc = 846, y_loc = 26)
        fugitive_status = self.typewritter_effect(text = fugitive["1"], font_size= 15, break_line= 30, speed = "slow", height_int= 7, width_int= 32, x_loc= 997, y_loc= 28, home_screen_return = False)
        ghost_gif = self.image_loader(filepath = misc("ghost_image_resized.gif"), x_loc = 845, y_loc = 200)
        rolling_message = self.rolling_effect(text = rolling_type_message[f"{random_int}"], font_size = 38, width_int= 55, height_int = 1, x_loc= 27, y_loc= 748)

    def image_loader_url(self, url:str, x_resize:int, y_resize:int):

        """
        Loads the image from a URL.

        Args:
            x_resize (int| Image.open.resize): To resize the image based on a given x axis.
            y_resize (int| Image.open.resize): To resize the image based on a given y axis.
        Raises:
            requests.exceptions.RequestException: if an ambiguous exception happens while handling the request.
            UnidentifiedImageError: if an image cannot be opened and identified.
            OSError: for I/O related errors.

        """
        try:
            logger.debug("Downloading image %s", url)
            pil_image = Image.open(requests.get(url, stream=True).raw).resize(size = (x_resize, y_resize))# A little to crypt for my taste.
            tk_image = ImageTk.PhotoImage(pil_image)
            image_label = tk.Label(self, image=tk_image, background= "#000000", borderwidth= 0.0)
            image_label._tag = "delete_me"
            image_label.image = tk_image # avoids tkinter garbage collector.
            image_label.place(x = 455, y = 24)

        except (requests.exceptions.RequestException, UnidentifiedImageError, OSError):

            logger.exception("Error loading image from %s", url)
