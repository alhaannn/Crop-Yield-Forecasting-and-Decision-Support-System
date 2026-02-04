from django.contrib import admin
from .models import Farm, Crop, YieldRecord, WeatherData, SoilData


@admin.register(Farm)
class FarmAdmin(admin.ModelAdmin):
    list_display = ('name', 'location', 'area_hectares', 'soil_type', 'owner_name', 'created_at')
    list_filter = ('soil_type', 'created_at')
    search_fields = ('name', 'location', 'owner_name')
    date_hierarchy = 'created_at'


@admin.register(Crop)
class CropAdmin(admin.ModelAdmin):
    list_display = ('name', 'variety', 'growing_season', 'typical_yield_per_hectare', 'water_requirement')
    list_filter = ('growing_season', 'water_requirement')
    search_fields = ('name', 'variety')


@admin.register(YieldRecord)
class YieldRecordAdmin(admin.ModelAdmin):
    list_display = ('farm', 'crop', 'season', 'year', 'area_planted', 'yield_per_hectare', 'harvest_date')
    list_filter = ('season', 'year', 'crop', 'farm')
    search_fields = ('farm__name', 'crop__name')
    date_hierarchy = 'harvest_date'
    readonly_fields = ('yield_per_hectare', 'created_at')


@admin.register(WeatherData)
class WeatherDataAdmin(admin.ModelAdmin):
    list_display = ('farm', 'date', 'temperature_avg', 'rainfall_mm', 'humidity_percent', 'fetched_from_api')
    list_filter = ('fetched_from_api', 'date')
    search_fields = ('farm__name',)
    date_hierarchy = 'date'


@admin.register(SoilData)
class SoilDataAdmin(admin.ModelAdmin):
    list_display = ('farm', 'test_date', 'ph_level', 'nitrogen_content', 'phosphorus_content', 'potassium_content')
    list_filter = ('test_date',)
    search_fields = ('farm__name',)
    date_hierarchy = 'test_date'
