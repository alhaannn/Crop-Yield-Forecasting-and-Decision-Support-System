"""
PDF Report Generation Views
Generate professional PDF reports for farms, crops, and analytics
"""
from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse
from django.db.models import Avg, Max, Min, Count, Sum
from .models import Farm, Crop, YieldRecord, SoilData, WeatherData
from datetime import datetime, timedelta
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
from reportlab.pdfgen import canvas


def report_home(request):
    """
    Main reports page - choose what to report on
    """
    farms = Farm.objects.all().order_by('name')
    crops = Crop.objects.all().order_by('name')
    
    context = {
        'farms': farms,
        'crops': crops,
    }
    
    return render(request, 'reports/report_home.html', context)


def farm_report_pdf(request, farm_id):
    """
    Generate comprehensive PDF report for a farm
    """
    farm = get_object_or_404(Farm, pk=farm_id)
    
    # Create the HttpResponse object with PDF headers
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="farm_report_{farm.name.replace(" ", "_")}.pdf"'
    
    # Create the PDF object
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
    
    # Container for the 'Flowable' objects
    elements = []
    
    # Define styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#2d5016'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=colors.HexColor('#4a7c2c'),
        spaceAfter=12,
        spaceBefore=12
    )
    
    # Title
    title = Paragraph(f"Farm Performance Report: {farm.name}", title_style)
    elements.append(title)
    elements.append(Spacer(1, 12))
    
    # Farm Details Section
    elements.append(Paragraph("Farm Details", heading_style))
    farm_data = [
        ['Location:', farm.location],
        ['Total Area:', f'{farm.area_hectares} hectares'],
        ['Coordinates:', f'{farm.latitude}, {farm.longitude}' if farm.latitude and farm.longitude else 'Not specified'],
        ['Report Date:', datetime.now().strftime('%B %d, %Y')],
    ]
    farm_table = Table(farm_data, colWidths=[2*inch, 4*inch])
    farm_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e8f5e9')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ]))
    elements.append(farm_table)
    elements.append(Spacer(1, 20))
    
    # Yield Statistics
    yield_records = YieldRecord.objects.filter(farm=farm)
    if yield_records.exists():
        elements.append(Paragraph("Yield Performance Summary", heading_style))
        
        stats = yield_records.aggregate(
            avg_yield=Avg('yield_per_hectare'),
            max_yield=Max('yield_per_hectare'),
            min_yield=Min('yield_per_hectare'),
            total_production=Sum('yield_per_hectare'),
            record_count=Count('id')
        )
        
        stats_data = [
            ['Metric', 'Value'],
            ['Average Yield', f"{stats['avg_yield']:.2f} kg/ha"],
            ['Maximum Yield', f"{stats['max_yield']:.2f} kg/ha"],
            ['Minimum Yield', f"{stats['min_yield']:.2f} kg/ha"],
            ['Total Records', str(stats['record_count'])],
        ]
        
        stats_table = Table(stats_data, colWidths=[3*inch, 3*inch])
        stats_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4caf50')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        elements.append(stats_table)
        elements.append(Spacer(1, 20))
        
        # Crop Performance Breakdown
        elements.append(Paragraph("Crop Performance Breakdown", heading_style))
        
        crop_performance = yield_records.values('crop__name').annotate(
            avg_yield=Avg('yield_per_hectare'),
            max_yield=Max('yield_per_hectare'),
            count=Count('id')
        ).order_by('-avg_yield')
        
        crop_data = [['Crop', 'Avg Yield (kg/ha)', 'Max Yield (kg/ha)', 'Records']]
        for cp in crop_performance:
            crop_data.append([
                cp['crop__name'],
                f"{cp['avg_yield']:.2f}",
                f"{cp['max_yield']:.2f}",
                str(cp['count'])
            ])
        
        crop_table = Table(crop_data, colWidths=[2*inch, 1.5*inch, 1.5*inch, 1*inch])
        crop_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2196f3')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.lightblue),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
        ]))
        elements.append(crop_table)
        elements.append(Spacer(1, 20))
    
    # Soil Health Status
    latest_soil = SoilData.objects.filter(farm=farm).order_by('-test_date').first()
    if latest_soil:
        elements.append(Paragraph("Latest Soil Health Status", heading_style))
        
        soil_data = [
            ['Parameter', 'Value', 'Status'],
            ['pH Level', f'{float(latest_soil.ph_level):.1f}', '✓ Good' if 6.0 <= float(latest_soil.ph_level) <= 7.5 else '⚠ Needs Attention'],
            ['Nitrogen', f'{float(latest_soil.nitrogen_content):.0f} kg/ha', '✓ Good' if float(latest_soil.nitrogen_content) > 100 else '⚠ Low'],
            ['Phosphorus', f'{float(latest_soil.phosphorus_content):.0f} kg/ha', '✓ Good' if float(latest_soil.phosphorus_content) > 50 else '⚠ Low'],
            ['Potassium', f'{float(latest_soil.potassium_content):.0f} kg/ha', '✓ Good' if float(latest_soil.potassium_content) > 100 else '⚠ Low'],
            ['Organic Matter', f'{float(latest_soil.organic_matter_percent):.1f}%', '✓ Good' if float(latest_soil.organic_matter_percent) > 2.5 else '⚠ Low'],
            ['Test Date', latest_soil.test_date.strftime('%B %d, %Y'), ''],
        ]
        
        soil_table = Table(soil_data, colWidths=[2*inch, 2*inch, 2*inch])
        soil_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#ff9800')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.lightyellow),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        elements.append(soil_table)
        elements.append(Spacer(1, 20))
    
    # Recommendations Section
    elements.append(Paragraph("Recommendations", heading_style))
    recommendations = []
    
    if latest_soil:
        ph = float(latest_soil.ph_level)
        nitrogen = float(latest_soil.nitrogen_content)
        
        if ph < 6.0:
            recommendations.append("• Apply lime to raise soil pH to optimal range (6.0-7.5)")
        elif ph > 7.5:
            recommendations.append("• Add sulfur to lower soil pH to optimal range (6.0-7.5)")
        
        if nitrogen < 100:
            recommendations.append("• Apply nitrogen fertilizers (urea or ammonium nitrate) to boost nitrogen levels")
        
        if float(latest_soil.phosphorus_content) < 50:
            recommendations.append("• Apply phosphorus fertilizers (superphosphate or DAP)")
        
        if float(latest_soil.potassium_content) < 100:
            recommendations.append("• Apply potassium fertilizers (potash)")
    else:
        recommendations.append("• Conduct soil testing to assess nutrient levels")
    
    recommendations.append("• Monitor soil moisture regularly")
    recommendations.append("• Implement crop rotation to maintain soil health")
    recommendations.append("• Keep detailed records of all farm activities")
    
    for rec in recommendations:
        elements.append(Paragraph(rec, styles['Normal']))
    
    elements.append(Spacer(1, 20))
    
    # Footer
    footer_style = ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=8,
        textColor=colors.grey,
        alignment=TA_CENTER
    )
    elements.append(Spacer(1, 30))
    elements.append(Paragraph(
        "Generated by Crop Yield Forecasting & Decision Support System",
        footer_style
    ))
    elements.append(Paragraph(
        f"Report Date: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}",
        footer_style
    ))
    
    # Build PDF
    doc.build(elements)
    
    # Get the value of the BytesIO buffer and write it to the response
    pdf = buffer.getvalue()
    buffer.close()
    response.write(pdf)
    
    return response


