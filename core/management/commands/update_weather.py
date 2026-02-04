"""
Management command to update weather data from OpenWeatherMap API
Usage: python manage.py update_weather [--farm_id ID]
"""
from django.core.management.base import BaseCommand
from core.models import Farm
from core.services.weather_api import get_weather_service


class Command(BaseCommand):
    help = 'Update weather data from OpenWeatherMap API for all farms with coordinates'

    def add_arguments(self, parser):
        parser.add_argument(
            '--farm_id',
            type=int,
            help='Update weather for a specific farm (optional)',
        )
        parser.add_argument(
            '--api_key',
            type=str,
            help='OpenWeatherMap API key (optional, uses settings by default)',
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('\n🌤️ Updating Weather Data...\n'))
        
        farm_id = options.get('farm_id')
        api_key = options.get('api_key')
        
        weather_service = get_weather_service(api_key=api_key)
        
        if farm_id:
            # Update specific farm
            try:
                farm = Farm.objects.get(pk=farm_id)
                if not farm.latitude or not farm.longitude:
                    self.stdout.write(self.style.WARNING(
                        f'Farm "{farm.name}" does not have coordinates set.'
                    ))
                    return
                
                result = weather_service.update_farm_weather(farm)
                if result:
                    self.stdout.write(self.style.SUCCESS(
                        f'✅ Updated weather for: {farm.name}'
                    ))
                else:
                    self.stdout.write(self.style.ERROR(
                        f'❌ Failed to update weather for: {farm.name}'
                    ))
            except Farm.DoesNotExist:
                self.stdout.write(self.style.ERROR(f'Farm with ID {farm_id} not found.'))
        else:
            # Update all farms
            updated_count = weather_service.update_all_farms_weather()
            
            if updated_count > 0:
                self.stdout.write(self.style.SUCCESS(
                    f'\n✅ Successfully updated weather for {updated_count} farm(s)\n'
                ))
            else:
                self.stdout.write(self.style.WARNING(
                    '\n⚠️ No farms updated. Make sure farms have coordinates (latitude/longitude) set.\n'
                ))
