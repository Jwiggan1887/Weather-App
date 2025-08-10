from flask import Flask, render_template, request
import requests
from datetime import datetime

app = Flask(__name__)

API_KEY = "6c49e95258162365e7541c90d795892b"

@app.route("/", methods=["GET", "POST"])
def index():
    forecast = []
    city_name = ""
    if request.method == "POST":
        city_name = request.form["city"]

        #Get city coordinates from current weather API
        geo_url = f"http://api.openweathermap.org/data/2.5/weather?q={city_name}&appid={API_KEY}&units=imperial"
        geo_response = requests.get(geo_url).json()
        print("DEBUG: Geo API Response =", geo_response)

        if geo_response.get("cod") != 200:
            return render_template("WeatherApp.html", error="City not found")

        lat = geo_response["coord"]["lat"]
        lon = geo_response["coord"]["lon"]

        #Get 7-day forecast & current weather data
        one_call_url = f"https://api.openweathermap.org/data/3.0/onecall?lat={lat}&lon={lon}&exclude=minutely,hourly,alerts&units=imperial&appid={API_KEY}"
        data = requests.get(one_call_url).json()

        #Get Air Quality
        air_url = f"http://api.openweathermap.org/data/2.5/air_pollution?lat={lat}&lon={lon}&appid={API_KEY}"
        air_data = requests.get(air_url).json()
        aqi = air_data["list"][0]["main"]["aqi"]

        #Format daily forecast
        for day in data["daily"]:
            forecast.append({
                "date": datetime.fromtimestamp(day["dt"]).strftime("%A, %b %d"),
                "temp_min": round(day["temp"]["min"]),
                "temp_max": round(day["temp"]["max"]),
                "humidity": day["humidity"],
                "pop": int(day.get("pop", 0) * 100),  # probability of precipitation %
                "description": day["weather"][0]["description"].title(),
                "icon": day["weather"][0]["icon"],
                "sunrise": datetime.fromtimestamp(day["sunrise"]).strftime("%I:%M %p"),
                "sunset": datetime.fromtimestamp(day["sunset"]).strftime("%I:%M %p"),
                "aqi": aqi
            })

    return render_template("WeatherApp.html", city=city_name.title(), forecast=forecast)

if __name__ == "__main__":
    app.run(debug=True)
