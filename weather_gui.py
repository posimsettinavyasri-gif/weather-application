import tkinter as tk
from tkinter import messagebox
import requests
from datetime import datetime

# ---------- WEATHER DETAILS ----------

def get_icon(code):
    if code == 0:
        return "SUNNY"
    elif code in [1, 2]:
        return "PARTLY CLOUDY"
    elif code == 3:
        return "CLOUDY"
    elif code in [45, 48]:
        return "FOGGY"
    elif code in [51, 53, 55, 61, 63, 65, 80, 81, 82]:
        return "RAINY"
    elif code in [71, 73, 75, 77, 85, 86]:
        return "SNOW"
    elif code in [95, 96, 99]:
        return "THUNDERSTORM"
    return "WEATHER"

def get_theme(code):
    if code == 0:
        return "#173b63"
    elif code in [1, 2, 3]:
        return "#34495e"
    elif code in [45, 48]:
        return "#52616b"
    elif code in [51, 53, 55, 61, 63, 65, 80, 81, 82]:
        return "#243b55"
    elif code in [71, 73, 75, 77, 85, 86]:
        return "#456268"
    elif code in [95, 96, 99]:
        return "#302b63"
    return "#142d4e"

# ---------- LIVE CLOCK ----------

def update_clock():
    now = datetime.now()
    date_label.config(text=now.strftime("%A, %d %B %Y"))
    time_label.config(text=now.strftime("%I:%M:%S %p"))
    root.after(1000, update_clock)

# ---------- DISPLAY WEATHER ----------

def show_weather(lat, lon, city):

    try:
        url = (
            "https://api.open-meteo.com/v1/forecast"
            f"?latitude={lat}&longitude={lon}"
            "&current=temperature_2m,relative_humidity_2m,"
            "apparent_temperature,weather_code,wind_speed_10m"
            "&daily=weather_code,temperature_2m_max,"
            "temperature_2m_min,precipitation_probability_max"
            "&timezone=auto&forecast_days=7"
        )

        response = requests.get(url, timeout=15)
        response.raise_for_status()
        data = response.json()

        current = data["current"]
        daily = data["daily"]

        code = current["weather_code"]
        theme = get_theme(code)

        root.config(bg=theme)
        header.config(bg=theme)
        forecast_frame.config(bg=theme)

        location_label.config(text=city.upper(), bg=theme)
        temp_label.config(
            text=f"{current['temperature_2m']}°C",
            bg=theme
        )
        condition_label.config(
            text=get_icon(code),
            bg=theme
        )

        feels_label.config(
            text=f"Feels Like: {current['apparent_temperature']}°C",
            bg=theme
        )

        humidity_label.config(
            text=f"Humidity\n{current['relative_humidity_2m']}%",
            bg="#234e70"
        )

        wind_label.config(
            text=f"Wind Speed\n{current['wind_speed_10m']} km/h",
            bg="#234e70"
        )

        for widget in forecast_frame.winfo_children():
            widget.destroy()

        for i in range(7):
            day = datetime.fromisoformat(
                daily["time"][i]
            ).strftime("%a")

            card = tk.Frame(
                forecast_frame,
                bg="#234e70",
                padx=10,
                pady=12
            )
            card.grid(row=0, column=i, padx=4, pady=8)

            details = [
                day,
                get_icon(daily["weather_code"][i]),
                f"Max {daily['temperature_2m_max'][i]}°",
                f"Min {daily['temperature_2m_min'][i]}°",
                f"Rain {daily['precipitation_probability_max'][i]}%"
            ]

            for detail in details:
                tk.Label(
                    card,
                    text=detail,
                    font=("Arial", 9, "bold"),
                    bg="#234e70",
                    fg="white",
                    wraplength=85
                ).pack(pady=5)

        status_label.config(
            text="Weather updated successfully"
        )

    except Exception as e:
        messagebox.showerror(
            "Weather Error",
            "Unable to get weather details.\n"
            "Please check your internet connection."
        )
        status_label.config(text="Weather update failed")

# ---------- CITY SEARCH ----------

def get_weather():
    city = city_entry.get().strip()

    if not city:
        messagebox.showwarning(
            "Input Required",
            "Please enter a city name."
        )
        return

    try:
        url = (
            "https://geocoding-api.open-meteo.com/v1/search"
            f"?name={requests.utils.quote(city)}&count=1&language=en&format=json"
        )

        response = requests.get(url, timeout=15)
        response.raise_for_status()
        results = response.json().get("results")

        if not results:
            messagebox.showerror(
                "City Not Found",
                "Please enter a valid city name."
            )
            return

        place = results[0]

        show_weather(
            place["latitude"],
            place["longitude"],
            place["name"]
        )

    except Exception:
        messagebox.showerror(
            "Connection Error",
            "Please check your internet connection."
        )

