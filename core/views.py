from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Count, Avg, Sum
from .models import Farm, Crop, YieldRecord, WeatherData, SoilData
from .forms import FarmForm, CropForm, YieldRecordForm, WeatherDataForm, SoilDataForm


# ==================== Dashboard ====================
def dashboard(request):
    """Enhanced main dashboard with comprehensive statistics and insights"""
    from datetime import datetime, timedelta
    from django.db.models import Max, Min, Q
    
    # Basic counts
    total_farms = Farm.objects.count()
    total_crops = Crop.objects.count()
    total_yield_records = YieldRecord.objects.count()
    
    # Weather and soil data counts
    total_weather_records = WeatherData.objects.count()
    total_soil_tests = SoilData.objects.count()
    
    # Yield statistics
    yield_stats = YieldRecord.objects.aggregate(
        avg_yield=Avg('yield_per_hectare'),
        max_yield=Max('yield_per_hectare'),
        min_yield=Min('yield_per_hectare'),
        total_production=Sum('actual_yield'),
        total_area=Sum('area_planted')
    )
    
    avg_yield = round(yield_stats['avg_yield'], 2) if yield_stats['avg_yield'] else 0
    max_yield = round(yield_stats['max_yield'], 2) if yield_stats['max_yield'] else 0
    total_production = round(yield_stats['total_production'], 2) if yield_stats['total_production'] else 0
    total_area = round(yield_stats['total_area'], 2) if yield_stats['total_area'] else 0
    
    # Productivity (production per hectare)
    productivity = round(total_production / total_area, 2) if total_area > 0 else 0
    
    # Recent activity (last 7 days)
    seven_days_ago = datetime.now() - timedelta(days=7)
    recent_yields_count = YieldRecord.objects.filter(created_at__gte=seven_days_ago).count()
    recent_weather_count = WeatherData.objects.filter(created_at__gte=seven_days_ago).count()
    recent_soil_count = SoilData.objects.filter(created_at__gte=seven_days_ago).count()
    
    # Recent yield records (last 10)
    recent_yields = YieldRecord.objects.select_related('farm', 'crop').order_by('-created_at')[:10]
    
    # Top performing crops
    top_crops = Crop.objects.annotate(
        avg_yield=Avg('yield_records__yield_per_hectare'),
        record_count=Count('yield_records')
    ).filter(record_count__gt=0).order_by('-avg_yield')[:5]
    
    # Top performing farms
    top_farms = Farm.objects.annotate(
        avg_yield=Avg('yield_records__yield_per_hectare'),
        record_count=Count('yield_records')
    ).filter(record_count__gt=0).order_by('-avg_yield')[:5]
    
    # Seasonal distribution
    season_distribution = YieldRecord.objects.values('season').annotate(
        count=Count('id'),
        avg_yield=Avg('yield_per_hectare')
    ).order_by('-count')[:4]
    
    # Farms needing attention (no recent data)
    thirty_days_ago = datetime.now() - timedelta(days=30)
    farms_needing_attention = Farm.objects.filter(
        Q(yield_records__created_at__lt=thirty_days_ago) | Q(yield_records__isnull=True)
    ).distinct()[:5]
    
    # Performance alerts
    alerts = []
    
    # Check for low-performing crops (below 80% of typical yield)
    for crop in Crop.objects.all():
        crop_yields = YieldRecord.objects.filter(crop=crop)
        if crop_yields.exists():
            crop_avg = crop_yields.aggregate(avg=Avg('yield_per_hectare'))['avg']
            typical = float(crop.typical_yield_per_hectare)
            if crop_avg < (typical * 0.8):
                alerts.append({
                    'type': 'warning',
                    'icon': '⚠️',
                    'message': f'{crop.name} is performing below expectations ({crop_avg:.0f} vs {typical:.0f} kg/ha)',
                    'link': f'/crops/{crop.pk}/'
                })
    
    # Check for farms without recent data
    if farms_needing_attention.count() > 0:
        alerts.append({
            'type': 'info',
            'icon': 'ℹ️',
            'message': f'{farms_needing_attention.count()} farms have no data in the last 30 days',
            'link': '/farms/'
        })
    
    # Check for excellent performers
    excellent_crops = Crop.objects.annotate(
        avg_yield=Avg('yield_records__yield_per_hectare')
    ).filter(yield_records__isnull=False)
    
    for crop in excellent_crops:
        typical = float(crop.typical_yield_per_hectare)
        if crop.avg_yield and crop.avg_yield > (typical * 1.2):
            alerts.append({
                'type': 'success',
                'icon': '🌟',
                'message': f'{crop.name} is exceeding expectations by {((crop.avg_yield/typical - 1) * 100):.0f}%',
                'link': f'/crops/{crop.pk}/'
            })
    
    # Recent weather updates
    recent_weather = WeatherData.objects.select_related('farm').order_by('-date')[:5]
    
    # Recent soil tests
    recent_soil = SoilData.objects.select_related('farm').order_by('-test_date')[:5]
    
    # Quick stats for charts
    monthly_yields_qs = YieldRecord.objects.filter(
        created_at__gte=datetime.now() - timedelta(days=180)
    ).values('year', 'season').annotate(
        avg_yield=Avg('yield_per_hectare'),
        count=Count('id')
    ).order_by('-year', '-season')[:6]
    
    # Convert to JSON-serializable format
    import json
    monthly_yields = json.dumps([
        {
            'year': item['year'],
            'season': item['season'],
            'avg_yield': float(item['avg_yield']) if item['avg_yield'] else 0,
            'count': item['count']
        }
        for item in monthly_yields_qs
    ])
    
    context = {
        # Basic counts
        'total_farms': total_farms,
        'total_crops': total_crops,
        'total_yield_records': total_yield_records,
        'total_weather_records': total_weather_records,
        'total_soil_tests': total_soil_tests,
        
        # Yield statistics
        'avg_yield': avg_yield,
        'max_yield': max_yield,
        'total_production': total_production,
        'total_area': total_area,
        'productivity': productivity,
        
        # Recent activity
        'recent_yields_count': recent_yields_count,
        'recent_weather_count': recent_weather_count,
        'recent_soil_count': recent_soil_count,
        'recent_yields': recent_yields,
        'recent_weather': recent_weather,
        'recent_soil': recent_soil,
        
        # Performance data
        'top_crops': top_crops,
        'top_farms': top_farms,
        'season_distribution': season_distribution,
        'monthly_yields': monthly_yields,
        
        # Alerts and notifications
        'alerts': alerts[:5],  # Limit to 5 alerts
        'farms_needing_attention': farms_needing_attention,
    }
    
    return render(request, 'dashboard/dashboard.html', context)


