"""
Decision Support and Recommendation Engine
"""
from core.models import Crop, SoilData, WeatherData


class RecommendationEngine:
    """
    Provides agricultural recommendations based on farm conditions
    """
    
    def __init__(self):
        pass
    
    def get_yield_improvement_recommendations(self, farm, crop, predicted_yield, typical_yield):
        """
        Generate recommendations to improve yield
        
        Args:
            farm: Farm object
            crop: Crop object
            predicted_yield: AI predicted yield
            typical_yield: Crop's typical yield
        
        Returns:
            List of recommendation dicts
        """
        recommendations = []
        
        # Get latest soil data
        soil_data = SoilData.objects.filter(farm=farm).order_by('-test_date').first()
        
        # Get recent weather
        weather_data = WeatherData.objects.filter(farm=farm).order_by('-date').first()
        
        # Yield comparison
        if predicted_yield < typical_yield * 0.8:
            recommendations.append({
                'category': 'Yield Alert',
                'priority': 'high',
                'icon': '⚠️',
                'message': f'Predicted yield is {((typical_yield - predicted_yield) / typical_yield * 100):.0f}% below typical yield for {crop.name}.',
                'action': 'Review soil and weather conditions. Consider soil amendments and irrigation optimization.'
            })
        elif predicted_yield > typical_yield * 1.2:
            recommendations.append({
                'category': 'Excellent Conditions',
                'priority': 'success',
                'icon': '✅',
                'message': f'Excellent growing conditions! Predicted yield is {((predicted_yield - typical_yield) / typical_yield * 100):.0f}% above typical.',
                'action': 'Maintain current practices. Ensure adequate pest management.'
            })
        
        # Soil recommendations
        if soil_data:
            # pH recommendations
            if soil_data.ph_level < 5.5:
                recommendations.append({
                    'category': 'Soil pH',
                    'priority': 'high',
                    'icon': '🌱',
                    'message': f'Soil is acidic (pH {soil_data.ph_level}). Most crops prefer pH 6.0-7.5.',
                    'action': 'Apply lime to increase soil pH. Recommended rate: 2-5 tonnes per hectare.'
                })
            elif soil_data.ph_level > 8.0:
                recommendations.append({
                    'category': 'Soil pH',
                    'priority': 'medium',
                    'icon': '🌱',
                    'message': f'Soil is alkaline (pH {soil_data.ph_level}). May reduce nutrient availability.',
                    'action': 'Apply sulfur or organic matter to reduce pH. Add compost regularly.'
                })
            
            # Nitrogen recommendations
            if soil_data.nitrogen_content < 200:
                recommendations.append({
                    'category': 'Nutrients - Nitrogen',
                    'priority': 'high',
                    'icon': '💚',
                    'message': f'Low nitrogen content ({soil_data.nitrogen_content:.0f} kg/ha). Critical for plant growth.',
                    'action': 'Apply nitrogen fertilizers (Urea or Ammonium Sulfate). Recommended: 100-150 kg/ha.'
                })
            elif soil_data.nitrogen_content > 400:
                recommendations.append({
                    'category': 'Nutrients - Nitrogen',
                    'priority': 'low',
                    'icon': '💚',
                    'message': f'High nitrogen levels ({soil_data.nitrogen_content:.0f} kg/ha).',
                    'action': 'Reduce nitrogen application to avoid lodging and pest issues.'
                })
            
            # Phosphorus recommendations
            if soil_data.phosphorus_content < 15:
                recommendations.append({
                    'category': 'Nutrients - Phosphorus',
                    'priority': 'medium',
                    'icon': '🟣',
                    'message': f'Low phosphorus ({soil_data.phosphorus_content:.0f} kg/ha). Important for root development.',
                    'action': 'Apply DAP (Di-Ammonium Phosphate) at 50-75 kg/ha during sowing.'
                })
            
            # Potassium recommendations
            if soil_data.potassium_content < 120:
                recommendations.append({
                    'category': 'Nutrients - Potassium',
                    'priority': 'medium',
                    'icon': '🟡',
                    'message': f'Low potassium ({soil_data.potassium_content:.0f} kg/ha). Essential for disease resistance.',
                    'action': 'Apply Muriate of Potash (MOP) at 30-50 kg/ha.'
                })
            
            # Organic matter
            if soil_data.organic_matter_percent < 2.0:
                recommendations.append({
                    'category': 'Soil Health',
                    'priority': 'medium',
                    'icon': '🌿',
                    'message': f'Low organic matter ({soil_data.organic_matter_percent}%). Affects water retention and nutrients.',
                    'action': 'Incorporate farmyard manure (10-15 tonnes/ha) or green manure crops.'
                })
        
        # Weather-based recommendations
        if weather_data:
            # Temperature recommendations
            if hasattr(crop, 'optimal_temperature_min') and hasattr(crop, 'optimal_temperature_max'):
                if weather_data.temperature_avg < crop.optimal_temperature_min:
                    recommendations.append({
                        'category': 'Temperature',
                        'priority': 'medium',
                        'icon': '🌡️',
                        'message': f'Temperature ({weather_data.temperature_avg}°C) below optimal for {crop.name}.',
                        'action': 'Consider mulching to maintain soil temperature. May delay sowing if possible.'
                    })
                elif weather_data.temperature_avg > crop.optimal_temperature_max:
                    recommendations.append({
                        'category': 'Temperature',
                        'priority': 'medium',
                        'icon': '🌡️',
                        'message': f'Temperature ({weather_data.temperature_avg}°C) above optimal for {crop.name}.',
                        'action': 'Ensure adequate irrigation. Consider shade netting for sensitive crops.'
                    })
            
            # Rainfall recommendations
            if crop.water_requirement == 'HIGH' and weather_data.rainfall_mm < 5:
                recommendations.append({
                    'category': 'Irrigation',
                    'priority': 'high',
                    'icon': '💧',
                    'message': f'{crop.name} requires high water. Recent rainfall is low ({weather_data.rainfall_mm}mm).',
                    'action': 'Implement regular irrigation schedule. Drip irrigation recommended for water efficiency.'
                })
            elif crop.water_requirement == 'LOW' and weather_data.rainfall_mm > 20:
                recommendations.append({
                    'category': 'Drainage',
                    'priority': 'medium',
                    'icon': '💧',
                    'message': f'High rainfall ({weather_data.rainfall_mm}mm) for a low water requirement crop.',
                    'action': 'Ensure proper drainage to prevent waterlogging. Check for fungal diseases.'
                })
        
        # General best practices
        if not recommendations:
            recommendations.append({
                'category': 'General',
                'priority': 'info',
                'icon': '✨',
                'message': 'Current conditions are favorable for cultivation.',
                'action': 'Continue regular monitoring. Implement integrated pest management practices.'
            })
        
        return recommendations
    
    def recommend_best_crops(self, farm, season):
        """
        Recommend best crops for a farm based on soil type and season
        
        Args:
            farm: Farm object
            season: Season (KHARIF, RABI, ZAID)
        
        Returns:
            List of recommended crops with reasons
        """
        soil_type = farm.soil_type
        recommendations = []
        
        # Soil type compatibility matrix
        soil_crop_map = {
            'ALLUVIAL': ['Rice (Paddy)', 'Wheat', 'Sugarcane', 'Maize (Corn)'],
            'BLACK': ['Cotton', 'Wheat', 'Soybean', 'Chickpea (Chana)'],
            'RED': ['Maize (Corn)', 'Chickpea (Chana)', 'Mustard'],
            'LATERITE': ['Rice (Paddy)', 'Maize (Corn)'],
            'SANDY': ['Mustard', 'Chickpea (Chana)'],
            'CLAYEY': ['Rice (Paddy)', 'Wheat'],
            'LOAMY': ['Wheat', 'Sugarcane', 'Cotton', 'Maize (Corn)'],
        }
        
        suitable_crops = soil_crop_map.get(soil_type, [])
        
        # Get crops from database
        for crop_name in suitable_crops:
            try:
                crop = Crop.objects.get(name=crop_name)
                
                # Check season compatibility
                season_compatible = (
                    crop.growing_season == season or
                    crop.growing_season == 'PERENNIAL' or
                    season in crop.growing_season
                )
                
                if season_compatible:
                    recommendations.append({
                        'crop': crop,
                        'reason': f'Well-suited for {farm.get_soil_type_display()} soil',
                        'expected_yield': crop.typical_yield_per_hectare,
                    })
            except Crop.DoesNotExist:
                pass
        
        return recommendations
    
    def get_irrigation_recommendations(self, farm, crop):
        """
        Get irrigation schedule recommendations
        
        Args:
            farm: Farm object
            crop: Crop object
        
        Returns:
            Dict with irrigation recommendations
        """
        water_req = crop.get_water_requirement_display()
        
        recommendations = {
            'frequency': '',
            'method': '',
            'tips': []
        }
        
        if crop.water_requirement == 'HIGH':
            recommendations['frequency'] = 'Every 3-4 days during growing season'
            recommendations['method'] = 'Flood irrigation or Drip irrigation (water efficient)'
            recommendations['tips'] = [
                'Critical stages: Vegetative growth and flowering',
                'Avoid water stress during grain filling',
                'Monitor soil moisture regularly'
            ]
        elif crop.water_requirement == 'MEDIUM':
            recommendations['frequency'] = 'Every 7-10 days'
            recommendations['method'] = 'Sprinkler or Drip irrigation'
            recommendations['tips'] = [
                'Water deeply but less frequently',
                'Critical stages: Initial growth and pod/grain development',
                'Reduce watering near harvest'
            ]
        else:  # LOW
            recommendations['frequency'] = 'Every 12-15 days'
            recommendations['method'] = 'Rainfed or minimal supplemental irrigation'
            recommendations['tips'] = [
                'Generally drought tolerant',
                'Supplemental irrigation only during prolonged dry spells',
                'Good drainage is essential'
            ]
        
        return recommendations


def get_recommendation_engine():
    """Factory function to get recommendation engine"""
    return RecommendationEngine()
