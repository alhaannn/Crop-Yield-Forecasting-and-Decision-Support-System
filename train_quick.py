"""
Quick script to train the yield prediction model
"""
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'crop_yield_system.settings')
django.setup()

from core.ml.predictor import get_predictor

print("🚀 Starting model training...")
print()

predictor = get_predictor()

try:
    results = predictor.train()
    print()
    print("=" * 50)
    print("✅ MODEL TRAINING SUCCESSFUL!")
    print("=" * 50)
    print(f"Training samples: {results['n_samples']}")
    print(f"Training R² score: {results['train_score']:.3f}")
    print(f"Testing R² score: {results['test_score']:.3f}")
    print()
    print("Model ready for predictions!")
except ValueError as e:
    print()
    print("⚠️ Note:", str(e))
    print()
    print("The model will be trained automatically when you make your first prediction.")
    print("For now, predictions will use simpler estimation methods.")
except Exception as e:
    print()
    print(f"❌ Error: {str(e)}")
    raise