def crop_report_pdf(request, crop_id):
    """
    Generate comprehensive PDF report for a crop
    """
    crop = get_object_or_404(Crop, pk=crop_id)
    
    # Create the HttpResponse object with PDF headers
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="crop_report_{crop.name.replace(" ", "_")}.pdf"'
    
    # Create the PDF object
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
    
    elements = []
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#2d5016'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=colors.HexColor('#4a7c2c'),
        spaceAfter=12,
        spaceBefore=12
    )
    
    # Title
    title = Paragraph(f"Crop Analysis Report: {crop.name}", title_style)
    elements.append(title)
    elements.append(Spacer(1, 12))
    
    # Crop Details
    elements.append(Paragraph("Crop Information", heading_style))
    crop_data = [
        ['Crop Name:', crop.name],
        ['Variety:', crop.variety if crop.variety else 'Not specified'],
        ['Typical Yield:', f'{crop.typical_yield_per_hectare} kg/ha'],
        ['Report Date:', datetime.now().strftime('%B %d, %Y')],
    ]
    crop_table = Table(crop_data, colWidths=[2*inch, 4*inch])
    crop_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e8f5e9')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ]))
    elements.append(crop_table)
    elements.append(Spacer(1, 20))
    
    # Performance Across All Farms
    yield_records = YieldRecord.objects.filter(crop=crop)
    if yield_records.exists():
        elements.append(Paragraph("Overall Performance Statistics", heading_style))
        
        stats = yield_records.aggregate(
            avg_yield=Avg('yield_per_hectare'),
            max_yield=Max('yield_per_hectare'),
            min_yield=Min('yield_per_hectare'),
            farm_count=Count('farm', distinct=True),
            record_count=Count('id')
        )
        
        typical_yield = float(crop.typical_yield_per_hectare)
        avg_yield = float(stats['avg_yield']) if stats['avg_yield'] else 0
        performance = (avg_yield / typical_yield * 100) if typical_yield > 0 else 0
        
        stats_data = [
            ['Metric', 'Value'],
            ['Average Yield', f"{stats['avg_yield']:.2f} kg/ha"],
            ['Maximum Yield Achieved', f"{stats['max_yield']:.2f} kg/ha"],
            ['Minimum Yield', f"{stats['min_yield']:.2f} kg/ha"],
            ['Performance vs Typical', f"{performance:.1f}%"],
            ['Number of Farms Growing', str(stats['farm_count'])],
            ['Total Yield Records', str(stats['record_count'])],
        ]
        
        stats_table = Table(stats_data, colWidths=[3*inch, 3*inch])
        stats_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4caf50')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        elements.append(stats_table)
        elements.append(Spacer(1, 20))
        
        # Farm Performance
        elements.append(Paragraph("Performance by Farm", heading_style))
        
        farm_performance = yield_records.values('farm__name').annotate(
            avg_yield=Avg('yield_per_hectare'),
            max_yield=Max('yield_per_hectare'),
            count=Count('id')
        ).order_by('-avg_yield')[:10]  # Top 10 farms
        
        farm_data = [['Farm', 'Avg Yield (kg/ha)', 'Max Yield (kg/ha)', 'Records']]
        for fp in farm_performance:
            farm_data.append([
                fp['farm__name'],
                f"{fp['avg_yield']:.2f}",
                f"{fp['max_yield']:.2f}",
                str(fp['count'])
            ])
        
        farm_table = Table(farm_data, colWidths=[2.5*inch, 1.5*inch, 1.5*inch, 0.5*inch])
        farm_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2196f3')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.lightblue),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
        ]))
        elements.append(farm_table)
        elements.append(Spacer(1, 20))
        
        # Seasonal Performance
        elements.append(Paragraph("Seasonal Performance", heading_style))
        
        seasonal = yield_records.values('season').annotate(
            avg_yield=Avg('yield_per_hectare'),
            count=Count('id')
        ).order_by('-avg_yield')
        
        if seasonal:  
            season_data = [['Season', 'Avg Yield (kg/ha)', 'Records', 'Performance']]
            for s in seasonal:
                season_name = dict(YieldRecord.SEASON_CHOICES).get(s['season'], s['season'])
                perf = (float(s['avg_yield']) / typical_yield * 100) if typical_yield > 0 else 0
                season_data.append([
                    season_name,
                    f"{s['avg_yield']:.2f}",
                    str(s['count']),
                    f"{perf:.0f}%"
                ])
            
            season_table = Table(season_data, colWidths=[1.5*inch, 1.5*inch, 1.5*inch, 1.5*inch])
            season_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#ff9800')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.lightyellow),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ]))
            elements.append(season_table)
            elements.append(Spacer(1, 20))
    
    # Cultivation Tips
    elements.append(Paragraph("Cultivation Tips & Best Practices", heading_style))
    tips = [
        f"• Target yield: {crop.typical_yield_per_hectare} kg/ha",
        "• Ensure proper soil preparation 2-3 weeks before planting",
        "• Test soil and adjust pH to 6.0-7.5 range",
        "• Apply appropriate fertilizers based on soil test results",
        "• Monitor for pests and diseases regularly",
        "• Maintain optimal irrigation schedule",
        "• Harvest at the right maturity stage for best results",
    ]
    
    for tip in tips:
        elements.append(Paragraph(tip, styles['Normal']))
    
    elements.append(Spacer(1, 20))
    
    # Footer
    footer_style = ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=8,
        textColor=colors.grey,
        alignment=TA_CENTER
    )
    elements.append(Spacer(1, 30))
    elements.append(Paragraph(
        "Generated by Crop Yield Forecasting & Decision Support System",
        footer_style
    ))
    elements.append(Paragraph(
        f"Report Date: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}",
        footer_style
    ))
    
    # Build PDF
    doc.build(elements)
    
    pdf = buffer.getvalue()
    buffer.close()
    response.write(pdf)
    
    return response


