# Indian Recipe LLM - Meal Planner

Fine-tuned Llama 3.2 1B model for Indian recipe recommendations based on available ingredients, trained and deployed on Modal.com using the open NousResearch/Llama-3.2-1B model (no token required).

## Overview

This project fine-tunes a Llama 3.2 1B language model using QLoRA on 500 Indian recipes. The model can suggest recipes based on:
- Available ingredients
- Cuisine preference (Punjabi, South Indian, Bengali, etc.)
- Meal type (breakfast, lunch, dinner)
- Dietary preferences (veg, non-veg)

**Key Features:**
- ✅ No Hugging Face token required (using open NousResearch model)
- ✅ No license acceptance needed
- ✅ Fast training (~20-30 minutes)
- ✅ Low cost (~$0.50-$1.00 for training)
- ✅ Easy deployment on Modal.com

## Project Structure

```
.
├── indian_recipes_500.json     # Training data (500 Indian recipes)
├── requirements.txt            # Python dependencies
├── prepare_data.py            # Data preparation script
├── train_modal.py             # Modal training script with QLoRA
├── deploy_modal.py            # Modal deployment with API endpoint
├── test_api.py                # API testing script
└── README.md                  # This file
```

## Prerequisites

1. **Python 3.11+**
2. **Modal.com Account**: Sign up at https://modal.com