# ==================== Farm CRUD ====================
def farm_list(request):
    """List all farms"""
    farms = Farm.objects.all().order_by('-created_at')
    return render(request, 'farms/farm_list.html', {'farms': farms})


def farm_create(request):
    """Create a new farm"""
    if request.method == 'POST':
        form = FarmForm(request.POST)
        if form.is_valid():
            farm = form.save()
            messages.success(request, f'Farm "{farm.name}" created successfully!')
            return redirect('farm_list')
    else:
        form = FarmForm()
    
    return render(request, 'farms/farm_form.html', {'form': form, 'action': 'Create'})


def farm_update(request, pk):
    """Update an existing farm"""
    farm = get_object_or_404(Farm, pk=pk)
    
    if request.method == 'POST':
        form = FarmForm(request.POST, instance=farm)
        if form.is_valid():
            form.save()
            messages.success(request, f'Farm "{farm.name}" updated successfully!')
            return redirect('farm_list')
    else:
        form = FarmForm(instance=farm)
    
    return render(request, 'farms/farm_form.html', {'form': form, 'action': 'Update', 'farm': farm})


def farm_delete(request, pk):
    """Delete a farm"""
    farm = get_object_or_404(Farm, pk=pk)
    
    if request.method == 'POST':
        farm_name = farm.name
        farm.delete()
        messages.success(request, f'Farm "{farm_name}" deleted successfully!')
        return redirect('farm_list')
    
    return render(request, 'farms/farm_confirm_delete.html', {'farm': farm})


def farm_detail(request, pk):
    """View farm details"""
    farm = get_object_or_404(Farm, pk=pk)
    yield_records = farm.yield_records.select_related('crop').order_by('-harvest_date')[:10]
    weather_data = farm.weather_data.order_by('-date')[:10]
    soil_data = farm.soil_data.order_by('-test_date')[:5]
    
    context = {
        'farm': farm,
        'yield_records': yield_records,
        'weather_data': weather_data,
        'soil_data': soil_data,
    }
    
    return render(request, 'farms/farm_detail.html', context)


# ==================== Crop CRUD ====================
def crop_list(request):
    """List all crops"""
    crops = Crop.objects.all().order_by('name')
    return render(request, 'crops/crop_list.html', {'crops': crops})


def crop_create(request):
    """Create a new crop"""
    if request.method == 'POST':
        form = CropForm(request.POST)
        if form.is_valid():
            crop = form.save()
            messages.success(request, f'Crop "{crop.name}" created successfully!')
            return redirect('crop_list')
    else:
        form = CropForm()
    
    return render(request, 'crops/crop_form.html', {'form': form, 'action': 'Create'})


def crop_update(request, pk):
    """Update an existing crop"""
    crop = get_object_or_404(Crop, pk=pk)
    
    if request.method == 'POST':
        form = CropForm(request.POST, instance=crop)
        if form.is_valid():
            form.save()
            messages.success(request, f'Crop "{crop.name}" updated successfully!')
            return redirect('crop_list')
    else:
        form = CropForm(instance=crop)
    
    return render(request, 'crops/crop_form.html', {'form': form, 'action': 'Update', 'crop': crop})