def summary_report_pdf(request):
    """
    Generate overall system summary report
    """
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="system_summary_report.pdf"'
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
    
    elements = []
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#2d5016'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=colors.HexColor('#4a7c2c'),
        spaceAfter=12,
        spaceBefore=12
    )
    
    # Title
    title = Paragraph("Crop Yield Forecasting System - Summary Report", title_style)
    elements.append(title)
    elements.append(Spacer(1, 12))
    
    # System Overview
    elements.append(Paragraph("System Overview", heading_style))
    
    overview_data = [
        ['Total Farms:', str(Farm.objects.count())],
        ['Total Crops:', str(Crop.objects.count())],
        ['Total Yield Records:', str(YieldRecord.objects.count())],
        ['Total Soil Tests:', str(SoilData.objects.count())],
        ['Total Weather Records:', str(WeatherData.objects.count())],
        ['Report Generated:', datetime.now().strftime('%B %d, %Y at %I:%M %p')],
    ]
    
    overview_table = Table(overview_data, colWidths=[3*inch, 3*inch])
    overview_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e8f5e9')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ]))
    elements.append(overview_table)
    elements.append(Spacer(1, 20))
    
    # Top Performing Crops
    top_crops = YieldRecord.objects.values('crop__name').annotate(
        avg_yield=Avg('yield_per_hectare')
    ).order_by('-avg_yield')[:5]
    
    if top_crops:
        elements.append(Paragraph("Top 5 Performing Crops", heading_style))
        
        crop_data = [['Rank', 'Crop', 'Average Yield (kg/ha)']]
        for idx, crop in enumerate(top_crops, 1):
            medal = '🥇' if idx == 1 else '🥈' if idx == 2 else '🥉' if idx == 3 else str(idx)
            crop_data.append([
                medal,
                crop['crop__name'],
                f"{crop['avg_yield']:.2f}"
            ])
        
        crop_table = Table(crop_data, colWidths=[1*inch, 3*inch, 2*inch])
        crop_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4caf50')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.lightgreen),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        elements.append(crop_table)
        elements.append(Spacer(1, 20))
    
    # Top Performing Farms
    top_farms = YieldRecord.objects.values('farm__name').annotate(
        avg_yield=Avg('yield_per_hectare')
    ).order_by('-avg_yield')[:5]
    
    if top_farms:
        elements.append(Paragraph("Top 5 Performing Farms", heading_style))
        
        farm_data = [['Rank', 'Farm', 'Average Yield (kg/ha)']]
        for idx, farm in enumerate(top_farms, 1):
            medal = '🥇' if idx == 1 else '🥈' if idx == 2 else '🥉' if idx == 3 else str(idx)
            farm_data.append([
                medal,
                farm['farm__name'],
                f"{farm['avg_yield']:.2f}"
            ])
        
        farm_table = Table(farm_data, colWidths=[1*inch, 3*inch, 2*inch])
        farm_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2196f3')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.lightblue),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        elements.append(farm_table)
        elements.append(Spacer(1, 20))
    
    # Footer
    footer_style = ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=8,
        textColor=colors.grey,
        alignment=TA_CENTER
    )
    elements.append(Spacer(1, 50))
    elements.append(Paragraph(
        "Generated by Crop Yield Forecasting & Decision Support System",
        footer_style
    ))
    elements.append(Paragraph(
        "© 2026 - All Rights Reserved",
        footer_style
    ))
    
    # Build PDF
    doc.build(elements)
    
    pdf = buffer.getvalue()
    buffer.close()
    response.write(pdf)
    
    return response
