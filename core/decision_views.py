"""
Decision Support System Views
Provides intelligent recommendations and decision-making tools
"""
from django.shortcuts import render, get_object_or_404
from django.db.models import Avg, Max, Min, Count, Q
from .models import Farm, Crop, YieldRecord, SoilData, WeatherData
from datetime import datetime, timedelta


def decision_support(request):
    """
    Main decision support system page
    """
    # Get all farms and crops for filtering
    farms = Farm.objects.all().order_by('name')
    crops = Crop.objects.all().order_by('name')
    
    context = {
        'farms': farms,
        'crops': crops,
    }
    
    return render(request, 'decision/decision_support.html', context)


def crop_recommendation(request):
    """
    Recommend best crops for a farm based on soil, weather, and historical data
    """
    farm_id = request.GET.get('farm')
    
    recommendations = []
    farm = None
    
    if farm_id:
        farm = get_object_or_404(Farm, pk=farm_id)
        
        # Get latest soil data for the farm
        latest_soil = SoilData.objects.filter(farm=farm).order_by('-test_date').first()
        
        # Get all crops and analyze suitability
        for crop in Crop.objects.all():
            score = 0
            reasons = []
            warnings = []
            
            # Check historical performance
            historical_yields = YieldRecord.objects.filter(farm=farm, crop=crop)
            if historical_yields.exists():
                avg_yield = historical_yields.aggregate(Avg('yield_per_hectare'))['yield_per_hectare__avg']
                typical_yield = float(crop.typical_yield_per_hectare)
                
                performance = (avg_yield / typical_yield) * 100 if typical_yield > 0 else 0
                
                if performance > 100:
                    score += 40
                    reasons.append(f"Historically performs {performance:.0f}% of typical yield on this farm")
                elif performance > 80:
                    score += 25
                    reasons.append(f"Good historical performance ({performance:.0f}% of typical)")
                else:
                    score += 10
                    warnings.append(f"Below-average past performance ({performance:.0f}% of typical)")
            else:
                score += 15
                reasons.append("No historical data - fresh opportunity")
            
            # Check soil compatibility
            if latest_soil:
                ph = float(latest_soil.ph_level)
                nitrogen = float(latest_soil.nitrogen_content)  # kg/ha
                
                # pH suitability (most crops prefer 6.0-7.5)
                if 6.0 <= ph <= 7.5:
                    score += 20
                    reasons.append(f"Good soil pH ({ph:.1f})")
                elif 5.5 <= ph <= 8.0:
                    score += 10
                    reasons.append(f"Acceptable soil pH ({ph:.1f})")
                else:
                    warnings.append(f"Soil pH ({ph:.1f}) may need adjustment")
                
                # Nitrogen levels (in kg/ha)
                if nitrogen > 100:
                    score += 15
                    reasons.append(f"Good nitrogen levels ({nitrogen:.0f} kg/ha)")
                elif nitrogen > 50:
                    score += 5
                    reasons.append(f"Moderate nitrogen ({nitrogen:.0f} kg/ha)")
                else:
                    warnings.append(f"Low nitrogen ({nitrogen:.0f} kg/ha) - fertilization needed")
            
            # Market potential (based on typical yield)
            typical_yield = float(crop.typical_yield_per_hectare)
            if typical_yield > 4000:
                score += 15
                reasons.append("High yield potential crop")
            elif typical_yield > 2000:
                score += 10
                reasons.append("Moderate yield potential")
            
            # Overall recommendation
            if score >= 70:
                recommendation = "Highly Recommended"
                badge = "success"
            elif score >= 50:
                recommendation = "Recommended"
                badge = "info"
            elif score >= 30:
                recommendation = "Consider with Caution"
                badge = "warning"
            else:
                recommendation = "Not Recommended"
                badge = "danger"
            
            recommendations.append({
                'crop': crop,
                'score': score,
                'recommendation': recommendation,
                'badge': badge,
                'reasons': reasons,
                'warnings': warnings,
            })
        
        # Sort by score
        recommendations.sort(key=lambda x: x['score'], reverse=True)
    
    # Get all farms for dropdown
    farms = Farm.objects.all().order_by('name')
    
    context = {
        'farms': farms,
        'selected_farm': farm,
        'recommendations': recommendations,
    }
    
    return render(request, 'decision/crop_recommendation.html', context)


