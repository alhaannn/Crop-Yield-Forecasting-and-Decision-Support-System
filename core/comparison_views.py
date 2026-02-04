"""
Views for yield comparison and benchmarking
"""
from django.shortcuts import render, get_object_or_404
from django.db.models import Avg, Max, Min, Count, Sum
from django.db.models.functions import Coalesce
from .models import Farm, Crop, YieldRecord
from datetime import datetime


def compare_yields(request):
    """
    Main yield comparison page with multiple comparison modes
    """
    # Get filter parameters
    comparison_mode = request.GET.get('mode', 'season')  # season, crop, farm
    selected_crop = request.GET.get('crop')
    selected_farm = request.GET.get('farm')
    selected_seasons = request.GET.getlist('seasons')
    
    # Get all options for filters - only show entities with yield records
    all_crops = Crop.objects.filter(yield_records__isnull=False).distinct().order_by('name')
    all_farms = Farm.objects.filter(yield_records__isnull=False).distinct().order_by('name')
    all_seasons = YieldRecord.SEASON_CHOICES
    
    # Initialize comparison data
    comparison_data = None
    chart_data = None
    statistics = None
    
    if comparison_mode == 'season' and selected_crop:
        # Compare seasons for a specific crop
        crop = get_object_or_404(Crop, pk=selected_crop)
        
        # Get yields by season
        season_yields = YieldRecord.objects.filter(
            crop=crop
        ).values('season').annotate(
            avg_yield=Avg('yield_per_hectare'),
            max_yield=Max('yield_per_hectare'),
            min_yield=Min('yield_per_hectare'),
            count=Count('id'),
            total_area=Sum('area_planted')
        ).order_by('-avg_yield')
        
        comparison_data = {
            'mode': 'season',
            'crop': crop,
            'results': season_yields
        }
        
        # Prepare chart data
        chart_data = {
            'labels': [dict(YieldRecord.SEASON_CHOICES).get(s['season'], s['season']) for s in season_yields],
            'avg_yields': [float(s['avg_yield']) for s in season_yields],
            'max_yields': [float(s['max_yield']) for s in season_yields],
            'min_yields': [float(s['min_yield']) for s in season_yields],
        }
        
        # Statistics
        overall = YieldRecord.objects.filter(crop=crop).aggregate(
            overall_avg=Avg('yield_per_hectare'),
            total_records=Count('id')
        )
        statistics = {
            'overall_avg': overall['overall_avg'],
            'total_records': overall['total_records'],
            'best_season': season_yields[0] if season_yields else None,
        }
    
    elif comparison_mode == 'crop' and selected_farm:
        # Compare crops for a specific farm
        farm = get_object_or_404(Farm, pk=selected_farm)
        
        # Get yields by crop
        crop_yields = YieldRecord.objects.filter(
            farm=farm
        ).values('crop__name', 'crop__pk').annotate(
            avg_yield=Avg('yield_per_hectare'),
            max_yield=Max('yield_per_hectare'),
            min_yield=Min('yield_per_hectare'),
            count=Count('id'),
            total_area=Sum('area_planted')
        ).order_by('-avg_yield')
        
        comparison_data = {
            'mode': 'crop',
            'farm': farm,
            'results': crop_yields
        }
        
        # Prepare chart data
        chart_data = {
            'labels': [c['crop__name'] for c in crop_yields],
            'avg_yields': [float(c['avg_yield']) for c in crop_yields],
            'max_yields': [float(c['max_yield']) for c in crop_yields],
            'min_yields': [float(c['min_yield']) for c in crop_yields],
        }
        
        # Statistics
        statistics = {
            'total_crops': crop_yields.count(),
            'total_records': sum(c['count'] for c in crop_yields),
            'best_crop': crop_yields[0] if crop_yields else None,
        }
    
    elif comparison_mode == 'farm' and selected_crop:
        # Compare farms for a specific crop
        crop = get_object_or_404(Crop, pk=selected_crop)
        
        # Get yields by farm
        farm_yields = YieldRecord.objects.filter(
            crop=crop
        ).values('farm__name', 'farm__pk', 'farm__location').annotate(
            avg_yield=Avg('yield_per_hectare'),
            max_yield=Max('yield_per_hectare'),
            min_yield=Min('yield_per_hectare'),
            count=Count('id'),
            total_area=Sum('area_planted')
        ).order_by('-avg_yield')
        
        comparison_data = {
            'mode': 'farm',
            'crop': crop,
            'results': farm_yields
        }
        
        # Prepare chart data
        chart_data = {
            'labels': [f['farm__name'] for f in farm_yields],
            'avg_yields': [float(f['avg_yield']) for f in farm_yields],
            'max_yields': [float(f['max_yield']) for f in farm_yields],
            'min_yields': [float(f['min_yield']) for f in farm_yields],
        }
        
        # Statistics
        statistics = {
            'total_farms': farm_yields.count(),
            'total_records': sum(f['count'] for f in farm_yields),
            'best_farm': farm_yields[0] if farm_yields else None,
            'typical_yield': float(crop.typical_yield_per_hectare)
        }
    
    context = {
        'all_crops': all_crops,
        'all_farms': all_farms,
        'all_seasons': all_seasons,
        'comparison_mode': comparison_mode,
        'selected_crop': selected_crop,
        'selected_farm': selected_farm,
        'selected_seasons': selected_seasons,
        'comparison_data': comparison_data,
        'chart_data': chart_data,
        'statistics': statistics,
    }
    
    return render(request, 'comparison/compare.html', context)


