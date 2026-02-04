from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class Farm(models.Model):
    """Model representing a farm/agricultural land"""
    
    SOIL_TYPE_CHOICES = [
        ('ALLUVIAL', 'Alluvial Soil'),
        ('BLACK', 'Black Soil'),
        ('RED', 'Red Soil'),
        ('LATERITE', 'Laterite Soil'),
        ('SANDY', 'Sandy Soil'),
        ('CLAYEY', 'Clayey Soil'),
        ('LOAMY', 'Loamy Soil'),
    ]
    
    name = models.CharField(max_length=200)
    location = models.CharField(max_length=300, help_text="City, State")
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    area_hectares = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0.01)])
    soil_type = models.CharField(max_length=20, choices=SOIL_TYPE_CHOICES)
    owner_name = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} - {self.location}"


class Crop(models.Model):
    """Model representing a crop type"""
    
    SEASON_CHOICES = [
        ('KHARIF', 'Kharif (Monsoon)'),
        ('RABI', 'Rabi (Winter)'),
        ('ZAID', 'Zaid (Summer)'),
        ('PERENNIAL', 'Perennial'),
    ]
    
    WATER_REQUIREMENT_CHOICES = [
        ('LOW', 'Low (< 400mm)'),
        ('MEDIUM', 'Medium (400-800mm)'),
        ('HIGH', 'High (> 800mm)'),
    ]
    
    name = models.CharField(max_length=100, unique=True)
    variety = models.CharField(max_length=100, blank=True)
    growing_season = models.CharField(max_length=20, choices=SEASON_CHOICES)
    typical_yield_per_hectare = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        help_text="Average yield in kg per hectare"
    )
    water_requirement = models.CharField(max_length=10, choices=WATER_REQUIREMENT_CHOICES)
    optimal_temperature_min = models.DecimalField(max_digits=4, decimal_places=1, help_text="°C")
    optimal_temperature_max = models.DecimalField(max_digits=4, decimal_places=1, help_text="°C")
    growth_duration_days = models.IntegerField(help_text="Days from sowing to harvest")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.get_growing_season_display()})"


class YieldRecord(models.Model):
    """Model for historical yield data"""
    
    SEASON_CHOICES = [
        ('KHARIF_2021', 'Kharif 2021'),
        ('RABI_2021', 'Rabi 2021-22'),
        ('ZAID_2022', 'Zaid 2022'),
        ('KHARIF_2022', 'Kharif 2022'),
        ('RABI_2022', 'Rabi 2022-23'),
        ('ZAID_2023', 'Zaid 2023'),
        ('KHARIF_2023', 'Kharif 2023'),
        ('RABI_2023', 'Rabi 2023-24'),
        ('ZAID_2024', 'Zaid 2024'),
        ('KHARIF_2024', 'Kharif 2024'),
        ('RABI_2024', 'Rabi 2024-25'),
        ('ZAID_2025', 'Zaid 2025'),
        ('KHARIF_2025', 'Kharif 2025'),
        ('RABI_2025', 'Rabi 2025-26'),
    ]
    
    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name='yield_records')
    crop = models.ForeignKey(Crop, on_delete=models.CASCADE, related_name='yield_records')
    season = models.CharField(max_length=20, choices=SEASON_CHOICES)
    year = models.IntegerField(validators=[MinValueValidator(2020), MaxValueValidator(2030)])
    area_planted = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        help_text="Hectares planted"
    )
    actual_yield = models.DecimalField(
        max_digits=12, 
        decimal_places=2,
        help_text="Total yield in kg"
    )
    yield_per_hectare = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        help_text="Auto-calculated: yield/area",
        blank=True,
        null=True
    )
    harvest_date = models.DateField()
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-year', '-harvest_date']
        unique_together = ['farm', 'crop', 'season', 'year']
    
    def save(self, *args, **kwargs):
        # Auto-calculate yield per hectare
        if self.area_planted and self.actual_yield:
            self.yield_per_hectare = self.actual_yield / self.area_planted
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.farm.name} - {self.crop.name} ({self.season})"


class WeatherData(models.Model):
    """Model for weather data collected for farms"""
    
    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name='weather_data')
    date = models.DateField()
    temperature_avg = models.DecimalField(max_digits=4, decimal_places=1, help_text="°C")
    temperature_min = models.DecimalField(max_digits=4, decimal_places=1, help_text="°C")
    temperature_max = models.DecimalField(max_digits=4, decimal_places=1, help_text="°C")
    rainfall_mm = models.DecimalField(max_digits=6, decimal_places=2, help_text="Rainfall in mm")
    humidity_percent = models.DecimalField(
        max_digits=5, 
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    wind_speed = models.DecimalField(max_digits=5, decimal_places=2, help_text="km/h", default=0)
    weather_description = models.CharField(max_length=100, blank=True)
    fetched_from_api = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-date']
        unique_together = ['farm', 'date']
        verbose_name_plural = "Weather data"
    
    def __str__(self):
        return f"{self.farm.name} - {self.date}"


class SoilData(models.Model):
    """Model for soil test data"""
    
    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name='soil_data')
    test_date = models.DateField()
    ph_level = models.DecimalField(
        max_digits=3, 
        decimal_places=1,
        validators=[MinValueValidator(0), MaxValueValidator(14)],
        help_text="Soil pH (0-14)"
    )
    nitrogen_content = models.DecimalField(
        max_digits=8, 
        decimal_places=2,
        help_text="Nitrogen in kg/ha"
    )
    phosphorus_content = models.DecimalField(
        max_digits=8, 
        decimal_places=2,
        help_text="Phosphorus in kg/ha"
    )
    potassium_content = models.DecimalField(
        max_digits=8, 
        decimal_places=2,
        help_text="Potassium in kg/ha"
    )
    organic_matter_percent = models.DecimalField(
        max_digits=5, 
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Organic matter %"
    )
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-test_date']
        verbose_name_plural = "Soil data"
    
    def __str__(self):
        return f"{self.farm.name} - Soil Test {self.test_date}"
