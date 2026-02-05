import requests
import time
import os
from typing import Optional, Dict
from datetime import datetime


class WeatherTool:

    def __init__(self):
        self.api_key = os.getenv("WEATHER_API_KEY")
        if not self.api_key:
            raise ValueError("WEATHER_API_KEY not found in environment variables")
        self.base_url = "https://api.weatherapi.com/v1"
        self.timeout = 10
        self.max_retries = 3

    def _make_request(
        self, endpoint: str, params: Dict, **kwargs
    ) -> Optional[Dict]:
        params["key"] = self.api_key
        url = f"{self.base_url}/{endpoint}"
        
        for attempt in range(self.max_retries):
            try:
                response = requests.get(
                    url, params=params, timeout=self.timeout, **kwargs
                )
                response.raise_for_status()
                return response.json()
            except requests.exceptions.RequestException as e:
                if attempt == self.max_retries - 1:
                    print(f"Weather API error after {self.max_retries} attempts: {e}")
                    return None
                time.sleep(2 ** attempt)

    def get_current_weather(self, city: str) -> Optional[Dict]:
        params = {"q": city, "aqi": "no"}
        
        data = self._make_request("current.json", params)
        if not data:
            return None

        location = data.get("location", {})
        current = data.get("current", {})

        return {
            "city": location.get("name"),
            "country": location.get("country"),
            "latitude": location.get("lat"),
            "longitude": location.get("lon"),
            "temperature": current.get("temp_c"),
            "humidity": current.get("humidity"),
            "weather": current.get("condition", {}).get("text"),
            "wind_speed": current.get("wind_kph"),
            "is_day": current.get("is_day") == 1,
            "timestamp": datetime.now().isoformat(),
        }

    def get_forecast(
        self, city: str, days: int = 7
    ) -> Optional[Dict]:
        days = min(days, 10)  # API limit for free tier
        
        params = {"q": city, "days": days, "aqi": "no", "alerts": "no"}
        
        data = self._make_request("forecast.json", params)
        if not data:
            return None

        location = data.get("location", {})
        forecast_days = data.get("forecast", {}).get("forecastday", [])
        
        forecast_data = []
        for day in forecast_days:
            day_data = day.get("day", {})
            forecast_data.append(
                {
                    "date": day.get("date"),
                    "max_temp": day_data.get("maxtemp_c"),
                    "min_temp": day_data.get("mintemp_c"),
                    "weather": day_data.get("condition", {}).get("text"),
                    "precipitation": day_data.get("totalprecip_mm"),
                }
            )

        return {
            "city": location.get("name"),
            "country": location.get("country"),
            "forecast": forecast_data,
        }