# ---------- MY LOCATION ----------

def get_location_weather():
    try:
        response = requests.get(
            "https://ipapi.co/json/",
            timeout=15
        )
        response.raise_for_status()

        location = response.json()

        if "latitude" not in location:
            raise ValueError("Location unavailable")

        show_weather(
            location["latitude"],
            location["longitude"],
            location.get("city", "My Location")
        )

    except Exception:
        messagebox.showerror(
            "Location Error",
            "Unable to detect your location."
        )

# ---------- MAIN WINDOW ----------

root = tk.Tk()
root.title("Weather Application")
root.geometry("1000x780")
root.minsize(850, 700)
root.config(bg="#173b63")

header = tk.Frame(root, bg="#173b63")
header.pack(fill="x", pady=15)

tk.Label(
    header,
    text="WEATHER DASHBOARD",
    font=("Arial", 25, "bold"),
    fg="white",
    bg="#173b63"
).pack()

location_label = tk.Label(
    header,
    text="SEARCH YOUR CITY",
    font=("Arial", 16, "bold"),
    fg="#dceeff",
    bg="#173b63"
)
location_label.pack(pady=8)

date_label = tk.Label(
    header,
    font=("Arial", 11),
    fg="white",
    bg="#173b63"
)
date_label.pack()

time_label = tk.Label(
    header,
    font=("Arial", 13, "bold"),
    fg="white",
    bg="#173b63"
)
time_label.pack(pady=3)

# Search section

search_frame = tk.Frame(root, bg="#173b63")
search_frame.pack(pady=15)

city_entry = tk.Entry(
    search_frame,
    font=("Arial", 14),
    width=22,
    justify="center"
)
city_entry.grid(row=0, column=0, padx=6, ipady=7)

tk.Button(
    search_frame,
    text="SEARCH",
    font=("Arial", 10, "bold"),
    bg="#00a8cc",
    fg="white",
    command=get_weather,
    padx=12,
    pady=8
).grid(row=0, column=1, padx=5)

tk.Button(
    search_frame,
    text="MY LOCATION",
    font=("Arial", 10, "bold"),
    bg="#16a085",
    fg="white",
    command=get_location_weather,
    padx=12,
    pady=8
).grid(row=0, column=2, padx=5)

# Current weather

temp_label = tk.Label(
    root,
    text="--°C",
    font=("Arial", 55, "bold"),
    fg="white",
    bg="#173b63"
)
temp_label.pack(pady=5)

condition_label = tk.Label(
    root,
    text="WEATHER",
    font=("Arial", 17, "bold"),
    fg="white",
    bg="#173b63"
)
condition_label.pack()

feels_label = tk.Label(
    root,
    text="Feels Like: --°C",
    font=("Arial", 12),
    fg="white",
    bg="#173b63"
)
feels_label.pack(pady=8)

# Weather information cards

metrics_frame = tk.Frame(root, bg="#173b63")
metrics_frame.pack(pady=18)

humidity_label = tk.Label(
    metrics_frame,
    text="Humidity\n--%",
    font=("Arial", 14, "bold"),
    fg="white",
    bg="#234e70",
    width=18,
    height=3
)
humidity_label.grid(row=0, column=0, padx=12)

wind_label = tk.Label(
    metrics_frame,
    text="Wind Speed\n-- km/h",
    font=("Arial", 14, "bold"),
    fg="white",
    bg="#234e70",
    width=18,
    height=3
)
wind_label.grid(row=0, column=1, padx=12)

# Seven-day forecast

tk.Label(
    root,
    text="7-DAY WEATHER FORECAST",
    font=("Arial", 17, "bold"),
    fg="white",
    bg="#173b63"
).pack(pady=15)

forecast_frame = tk.Frame(root, bg="#173b63")
forecast_frame.pack(pady=5)

status_label = tk.Label(
    root,
    text="Enter a city to get weather details",
    font=("Arial", 10),
    fg="white",
    bg="#173b63"
)
status_label.pack(pady=15)

tk.Label(
    root,
    text="Powered by Open-Meteo API",
    font=("Arial", 9),
    fg="#dceeff",
    bg="#173b63"
).pack(side="bottom", pady=10)

update_clock()
root.mainloop()