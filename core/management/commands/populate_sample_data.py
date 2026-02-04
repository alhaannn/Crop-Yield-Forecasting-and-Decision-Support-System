"""
Management command to populate the database with real Indian agriculture sample data
Usage: python manage.py populate_sample_data
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from core.models import Farm, Crop, YieldRecord, WeatherData, SoilData
from datetime import date, timedelta
import random


class Command(BaseCommand):
    help = 'Populates the database with Indian agriculture sample data'

    def handle(self, *args, **kwargs):
        self.stdout.write('Populating sample data...')
        
        # Create Farms (Indian agricultural regions)
        farms_data = [
            {
                'name': 'Punjab Greenbelt Farm',
                'location': 'Ludhiana, Punjab',
                'latitude': 30.9010,
                'longitude': 75.8573,
                'area_hectares': 25.50,
                'soil_type': 'ALLUVIAL',
                'owner_name': 'Harvinder Singh'
            },
            {
                'name': 'Maharashtra Cotton Fields',
                'location': 'Akola, Maharashtra',
                'latitude': 20.7002,
                'longitude': 77.0082,
                'area_hectares': 18.75,
                'soil_type': 'BLACK',
                'owner_name': 'Rajesh Patil'
            },
            {
                'name': 'Uttar Pradesh Sugar Belt',
                'location': 'Muzaffarnagar, UP',
                'latitude': 29.4727,
                'longitude': 77.7085,
                'area_hectares': 32.00,
                'soil_type': 'LOAMY',
                'owner_name': 'Ramesh Kumar'
            },
            {
                'name': 'Karnataka Coffee Estates',
                'location': 'Chikmagalur, Karnataka',
                'latitude': 13.3161,
                'longitude': 75.7720,
                'area_hectares': 12.50,
                'soil_type': 'RED',
                'owner_name': 'Suresh Gowda'
            },
            {
                'name': 'Madhya Pradesh Wheat Farm',
                'location': 'Indore, MP',
                'latitude': 22.7196,
                'longitude': 75.8577,
                'area_hectares': 40.00,
                'soil_type': 'BLACK',
                'owner_name': 'Dinesh Sharma'
            }
        ]
        
        farms = []
        for farm_data in farms_data:
            farm, created = Farm.objects.get_or_create(**farm_data)
            farms.append(farm)
            if created:
                self.stdout.write(f'  ✓ Created farm: {farm.name}')
        
        # Create Crops (Major Indian crops)
        crops_data = [
            {
                'name': 'Rice (Paddy)',
                'variety': 'Basmati',
                'growing_season': 'KHARIF',
                'typical_yield_per_hectare': 3500.00,
                'water_requirement': 'HIGH',
                'optimal_temperature_min': 21.0,
                'optimal_temperature_max': 37.0,
                'growth_duration_days': 120
            },
            {
                'name': 'Wheat',
                'variety': 'PBW 343',
                'growing_season': 'RABI',
                'typical_yield_per_hectare': 4200.00,
                'water_requirement': 'MEDIUM',
                'optimal_temperature_min': 10.0,
                'optimal_temperature_max': 25.0,
                'growth_duration_days': 120
            },
            {
                'name': 'Cotton',
                'variety': 'Bt Cotton',
                'growing_season': 'KHARIF',
                'typical_yield_per_hectare': 2800.00,
                'water_requirement': 'MEDIUM',
                'optimal_temperature_min': 21.0,
                'optimal_temperature_max': 30.0,
                'growth_duration_days': 180
            },
            {
                'name': 'Sugarcane',
                'variety': 'Co 86032',
                'growing_season': 'PERENNIAL',
                'typical_yield_per_hectare': 70000.00,
                'water_requirement': 'HIGH',
                'optimal_temperature_min': 21.0,
                'optimal_temperature_max': 27.0,
                'growth_duration_days': 365
            },
            {
                'name': 'Chickpea (Chana)',
                'variety': 'Pusa 256',
                'growing_season': 'RABI',
                'typical_yield_per_hectare': 1600.00,
                'water_requirement': 'LOW',
                'optimal_temperature_min': 10.0,
                'optimal_temperature_max': 30.0,
                'growth_duration_days': 100
            },
            {
                'name': 'Mustard',
                'variety': 'Pusa Bold',
                'growing_season': 'RABI',
                'typical_yield_per_hectare': 1400.00,
                'water_requirement': 'LOW',
                'optimal_temperature_min': 10.0,
                'optimal_temperature_max': 25.0,
                'growth_duration_days': 120
            },
            {
                'name': 'Soybean',
                'variety': 'JS 335',
                'growing_season': 'KHARIF',
                'typical_yield_per_hectare': 2200.00,
                'water_requirement': 'MEDIUM',
                'optimal_temperature_min': 20.0,
                'optimal_temperature_max': 30.0,
                'growth_duration_days': 100
            },
            {
                'name': 'Maize (Corn)',
                'variety': 'DHM 117',
                'growing_season': 'KHARIF',
                'typical_yield_per_hectare': 5500.00,
                'water_requirement': 'MEDIUM',
                'optimal_temperature_min': 18.0,
                'optimal_temperature_max': 32.0,
                'growth_duration_days': 90
            }
        ]
        
        crops = []
        for crop_data in crops_data:
            crop, created = Crop.objects.get_or_create(
                name=crop_data['name'],
                defaults=crop_data
            )
            crops.append(crop)
            if created:
                self.stdout.write(f'  ✓ Created crop: {crop.name}')
        
        # Create Historical Yield Records (5 years of data)
        yield_records_created = 0
        seasons_years = [
            ('KHARIF_2021', 2021), ('RABI_2021', 2022),
            ('KHARIF_2022', 2022), ('RABI_2022', 2023),
            ('KHARIF_2023', 2023), ('RABI_2023', 2024),
            ('KHARIF_2024', 2024), ('RABI_2024', 2025),
            ('KHARIF_2025', 2025),
        ]
        
        # Create yield records for each farm-crop combination
        for farm in farms[:3]:  # First 3 farms
            suitable_crops = []
            if farm.soil_type == 'ALLUVIAL':
                suitable_crops = [c for c in crops if c.name in ['Rice (Paddy)', 'Wheat', 'Sugarcane']]
            elif farm.soil_type == 'BLACK':
                suitable_crops = [c for c in crops if c.name in ['Cotton', 'Wheat', 'Soybean']]
            elif farm.soil_type == 'LOAMY':
                suitable_crops = [c for c in crops if c.name in ['Sugarcane', 'Wheat', 'Rice (Paddy)']]
            
            for crop in suitable_crops[:2]:  # 2 crops per farm
                for season, year in seasons_years:
                    if (crop.growing_season in season or crop.growing_season == 'PERENNIAL'):
                        # Calculate realistic yield with some variation
                        yield_variation = random.uniform(0.85, 1.15)
                        area_variation = random.uniform(0.7, 1.0)
                        area = float(farm.area_hectares) * area_variation
                        yield_per_ha = float(crop.typical_yield_per_hectare) * yield_variation
                        total_yield = area * yield_per_ha
                        
                        # Determine harvest date
                        if 'KHARIF' in season:
                            harvest_month = random.choice([10, 11])  # Oct-Nov
                        elif 'RABI' in season:
                            harvest_month = random.choice([3, 4])  # Mar-Apr
                        else:  # ZAID
                            harvest_month = random.choice([6, 7])  # Jun-Jul
                        
                        harvest_day = random.randint(1, 28)
                        harvest_date = date(year, harvest_month, harvest_day)
                        
                        try:
                            YieldRecord.objects.get_or_create(
                                farm=farm,
                                crop=crop,
                                season=season,
                                year=year,
                                defaults={
                                    'area_planted': round(area, 2),
                                    'actual_yield': round(total_yield, 2),
                                    'harvest_date': harvest_date,
                                    'notes': f'Normal harvest season for {crop.name}'
                                }
                            )
                            yield_records_created += 1
                        except:
                            pass
        
        self.stdout.write(f'  ✓ Created {yield_records_created} yield records')
        
        # Create Weather Data (sample for each farm for recent dates)
        weather_records_created = 0
        for farm in farms:
            for days_ago in range(30, 0, -1):
                weather_date = date.today() - timedelta(days=days_ago)
                
                # Simulate realistic weather based on location
                base_temp = 25.0 if farm.latitude < 20 else 22.0
                temp_variation = random.uniform(-5, 8)
                temp_avg = base_temp + temp_variation
                
                WeatherData.objects.get_or_create(
                    farm=farm,
                    date=weather_date,
                    defaults={
                        'temperature_avg': round(temp_avg, 1),
                        'temperature_min': round(temp_avg - 5, 1),
                        'temperature_max': round(temp_avg + 7, 1),
                        'rainfall_mm': round(random.uniform(0, 15), 2),
                        'humidity_percent': round(random.uniform(40, 85), 2),
                        'wind_speed': round(random.uniform(5, 20), 2),
                        'weather_description': random.choice(['Clear', 'Partly Cloudy', 'Cloudy', 'Light Rain']),
                        'fetched_from_api': False
                    }
                )
                weather_records_created += 1
        
        self.stdout.write(f'  ✓ Created {weather_records_created} weather records')
        
        # Create Soil Data (one test per farm)
        soil_records_created = 0
        for farm in farms:
            # Realistic soil values based on soil type
            if farm.soil_type == 'ALLUVIAL':
                ph_range = (6.5, 7.5)
                npk_multiplier = 1.2
            elif farm.soil_type == 'BLACK':
                ph_range = (7.0, 8.5)
                npk_multiplier = 1.0
            elif farm.soil_type == 'RED':
                ph_range = (5.0, 6.5)
                npk_multiplier = 0.8
            else:
                ph_range = (6.0, 7.0)
                npk_multiplier = 1.0
            
            SoilData.objects.get_or_create(
                farm=farm,
                test_date=date.today() - timedelta(days=random.randint(30, 180)),
                defaults={
                    'ph_level': round(random.uniform(*ph_range), 1),
                    'nitrogen_content': round(random.uniform(200, 350) * npk_multiplier, 2),
                    'phosphorus_content': round(random.uniform(15, 45) * npk_multiplier, 2),
                    'potassium_content': round(random.uniform(120, 250) * npk_multiplier, 2),
                    'organic_matter_percent': round(random.uniform(1.5, 4.5), 2),
                    'notes': 'Regular soil test for nutrient assessment'
                }
            )
            soil_records_created += 1
        
        self.stdout.write(f'  ✓ Created {soil_records_created} soil test records')
        
        self.stdout.write(self.style.SUCCESS('\n✅ Sample data populated successfully!'))
        self.stdout.write(f'\nSummary:')
        self.stdout.write(f'  - Farms: {len(farms)}')
        self.stdout.write(f'  - Crops: {len(crops)}')
        self.stdout.write(f'  - Yield Records: {yield_records_created}')
        self.stdout.write(f'  - Weather Records: {weather_records_created}')
        self.stdout.write(f'  - Soil Records: {soil_records_created}')