**That's it!** No Hugging Face token needed - we're using the open [NousResearch/Llama-3.2-1B](https://huggingface.co/NousResearch/Llama-3.2-1B) model.

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Modal

```bash
# Install Modal CLI
pip install modal

# Authenticate with Modal
modal token new
```

That's it! No secrets or tokens needed.

### 3. Prepare Training Data

```bash
python prepare_data.py
```

This will:
- Load `indian_recipes_500.json`
- Convert to instruction-tuning format
- Split into train (90%) and validation (10%)
- Create `train_data.jsonl` and `val_data.jsonl`

## Training the Model

### Start Training on Modal

```bash
modal run train_modal.py
```

**Training Details:**
- **Duration**: 20-30 minutes
- **Cost**: ~$0.50-$1.00 (on A10G GPU)
- **Method**: QLoRA (4-bit quantization + LoRA adapters)
- **Epochs**: 3
- **Model**: NousResearch/Llama-3.2-1B (open model, no token required)

The trained model adapters will be saved to a Modal volume named `recipe-model-vol`.

### Training Configuration

The QLoRA configuration uses:
- **Rank (r)**: 16
- **Alpha**: 32
- **Target modules**: q_proj, k_proj, v_proj, o_proj
- **Learning rate**: 2e-4
- **Batch size**: 4 (with gradient accumulation of 4)

## Deploying the Model

### Deploy API to Modal

```bash
modal deploy deploy_modal.py
```

This will:
- Create a web endpoint for recipe generation
- Auto-scale from 0 to N instances based on demand
- Keep containers warm for 5 minutes (configurable)

After deployment, Modal will provide you with:
- API endpoint URL (e.g., `https://your-app--generate-recipe-endpoint.modal.run`)
- Health check endpoint

### API Endpoints

#### 1. Generate Recipe (POST)

**Endpoint**: `/generate-recipe`

**Request Format**:
```json
{
  "ingredients": ["potato", "tomato", "onion", "cabbage"],
  "cuisine": "Indian",
  "mealType": "Dinner",
  "diet": "veg"
}
```

**Response Format**:
```json
{
  "recipeName": "Cabbage Kofta Curry",
  "steps": [
    "Grate cabbage and squeeze out excess water.",
    "Mix grated cabbage with gram flour, ginger, garlic, and spices.",
    "Form the mixture into small kofta balls and deep fry until golden brown.",
    "Prepare a curry base with vegetable oil, ginger, garlic, and spices.",
    "Add the fried kofta balls to the curry and simmer for 10-15 minutes.",
    "Garnish with fresh coriander and serve hot with rice or roti."
  ],
  "calories": "450"
}
```

#### 2. Health Check (GET)

**Endpoint**: `/health-check`

**Response**:
```json
{
  "status": "healthy",
  "service": "Indian Recipe LLM API"
}
```

## Testing

### Test the Deployed API

```bash
python test_api.py <YOUR_API_URL>
```

Example:
```bash
python test_api.py https://your-app--generate-recipe-endpoint.modal.run
```

### Test Locally (Example Output)

```bash
python test_api.py
```

This shows the expected output format without making actual API calls.

## Usage Examples

### Python

```python
import requests

response = requests.post(
    "https://your-app--generate-recipe-endpoint.modal.run/generate-recipe",
    json={
        "ingredients": ["rice", "lentils", "turmeric", "cumin"],
        "cuisine": "South Indian",
        "mealType": "lunch",
        "diet": "veg"
    }
)

recipe = response.json()
print(f"Recipe: {recipe['recipeName']}")
for i, step in enumerate(recipe['steps'], 1):
    print(f"{i}. {step}")
```

### cURL

```bash
curl -X POST https://your-app--generate-recipe-endpoint.modal.run/generate-recipe \
  -H "Content-Type: application/json" \
  -d '{
    "ingredients": ["potato", "onion", "tomato"],
    "cuisine": "Indian",
    "mealType": "dinner",
    "diet": "veg"
  }'
```

### JavaScript/TypeScript

```javascript
const response = await fetch(
  'https://your-app--generate-recipe-endpoint.modal.run/generate-recipe',
  {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      ingredients: ['chickpeas', 'onions', 'tomatoes', 'spices'],
      cuisine: 'Punjabi',
      mealType: 'lunch',
      diet: 'veg'
    })
  }
);

const recipe = await response.json();
console.log(recipe);
```

## Cost Estimates

### Training
- **A10G GPU**: ~$1.10/hour × 0.3-0.5 hour = **$0.33-$0.55** (1B model is faster!)
- **A100 GPU**: ~$3.00/hour × 0.2-0.3 hour = **$0.60-$0.90**

### Inference (Deployed API)
- **A10G GPU**: ~$1.10/hour
- **Auto-scaling**: Pay only when handling requests
- **Idle timeout**: Container shuts down after 5 minutes of inactivity
- **Typical cost**: ~$0.01-$0.05 per 100 requests

## Technical Details

### Model Architecture
- **Base Model**: NousResearch/Llama-3.2-1B (1.23B parameters)
- **Fine-tuning Method**: QLoRA (Quantized Low-Rank Adaptation)
- **Quantization**: 4-bit (NF4)
- **LoRA Rank**: 16
- **Trainable Parameters**: ~1% of total model parameters
- **License**: Open model, no restrictions

### Performance
- **Inference Latency**: 1-3 seconds per request (faster than 3B!)
- **GPU Memory**: ~4-5 GB
- **Model Size**: ~1.2GB (base) + 30MB (adapters)
- **Context Length**: 512 tokens (training), expandable for inference

### Data Format
The model is trained on instruction-response pairs:

**Instruction**:
```
Given ingredients: potato, onion, tomato, cuisine: Indian, 
mealType: dinner, diet: veg, suggest an Indian recipe.
```

**Response**:
```
Recipe Name: Aloo Matar Curry
Steps:
1. Heat oil in a pan and add cumin seeds
2. Add onions and sauté until golden
...
Calories: 350 calories
```

## Troubleshooting

### Common Issues

1. **Out of memory during training**
   - Reduce `per_device_train_batch_size` in `train_modal.py`
   - Increase `gradient_accumulation_steps` to maintain effective batch size

2. **API timeout on first request**
   - First request triggers cold start (container initialization)
   - Subsequent requests are faster
   - Increase `container_idle_timeout` to keep containers warm longer

3. **Poor recipe quality**
   - Increase training epochs
   - Adjust temperature (lower = more deterministic, higher = more creative)
   - Fine-tune LoRA parameters (rank, alpha)

## Customization

### Adjust Training Parameters

Edit `train_modal.py`:
```python
training_args = TrainingArguments(
    num_train_epochs=5,  # Increase for more training
    learning_rate=1e-4,   # Adjust learning rate
    per_device_train_batch_size=2,  # Reduce if OOM
)
```

### Modify Generation Parameters

Edit `deploy_modal.py`:
```python
outputs = self.model.generate(
    max_new_tokens=500,    # Longer recipes
    temperature=0.8,        # More creative
    top_p=0.95,            # Nucleus sampling
)
```

### Add More Data

To add more recipes:
1. Add entries to `indian_recipes_500.json`
2. Re-run `python prepare_data.py`
3. Re-train with `modal run train_modal.py`

## Next Steps

1. **Improve Data Quality**: Add more diverse recipes with dietary restrictions
2. **Add Features**: Support for cook time, difficulty level, nutrition info
3. **Multi-turn Conversations**: Handle follow-up questions and modifications
4. **Recipe Images**: Integrate with image generation for visual recipes
5. **User Feedback Loop**: Collect ratings to improve recommendations

## License

This project uses [NousResearch/Llama-3.2-1B](https://huggingface.co/NousResearch/Llama-3.2-1B), which is openly available under the Llama 3.2 Community License. No special permissions or token required.

## Support

For issues with:
- **Modal**: https://modal.com/docs
- **Transformers**: https://huggingface.co/docs/transformers
- **This project**: Create an issue in the repository

## Acknowledgments

- Dataset: 500 Indian recipes (curated)
- Model: Meta's Llama 3.2 3B
- Fine-tuning: QLoRA method by Dettmers et al.
- Platform: Modal.com for GPU infrastructure

