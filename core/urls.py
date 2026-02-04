from django.urls import path
from . import views
from . import analytics_views
from . import comparison_views
from . import decision_views
from . import report_views

urlpatterns = [
    # Dashboard
    path('', views.dashboard, name='dashboard'),
    
    # Farm URLs
    path('farms/', views.farm_list, name='farm_list'),
    path('farms/create/', views.farm_create, name='farm_create'),
    path('farms/<int:pk>/', views.farm_detail, name='farm_detail'),
    path('farms/<int:pk>/update/', views.farm_update, name='farm_update'),
    path('farms/<int:pk>/delete/', views.farm_delete, name='farm_delete'),
    path('farms/<int:pk>/update-weather/', analytics_views.update_farm_weather_view, name='update_farm_weather'),
    path('farms/<int:pk>/analytics/', analytics_views.farm_analytics, name='farm_analytics'),
    
    # Crop URLs
    path('crops/', views.crop_list, name='crop_list'),
    path('crops/create/', views.crop_create, name='crop_create'),
    path('crops/<int:pk>/', views.crop_detail, name='crop_detail'),
    path('crops/<int:pk>/update/', views.crop_update, name='crop_update'),
    path('crops/<int:pk>/delete/', views.crop_delete, name='crop_delete'),
    
    # Yield Record URLs
    path('yields/', views.yield_list, name='yield_list'),
    path('yields/create/', views.yield_create, name='yield_create'),
    path('yields/<int:pk>/update/', views.yield_update, name='yield_update'),
    path('yields/<int:pk>/delete/', views.yield_delete, name='yield_delete'),
    
    # AI Prediction
    path('predict/', views.predict_yield, name='predict_yield'),
    
    # Analytics (Phase 5)
    path('analytics/weather/', analytics_views.weather_analytics, name='weather_analytics'),
    path('analytics/soil/', analytics_views.soil_analytics, name='soil_analytics'),
    
    # Comparison & Benchmarking (Phase 6)
    path('compare/', comparison_views.compare_yields, name='compare_yields'),
    path('compare/benchmarks/', comparison_views.benchmark_analysis, name='benchmark_analysis'),
    path('compare/trends/', comparison_views.performance_trends, name='performance_trends'),
    
    # Decision Support System (Phase 8)
    path('decision/', decision_views.decision_support, name='decision_support'),
    path('decision/crop-recommendation/', decision_views.crop_recommendation, name='crop_recommendation'),
    path('decision/planting-advisor/', decision_views.planting_advisor, name='planting_advisor'),
    path('decision/resource-optimizer/', decision_views.resource_optimizer, name='resource_optimizer'),
    path('decision/risk-assessment/', decision_views.risk_assessment, name='risk_assessment'),
    
    # PDF Reports (Phase 9)
    path('reports/', report_views.report_home, name='report_home'),
    path('reports/farm/<int:farm_id>/pdf/', report_views.farm_report_pdf, name='farm_report_pdf'),
    path('reports/crop/<int:crop_id>/pdf/', report_views.crop_report_pdf, name='crop_report_pdf'),
    path('reports/summary/pdf/', report_views.summary_report_pdf, name='summary_report_pdf'),
]