def benchmark_analysis(request):
    """
    Benchmarking analysis view - compare farms/crops against averages
    """
    # Get all crops with their performance metrics
    crop_benchmarks = []
    
    for crop in Crop.objects.all():
        yields = YieldRecord.objects.filter(crop=crop)
        
        if yields.exists():
            stats = yields.aggregate(
                avg_yield=Avg('yield_per_hectare'),
                max_yield=Max('yield_per_hectare'),
                min_yield=Min('yield_per_hectare'),
                total_records=Count('id')
            )
            
            typical_yield = float(crop.typical_yield_per_hectare)
            actual_avg = float(stats['avg_yield'])
            
            # Calculate performance vs typical
            performance_percent = ((actual_avg - typical_yield) / typical_yield * 100) if typical_yield > 0 else 0
            
            crop_benchmarks.append({
                'crop': crop,
                'typical_yield': typical_yield,
                'actual_avg': actual_avg,
                'max_yield': float(stats['max_yield']),
                'min_yield': float(stats['min_yield']),
                'total_records': stats['total_records'],
                'performance_percent': performance_percent,
                'performance_status': 'excellent' if performance_percent > 20 else 'good' if performance_percent > 0 else 'below'
            })
    
    # Sort by performance
    crop_benchmarks.sort(key=lambda x: x['performance_percent'], reverse=True)
    
    # Get farm benchmarks
    farm_benchmarks = []
    
    for farm in Farm.objects.all():
        yields = YieldRecord.objects.filter(farm=farm)
        
        if yields.exists():
            stats = yields.aggregate(
                avg_yield=Avg('yield_per_hectare'),
                max_yield=Max('yield_per_hectare'),
                min_yield=Min('yield_per_hectare'),
                total_records=Count('id'),
                total_area=Sum('area_planted')
            )
            
            farm_benchmarks.append({
                'farm': farm,
                'avg_yield': float(stats['avg_yield']),
                'max_yield': float(stats['max_yield']),
                'min_yield': float(stats['min_yield']),
                'total_records': stats['total_records'],
                'total_area': float(stats['total_area']) if stats['total_area'] else 0,
            })
    
    # Sort by average yield
    farm_benchmarks.sort(key=lambda x: x['avg_yield'], reverse=True)
    
    # Overall statistics
    overall_stats = YieldRecord.objects.aggregate(
        total_records=Count('id'),
        avg_yield=Avg('yield_per_hectare'),
        total_production=Sum('actual_yield')
    )
    
    context = {
        'crop_benchmarks': crop_benchmarks,
        'farm_benchmarks': farm_benchmarks,
        'overall_stats': overall_stats,
    }
    
    return render(request, 'comparison/benchmarks.html', context)


def performance_trends(request):
    """
    Performance trends over time
    """
    # Get yields by year
    yearly_performance_qs = YieldRecord.objects.values('year').annotate(
        avg_yield=Avg('yield_per_hectare'),
        total_production=Sum('actual_yield'),
        total_area=Sum('area_planted'),
        record_count=Count('id')
    ).order_by('year')
    
    # Convert to list to support template filters (|first, |last) that use indexing
    yearly_performance = list(yearly_performance_qs)
    
    # Prepare chart data - handle empty querysets
    trend_data = {
        'years': [y['year'] for y in yearly_performance] if yearly_performance else [],
        'avg_yields': [float(y['avg_yield']) if y['avg_yield'] else 0 for y in yearly_performance] if yearly_performance else [],
        'total_production': [float(y['total_production']) if y['total_production'] else 0 for y in yearly_performance] if yearly_performance else [],
        'total_area': [float(y['total_area']) if y['total_area'] else 0 for y in yearly_performance] if yearly_performance else [],
    }
    
    # Get crop-wise trends - Get top 5 crops by total yield records
    top_crops = Crop.objects.annotate(
        record_count=Count('yield_records')
    ).filter(record_count__gt=0).order_by('-record_count')[:5]
    
    crop_trends = {}
    for crop in top_crops:
        crop_yearly = YieldRecord.objects.filter(crop=crop).values('year').annotate(
            avg_yield=Avg('yield_per_hectare')
        ).order_by('year')
        
        if crop_yearly.exists():
            crop_trends[crop.name] = {
                'years': [y['year'] for y in crop_yearly],
                'yields': [float(y['avg_yield']) if y['avg_yield'] else 0 for y in crop_yearly]
            }
    
    context = {
        'yearly_performance': yearly_performance,
        'trend_data': trend_data,
        'crop_trends': crop_trends,
    }
    
    return render(request, 'comparison/trends.html', context)
