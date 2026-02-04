# 📘 User Guide - Crop Yield Forecasting System

> Complete guide to using all features of the Crop Yield Forecasting & Decision Support System

---

## 📑 Table of Contents

1. [Getting Started](#getting-started)
2. [Dashboard Overview](#dashboard-overview)
3. [Managing Farms](#managing-farms)
4. [Managing Crops](#managing-crops)
5. [Recording Yields](#recording-yields)
6. [AI Yield Predictions](#ai-yield-predictions)
7. [Weather Analytics](#weather-analytics)
8. [Soil Analytics](#soil-analytics)
9. [Comparing Performance](#comparing-performance)
10. [Decision Support Tools](#decision-support-tools)
11. [Generating Reports](#generating-reports)
12. [Tips & Best Practices](#tips--best-practices)
13. [Troubleshooting](#troubleshooting)

---

## Getting Started

### First Time Setup

1. **Open the Application**
   - Navigate to `http://127.0.0.1:8000` in your browser
   - You'll land on the Dashboard

2. **Recommended First Steps**
   ```
   Step 1: Add your farms (Farm Management)
   Step 2: Add your crops (Crop Management)
   Step 3: Record yield data (Yield Records)
   Step 4: Explore analytics and predictions
   ```

### Navigation Bar

The navigation bar at the top provides quick access to all features:

| Menu Item | Description |
|-----------|-------------|
| **Dashboard** | Main overview page |
| **Farms** | Manage farm records |
| **Crops** | Manage crop types |
| **Yield Records** | Record harvest data |
| **AI Prediction** | Get yield predictions |
| **Analytics ▾** | Weather & Soil analytics |
| **Compare ▾** | Comparison tools |
| **Decision ▾** | Decision support tools |
| **Reports** | Generate PDF reports |
| **Admin** | Admin panel access |

---

## Dashboard Overview

### What You'll See

The Dashboard provides a real-time overview of your entire farming operation:

#### 📊 Quick Statistics Cards
At the top, you'll see key metrics:
- **Total Farms**: Number of farms in the system
- **Crop Types**: Number of different crops
- **Yield Records**: Total harvest records
- **Avg Yield**: Average yield across all crops (kg/ha)
- **Productivity**: Overall production efficiency

#### 🔔 Alerts & Notifications
The alert section shows:
- ⚠️ **Warnings**: Crops performing below expectations
- ℹ️ **Info**: Farms needing attention
- 🌟 **Success**: Exceptionally performing crops

**Click any alert** to navigate to the relevant section.

#### 📈 Performance Trends Chart
An interactive line chart showing:
- Average yield over the last 6 months
- Number of records per period
- Hover over points for details

#### 🌾 Seasonal Distribution
See how your yields are distributed across seasons:
- Kharif (Monsoon)
- Rabi (Winter)
- Zaid (Summer)

#### 📋 Recent Activity
Quick view of:
- Latest yield records
- Recent weather data
- Recent soil tests

---

## Managing Farms

### Viewing All Farms

1. Click **Farms** in the navigation bar
2. You'll see a list of all registered farms
3. Each card shows:
   - Farm name
   - Location
   - Area (hectares)
   - Soil type

### Adding a New Farm

1. Click **Farms** → **Create New Farm** (or the + button)
2. Fill in the form:

| Field | Description | Example |
|-------|-------------|---------|
| **Name** | Farm name | "Green Valley Farm" |
| **Location** | City, State | "Pune, Maharashtra" |
| **Latitude** | GPS latitude (optional) | 18.5204 |
| **Longitude** | GPS longitude (optional) | 73.8567 |
| **Area (hectares)** | Total farm area | 25.5 |
| **Soil Type** | Select from dropdown | "Black Soil" |
| **Owner Name** | Farm owner | "John Farmer" |

3. Click **Save Farm**

### Editing a Farm

1. Go to **Farms** list
2. Click on the farm name to view details
3. Click **Edit** button
4. Modify the fields
5. Click **Save Changes**

### Deleting a Farm

1. Go to farm details page
2. Click **Delete** button
3. Confirm deletion

> ⚠️ **Warning**: Deleting a farm will also delete all associated yield records, weather data, and soil data!

---

## Managing Crops

### Viewing All Crops

1. Click **Crops** in the navigation bar
2. Browse the crop catalogue
3. See variety, season, and typical yield for each

### Adding a New Crop

1. Click **Crops** → **Create New Crop**
2. Fill in the form:

| Field | Description | Example |
|-------|-------------|---------|
| **Crop Name** | Name of the crop | "Rice" |
| **Variety** | Specific variety (optional) | "Basmati" |
| **Growing Season** | Primary season | "Kharif" |
| **Typical Yield** | Expected yield (kg/ha) | 4500 |
| **Water Requirement** | Water needs | "High" |
| **Min Temperature** | Optimal minimum (°C) | 20 |
| **Max Temperature** | Optimal maximum (°C) | 35 |
| **Growth Duration** | Days to harvest | 120 |

3. Click **Save Crop**

### Understanding Seasons

| Season | Months | Characteristics |
|--------|--------|-----------------|
| **Kharif** | June - October | Monsoon crops (Rice, Cotton, Maize) |
| **Rabi** | October - March | Winter crops (Wheat, Mustard, Peas) |
| **Zaid** | March - June | Summer crops (Watermelon, Cucumber) |
| **Perennial** | Year-round | Sugarcane, Coconut, Tea |

---

## Recording Yields

### Why Record Yields?

Recording yield data helps:
- Track farm performance over time
- Enable accurate AI predictions
- Generate meaningful analytics
- Compare performance across farms

### Adding a Yield Record

1. Click **Yield Records** → **Add New Record**
2. Fill in the form:

| Field | Description | Example |
|-------|-------------|---------|
| **Farm** | Select farm | "Green Valley Farm" |
| **Crop** | Select crop | "Wheat" |
| **Year** | Harvest year | 2026 |
| **Season** | Growing season | "Rabi" |
| **Area Planted (ha)** | Cultivated area | 10.5 |
| **Expected Yield (kg)** | Anticipated yield | 45000 |
| **Actual Yield (kg)** | Harvested yield | 47250 |
| **Weather Conditions** | Description | "Good monsoon, no pest issues" |
| **Notes** | Additional notes | "Used new fertilizer mix" |

3. Click **Save Record**

> 💡 **Tip**: The more yield records you add, the more accurate your AI predictions become!

### Viewing Yield History

1. Go to **Yield Records**
2. Use filters to narrow down:
   - Filter by farm
   - Filter by crop
   - Filter by year/season
3. Click any record to view details

---

## AI Yield Predictions

### How It Works

The AI Prediction system uses Machine Learning to predict crop yields based on:
- Historical yield data
- Weather conditions
- Soil characteristics
- Crop type and season

### Getting a Prediction

1. Click **AI Prediction** in the navbar
2. Fill in the prediction form:

**Location & Crop:**
- Select Farm
- Select Crop
- Choose Season
- Enter Area to Plant (hectares)

**Weather Parameters:**
- Average Temperature (°C)
- Total Rainfall (mm)

**Soil Parameters:**
- pH Level (e.g., 6.5)
- Nitrogen Content (kg/ha)
- Phosphorus Content (kg/ha)
- Potassium Content (kg/ha)

3. Click **Get Prediction**

### Understanding Results

The prediction page shows:

#### 🎯 Predicted Yield
- Total yield in kg
- Yield per hectare (kg/ha)
- Comparison to typical yield

#### 📊 Confidence Score
- 0-100% confidence level
- Higher is better
- Based on data quality and model accuracy

#### 📈 Contributing Factors
- Ranked list of factors affecting yield
- Positive and negative influences

#### 💡 Recommendations
- Actionable suggestions to improve yield
- Based on your input parameters

---

## Weather Analytics

### Accessing Weather Analytics

1. Click **Analytics** → **Weather**
2. Select a farm to analyze
3. Choose date range

### Available Charts

#### 🌡️ Temperature Trends
- Daily max/min temperatures
- Average temperature line
- Hover for exact values

#### 🌧️ Rainfall Patterns
- Monthly rainfall bar chart
- Cumulative rainfall
- Comparison to averages

#### 💧 Humidity Levels
- Daily humidity percentage
- Trend over time

#### ☀️ Weather Conditions
- Pie chart of conditions (Sunny, Cloudy, Rainy, etc.)
- Distribution over selected period

### Adding Weather Data

1. Navigate to farm details
2. Click **Add Weather Data**
3. Enter:
   - Date
   - Max Temperature
   - Min Temperature
   - Humidity
   - Rainfall
   - Wind Speed
   - Weather Condition

---

## Soil Analytics

### Accessing Soil Analytics

1. Click **Analytics** → **Soil**
2. Select a farm
3. View latest soil health status

### Soil Health Dashboard

#### pH Level Indicator
| Range | Status | Action |
|-------|--------|--------|
| 6.0 - 7.5 | ✅ Optimal | Maintain current practices |
| < 6.0 | ⚠️ Acidic | Apply lime |
| > 7.5 | ⚠️ Alkaline | Apply sulfur |

#### Nutrient Levels
| Nutrient | Good Level | Low Status |
|----------|------------|------------|
| **Nitrogen** | > 100 kg/ha | Apply urea |
| **Phosphorus** | > 50 kg/ha | Apply DAP |
| **Potassium** | > 100 kg/ha | Apply potash |
| **Organic Matter** | > 2.5% | Add compost |

### Adding Soil Test Data

1. Go to farm details
2. Click **Add Soil Test**
3. Enter test results:
   - Test Date
   - pH Level
   - Nitrogen (kg/ha)
   - Phosphorus (kg/ha)
   - Potassium (kg/ha)
   - Organic Matter (%)
   - Soil Moisture (%)

---

## Comparing Performance

### Yield Comparison

**URL**: Analytics → Compare → Yield Comparison

Compare yields across multiple farms:
1. Select farms to compare
2. Choose crop type
3. Select time period
4. View side-by-side comparison

**Charts include:**
- Bar chart of average yields
- Performance ranking table
- Statistical summary

### Benchmark Analysis

**URL**: Analytics → Compare → Benchmarks

See how farms perform against benchmarks:
- Performance vs. typical yield
- Top performers highlighted
- Improvement opportunities identified

**Key Metrics:**
- Performance Score (%)
- Ranking among all farms
- Gap to top performer

### Performance Trends

**URL**: Analytics → Compare → Trends

Analyze performance over time:
1. View yearly trends
2. Seasonal patterns
3. Growth rates
4. Projections

**Insights shown:**
- 🔼 Increase indicators
- 🔽 Decrease indicators
- ➡️ Stable performance

---

## Decision Support Tools

### Decision Support Overview

**URL**: Decision (in navbar)

Central hub for all decision-making tools:
- Quick access cards
- Recommendations summary
- Action items

### Crop Recommendation

**URL**: Decision → Crop Recommendation

Get AI-powered crop suggestions based on:
- Your soil type
- Weather patterns
- Historical performance
- Season compatibility

**How to use:**
1. Select your farm
2. Review current conditions
3. View ranked recommendations
4. See expected yields and confidence

### Planting Advisor

**URL**: Decision → Planting Advisor

Plan your planting schedule:
- Optimal planting windows
- Weather-based timing
- Crop rotation suggestions

**Features:**
- Calendar view
- Alert for upcoming windows
- Historical success rates

### Resource Optimizer

**URL**: Decision → Resource Optimizer

Optimize your resource usage:
- Water management
- Fertilizer planning
- Labor allocation
- Cost analysis

**Outputs:**
- Recommended quantities
- Cost projections
- ROI estimates

### Risk Assessment

**URL**: Decision → Risk Assessment

Evaluate potential risks:

| Risk Type | Factors Considered |
|-----------|-------------------|
| **Weather** | Drought, flood, frost probability |
| **Pest/Disease** | Historical outbreaks, season |
| **Market** | Price volatility, demand |
| **Yield** | Variability, historical gaps |

**Risk Ratings:**
- 🟢 Low Risk
- 🟡 Medium Risk
- 🔴 High Risk

---

## Generating Reports

### Available Report Types

| Report | Description | Best For |
|--------|-------------|----------|
| **Farm Report** | Complete farm analysis | Farm owners |
| **Crop Report** | Crop-specific analysis | Agronomists |
| **Summary Report** | System-wide overview | Managers |

### Generating a Farm Report

1. Go to **Reports**
2. Select **Farm Reports** tab
3. Choose a farm from dropdown
4. Click **Generate Farm Report**
5. PDF downloads automatically

**Report Contents:**
- Farm details and location
- Yield performance summary
- Crop breakdown by performance
- Soil health status (if available)
- Customized recommendations

### Generating a Crop Report

1. Go to **Reports**
2. Select **Crop Reports** tab
3. Choose a crop from dropdown
4. Click **Generate Crop Report**
5. PDF downloads automatically

**Report Contents:**
- Crop information
- Performance across all farms
- Seasonal analysis
- Top performing farms for this crop
- Cultivation tips

### Generating Summary Report

1. Go to **Reports**
2. Click **Generate System Summary**
3. PDF with complete overview downloads

**Report Contents:**
- Total system statistics
- Top 5 performing crops
- Top 5 performing farms
- Key metrics and trends

---

## Tips & Best Practices

### Data Quality Tips

1. **Regular Data Entry**
   - Record yields immediately after harvest
   - Update weather data weekly
   - Do soil tests each season

2. **Accurate Measurements**
   - Use calibrated equipment
   - Measure actual area planted
   - Weigh yields accurately

3. **Complete Records**
   - Fill all optional fields when possible
   - Add detailed notes
   - Record weather conditions

### Getting Better Predictions

| Factor | Impact on Accuracy |
|--------|-------------------|
| More yield records | ⬆️ Higher accuracy |
| Recent soil tests | ⬆️ Higher accuracy |
| Complete data | ⬆️ Higher accuracy |
| Missing data | ⬇️ Lower accuracy |

### Optimal Workflows

**Weekly:**
- Check dashboard alerts
- Update weather data
- Review recent yields

**Monthly:**
- Generate farm reports
- Analyze trends
- Plan upcoming activities

**Seasonally:**
- Conduct soil tests
- Use crop recommendations
- Review comparison data

---

## Troubleshooting

### Common Issues

#### Charts Not Displaying

**Problem**: Empty charts on dashboard or analytics

**Solutions:**
1. Refresh the page (Ctrl+Shift+R)
2. Check if you have data in the system
3. Ensure JavaScript is enabled
4. Try a different browser

#### Prediction Not Working

**Problem**: Error when generating prediction

**Solutions:**
1. Ensure you have at least 5 yield records
2. Fill all required fields
3. Use valid number ranges
4. Check internet connection

#### PDF Not Downloading

**Problem**: Report PDF fails to generate

**Solutions:**
1. Check pop-up blocker settings
2. Try right-click → Save As
3. Clear browser cache
4. Try a different browser

#### Data Not Saving

**Problem**: Form submission fails

**Solutions:**
1. Check all required fields
2. Ensure valid data types
3. Check for duplicate entries
4. Refresh and try again

### Getting Help

If you encounter issues:

1. Check this user guide
2. Review error messages carefully
3. Check browser console (F12)
4. Contact system administrator

---

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl + Shift + R` | Hard refresh page |
| `Tab` | Navigate form fields |
| `Enter` | Submit form |
| `Esc` | Close modals |

---

## Glossary

| Term | Definition |
|------|------------|
| **Hectare** | 10,000 square meters (≈ 2.47 acres) |
| **Yield per hectare** | Crop production divided by area planted |
| **Kharif** | Monsoon season crops (June-October) |
| **Rabi** | Winter season crops (October-March) |
| **Zaid** | Summer season crops (March-June) |
| **pH Level** | Soil acidity/alkalinity measure (0-14) |
| **NPK** | Nitrogen, Phosphorus, Potassium |
| **Benchmark** | Standard for comparison |

---

<p align="center">
  <strong>Happy Farming! 🌾</strong><br>
  <em>For questions or feedback, contact your system administrator.</em>
</p>