def planting_advisor(request):
    """
    Advise on optimal planting schedules and seasons
    """
    crop_id = request.GET.get('crop')
    farm_id = request.GET.get('farm')
    
    advice = None
    crop = None
    farm = None
    seasonal_data = []
    
    if crop_id:
        crop = get_object_or_404(Crop, pk=crop_id)
        
        # Analyze seasonal performance
        season_performance = YieldRecord.objects.filter(crop=crop).values('season').annotate(
            avg_yield=Avg('yield_per_hectare'),
            max_yield=Max('yield_per_hectare'),
            count=Count('id')
        ).order_by('-avg_yield')
        
        typical_yield = float(crop.typical_yield_per_hectare)
        
        for season_data in season_performance:
            season_code = season_data['season']
            season_name = dict(YieldRecord.SEASON_CHOICES).get(season_code, season_code)
            avg = float(season_data['avg_yield'])  # Convert Decimal to float
            performance = (avg / typical_yield * 100) if typical_yield > 0 else 0
            
            if performance > 100:
                recommendation = "Excellent Season"
                badge = "success"
            elif performance > 80:
                recommendation = "Good Season"
                badge = "info"
            else:
                recommendation = "Below Average"
                badge = "warning"
            
            seasonal_data.append({
                'season': season_name,
                'avg_yield': avg,
                'max_yield': season_data['max_yield'],
                'record_count': season_data['count'],
                'performance': performance,
                'recommendation': recommendation,
                'badge': badge,
            })
        
        # General advice
        if farm_id:
            farm = get_object_or_404(Farm, pk=farm_id)
            
            # Get farm-specific data
            farm_yields = YieldRecord.objects.filter(farm=farm, crop=crop)
            if farm_yields.exists():
                farm_avg = float(farm_yields.aggregate(Avg('yield_per_hectare'))['yield_per_hectare__avg'])  # Convert Decimal to float
                farm_performance = (farm_avg / typical_yield * 100) if typical_yield > 0 else 0
                
                advice = {
                    'farm_performance': farm_performance,
                    'farm_avg_yield': farm_avg,
                }
    
    # Get all crops and farms for dropdowns
    crops = Crop.objects.all().order_by('name')
    farms = Farm.objects.all().order_by('name')
    
    context = {
        'crops': crops,
        'farms': farms,
        'selected_crop': crop,
        'selected_farm': farm,
        'seasonal_data': seasonal_data,
        'advice': advice,
    }
    
    return render(request, 'decision/planting_advisor.html', context)


def resource_optimizer(request):
    """
    Optimize resource allocation (land, water, fertilizer)
    """
    farm_id = request.GET.get('farm')
    
    optimization = None
    farm = None
    
    if farm_id:
        farm = get_object_or_404(Farm, pk=farm_id)
        
        # Get latest soil data
        latest_soil = SoilData.objects.filter(farm=farm).order_by('-test_date').first()
        
        # Analyze current resource status
        soil_health = "Unknown"
        fertilizer_needs = []
        water_management = []
        
        if latest_soil:
            ph = float(latest_soil.ph_level)
            nitrogen = float(latest_soil.nitrogen_content)  # kg/ha
            phosphorus = float(latest_soil.phosphorus_content)  # kg/ha
            potassium = float(latest_soil.potassium_content)  # kg/ha
            organic_matter = float(latest_soil.organic_matter_percent)
            
            # Soil health assessment
            health_score = 0
            
            if 6.0 <= ph <= 7.5:
                health_score += 20
            if nitrogen > 100:  # kg/ha
                health_score += 20
            if phosphorus > 50:  # kg/ha
                health_score += 20
            if potassium > 100:  # kg/ha
                health_score += 20
            if organic_matter > 2.5:
                health_score += 20
            
            if health_score >= 80:
                soil_health = "Excellent"
            elif health_score >= 60:
                soil_health = "Good"
            elif health_score >= 40:
                soil_health = "Fair"
            else:
                soil_health = "Poor"
            
            # Fertilizer recommendations (values in kg/ha)
            if nitrogen < 75:
                fertilizer_needs.append("Nitrogen (N): Add urea or ammonium nitrate - Low nitrogen detected")
            elif nitrogen < 125:
                fertilizer_needs.append("Nitrogen (N): Moderate application recommended")
            
            if phosphorus < 25:
                fertilizer_needs.append("Phosphorus (P): Add superphosphate - Low levels")
            elif phosphorus < 75:
                fertilizer_needs.append("Phosphorus (P): Maintenance application")
            
            if potassium < 50:
                fertilizer_needs.append("Potassium (K): Add potash - Low levels")
            elif potassium < 150:
                fertilizer_needs.append("Potassium (K): Moderate application")
            
            if organic_matter < 2.0:
                fertilizer_needs.append("Organic Matter: Add compost or manure - Critical")
            
            # Water management advice
            if ph < 6.0:
                water_management.append("Acidic soil: Consider liming to raise pH")
            elif ph > 7.5:
                water_management.append("Alkaline soil: Add sulfur to lower pH")
            
            water_management.append("Monitor soil moisture regularly")
            water_management.append("Implement drip irrigation for water efficiency")
            
            optimization = {
                'soil_health': soil_health,
                'health_score': health_score,
                'fertilizer_needs': fertilizer_needs if fertilizer_needs else ["No immediate fertilizer needs - maintain current levels"],
                'water_management': water_management,
                'ph': ph,
                'nitrogen': nitrogen,
                'phosphorus': phosphorus,
                'potassium': potassium,
                'organic_matter': organic_matter,
            }
    
    # Get all farms for dropdown
    farms = Farm.objects.all().order_by('name')
    
    context = {
        'farms': farms,
        'selected_farm': farm,
        'optimization': optimization,
    }
    
    return render(request, 'decision/resource_optimizer.html', context)


