"""
AI-based Crop Yield Prediction Engine using Random Forest Regressor
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import LabelEncoder
import joblib
import os
from django.conf import settings
from core.models import YieldRecord, Crop, Farm, WeatherData, SoilData


class YieldPredictor:
    """
    Machine learning model for predicting crop yields using Random Forest
    """
    
    def __init__(self):
        self.model = RandomForestRegressor(
            n_estimators=100,
            max_depth=10,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42
        )
        self.crop_encoder = LabelEncoder()
        self.soil_encoder = LabelEncoder()
        self.season_encoder = LabelEncoder()
        self.is_trained = False
        self.model_path = os.path.join(settings.BASE_DIR, 'ml_models')
        
        # Create model directory if it doesn't exist
        os.makedirs(self.model_path, exist_ok=True)
    
    def prepare_features(self, yield_records):
        """
        Extract and engineer features from yield records
        """
        features = []
        targets = []
        
        for record in yield_records:
            # Get related data
            farm = record.farm
            crop = record.crop
            
            # Get latest soil data for the farm
            soil_data = SoilData.objects.filter(
                farm=farm,
                test_date__lte=record.harvest_date
            ).order_by('-test_date').first()
            
            # Get weather data around harvest time (30 days before)
            from datetime import timedelta
            start_date = record.harvest_date - timedelta(days=30)
            weather_records = WeatherData.objects.filter(
                farm=farm,
                date__gte=start_date,
                date__lte=record.harvest_date
            )
            
            # Skip if no soil or weather data
            if not soil_data or not weather_records.exists():
                continue
            
            # Calculate average weather conditions
            avg_temp = weather_records.aggregate(avg=np.mean)['avg'] or crop.optimal_temperature_min
            avg_rainfall = sum([w.rainfall_mm for w in weather_records]) / len(weather_records)
            avg_humidity = sum([w.humidity_percent for w in weather_records]) / len(weather_records)
            
            # Create feature vector
            feature_vector = [
                crop.pk,  # Crop ID (will be encoded)
                farm.soil_type,  # Soil type (will be encoded)
                record.season,  # Season (will be encoded)
                float(record.area_planted),
                float(crop.typical_yield_per_hectare),
                float(crop.optimal_temperature_min),
                float(crop.optimal_temperature_max),
                crop.growth_duration_days,
                float(soil_data.ph_level),
                float(soil_data.nitrogen_content),
                float(soil_data.phosphorus_content),
                float(soil_data.potassium_content),
                float(soil_data.organic_matter_percent),
                avg_temp,
                avg_rainfall,
                avg_humidity,
            ]
            
            features.append(feature_vector)
            targets.append(float(record.yield_per_hectare))
        
        return np.array(features), np.array(targets)
    
    def train(self):
        """
        Train the Random Forest model on historical data
        """
        print("🤖 Training yield prediction model...")
        
        # Get all yield records with sufficient data
        yield_records = YieldRecord.objects.select_related('farm', 'crop').all()
        
        if len(yield_records) < 10:
            raise ValueError("Not enough training data. Need at least 10 yield records.")
        
        # Prepare features
        X, y = self.prepare_features(yield_records)
        
        if len(X) < 5:
            raise ValueError("Not enough valid records with complete data.")
        
        print(f"  📊 Training dataset: {len(X)} records")
        
        # Convert categorical features
        df = pd.DataFrame(X)
        
        # Encode crop (column 0)
        df[0] = self.crop_encoder.fit_transform(df[0])
        
        # Encode soil type (column 1)
        df[1] = self.soil_encoder.fit_transform(df[1])
        
        # Encode season (column 2)
        df[2] = self.season_encoder.fit_transform(df[2])
        
        X_encoded = df.values
        
        # Split data
        if len(X_encoded) >= 10:
            X_train, X_test, y_train, y_test = train_test_split(
                X_encoded, y, test_size=0.2, random_state=42
            )
        else:
            X_train, X_test, y_train, y_test = X_encoded, X_encoded, y, y
        
        # Train model
        self.model.fit(X_train, y_train)
        
        # Calculate accuracy
        train_score = self.model.score(X_train, y_train)
        test_score = self.model.score(X_test, y_test) if len(X_test) > 0 else train_score
        
        print(f"  ✅ Training R² score: {train_score:.3f}")
        print(f"  ✅ Testing R² score: {test_score:.3f}")
        
        # Cross-validation if enough data
        if len(X_encoded) >= 10:
            cv_scores = cross_val_score(self.model, X_encoded, y, cv=min(5, len(X_encoded)))
            print(f"  ✅ Cross-validation score: {cv_scores.mean():.3f} (+/- {cv_scores.std() * 2:.3f})")
        
        self.is_trained = True
        
        # Save model
        self.save_model()
        
        return {
            'train_score': train_score,
            'test_score': test_score,
            'n_samples': len(X),
        }
    
    def predict_simple(self, crop_id, farm_id, season, area_planted, soil_data_dict, weather_data_dict):
        """
        Simple rule-based prediction when ML model isn't available
        Uses crop typical yield adjusted by soil and weather conditions
        """
        # Get crop and farm objects
        crop = Crop.objects.get(pk=crop_id)
        farm = Farm.objects.get(pk=farm_id)
        
        # Start with typical yield
        base_yield = float(crop.typical_yield_per_hectare)
        
        # Soil adjustments
        ph_factor = 1.0
        nutrient_factor = 1.0
        
        # pH adjustment
        optimal_ph = 6.5
        ph_diff = abs(soil_data_dict['ph_level'] - optimal_ph)
        if ph_diff > 1.5:
            ph_factor = 0.85  # Poor pH
        elif ph_diff > 0.8:
            ph_factor = 0.95  # Suboptimal pH
        else:
            ph_factor = 1.0   # Good pH
        
        # Nitrogen adjustment
        if soil_data_dict['nitrogen'] < 200:
            nutrient_factor *= 0.90  # Low nitrogen
        elif soil_data_dict['nitrogen'] > 400:
            nutrient_factor *= 1.05  # High nitrogen
        
        # Phosphorus adjustment
        if soil_data_dict['phosphorus'] < 15:
            nutrient_factor *= 0.95  # Low phosphorus
        
        # Potassium adjustment
        if soil_data_dict['potassium'] < 120:
            nutrient_factor *= 0.95  # Low potassium
        
        # Organic matter bonus
        if soil_data_dict['organic_matter'] > 3.0:
            nutrient_factor *= 1.05  # Good organic matter
        elif soil_data_dict['organic_matter'] < 1.5:
            nutrient_factor *= 0.92  # Low organic matter
        
        # Weather adjustments
        temp_factor = 1.0
        water_factor = 1.0
        
        # Temperature adjustment
        avg_temp = weather_data_dict['avg_temp']
        if avg_temp < float(crop.optimal_temperature_min):
            temp_diff = float(crop.optimal_temperature_min) - avg_temp
            temp_factor = max(0.75, 1.0 - (temp_diff * 0.03))
        elif avg_temp > float(crop.optimal_temperature_max):
            temp_diff = avg_temp - float(crop.optimal_temperature_max)
            temp_factor = max(0.75, 1.0 - (temp_diff * 0.03))
        
        # Rainfall/water adjustment based on crop water requirement
        rainfall = weather_data_dict['rainfall']
        if crop.water_requirement == 'HIGH':
            if rainfall < 30:
                water_factor = 0.85  # Insufficient water for high-water crop
            elif rainfall > 100:
                water_factor = 0.92  # Too much water
            else:
                water_factor = 1.05  # Good water
        elif crop.water_requirement == 'MEDIUM':
            if rainfall < 20 or rainfall > 120:
                water_factor = 0.90
            else:
                water_factor = 1.0
        else:  # LOW water requirement
            if rainfall > 80:
                water_factor = 0.88  # Too much water for low-water crop
            else:
                water_factor = 1.0
        
        # Calculate final prediction
        predicted_yield = base_yield * ph_factor * nutrient_factor * temp_factor * water_factor
        
        # Calculate confidence (lower for simple prediction)
        confidence = 65.0  # Base confidence for rule-based prediction
        
        # Adjust confidence based on how many factors are optimal
        optimal_count = 0
        if ph_factor >= 0.98: optimal_count += 1
        if nutrient_factor >= 0.98: optimal_count += 1
        if temp_factor >= 0.98: optimal_count += 1
        if water_factor >= 0.98: optimal_count += 1
        
        confidence += (optimal_count * 5)  # Up to 85% confidence
        
        # Calculate range (wider for simple prediction)
        variation = predicted_yield * 0.15  # ±15% variation
        min_yield = max(0, predicted_yield - variation)
        max_yield = predicted_yield + variation
        
        return {
            'predicted_yield_per_hectare': round(predicted_yield, 2),
            'total_predicted_yield': round(predicted_yield * area_planted, 2),
            'confidence': round(confidence, 1),
            'min_yield': round(min_yield, 2),
            'max_yield': round(max_yield, 2),
            'area_planted': area_planted,
            'method': 'rule-based'  # Indicate this is a simple prediction
        }
    
    def predict(self, crop_id, farm_id, season, area_planted, soil_data_dict, weather_data_dict):
        """
        Predict yield for given parameters
        
        Args:
            crop_id: Crop object ID
            farm_id: Farm object ID
            season: Season string
            area_planted: Area in hectares
            soil_data_dict: Dict with pH, N, P, K, organic_matter
            weather_data_dict: Dict with avg_temp, rainfall, humidity
        
        Returns:
            Dict with prediction, confidence, and range
        """
        # Try to load model if not trained
        if not self.is_trained:
            try:
                self.load_model()
            except:
                # If model loading fails, use simple prediction
                print("  ℹ️ Using rule-based prediction (ML model not available)")
                return self.predict_simple(crop_id, farm_id, season, area_planted, 
                                          soil_data_dict, weather_data_dict)
        
        # Get crop and farm objects
        crop = Crop.objects.get(pk=crop_id)
        farm = Farm.objects.get(pk=farm_id)
        
        # Prepare feature vector
        feature_vector = [
            crop_id,
            farm.soil_type,
            season,
            float(area_planted),
            float(crop.typical_yield_per_hectare),
            float(crop.optimal_temperature_min),
            float(crop.optimal_temperature_max),
            crop.growth_duration_days,
            soil_data_dict['ph_level'],
            soil_data_dict['nitrogen'],
            soil_data_dict['phosphorus'],
            soil_data_dict['potassium'],
            soil_data_dict['organic_matter'],
            weather_data_dict['avg_temp'],
            weather_data_dict['rainfall'],
            weather_data_dict['humidity'],
        ]
        
        # Convert to DataFrame for encoding
        df = pd.DataFrame([feature_vector])
        
        # Encode categorical variables
        try:
            df[0] = self.crop_encoder.transform([crop_id])
            df[1] = self.soil_encoder.transform([farm.soil_type])
            df[2] = self.season_encoder.transform([season])
        except ValueError:
            # If encoding fails, use simple prediction
            print("  ℹ️ Encoding failed, using rule-based prediction")
            return self.predict_simple(crop_id, farm_id, season, area_planted,
                                      soil_data_dict, weather_data_dict)
        
        X = df.values
        
        try:
            # Make prediction
            predicted_yield = self.model.predict(X)[0]
            
            # Calculate confidence using tree predictions variance
            predictions = np.array([tree.predict(X)[0] for tree in self.model.estimators_])
            confidence = max(0, min(100, 100 * (1 - predictions.std() / max(predictions.mean(), 1))))
            
            # Calculate prediction range
            prediction_std = predictions.std()
            min_yield = max(0, predicted_yield - prediction_std)
            max_yield = predicted_yield + prediction_std
            
            return {
                'predicted_yield_per_hectare': round(predicted_yield, 2),
                'total_predicted_yield': round(predicted_yield * area_planted, 2),
                'confidence': round(confidence, 1),
                'min_yield': round(min_yield, 2),
                'max_yield': round(max_yield, 2),
                'area_planted': area_planted,
                'method': 'ml'  # Machine learning prediction
            }
        except Exception as e:
            # If ML prediction fails, fall back to simple method
            print(f"  ℹ️ ML prediction error: {e}, using rule-based prediction")
            return self.predict_simple(crop_id, farm_id, season, area_planted,
                                      soil_data_dict, weather_data_dict)

    
    def save_model(self):
        """Save trained model and encoders to disk"""
        model_file = os.path.join(self.model_path, 'yield_predictor.pkl')
        encoders_file = os.path.join(self.model_path, 'encoders.pkl')
        
        joblib.dump(self.model, model_file)
        joblib.dump({
            'crop': self.crop_encoder,
            'soil': self.soil_encoder,
            'season': self.season_encoder,
        }, encoders_file)
        
        print(f"  💾 Model saved to {model_file}")
    
    def load_model(self):
        """Load trained model and encoders from disk"""
        model_file = os.path.join(self.model_path, 'yield_predictor.pkl')
        encoders_file = os.path.join(self.model_path, 'encoders.pkl')
        
        if os.path.exists(model_file) and os.path.exists(encoders_file):
            self.model = joblib.load(model_file)
            encoders = joblib.load(encoders_file)
            self.crop_encoder = encoders['crop']
            self.soil_encoder = encoders['soil']
            self.season_encoder = encoders['season']
            self.is_trained = True
            print("  ✅ Model loaded successfully")
            return True
        else:
            print("  ⚠️ No trained model found. Training new model...")
            self.train()
            return True
    
    def get_feature_importance(self):
        """Get feature importance rankings"""
        if not self.is_trained:
            return None
        
        feature_names = [
            'Crop Type', 'Soil Type', 'Season', 'Area Planted',
            'Typical Yield', 'Min Temperature', 'Max Temperature',
            'Growth Duration', 'pH Level', 'Nitrogen', 'Phosphorus',
            'Potassium', 'Organic Matter', 'Avg Temperature',
            'Rainfall', 'Humidity'
        ]
        
        importances = self.model.feature_importances_
        feature_importance = sorted(
            zip(feature_names, importances),
            key=lambda x: x[1],
            reverse=True
        )
        
        return feature_importance


# Global predictor instance
_predictor = None

def get_predictor():
    """Get or create predictor instance"""
    global _predictor
    if _predictor is None:
        _predictor = YieldPredictor()
        try:
            _predictor.load_model()
        except:
            pass
    return _predictor
