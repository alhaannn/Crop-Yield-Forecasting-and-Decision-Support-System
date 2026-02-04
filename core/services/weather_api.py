"""
OpenWeatherMap API Integration for automated weather data fetching
"""
import requests
from datetime import datetime, timedelta
from django.conf import settings
from core.models import Farm, WeatherData


class WeatherAPIService:
    """
    Service for fetching weather data from OpenWeatherMap API
    """
    
    def __init__(self, api_key=None):
        # Use provided API key or get from settings
        self.api_key = api_key or getattr(settings, 'OPENWEATHER_API_KEY', None)
        self.base_url = "https://api.openweathermap.org/data/2.5"
    
    def fetch_current_weather(self, latitude, longitude):
        """
        Fetch current weather for given coordinates
        
        Args:
            latitude: Latitude coordinate
            longitude: Longitude coordinate
        
        Returns:
            Dict with weather data or None if failed
        """
        if not self.api_key:
            print("⚠️ OpenWeatherMap API key not configured")
            return None
        
        try:
            url = f"{self.base_url}/weather"
            params = {
                'lat': latitude,
                'lon': longitude,
                'appid': self.api_key,
                'units': 'metric'  # Celsius
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            # Extract relevant weather data
            weather_data = {
                'temperature_avg': data['main']['temp'],
                'temperature_min': data['main']['temp_min'],
                'temperature_max': data['main']['temp_max'],
                'humidity_percent': data['main']['humidity'],
                'wind_speed': data['wind']['speed'] * 3.6,  # Convert m/s to km/h
                'weather_description': data['weather'][0]['description'],
                'rainfall_mm': data.get('rain', {}).get('1h', 0),  # Rain in last hour
            }
            
            return weather_data
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Error fetching weather data: {e}")
            return None
        except KeyError as e:
            print(f"❌ Error parsing weather data: {e}")
            return None
    
    def fetch_forecast(self, latitude, longitude, days=5):
        """
        Fetch weather forecast for given coordinates
        
        Args:
            latitude: Latitude coordinate
            longitude: Longitude coordinate
            days: Number of days to forecast (max 5 for free tier)
        
        Returns:
            List of daily weather forecasts
        """
        if not self.api_key:
            print("⚠️ OpenWeatherMap API key not configured")
            return None
        
        try:
            url = f"{self.base_url}/forecast"
            params = {
                'lat': latitude,
                'lon': longitude,
                'appid': self.api_key,
                'units': 'metric',
                'cnt': min(days * 8, 40)  # 8 forecasts per day (3-hour intervals)
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            # Group forecasts by day
            daily_forecasts = {}
            
            for item in data['list']:
                date = datetime.fromtimestamp(item['dt']).date()
                
                if date not in daily_forecasts:
                    daily_forecasts[date] = []
                
                daily_forecasts[date].append({
                    'temp': item['main']['temp'],
                    'temp_min': item['main']['temp_min'],
                    'temp_max': item['main']['temp_max'],
                    'humidity': item['main']['humidity'],
                    'wind_speed': item['wind']['speed'] * 3.6,
                    'description': item['weather'][0]['description'],
                    'rain': item.get('rain', {}).get('3h', 0),
                })
            
            # Calculate daily averages
            forecast_list = []
            for date, forecasts in daily_forecasts.items():
                forecast_list.append({
                    'date': date,
                    'temperature_avg': sum(f['temp'] for f in forecasts) / len(forecasts),
                    'temperature_min': min(f['temp_min'] for f in forecasts),
                    'temperature_max': max(f['temp_max'] for f in forecasts),
                    'humidity_percent': sum(f['humidity'] for f in forecasts) / len(forecasts),
                    'wind_speed': sum(f['wind_speed'] for f in forecasts) / len(forecasts),
                    'weather_description': forecasts[0]['description'],
                    'rainfall_mm': sum(f['rain'] for f in forecasts),
                })
            
            return forecast_list
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Error fetching forecast: {e}")
            return None
        except KeyError as e:
            print(f"❌ Error parsing forecast: {e}")
            return None
    
    def update_farm_weather(self, farm):
        """
        Fetch and save current weather for a farm
        
        Args:
            farm: Farm object with latitude and longitude
        
        Returns:
            WeatherData object or None if failed
        """
        if not farm.latitude or not farm.longitude:
            print(f"⚠️ Farm {farm.name} doesn't have coordinates")
            return None
        
        weather_data = self.fetch_current_weather(farm.latitude, farm.longitude)
        
        if weather_data:
            # Create WeatherData record
            weather_record, created = WeatherData.objects.update_or_create(
                farm=farm,
                date=datetime.now().date(),
                defaults={
                    'temperature_avg': weather_data['temperature_avg'],
                    'temperature_min': weather_data['temperature_min'],
                    'temperature_max': weather_data['temperature_max'],
                    'rainfall_mm': weather_data['rainfall_mm'],
                    'humidity_percent': weather_data['humidity_percent'],
                    'wind_speed': weather_data['wind_speed'],
                    'weather_description': weather_data['weather_description'],
                    'fetched_from_api': True,
                }
            )
            
            action = "Created" if created else "Updated"
            print(f"✅ {action} weather data for {farm.name}")
            return weather_record
        
        return None
    
    def update_all_farms_weather(self):
        """
        Update weather data for all farms with coordinates
        
        Returns:
            Number of farms updated
        """
        farms = Farm.objects.exclude(latitude__isnull=True, longitude__isnull=True)
        updated_count = 0
        
        for farm in farms:
            if self.update_farm_weather(farm):
                updated_count += 1
        
        print(f"✅ Updated weather for {updated_count} farms")
        return updated_count
    
    def get_average_weather_for_prediction(self, farm, days=30):
        """
        Get average weather conditions for a farm (last N days)
        Used for yield prediction
        
        Args:
            farm: Farm object
            days: Number of days to average
        
        Returns:
            Dict with average weather conditions
        """
        from datetime import timedelta
        
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=days)
        
        weather_records = WeatherData.objects.filter(
            farm=farm,
            date__gte=start_date,
            date__lte=end_date
        )
        
        if not weather_records.exists():
            # Return default values based on crop optimal conditions
            return {
                'avg_temp': 25.0,
                'rainfall': 50.0,
                'humidity': 65.0,
            }
        
        count = weather_records.count()
        
        return {
            'avg_temp': sum(float(w.temperature_avg) for w in weather_records) / count,
            'rainfall': sum(float(w.rainfall_mm) for w in weather_records) / count,
            'humidity': sum(float(w.humidity_percent) for w in weather_records) / count,
        }


def get_weather_service(api_key=None):
    """
    Factory function to get WeatherAPIService instance
    """
    return WeatherAPIService(api_key=api_key)
