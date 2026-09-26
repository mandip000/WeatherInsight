"""
main.py — WeatherInsight dashboard.

Sidebar navigation (Dashboard / History / Visualizations /
ML Predictions / Settings / About) plus card-based pages, styled to
match a modern weather dashboard. This file only builds the GUI and
wires buttons to the other modules — no API, data, or ML logic lives
here.
"""

import os
import tkinter as tk
from tkinter import ttk
from datetime import datetime, timezone, timedelta

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

import config
import weather_api
import data_manager
import visualization
import ml_model
import ui_dialogs
import ui_widgets
import icons
import air_quality
import forecast_manager

NAV_ITEMS = [
    ("dashboard", "🏠", "Dashboard"),
    ("history", "🕘", "History"),
    ("visual", "📈", "Visualizations"),
    ("ml", "🌐", "ML Predictions"),
    ("settings", "⚙️", "Settings"),
    ("about", "ℹ️", "About"),
]


class WeatherInsightApp:
    def __init__(self, root):
        self.root = root
        self.root.title("WeatherInsight")
        self.root.geometry("1300x830")
        self.root.configure(bg=config.BG_COLOR)

        self.current_weather = None
        self.trained_model = None
        self.trained_df = None
        self._icon_refs = []  # keeps PhotoImage objects alive

        self.pages = {}
        self._build_sidebar()
        self._build_content_area()
        self.show_page("dashboard")
        self.refresh_history_table()

    # ================= LAYOUT =================
    def _build_sidebar(self):
        sidebar = tk.Frame(self.root, bg=config.SIDEBAR_COLOR, width=230)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        logo = tk.Frame(sidebar, bg=config.SIDEBAR_COLOR)
        logo.pack(fill="x", pady=(28, 4), padx=20)
        tk.Label(logo, text="⛅", bg=config.SIDEBAR_COLOR, font=("Segoe UI Emoji", 30)).pack()
        tk.Label(logo, text="WeatherInsight", bg=config.SIDEBAR_COLOR, fg=config.FG_COLOR,
                 font=(config.FONT_FAMILY, 15, "bold")).pack(pady=(6, 0))
        tk.Label(logo, text="Live Weather Dashboard", bg=config.SIDEBAR_COLOR, fg=config.ACCENT_COLOR,
                 font=(config.FONT_FAMILY, 9)).pack()

        nav_frame = tk.Frame(sidebar, bg=config.SIDEBAR_COLOR)
        nav_frame.pack(fill="x", pady=(24, 0))

        self.nav_buttons = {}
        for key, icon_char, label in NAV_ITEMS:
            btn = ui_widgets.make_sidebar_button(nav_frame, label, icon_char, command=lambda k=key: self.show_page(k))
            btn.pack(fill="x", padx=10, pady=2)
            self.nav_buttons[key] = btn

        bottom = tk.Frame(sidebar, bg=config.SIDEBAR_COLOR)
        bottom.pack(side="bottom", fill="x", padx=18, pady=20)
        self.sidebar_city_label = tk.Label(
            bottom, text="📍 No city searched yet", bg=config.SIDEBAR_COLOR, fg=config.FG_COLOR,
            font=(config.FONT_FAMILY, 10, "bold"), anchor="w", justify="left", wraplength=190,
        )
        self.sidebar_city_label.pack(fill="x")
        self.sidebar_time_label = tk.Label(
            bottom, text="", bg=config.SIDEBAR_COLOR, fg=config.MUTED_COLOR,
            font=(config.FONT_FAMILY, 9), anchor="w",
        )
        self.sidebar_time_label.pack(fill="x")

    def _build_content_area(self):
        self.content = tk.Frame(self.root, bg=config.BG_COLOR)
        self.content.pack(side="left", fill="both", expand=True)

        self._build_dashboard_page()
        self._build_history_page()
        self._build_visual_page()
        self._build_ml_page()
        self._build_settings_page()
        self._build_about_page()

    def show_page(self, key):
        for page in self.pages.values():
            page.pack_forget()
        self.pages[key].pack(fill="both", expand=True)

        for k, btn in self.nav_buttons.items():
            active = k == key
            btn.configure(
                bg=config.ACCENT_COLOR if active else config.SIDEBAR_COLOR,
                fg="#ffffff" if active else config.MUTED_COLOR,
            )

        if key == "history":
            self.refresh_history_table()

    # ================= DASHBOARD PAGE =================
    def _build_dashboard_page(self):
        page = tk.Frame(self.content, bg=config.BG_COLOR)
        self.pages["dashboard"] = page

        outer = tk.Frame(page, bg=config.BG_COLOR)
        outer.pack(fill="both", expand=True, padx=24, pady=20)

        # ---- Search bar ----
        search_row = tk.Frame(outer, bg=config.BG_COLOR)
        search_row.pack(fill="x", pady=(0, 16))

        self.city_entry = tk.Entry(
            search_row, bg=config.ENTRY_BG, fg=config.FG_COLOR, insertbackground=config.FG_COLOR,
            font=(config.FONT_FAMILY, 12), relief="flat",
            highlightthickness=1, highlightbackground=config.CARD_BORDER,
        )
        self.city_entry.pack(side="left", fill="x", expand=True, ipady=8, padx=(0, 10))
        self.city_entry.bind("<Return>", lambda e: self.get_weather())

        tk.Button(
            search_row, text="GET WEATHER", command=self.get_weather,
            bg=config.ACCENT_COLOR, fg="#ffffff", activebackground=config.BUTTON_ACTIVE_BG,
            activeforeground="#ffffff", font=(config.FONT_FAMILY, 10, "bold"),
            relief="flat", bd=0, padx=22, pady=10, cursor="hand2",
        ).pack(side="left")

        # ---- Hero current weather card ----
        hero = ui_widgets.make_card(outer)
        hero.pack(fill="x", pady=(0, 16))
        hero_inner = tk.Frame(hero, bg=config.CARD_COLOR)
        hero_inner.pack(fill="x", padx=20, pady=18)

        left = tk.Frame(hero_inner, bg=config.CARD_COLOR)
        left.pack(side="left", fill="y")

        self.hero_city_label = tk.Label(left, text="Search a city to begin", bg=config.CARD_COLOR,
                                         fg=config.FG_COLOR, font=(config.FONT_FAMILY, 16, "bold"))
        self.hero_city_label.pack(anchor="w")
        self.hero_date_label = tk.Label(left, text="", bg=config.CARD_COLOR, fg=config.MUTED_COLOR,
                                         font=(config.FONT_FAMILY, 10))
        self.hero_date_label.pack(anchor="w", pady=(2, 12))

        temp_row = tk.Frame(left, bg=config.CARD_COLOR)
        temp_row.pack(anchor="w")
        self.hero_icon_label = tk.Label(temp_row, bg=config.CARD_COLOR, text="🌡️", font=("Segoe UI Emoji", 40))
        self.hero_icon_label.pack(side="left", padx=(0, 12))
        self.hero_temp_label = tk.Label(temp_row, text="--°C", bg=config.CARD_COLOR, fg=config.FG_COLOR,
                                         font=(config.FONT_FAMILY, 36, "bold"))
        self.hero_temp_label.pack(side="left")

        self.hero_condition_label = tk.Label(left, text="", bg=config.CARD_COLOR, fg=config.MUTED_COLOR,
                                              font=(config.FONT_FAMILY, 12))
        self.hero_condition_label.pack(anchor="w", pady=(6, 0))

        right = tk.Frame(hero_inner, bg=config.CARD_COLOR)
        right.pack(side="right", fill="both", expand=True, padx=(40, 0))

        self.detail_labels = {}
        details = [
            ("feels_like", "🌡️", "Feels Like", config.ORANGE_ICON),
            ("humidity", "💧", "Humidity", config.BLUE_ICON),
            ("pressure", "📟", "Pressure", config.GREEN_ICON),
            ("wind_speed", "💨", "Wind Speed", config.TEAL_ICON),
            ("visibility", "👁️", "Visibility", config.BLUE_ICON),
            ("weather_condition", "⛅", "Weather Condition", config.MUTED_COLOR),
        ]
        for i, (key, icon_char, label, color) in enumerate(details):
            r, c = divmod(i, 2)
            cell = tk.Frame(right, bg=config.CARD_COLOR)
            cell.grid(row=r, column=c, sticky="w", padx=16, pady=8)
            tk.Label(cell, text=icon_char, bg=config.CARD_COLOR, fg=color,
                     font=("Segoe UI Emoji", 14)).grid(row=0, column=0, rowspan=2, padx=(0, 8))
            tk.Label(cell, text=label, bg=config.CARD_COLOR, fg=config.MUTED_COLOR,
                     font=(config.FONT_FAMILY, 9)).grid(row=0, column=1, sticky="w")
            value_lbl = tk.Label(cell, text="--", bg=config.CARD_COLOR, fg=config.FG_COLOR,
                                  font=(config.FONT_FAMILY, 12, "bold"))
            value_lbl.grid(row=1, column=1, sticky="w")
            self.detail_labels[key] = value_lbl

        # ---- Row: 5-Day Forecast + Air Quality ----
        row2 = tk.Frame(outer, bg=config.BG_COLOR)
        row2.pack(fill="x", pady=(0, 16))

        forecast_card = ui_widgets.make_card(row2)
        forecast_card.pack(side="left", fill="both", expand=True, padx=(0, 8))
        ui_widgets.make_card_title(forecast_card, "5-Day Forecast", "📅")
        self.forecast_row = tk.Frame(forecast_card, bg=config.CARD_COLOR)
        self.forecast_row.pack(fill="x", padx=16, pady=(0, 16))
        tk.Label(self.forecast_row, text="Search a city to see the forecast", bg=config.CARD_COLOR,
                 fg=config.MUTED_COLOR, font=(config.FONT_FAMILY, 10)).pack(pady=20)

        aqi_card = ui_widgets.make_card(row2)
        aqi_card.pack(side="left", fill="both", expand=True, padx=(8, 0))
        ui_widgets.make_card_title(aqi_card, "Air Quality Index", "🍃")
        aqi_body = tk.Frame(aqi_card, bg=config.CARD_COLOR)
        aqi_body.pack(fill="x", padx=16, pady=(0, 16))

        self.aqi_canvas = tk.Canvas(aqi_body, width=140, height=140, bg=config.CARD_COLOR, highlightthickness=0)
        self.aqi_canvas.pack(side="left")

        aqi_text = tk.Frame(aqi_body, bg=config.CARD_COLOR)
        aqi_text.pack(side="left", padx=16, fill="both", expand=True)
        self.aqi_summary_label = tk.Label(aqi_text, text="Search a city to see air quality", bg=config.CARD_COLOR,
                                           fg=config.MUTED_COLOR, font=(config.FONT_FAMILY, 10),
                                           wraplength=220, justify="left")
        self.aqi_summary_label.pack(anchor="w")
        self.aqi_pm_label = tk.Label(aqi_text, text="", bg=config.CARD_COLOR, fg=config.FG_COLOR,
                                      font=(config.FONT_FAMILY, 9), justify="left")
        self.aqi_pm_label.pack(anchor="w", pady=(8, 0))

        # ---- Row: Weather Details + Recent History ----
        row3 = tk.Frame(outer, bg=config.BG_COLOR)
        row3.pack(fill="both", expand=True)

        details_card = ui_widgets.make_card(row3)
        details_card.pack(side="left", fill="both", expand=True, padx=(0, 8))
        ui_widgets.make_card_title(details_card, "Weather Details", "📋")
        self.details_grid = tk.Frame(details_card, bg=config.CARD_COLOR)
        self.details_grid.pack(fill="x", padx=16, pady=(0, 16))

        history_card = ui_widgets.make_card(row3)
        history_card.pack(side="left", fill="both", expand=True, padx=(8, 0))
        ui_widgets.make_card_title(history_card, "Recent History", "🕘")
        self.recent_history_frame = tk.Frame(history_card, bg=config.CARD_COLOR)
        self.recent_history_frame.pack(fill="both", expand=True, padx=16, pady=(0, 16))
        tk.Label(self.recent_history_frame, text="No records yet", bg=config.CARD_COLOR,
                 fg=config.MUTED_COLOR, font=(config.FONT_FAMILY, 10)).pack(pady=20)

        tk.Label(outer, text="Data provided by OpenWeatherMap   |   Built with Python & Tkinter",
                 bg=config.BG_COLOR, fg=config.MUTED_COLOR, font=(config.FONT_FAMILY, 9)).pack(pady=(14, 0))

    # ================= HISTORY PAGE =================
    def _build_history_page(self):
        page = tk.Frame(self.content, bg=config.BG_COLOR)
        self.pages["history"] = page

        outer = tk.Frame(page, bg=config.BG_COLOR)
        outer.pack(fill="both", expand=True, padx=24, pady=20)

        tk.Label(outer, text="Weather History", bg=config.BG_COLOR, fg=config.FG_COLOR,
                 font=(config.FONT_FAMILY, 16, "bold")).pack(anchor="w", pady=(0, 12))

        card = ui_widgets.make_card(outer)
        card.pack(fill="both", expand=True)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Dash.Treeview", background=config.CARD_COLOR, foreground=config.FG_COLOR,
                         fieldbackground=config.CARD_COLOR, rowheight=26,
                         font=(config.FONT_FAMILY, 10), borderwidth=0)
        style.configure("Dash.Treeview.Heading", background=config.SIDEBAR_COLOR, foreground=config.MUTED_COLOR,
                         font=(config.FONT_FAMILY, 9, "bold"))
        style.map("Dash.Treeview", background=[("selected", config.ACCENT_COLOR)],
                  foreground=[("selected", "#ffffff")])

        columns = ["timestamp", "city", "country", "temperature", "humidity", "weather_condition"]
        self.history_tree = ttk.Treeview(card, columns=columns, show="headings", style="Dash.Treeview")
        for col in columns:
            self.history_tree.heading(col, text=col.replace("_", " ").upper())
            self.history_tree.column(col, width=140, anchor="center")
        self.history_tree.pack(fill="both", expand=True, padx=16, pady=16)

    def refresh_history_table(self):
        for row in self.history_tree.get_children():
            self.history_tree.delete(row)

        df = data_manager.load_weather_data()
        if df.empty:
            return
        for _, row in df.tail(50).iloc[::-1].iterrows():
            self.history_tree.insert("", "end", values=[
                row["timestamp"], row["city"], row["country"], f'{row["temperature"]:.1f}',
                f'{row["humidity"]:.0f}', row["weather_condition"],
            ])

    # ================= VISUALIZATIONS PAGE =================
    def _build_visual_page(self):
        page = tk.Frame(self.content, bg=config.BG_COLOR)
        self.pages["visual"] = page

        outer = tk.Frame(page, bg=config.BG_COLOR)
        outer.pack(fill="both", expand=True, padx=24, pady=20)

        tk.Label(outer, text="Visualizations", bg=config.BG_COLOR, fg=config.FG_COLOR,
                 font=(config.FONT_FAMILY, 16, "bold")).pack(anchor="w", pady=(0, 12))

        btn_row = tk.Frame(outer, bg=config.BG_COLOR)
        btn_row.pack(fill="x", pady=(0, 12))
        for text, cmd in [
            ("Temperature Trend", self.show_temperature_graph),
            ("Humidity Trend", self.show_humidity_graph),
            ("Weather Analysis", self.show_weather_analysis_graph),
        ]:
            self._secondary_button(btn_row, text, cmd).pack(side="left", padx=(0, 8))

        self.visual_card = ui_widgets.make_card(outer)
        self.visual_card.pack(fill="both", expand=True)
        self.visual_canvas_holder = tk.Frame(self.visual_card, bg=config.CARD_COLOR)
        self.visual_canvas_holder.pack(fill="both", expand=True, padx=16, pady=16)
        tk.Label(self.visual_canvas_holder, text="Select a graph above", bg=config.CARD_COLOR,
                 fg=config.MUTED_COLOR, font=(config.FONT_FAMILY, 11)).pack(expand=True)

    def _secondary_button(self, parent, text, command):
        return tk.Button(
            parent, text=text, command=command, bg=config.CARD_COLOR, fg=config.FG_COLOR,
            activebackground=config.ACCENT_COLOR, activeforeground="#ffffff",
            font=(config.FONT_FAMILY, 10, "bold"), relief="flat", bd=0,
            highlightbackground=config.CARD_BORDER, highlightthickness=1, padx=16, pady=8, cursor="hand2",
        )

    def _embed_figure(self, holder, fig):
        for w in holder.winfo_children():
            w.destroy()
        canvas = FigureCanvasTkAgg(fig, master=holder)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    def show_temperature_graph(self):
        df = self._get_current_city_history()
        if df is not None:
            self._embed_figure(self.visual_canvas_holder, visualization.build_temperature_figure(df))

    def show_humidity_graph(self):
        df = self._get_current_city_history()
        if df is not None:
            self._embed_figure(self.visual_canvas_holder, visualization.build_humidity_figure(df))

    def show_weather_analysis_graph(self):
        df = self._get_current_city_history()
        if df is not None:
            self._embed_figure(self.visual_canvas_holder, visualization.build_weather_analysis_figure(df))

    # ================= ML PREDICTIONS PAGE =================
    def _build_ml_page(self):
        page = tk.Frame(self.content, bg=config.BG_COLOR)
        self.pages["ml"] = page

        outer = tk.Frame(page, bg=config.BG_COLOR)
        outer.pack(fill="both", expand=True, padx=24, pady=20)

        tk.Label(outer, text="ML Predictions", bg=config.BG_COLOR, fg=config.FG_COLOR,
                 font=(config.FONT_FAMILY, 16, "bold")).pack(anchor="w", pady=(0, 12))

        btn_row = tk.Frame(outer, bg=config.BG_COLOR)
        btn_row.pack(fill="x", pady=(0, 12))
        tk.Button(
            btn_row, text="TRAIN MODEL", command=self.train_model, bg=config.ACCENT_COLOR, fg="#ffffff",
            activebackground=config.BUTTON_ACTIVE_BG, activeforeground="#ffffff",
            font=(config.FONT_FAMILY, 10, "bold"), relief="flat", bd=0, padx=18, pady=9, cursor="hand2",
        ).pack(side="left", padx=(0, 8))
        self._secondary_button(btn_row, "PREDICT TEMPERATURE", self.predict_temperature).pack(side="left")

        result_card = ui_widgets.make_card(outer)
        result_card.pack(fill="x", pady=(0, 12))
        result_inner = tk.Frame(result_card, bg=config.CARD_COLOR)
        result_inner.pack(fill="x", padx=16, pady=14)
        self.ml_model_label = tk.Label(result_inner, text="Model: —", bg=config.CARD_COLOR, fg=config.FG_COLOR,
                                        font=(config.FONT_FAMILY, 11, "bold"))
        self.ml_model_label.pack(anchor="w")
        self.ml_mae_label = tk.Label(result_inner, text="MAE: —", bg=config.CARD_COLOR, fg=config.MUTED_COLOR,
                                      font=(config.FONT_FAMILY, 10))
        self.ml_mae_label.pack(anchor="w")
        self.ml_prediction_label = tk.Label(result_inner, text="Predicted Temperature: —", bg=config.CARD_COLOR,
                                             fg=config.ACCENT_COLOR, font=(config.FONT_FAMILY, 12, "bold"))
        self.ml_prediction_label.pack(anchor="w", pady=(6, 0))

        self.ml_graph_card = ui_widgets.make_card(outer)
        self.ml_graph_card.pack(fill="both", expand=True)
        self.ml_graph_holder = tk.Frame(self.ml_graph_card, bg=config.CARD_COLOR)
        self.ml_graph_holder.pack(fill="both", expand=True, padx=16, pady=16)
        tk.Label(self.ml_graph_holder, text="Train the model, then predict to see the graph",
                 bg=config.CARD_COLOR, fg=config.MUTED_COLOR, font=(config.FONT_FAMILY, 11)).pack(expand=True)

    def train_model(self):
        df = self._get_current_city_history()
        if df is None:
            return

        X, y = ml_model.prepare_data(df)
        try:
            model, mae = ml_model.train_model(X, y)
        except ValueError as e:
            ui_dialogs.show_dialog(self.root, "Not Enough Data", str(e), kind="warning")
            return

        self.trained_model = model
        self.trained_df = df
        self.ml_model_label.config(text="Model: Linear Regression")
        self.ml_mae_label.config(text=f"MAE: {mae:.2f}°C  (lower = more accurate)")
        ui_dialogs.show_dialog(self.root, "Model Trained", f"MAE: {mae:.2f}°C", kind="success")

    def predict_temperature(self):
        if self.trained_model is None:
            ui_dialogs.show_dialog(self.root, "No Model", "Please train the ML model first.", kind="warning")
            return

        next_index = len(self.trained_df)
        prediction = ml_model.predict_temperature(self.trained_model, next_index)
        self.ml_prediction_label.config(text=f"Predicted Temperature: {prediction:.1f}°C")

        fig = visualization.build_prediction_figure(self.trained_df, prediction)
        self._embed_figure(self.ml_graph_holder, fig)

        ui_dialogs.show_dialog(self.root, "Prediction", f"Predicted Temperature: {prediction:.1f}°C", kind="success")

    # ================= SETTINGS PAGE =================
    def _build_settings_page(self):
        page = tk.Frame(self.content, bg=config.BG_COLOR)
        self.pages["settings"] = page

        outer = tk.Frame(page, bg=config.BG_COLOR)
        outer.pack(fill="both", expand=True, padx=24, pady=20)

        tk.Label(outer, text="Settings", bg=config.BG_COLOR, fg=config.FG_COLOR,
                 font=(config.FONT_FAMILY, 16, "bold")).pack(anchor="w", pady=(0, 12))

        card = ui_widgets.make_card(outer)
        card.pack(fill="x")
        inner = tk.Frame(card, bg=config.CARD_COLOR)
        inner.pack(fill="x", padx=20, pady=16)

        key_status = "Configured ✓" if config.API_KEY and config.API_KEY != "your_api_key_here" else "Missing — check your .env file"
        rows = [
            ("API Key Status", key_status),
            ("Weather Data File", os.path.abspath(config.DATA_FILE)),
            ("Power BI Export File", os.path.abspath(config.POWERBI_FILE)),
            ("Graphs Folder", os.path.abspath(config.GRAPH_FOLDER)),
        ]
        for label, value in rows:
            row = tk.Frame(inner, bg=config.CARD_COLOR)
            row.pack(fill="x", pady=6)
            tk.Label(row, text=label, bg=config.CARD_COLOR, fg=config.MUTED_COLOR,
                     font=(config.FONT_FAMILY, 10), width=22, anchor="w").pack(side="left")
            tk.Label(row, text=value, bg=config.CARD_COLOR, fg=config.FG_COLOR,
                     font=(config.FONT_FAMILY, 10, "bold"), anchor="w").pack(side="left")

    # ================= ABOUT PAGE =================
    def _build_about_page(self):
        page = tk.Frame(self.content, bg=config.BG_COLOR)
        self.pages["about"] = page

        outer = tk.Frame(page, bg=config.BG_COLOR)
        outer.pack(fill="both", expand=True, padx=24, pady=20)

        card = ui_widgets.make_card(outer)
        card.pack(fill="both", expand=True)
        inner = tk.Frame(card, bg=config.CARD_COLOR)
        inner.pack(fill="both", expand=True, padx=24, pady=20)

        tk.Label(inner, text="WeatherInsight", bg=config.CARD_COLOR, fg=config.FG_COLOR,
                 font=(config.FONT_FAMILY, 18, "bold")).pack(anchor="w")
        tk.Label(inner, text="Weather Data Analysis & Prediction System", bg=config.CARD_COLOR,
                 fg=config.ACCENT_COLOR, font=(config.FONT_FAMILY, 11)).pack(anchor="w", pady=(2, 16))

        desc = ("A beginner-to-intermediate Python project that fetches real-time weather data, "
                "stores and cleans it with Pandas, visualizes trends with Matplotlib, predicts "
                "temperature with a simple Linear Regression model, and exports clean data for Power BI.")
        tk.Label(inner, text=desc, bg=config.CARD_COLOR, fg=config.FG_COLOR, font=(config.FONT_FAMILY, 10),
                 wraplength=700, justify="left").pack(anchor="w", pady=(0, 16))

        tk.Label(inner, text="Technologies", bg=config.CARD_COLOR, fg=config.FG_COLOR,
                 font=(config.FONT_FAMILY, 12, "bold")).pack(anchor="w")
        for tech in ["Python", "Requests", "Pandas", "Matplotlib", "Scikit-learn", "Tkinter", "Pillow", "Power BI"]:
            tk.Label(inner, text=f"•  {tech}", bg=config.CARD_COLOR, fg=config.MUTED_COLOR,
                     font=(config.FONT_FAMILY, 10)).pack(anchor="w")

    # ================= DATA ACTIONS =================
    def get_weather(self):
        city = self.city_entry.get().strip()
        if not city:
            ui_dialogs.show_dialog(self.root, "Missing City", "Please enter a city name.", kind="warning")
            return

        try:
            weather_info = weather_api.get_weather(city)
        except ValueError as e:
            ui_dialogs.show_dialog(self.root, "Error", str(e), kind="error")
            return

        self.current_weather = weather_info
        data_manager.save_weather_data(weather_info)

        self._update_hero(weather_info)
        self._update_weather_details_card(weather_info)
        self._update_sidebar_status(weather_info)
        self._update_recent_history()
        self.refresh_history_table()

        try:
            forecast_list = weather_api.get_forecast(weather_info["lat"], weather_info["lon"])
            daily = forecast_manager.build_daily_forecast(forecast_list)
            self._update_forecast_card(daily)
        except ValueError:
            self._clear_forecast_card()

        try:
            aq = weather_api.get_air_quality(weather_info["lat"], weather_info["lon"])
            summary = air_quality.analyze(aq["components"])
            self._update_aqi_card(summary)
        except ValueError:
            self._clear_aqi_card()

    def _local_datetime(self, w):
        utc_time = datetime.fromtimestamp(w["dt"], tz=timezone.utc)
        return utc_time + timedelta(seconds=w["timezone_offset"])

    def _update_hero(self, w):
        flag = ui_widgets.country_to_flag(w["country"])
        self.hero_city_label.config(text=f'{w["city"]}, {w["country"]}  {flag}')
        self.hero_date_label.config(text=self._local_datetime(w).strftime("%A, %d %B %Y  %I:%M %p"))

        photo = icons.get_icon(w["icon_code"], size=64)
        if photo:
            self.hero_icon_label.config(image=photo, text="")
            self._icon_refs.append(photo)
        else:
            self.hero_icon_label.config(image="", text=icons.get_emoji(w["icon_code"]))

        self.hero_temp_label.config(text=f'{w["temperature"]:.1f}°C')
        self.hero_condition_label.config(text=w["weather_description"])

        self.detail_labels["feels_like"].config(text=f'{w["feels_like"]:.1f}°C')
        self.detail_labels["humidity"].config(text=f'{w["humidity"]}%')
        self.detail_labels["pressure"].config(text=f'{w["pressure"]} hPa')
        self.detail_labels["wind_speed"].config(text=f'{w["wind_speed"]} m/s')
        vis = w["visibility"]
        vis_text = f'{vis / 1000:.1f} km' if isinstance(vis, (int, float)) else str(vis)
        self.detail_labels["visibility"].config(text=vis_text)
        self.detail_labels["weather_condition"].config(text=w["weather_condition"])

    def _update_weather_details_card(self, w):
        for widget in self.details_grid.winfo_children():
            widget.destroy()

        sunrise_dt = datetime.fromtimestamp(w["sunrise"], tz=timezone.utc) + timedelta(seconds=w["timezone_offset"])
        sunset_dt = datetime.fromtimestamp(w["sunset"], tz=timezone.utc) + timedelta(seconds=w["timezone_offset"])
        dew_point = data_manager.calculate_dew_point(w["temperature"], w["humidity"])
        compass = ui_widgets.deg_to_compass(w.get("wind_deg", 0))

        rows = [
            ("🌅", "Sunrise", sunrise_dt.strftime("%I:%M %p")),
            ("💧", "Dew Point", f"{dew_point:.1f}°C"),
            ("🌇", "Sunset", sunset_dt.strftime("%I:%M %p")),
            ("🧭", "Wind Direction", compass),
            ("☁️", "Cloudiness", f'{w.get("clouds", 0)}%'),
        ]
        for i, (icon_char, label, value) in enumerate(rows):
            r, c = divmod(i, 2)
            cell = tk.Frame(self.details_grid, bg=config.CARD_COLOR)
            cell.grid(row=r, column=c, sticky="w", padx=10, pady=8)
            tk.Label(cell, text=icon_char, bg=config.CARD_COLOR,
                     font=("Segoe UI Emoji", 13)).grid(row=0, column=0, rowspan=2, padx=(0, 8))
            tk.Label(cell, text=label, bg=config.CARD_COLOR, fg=config.MUTED_COLOR,
                     font=(config.FONT_FAMILY, 9)).grid(row=0, column=1, sticky="w")
            tk.Label(cell, text=value, bg=config.CARD_COLOR, fg=config.FG_COLOR,
                     font=(config.FONT_FAMILY, 11, "bold")).grid(row=1, column=1, sticky="w")

    def _update_forecast_card(self, daily):
        for w in self.forecast_row.winfo_children():
            w.destroy()

        for day in daily:
            cell = tk.Frame(self.forecast_row, bg=config.CARD_COLOR)
            cell.pack(side="left", expand=True, fill="both", padx=4)

            tk.Label(cell, text=day["day_label"], bg=config.CARD_COLOR, fg=config.MUTED_COLOR,
                     font=(config.FONT_FAMILY, 9, "bold")).pack(pady=(8, 2))

            photo = icons.get_icon(day["icon_code"], size=40)
            if photo:
                icon_lbl = tk.Label(cell, image=photo, bg=config.CARD_COLOR)
                self._icon_refs.append(photo)
            else:
                icon_lbl = tk.Label(cell, text=icons.get_emoji(day["icon_code"]),
                                     bg=config.CARD_COLOR, font=("Segoe UI Emoji", 20))
            icon_lbl.pack(pady=4)

            tk.Label(cell, text=f'{day["high"]:.0f}°C', bg=config.CARD_COLOR, fg=config.ORANGE_ICON,
                     font=(config.FONT_FAMILY, 10, "bold")).pack()
            tk.Label(cell, text=f'{day["low"]:.0f}°C', bg=config.CARD_COLOR, fg=config.BLUE_ICON,
                     font=(config.FONT_FAMILY, 10)).pack(pady=(0, 8))

    def _clear_forecast_card(self):
        for w in self.forecast_row.winfo_children():
            w.destroy()
        tk.Label(self.forecast_row, text="Forecast unavailable right now", bg=config.CARD_COLOR,
                 fg=config.MUTED_COLOR, font=(config.FONT_FAMILY, 10)).pack(pady=20)

    def _update_aqi_card(self, summary):
        self.aqi_canvas.delete("all")
        fraction = min(summary["aqi"] / 200, 1.0)  # visual scale: 0-200 covers Good..Unhealthy
        ui_widgets.draw_gauge(self.aqi_canvas, 70, 70, 58, fraction, summary["color"], config.CARD_BORDER)
        self.aqi_canvas.create_text(70, 62, text=str(summary["aqi"]), fill=config.FG_COLOR,
                                     font=(config.FONT_FAMILY, 20, "bold"))
        self.aqi_canvas.create_text(70, 84, text=summary["label"], fill=summary["color"],
                                     font=(config.FONT_FAMILY, 9, "bold"))

        descriptions = {
            "Good": "Air quality is satisfactory and poses little or no risk.",
            "Moderate": "Air quality is acceptable; sensitive individuals should take care.",
        }
        self.aqi_summary_label.config(
            text=descriptions.get(summary["label"], "Air quality may affect sensitive groups — take precautions.")
        )
        self.aqi_pm_label.config(
            text=f'PM2.5: {summary["pm25"]:.1f} µg/m³\nPM10: {summary["pm10"]:.1f} µg/m³\nO3: {summary["o3"]:.1f} µg/m³'
        )

    def _clear_aqi_card(self):
        self.aqi_canvas.delete("all")
        self.aqi_summary_label.config(text="Air quality unavailable right now")
        self.aqi_pm_label.config(text="")

    def _update_sidebar_status(self, w):
        flag = ui_widgets.country_to_flag(w["country"])
        self.sidebar_city_label.config(text=f'📍 {w["city"]}, {w["country"]} {flag}')
        self.sidebar_time_label.config(text=self._local_datetime(w).strftime("%d %b %Y  %I:%M %p"))

    def _update_recent_history(self):
        for w in self.recent_history_frame.winfo_children():
            w.destroy()

        recent = data_manager.get_recent_records(5)
        if recent.empty:
            tk.Label(self.recent_history_frame, text="No records yet", bg=config.CARD_COLOR,
                     fg=config.MUTED_COLOR, font=(config.FONT_FAMILY, 10)).pack(pady=20)
            return

        for _, row in recent.iterrows():
            r = tk.Frame(self.recent_history_frame, bg=config.CARD_COLOR)
            r.pack(fill="x", pady=4)
            flag = ui_widgets.country_to_flag(row.get("country", ""))
            tk.Label(r, text=f'{row["city"]}, {row.get("country", "")} {flag}', bg=config.CARD_COLOR,
                     fg=config.FG_COLOR, font=(config.FONT_FAMILY, 10), anchor="w").pack(side="left")
            tk.Label(r, text=row["timestamp"].strftime("%d %b %Y %I:%M %p"), bg=config.CARD_COLOR,
                     fg=config.MUTED_COLOR, font=(config.FONT_FAMILY, 9)).pack(side="left", padx=10)
            tk.Label(r, text=f'{row["temperature"]:.1f}°C', bg=config.CARD_COLOR, fg=config.ORANGE_ICON,
                     font=(config.FONT_FAMILY, 10, "bold")).pack(side="right")

    def _get_current_city_history(self):
        if not self.current_weather:
            ui_dialogs.show_dialog(self.root, "No City Selected", "Please search for a city first.", kind="warning")
            return None

        city = self.current_weather["city"]
        df = data_manager.get_city_history(city)
        if len(df) < 2:
            ui_dialogs.show_dialog(
                self.root, "Not Enough Data",
                "Not enough historical data available for analysis.\nPlease collect more weather records.",
                kind="warning",
            )
            return None
        return df


def main():
    root = tk.Tk()
    WeatherInsightApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
