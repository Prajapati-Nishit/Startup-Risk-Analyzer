"""
Django management command to train the ML model.
"""

from django.core.management.base import BaseCommand
from django.conf import settings
import os
import sys


class Command(BaseCommand):
    help = 'Train the startup risk prediction model'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--samples',
            type=int,
            default=5000,
            help='Number of synthetic samples to generate for training'
        )
        
        parser.add_argument(
            '--force',
            action='store_true',
            help='Force retrain even if model exists'
        )
    
    def handle(self, *args, **options):
        self.stdout.write('Starting model training...')
        
        try:
            # Import and run training
            from ml_model.train_model import StartupRiskPredictor
            
            predictor = StartupRiskPredictor()
            
            # Generate data
            self.stdout.write(f'Generating {options["samples"]} synthetic samples...')
            df = predictor.generate_synthetic_data(n_samples=options['samples'])
            
            # Preprocess
            self.stdout.write('Preprocessing data...')
            X, y = predictor.preprocess_data(df)
            
            # Train
            self.stdout.write('Training model...')
            score = predictor.train_model(X, y)
            
            # Save
            self.stdout.write('Saving model...')
            predictor.save_model()
            
            # Create visualizations
            self.stdout.write('Creating visualizations...')
            predictor.create_visualizations()
            
            self.stdout.write(
                self.style.SUCCESS(
                    f'Model training completed successfully! R² score: {score:.4f}'
                )
            )
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Model training failed: {str(e)}')
            )
            raise
