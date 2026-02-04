from django import forms
from .models import Farm, Crop, YieldRecord, WeatherData, SoilData


class PredictionForm(forms.Form):
    """Form for AI yield prediction"""
    
    farm = forms.ModelChoiceField(
        queryset=Farm.objects.all(),
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="Select Farm"
    )
    
    crop = forms.ModelChoiceField(
        queryset=Crop.objects.all(),
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="Select Crop"
    )
    
    season = forms.ChoiceField(
        choices=YieldRecord.SEASON_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="Growing Season"
    )
    
    area_planted = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Hectares to plant',
            'step': '0.01'
        }),
        label="Area to Plant (hectares)"
    )
    
    # Soil parameters
    ph_level = forms.DecimalField(
        max_digits=3,
        decimal_places=1,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '6.0 - 7.5',
            'step': '0.1'
        }),
        label="Soil pH Level",
        initial=6.5
    )
    
    nitrogen_content = forms.DecimalField(
        max_digits=8,
        decimal_places=2,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'kg/ha',
            'step': '0.01'
        }),
        label="Nitrogen (N) kg/ha",
        initial=250
    )
    
    phosphorus_content = forms.DecimalField(
        max_digits=8,
        decimal_places=2,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'kg/ha',
            'step': '0.01'
        }),
        label="Phosphorus (P) kg/ha",
        initial=30
    )
    
    potassium_content = forms.DecimalField(
        max_digits=8,
        decimal_places=2,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'kg/ha',
            'step': '0.01'
        }),
        label="Potassium (K) kg/ha",
        initial=200
    )
    
    organic_matter_percent = forms.DecimalField(
        max_digits=5,
        decimal_places=2,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '1.0 - 5.0',
            'step': '0.01'
        }),
        label="Organic Matter %",
        initial=2.5
    )
    
    # Weather parameters
    avg_temperature = forms.DecimalField(
        max_digits=4,
        decimal_places=1,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '°C',
            'step': '0.1'
        }),
        label="Average Temperature (°C)",
        initial=25.0
    )
    
    rainfall = forms.DecimalField(
        max_digits=6,
        decimal_places=2,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'mm',
            'step': '0.01'
        }),
        label="Expected Rainfall (mm)",
        initial=50.0
    )
    
    humidity = forms.DecimalField(
        max_digits=5,
        decimal_places=2,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '%',
            'step': '0.01'
        }),
        label="Average Humidity (%)",
        initial=65.0
    )
    
    def clean(self):
        cleaned_data = super().clean()
        
        # Get latest soil data for the selected farm if available
        farm = cleaned_data.get('farm')
        if farm:
            latest_soil = SoilData.objects.filter(farm=farm).order_by('-test_date').first()
            if latest_soil and not any(self.errors):
                # Auto-fill soil data if not manually changed
                if 'ph_level' not in self.changed_data:
                    cleaned_data['ph_level'] = latest_soil.ph_level
                if 'nitrogen_content' not in self.changed_data:
                    cleaned_data['nitrogen_content'] = latest_soil.nitrogen_content
                if 'phosphorus_content' not in self.changed_data:
                    cleaned_data['phosphorus_content'] = latest_soil.phosphorus_content
                if 'potassium_content' not in self.changed_data:
                    cleaned_data['potassium_content'] = latest_soil.potassium_content
                if 'organic_matter_percent' not in self.changed_data:
                    cleaned_data['organic_matter_percent'] = latest_soil.organic_matter_percent
        
        return cleaned_data


class FarmForm(forms.ModelForm):
    """Form for creating and editing farms"""
    
    class Meta:
        model = Farm
        fields = ['name', 'location', 'latitude', 'longitude', 'area_hectares', 'soil_type', 'owner_name']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter farm name'
            }),
            'location': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'City, State'
            }),
            'latitude': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., 28.6139',
                'step': '0.000001'
            }),
            'longitude': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., 77.2090',
                'step': '0.000001'
            }),
            'area_hectares': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Area in hectares',
                'step': '0.01'
            }),
            'soil_type': forms.Select(attrs={
                'class': 'form-control'
            }),
            'owner_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Owner/Farmer name'
            }),
        }


class CropForm(forms.ModelForm):
    """Form for creating and editing crops"""
    
    class Meta:
        model = Crop
        fields = [
            'name', 'variety', 'growing_season', 'typical_yield_per_hectare',
            'water_requirement', 'optimal_temperature_min', 'optimal_temperature_max',
            'growth_duration_days'
        ]
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Crop name'
            }),
            'variety': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Basmati, Bt Cotton'
            }),
            'growing_season': forms.Select(attrs={
                'class': 'form-control'
            }),
            'typical_yield_per_hectare': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'kg per hectare',
                'step': '0.01'
            }),
            'water_requirement': forms.Select(attrs={
                'class': 'form-control'
            }),
            'optimal_temperature_min': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '°C',
                'step': '0.1'
            }),
            'optimal_temperature_max': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '°C',
                'step': '0.1'
            }),
            'growth_duration_days': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Days from sowing to harvest'
            }),
        }


class YieldRecordForm(forms.ModelForm):
    """Form for creating and editing yield records"""
    
    class Meta:
        model = YieldRecord
        fields = ['farm', 'crop', 'season', 'year', 'area_planted', 'actual_yield', 'harvest_date', 'notes']
        widgets = {
            'farm': forms.Select(attrs={'class': 'form-control'}),
            'crop': forms.Select(attrs={'class': 'form-control'}),
            'season': forms.Select(attrs={'class': 'form-control'}),
            'year': forms.NumberInput(attrs={'class': 'form-control'}),
            'area_planted': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Hectares',
                'step': '0.01'
            }),
            'actual_yield': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Total yield in kg',
                'step': '0.01'
            }),
            'harvest_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Additional notes (optional)'
            }),
        }


class WeatherDataForm(forms.ModelForm):
    """Form for weather data entry"""
    
    class Meta:
        model = WeatherData
        fields = [
            'farm', 'date', 'temperature_avg', 'temperature_min', 'temperature_max',
            'rainfall_mm', 'humidity_percent', 'wind_speed', 'weather_description'
        ]
        widgets = {
            'farm': forms.Select(attrs={'class': 'form-control'}),
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'temperature_avg': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
            'temperature_min': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
            'temperature_max': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
            'rainfall_mm': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'humidity_percent': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'wind_speed': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'weather_description': forms.TextInput(attrs={'class': 'form-control'}),
        }


class SoilDataForm(forms.ModelForm):
    """Form for soil test data entry"""
    
    class Meta:
        model = SoilData
        fields = [
            'farm', 'test_date', 'ph_level', 'nitrogen_content',
            'phosphorus_content', 'potassium_content', 'organic_matter_percent', 'notes'
        ]
        widgets = {
            'farm': forms.Select(attrs={'class': 'form-control'}),
            'test_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'ph_level': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
            'nitrogen_content': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'phosphorus_content': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'potassium_content': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'organic_matter_percent': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
