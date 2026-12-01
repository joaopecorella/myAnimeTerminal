"""
myAnimeTerminal package.

Module map (where to look when something breaks):

    paths.py        Every file/folder location the app uses. Built from this file's
                    location, so the app works no matter which folder you start it from.
    log_setup.py    Logging to the terminal and to logs/myanimeterminal.log, plus hooks
                    that record full tracebacks for crashes in Tk callbacks and threads.
    data_loading.py Reading config.yaml and the CSV datasets.
    main_window.py  The AnimeApp window. Builds the screen and the HOME button.
    effects.py      Typewriter / rolling text effects and image loading.
    browse.py       Genre/studio boxes, the search box and the results tables.
    jikan.py        Requests to the Jikan (MyAnimeList) API and the info/review widgets.
    favorites.py    SAVED / DEL buttons and the saved_titles.csv file.
    messages.py     Text shown on screen (poems, boot sequence, banners).
    tk_config.py    ttk styling.
"""
