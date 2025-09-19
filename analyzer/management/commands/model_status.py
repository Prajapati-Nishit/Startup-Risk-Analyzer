"""
Django management command to check model status.
"""

from django.core.management.base import BaseCommand
from analyzer.utils import ModelManager


class Command(BaseCommand):
    help = 'Check the status of the ML model'
    
    def handle(self, *args, **options):
        self.stdout.write('Checking model status...')
        
        status = ModelManager.get_model_status()
        
        if status['status'] == 'active':
            self.stdout.write(self.style.SUCCESS('Model is active and ready'))
            
            model_info = status['model_info']
            self.stdout.write(f"Model version: {model_info.get('model_version', 'Unknown')}")
            self.stdout.write(f"Trained at: {model_info.get('trained_at', 'Unknown')}")
            self.stdout.write(f"Feature count: {model_info.get('feature_count', 'Unknown')}")
            self.stdout.write(f"Recent predictions: {status['recent_predictions']}")
            
        else:
            self.stdout.write(
                self.style.ERROR(f"Model status: {status['status']}")
            )
            if 'message' in status:
                self.stdout.write(f"Error: {status['message']}")