def risk_assessment(request):
    """
    Assess risks and provide mitigation strategies
    """
    farm_id = request.GET.get('farm')
    
    risks = []
    farm = None
    risk_score = 0
    
    if farm_id:
        farm = get_object_or_404(Farm, pk=farm_id)
        
        # Check for data recency
        latest_yield = YieldRecord.objects.filter(farm=farm).order_by('-created_at').first()
        latest_soil = SoilData.objects.filter(farm=farm).order_by('-test_date').first()
        latest_weather = WeatherData.objects.filter(farm=farm).order_by('-date').first()
        
        thirty_days_ago = datetime.now() - timedelta(days=30)
        ninety_days_ago = datetime.now() - timedelta(days=90)
        
        # Data recency risk
        if not latest_yield or latest_yield.created_at.replace(tzinfo=None) < ninety_days_ago:
            risks.append({
                'category': 'Data Gap',
                'severity': 'Medium',
                'badge': 'warning',
                'issue': 'No recent yield data',
                'mitigation': 'Add recent yield records to enable accurate forecasting',
            })
            risk_score += 20
        
        if not latest_soil or latest_soil.test_date < (datetime.now().date() - timedelta(days=180)):
            risks.append({
                'category': 'Soil Health',
                'severity': 'Medium',
                'badge': 'warning',
                'issue': 'Soil test data is outdated',
                'mitigation': 'Conduct soil testing to assess current nutrient levels',
            })
            risk_score += 20
        
        # Soil quality risks
        if latest_soil:
            ph = float(latest_soil.ph_level)
            nitrogen = float(latest_soil.nitrogen_content)  # kg/ha
            
            if ph < 5.5 or ph > 8.0:
                risks.append({
                    'category': 'Soil pH',
                    'severity': 'High',
                    'badge': 'danger',
                    'issue': f'Soil pH ({ph:.1f}) is outside optimal range',
                    'mitigation': 'Add lime (if acidic) or sulfur (if alkaline) to adjust pH',
                })
                risk_score += 30
            
            if nitrogen < 50:  # kg/ha
                risks.append({
                    'category': 'Soil Fertility',
                    'severity': 'High',
                    'badge': 'danger',
                    'issue': f'Very low nitrogen levels ({nitrogen:.0f} kg/ha)',
                    'mitigation': 'Apply nitrogen fertilizers immediately',
                })
                risk_score += 30
        
        # Performance risk
        recent_yields = YieldRecord.objects.filter(farm=farm).order_by('-year', '-season')[:5]
        if recent_yields.count() >= 3:
            yields = [float(y.yield_per_hectare) for y in recent_yields]
            avg_yield = sum(yields) / len(yields)
            
            # Check if yields are declining
            if len(yields) >= 3 and yields[0] < yields[-1] * 0.9:
                risks.append({
                    'category': 'Declining Yields',
                    'severity': 'High',
                    'badge': 'danger',
                    'issue': 'Yield trends show decline',
                    'mitigation': 'Review farming practices, soil health, and crop rotation',
                })
                risk_score += 35
        
        # Overall risk assessment
        if risk_score == 0:
            risks.append({
                'category': 'Overall',
                'severity': 'Low',
                'badge': 'success',
                'issue': 'No major risks detected',
                'mitigation': 'Continue current best practices and regular monitoring',
            })
    
    # Get all farms for dropdown
    farms = Farm.objects.all().order_by('name')
    
    # Determine overall risk level
    if risk_score >= 60:
        overall_risk = "High Risk"
        overall_badge = "danger"
    elif risk_score >= 30:
        overall_risk = "Medium Risk"
        overall_badge = "warning"
    else:
        overall_risk = "Low Risk"
        overall_badge = "success"
    
    context = {
        'farms': farms,
        'selected_farm': farm,
        'risks': risks,
        'risk_score': risk_score,
        'overall_risk': overall_risk,
        'overall_badge': overall_badge,
    }
    
    return render(request, 'decision/risk_assessment.html', context)