def crop_delete(request, pk):
    """Delete a crop"""
    crop = get_object_or_404(Crop, pk=pk)
    
    if request.method == 'POST':
        crop_name = crop.name
        crop.delete()
        messages.success(request, f'Crop "{crop_name}" deleted successfully!')
        return redirect('crop_list')
    
    return render(request, 'crops/crop_confirm_delete.html', {'crop': crop})


def crop_detail(request, pk):
    """View crop details"""
    crop = get_object_or_404(Crop, pk=pk)
    yield_records = crop.yield_records.select_related('farm').order_by('-harvest_date')[:10]
    
    # Calculate statistics
    total_records = yield_records.count()
    if total_records > 0:
        avg_yield = crop.yield_records.aggregate(Avg('yield_per_hectare'))['yield_per_hectare__avg']
    else:
        avg_yield = None
    
    context = {
        'crop': crop,
        'yield_records': yield_records,
        'total_records': total_records,
        'avg_yield': round(avg_yield, 2) if avg_yield else None,
    }
    
    return render(request, 'crops/crop_detail.html', context)


# ==================== Yield Record CRUD ====================
def yield_list(request):
    """List all yield records"""
    yields = YieldRecord.objects.select_related('farm', 'crop').order_by('-harvest_date')
    return render(request, 'yields/yield_list.html', {'yields': yields})


def yield_create(request):
    """Create a new yield record"""
    if request.method == 'POST':
        form = YieldRecordForm(request.POST)
        if form.is_valid():
            yield_record = form.save()
            messages.success(request, 'Yield record created successfully!')
            return redirect('yield_list')
    else:
        form = YieldRecordForm()
    
    return render(request, 'yields/yield_form.html', {'form': form, 'action': 'Create'})


def yield_update(request, pk):
    """Update an existing yield record"""
    yield_record = get_object_or_404(YieldRecord, pk=pk)
    
    if request.method == 'POST':
        form = YieldRecordForm(request.POST, instance=yield_record)
        if form.is_valid():
            form.save()
            messages.success(request, 'Yield record updated successfully!')
            return redirect('yield_list')
    else:
        form = YieldRecordForm(instance=yield_record)
    
    return render(request, 'yields/yield_form.html', {'form': form, 'action': 'Update', 'yield_record': yield_record})


def yield_delete(request, pk):
    """Delete a yield record"""
    yield_record = get_object_or_404(YieldRecord, pk=pk)
    
    if request.method == 'POST':
        yield_record.delete()
        messages.success(request, 'Yield record deleted successfully!')
        return redirect('yield_list')
    
    return render(request, 'yields/yield_confirm_delete.html', {'yield_record': yield_record})


# ==================== AI Prediction Views ====================
def predict_yield(request):
    """AI-based yield prediction using Random Forest"""
    from .forms import PredictionForm
    from .ml.predictor import get_predictor
    from .ml.recommender import get_recommendation_engine
    
    prediction_result = None
    recommendations = None
    
    if request.method == 'POST':
        form = PredictionForm(request.POST)
        if form.is_valid():
            try:
                # Get form data
                farm = form.cleaned_data['farm']
                crop = form.cleaned_data['crop']
                season = form.cleaned_data['season']
                area_planted = form.cleaned_data['area_planted']
                
                # Prepare soil data
                soil_data = {
                    'ph_level': float(form.cleaned_data['ph_level']),
                    'nitrogen': float(form.cleaned_data['nitrogen_content']),
                    'phosphorus': float(form.cleaned_data['phosphorus_content']),
                    'potassium': float(form.cleaned_data['potassium_content']),
                    'organic_matter': float(form.cleaned_data['organic_matter_percent']),
                }
                
                # Prepare weather data
                weather_data = {
                    'avg_temp': float(form.cleaned_data['avg_temperature']),
                    'rainfall': float(form.cleaned_data['rainfall']),
                    'humidity': float(form.cleaned_data['humidity']),
                }
                
                # Get predictor and make prediction
                predictor = get_predictor()
                
                prediction_result = predictor.predict(
                    crop_id=crop.pk,
                    farm_id=farm.pk,
                    season=season,
                    area_planted=float(area_planted),
                    soil_data_dict=soil_data,
                    weather_data_dict=weather_data
                )
                
                # Get recommendations
                recommender = get_recommendation_engine()
                recommendations = recommender.get_yield_improvement_recommendations(
                    farm=farm,
                    crop=crop,
                    predicted_yield=prediction_result['predicted_yield_per_hectare'],
                    typical_yield=float(crop.typical_yield_per_hectare)
                )
                
                messages.success(request, '🤖 AI Prediction generated successfully!')
                
            except Exception as e:
                messages.error(request, f'Error generating prediction: {str(e)}')
    else:
        form = PredictionForm()
    
    context = {
        'form': form,
        'prediction': prediction_result,
        'recommendations': recommendations,
    }
    
    return render(request, 'predictions/predict.html', context)

