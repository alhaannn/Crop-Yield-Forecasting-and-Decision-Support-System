"""
Views for weather and soil data visualization and analysis
"""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db.models import Avg, Max, Min, Count
from datetime import datetime, timedelta
from .models import Farm, WeatherData, SoilData
from .services.weather_api import get_weather_service


def weather_analytics(request):
    """Weather analytics dashboard"""
    
    # Get farms with weather data
    farms_with_weather = Farm.objects.filter(weather_data__isnull=False).distinct()
    
    # Get recent weather data
    seven_days_ago = datetime.now().date() - timedelta(days=7)
    recent_weather = WeatherData.objects.filter(
        date__gte=seven_days_ago
    ).select_related('farm').order_by('-date')[:50]
    
    # Weather statistics
    weather_stats = WeatherData.objects.aggregate(
        avg_temp=Avg('temperature_avg'),
        avg_rainfall=Avg('rainfall_mm'),
        avg_humidity=Avg('humidity_percent'),
        max_temp=Max('temperature_max'),
        min_temp=Min('temperature_min'),
    )
    
    # Get weather trends (last 30 days)
    thirty_days_ago = datetime.now().date() - timedelta(days=30)
    weather_trends = WeatherData.objects.filter(
        date__gte=thirty_days_ago
    ).values('date').annotate(
        avg_temp=Avg('temperature_avg'),
        total_rainfall=Avg('rainfall_mm'),
        avg_humidity=Avg('humidity_percent')
    ).order_by('date')
    
    # Prepare chart data
    chart_dates = [w['date'].strftime('%d %b') for w in weather_trends]
    chart_temps = [float(w['avg_temp']) if w['avg_temp'] else 0 for w in weather_trends]
    chart_rainfall = [float(w['total_rainfall']) if w['total_rainfall'] else 0 for w in weather_trends]
    chart_humidity = [float(w['avg_humidity']) if w['avg_humidity'] else 0 for w in weather_trends]
    
    context = {
        'farms_with_weather': farms_with_weather,
        'recent_weather': recent_weather,
        'weather_stats': weather_stats,
        'chart_dates': chart_dates,
        'chart_temps': chart_temps,
        'chart_rainfall': chart_rainfall,
        'chart_humidity': chart_humidity,
    }
    
    return render(request, 'analytics/weather_analytics.html', context)


def soil_analytics(request):
    """Soil data analytics dashboard"""
    
    # Get farms with soil data
    farms_with_soil = Farm.objects.filter(soil_data__isnull=False).distinct()
    
    # Get recent soil tests
    recent_soil_tests = SoilData.objects.select_related('farm').order_by('-test_date')[:20]
    
    # Soil statistics
    soil_stats = SoilData.objects.aggregate(
        avg_ph=Avg('ph_level'),
        avg_nitrogen=Avg('nitrogen_content'),
        avg_phosphorus=Avg('phosphorus_content'),
        avg_potassium=Avg('potassium_content'),
        avg_organic_matter=Avg('organic_matter_percent'),
    )
    
    # Get soil health distribution
    soil_health = {
        'good_ph': SoilData.objects.filter(ph_level__gte=6.0, ph_level__lte=7.5).count(),
        'poor_ph': SoilData.objects.exclude(ph_level__gte=6.0, ph_level__lte=7.5).count(),
        'good_nitrogen': SoilData.objects.filter(nitrogen_content__gte=200).count(),
        'low_nitrogen': SoilData.objects.filter(nitrogen_content__lt=200).count(),
        'good_organic': SoilData.objects.filter(organic_matter_percent__gte=2.0).count(),
        'low_organic': SoilData.objects.filter(organic_matter_percent__lt=2.0).count(),
    }
    
    # NPK levels by farm
    farms_npk = []
    for farm in farms_with_soil:
        latest_soil = SoilData.objects.filter(farm=farm).order_by('-test_date').first()
        if latest_soil:
            farms_npk.append({
                'farm': farm.name,
                'n': float(latest_soil.nitrogen_content),
                'p': float(latest_soil.phosphorus_content),
                'k': float(latest_soil.potassium_content),
            })
    
    context = {
        'farms_with_soil': farms_with_soil,
        'recent_soil_tests': recent_soil_tests,
        'soil_stats': soil_stats,
        'soil_health': soil_health,
        'farms_npk': farms_npk,
    }
    
    return render(request, 'analytics/soil_analytics.html', context)


def farm_analytics(request, pk):
    """Detailed analytics for a specific farm"""
    farm = get_object_or_404(Farm, pk=pk)
    
    # Weather data (last 30 days)
    thirty_days_ago = datetime.now().date() - timedelta(days=30)
    weather_data = farm.weather_data.filter(
        date__gte=thirty_days_ago
    ).order_by('date')
    
    # Soil test history
    soil_data = farm.soil_data.order_by('-test_date')[:5]
    
    # Yield records
    yield_records = farm.yield_records.select_related('crop').order_by('-harvest_date')[:10]
    
    # Weather chart data
    weather_chart = {
        'dates': [w.date.strftime('%d %b') for w in weather_data],
        'temps': [float(w.temperature_avg) for w in weather_data],
        'rainfall': [float(w.rainfall_mm) for w in weather_data],
        'humidity': [float(w.humidity_percent) for w in weather_data],
    }
    
    # Soil trend data (if multiple tests)
    if soil_data.count() > 1:
        soil_chart = {
            'dates': [s.test_date.strftime('%d %b %Y') for s in reversed(list(soil_data))],
            'ph': [float(s.ph_level) for s in reversed(list(soil_data))],
            'nitrogen': [float(s.nitrogen_content) for s in reversed(list(soil_data))],
            'phosphorus': [float(s.phosphorus_content) for s in reversed(list(soil_data))],
            'potassium': [float(s.potassium_content) for s in reversed(list(soil_data))],
        }
    else:
        soil_chart = None
    
    # Yield trends
    if yield_records.exists():
        yield_chart = {
            'seasons': [f"{y.crop.name} {y.season}" for y in reversed(list(yield_records))],
            'yields': [float(y.yield_per_hectare) for y in reversed(list(yield_records))],
        }
    else:
        yield_chart = None
    
    context = {
        'farm': farm,
        'weather_data': weather_data,
        'soil_data': soil_data,
        'yield_records': yield_records,
        'weather_chart': weather_chart,
        'soil_chart': soil_chart,
        'yield_chart': yield_chart,
    }
    
    return render(request, 'analytics/farm_analytics.html', context)


def update_farm_weather_view(request, pk):
    """Update weather for a specific farm"""
    farm = get_object_or_404(Farm, pk=pk)
    
    if not farm.latitude or not farm.longitude:
        messages.warning(request, f'Farm "{farm.name}" does not have coordinates set. Please add latitude and longitude.')
        return redirect('farm_detail', pk=pk)
    
    weather_service = get_weather_service()
    result = weather_service.update_farm_weather(farm)
    
    if result:
        messages.success(request, f'✅ Weather data updated successfully for {farm.name}!')
    else:
        messages.error(request, f'❌ Failed to update weather data. Check your API key configuration.')
    
    return redirect('farm_detail', pk=pk)
