"""
Training script for fine-tuning BERT models on custom hackathon evaluation data.
This is optional and only needed if you want to train the model on your own data.
"""

import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from transformers import AutoTokenizer, AutoModel, AdamW
from sklearn.model_selection import train_test_split
import json
import numpy as np
from tqdm import tqdm
import os

from config import MODEL_NAME, MODEL_PATH, EVALUATION_CATEGORIES

class HackathonDataset(Dataset):
    """Custom dataset for hackathon project evaluation."""
    
    def __init__(self, data, tokenizer, max_length=512):
        self.data = data
        self.tokenizer = tokenizer
        self.max_length = max_length
        self.categories = list(EVALUATION_CATEGORIES.keys())
    
    def __len__(self):
        return len(self.data)
    
    def __getitem__(self, idx):
        item = self.data[idx]
        
        # Combine problem and solution
        text = f"Problem: {item['problem']} Solution: {item['solution']}"
        
        # Tokenize
        encoding = self.tokenizer(
            text,
            max_length=self.max_length,
            padding='max_length',
            truncation=True,
            return_tensors='pt'
        )
        
        # Get scores for all categories
        scores = []
        for category in self.categories:
            score = item['scores'].get(category, 5.0) / 10.0  # Normalize to 0-1
            scores.append(score)
        
        return {
            'input_ids': encoding['input_ids'].squeeze(),
            'attention_mask': encoding['attention_mask'].squeeze(),
            'scores': torch.tensor(scores, dtype=torch.float)
        }


class BERTEvaluatorModel(nn.Module):
    """BERT-based model for project evaluation."""
    
    def __init__(self, model_name, num_categories):
        super().__init__()
        self.bert = AutoModel.from_pretrained(model_name)
        self.dropout = nn.Dropout(0.3)
        self.regressor = nn.Linear(self.bert.config.hidden_size, num_categories)
    
    def forward(self, input_ids, attention_mask):
        outputs = self.bert(input_ids=input_ids, attention_mask=attention_mask)
        pooled_output = outputs.last_hidden_state[:, 0, :]  # [CLS] token
        pooled_output = self.dropout(pooled_output)
        scores = torch.sigmoid(self.regressor(pooled_output))  # Output between 0-1
        return scores


def load_training_data(data_path='./data/training_data.json'):
    """Load training data from JSON file."""
    if not os.path.exists(data_path):
        print(f"⚠️  Training data not found at {data_path}")
        print("Creating sample training data...")
        create_sample_data(data_path)
    
    with open(data_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    return data


def create_sample_data(output_path):
    """Create sample training data for demonstration."""
    sample_data = [
        {
            "problem": "Students struggle to find study partners with similar interests and schedules.",
            "solution": "A mobile app that matches students based on courses, availability, and study preferences using a recommendation algorithm.",
            "scores": {
                "uniqueness": 6.5,
                "clarity": 8.0,
                "relevancy": 9.0,
                "feasibility": 8.5,
                "potential": 7.0
            }
        },
        {
            "problem": "Food waste in restaurants is a major environmental and economic issue.",
            "solution": "An AI system that predicts demand and optimizes ingredient ordering, with a marketplace to sell surplus food at discount prices.",
            "scores": {
                "uniqueness": 7.5,
                "clarity": 8.5,
                "relevancy": 9.5,
                "feasibility": 7.0,
                "potential": 9.0
            }
        },
        # Add more sample data...
    ]
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(sample_data, f, indent=2)
    
    print(f"✓ Created sample training data at {output_path}")


def train_model(
    data_path='./data/training_data.json',
    epochs=5,
    batch_size=8,
    learning_rate=2e-5,
    save_path=MODEL_PATH
):
    """Train the BERT evaluation model."""
    
    print("=" * 60)
    print("🤖 Training BERT Evaluation Model")
    print("=" * 60)
    
    # Set device
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Using device: {device}")
    
    # Load data
    print("\n📊 Loading training data...")
    data = load_training_data(data_path)
    print(f"Loaded {len(data)} training examples")
    
    # Split data
    train_data, val_data = train_test_split(data, test_size=0.2, random_state=42)
    print(f"Train: {len(train_data)}, Validation: {len(val_data)}")
    
    # Initialize tokenizer and model
    print(f"\n🔧 Initializing model: {MODEL_NAME}")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    
    num_categories = len(EVALUATION_CATEGORIES)
    model = BERTEvaluatorModel(MODEL_NAME, num_categories).to(device)
    
    # Create datasets and dataloaders
    train_dataset = HackathonDataset(train_data, tokenizer)
    val_dataset = HackathonDataset(val_data, tokenizer)
    
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size)
    
    # Optimizer and loss
    optimizer = AdamW(model.parameters(), lr=learning_rate)
    criterion = nn.MSELoss()
    
    # Training loop
    print(f"\n🚀 Starting training for {epochs} epochs...\n")
    
    best_val_loss = float('inf')
    
    for epoch in range(epochs):
        # Training
        model.train()
        train_loss = 0
        train_bar = tqdm(train_loader, desc=f"Epoch {epoch+1}/{epochs} [Train]")
        
        for batch in train_bar:
            input_ids = batch['input_ids'].to(device)
            attention_mask = batch['attention_mask'].to(device)
            scores = batch['scores'].to(device)
            
            optimizer.zero_grad()
            predictions = model(input_ids, attention_mask)
            loss = criterion(predictions, scores)
            
            loss.backward()
            optimizer.step()
            
            train_loss += loss.item()
            train_bar.set_postfix({'loss': f"{loss.item():.4f}"})
        
        avg_train_loss = train_loss / len(train_loader)
        
        # Validation
        model.eval()
        val_loss = 0
        
        with torch.no_grad():
            for batch in tqdm(val_loader, desc=f"Epoch {epoch+1}/{epochs} [Val]  "):
                input_ids = batch['input_ids'].to(device)
                attention_mask = batch['attention_mask'].to(device)
                scores = batch['scores'].to(device)
                
                predictions = model(input_ids, attention_mask)
                loss = criterion(predictions, scores)
                val_loss += loss.item()
        
        avg_val_loss = val_loss / len(val_loader)
        
        print(f"\nEpoch {epoch+1}: Train Loss = {avg_train_loss:.4f}, Val Loss = {avg_val_loss:.4f}")
        
        # Save best model
        if avg_val_loss < best_val_loss:
            best_val_loss = avg_val_loss
            os.makedirs(save_path, exist_ok=True)
            
            # Save model
            torch.save({
                'epoch': epoch,
                'model_state_dict': model.state_dict(),
                'optimizer_state_dict': optimizer.state_dict(),
                'val_loss': avg_val_loss,
            }, os.path.join(save_path, 'model.pt'))
            
            # Save tokenizer
            tokenizer.save_pretrained(save_path)
            
            print(f"✓ Saved best model (val_loss: {avg_val_loss:.4f})")
        
        print()
    
    print("=" * 60)
    print("✅ Training completed!")
    print(f"Best validation loss: {best_val_loss:.4f}")
    print(f"Model saved to: {save_path}")
    print("=" * 60)


if __name__ == "__main__":
    # You can customize these parameters
    train_model(
        data_path='./data/training_data.json',
        epochs=5,
        batch_size=8,
        learning_rate=2e-5
    )
