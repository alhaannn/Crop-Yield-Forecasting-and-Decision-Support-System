"""
Management command to train the AI yield prediction model
Usage: python manage.py train_model
"""
from django.core.management.base import BaseCommand
from core.ml.predictor import get_predictor


class Command(BaseCommand):
    help = 'Train the AI yield prediction model using historical data'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS('\n🚀 Starting AI Model Training...\n'))
        
        try:
            # Get predictor instance
            predictor = get_predictor()
            
            # Train the model
            results = predictor.train()
            
            self.stdout.write(self.style.SUCCESS('\n✅ Model Training Complete!\n'))
            self.stdout.write(f'Training Samples: {results["n_samples"]}')
            self.stdout.write(f'Training R² Score: {results["train_score"]:.3f}')
            self.stdout.write(f'Testing R² Score: {results["test_score"]:.3f}')
            
            # Show feature importance
            self.stdout.write(self.style.SUCCESS('\n📊 Feature Importance:\n'))
            importance = predictor.get_feature_importance()
            if importance:
                for feat, imp in importance[:10]:  # Top 10 features
                    self.stdout.write(f'  {feat}: {imp:.3f}')
            
            self.stdout.write(self.style.SUCCESS('\n💾 Model saved successfully!\n'))
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'\n❌ Error training model: {str(e)}\n'))
            raise
