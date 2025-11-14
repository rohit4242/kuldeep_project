# Quick Start Guide

Get your Indian Recipe LLM up and running in 5 steps!

## Prerequisites

- Python 3.11 or higher
- Modal.com account (sign up at https://modal.com)

**No Hugging Face token needed!** We're using the open [NousResearch/Llama-3.2-1B](https://huggingface.co/NousResearch/Llama-3.2-1B) model.

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Setup Modal

### Option A: Automated Setup (Recommended)

**Windows:**
```bash
setup_modal.bat
```

**Linux/Mac:**
```bash
chmod +x setup_modal.sh
./setup_modal.sh
```

### Option B: Manual Setup

```bash
# Install Modal
pip install modal

# Authenticate
modal token new
```

**That's it!** No Hugging Face token or secrets needed.

## Step 3: Prepare Training Data

```bash
python prepare_data.py
```

This converts `indian_recipes_500.json` into training format and creates:
- `train_data.jsonl` (436 recipes)
- `val_data.jsonl` (49 recipes)

## Step 4: Validate Setup

```bash
python validate_setup.py
```

This checks:
- Python version
- Installed packages
- Training data files
- Modal authentication
- Model information

**Fix any issues before proceeding!**

## Step 5: Train the Model

```bash
modal run train_modal.py
```

**Training details:**
- Duration: 20-30 minutes
- Cost: ~$0.50-$1.00 (A10G GPU)
- Model: NousResearch/Llama-3.2-1B (1B parameters - fast and efficient!)
- Output: Model adapters saved to Modal volume

**What happens during training:**
1. Data is uploaded to Modal
2. Container is built with dependencies
3. Model is downloaded and loaded in 4-bit
4. QLoRA fine-tuning runs for 3 epochs
5. Adapters are saved to persistent volume

**Monitor training:**
- Watch the console for progress
- Training loss should decrease
- Validation metrics are shown after each epoch

## Step 6: Deploy the Model

```bash
modal deploy deploy_modal.py
```

**After deployment, you'll get:**
- API endpoint URL (save this!)
- Example: `https://your-app--generate-recipe-endpoint.modal.run`

**The API will:**
- Auto-scale from 0 to N instances
- Start on first request (cold start ~10-20s)
- Stay warm for 5 minutes after last request

## Step 7: Test the API

```bash
python test_api.py <YOUR_API_URL>
```

Example:
```bash
python test_api.py https://your-app--generate-recipe-endpoint.modal.run
```

**Expected output:**
```json
{
  "recipeName": "Cabbage Kofta Curry",
  "steps": [
    "Grate cabbage and squeeze out excess water.",
    "Mix with gram flour, ginger, garlic, and spices.",
    ...
  ],
  "calories": "450"
}
```

## Using the API

### Python Example

```python
import requests

response = requests.post(
    "YOUR_API_URL/generate-recipe",
    json={
        "ingredients": ["potato", "tomato", "onion", "cabbage"],
        "cuisine": "Indian",
        "mealType": "Dinner",
        "diet": "veg"
    }
)

recipe = response.json()
print(f"Recipe: {recipe['recipeName']}")
```

### cURL Example

```bash
curl -X POST YOUR_API_URL/generate-recipe \
  -H "Content-Type: application/json" \
  -d '{
    "ingredients": ["rice", "lentils", "turmeric"],
    "cuisine": "South Indian",
    "mealType": "lunch",
    "diet": "veg"
  }'
```

## Troubleshooting

### "Modal not authenticated"
```bash
modal token new
```

### "Model download fails"
- Check your internet connection
- Modal will automatically download NousResearch/Llama-3.2-1B (no token needed)
- Retry if download is interrupted

### API timeout on first request
- First request triggers cold start (~10-20s)
- Subsequent requests are fast (2-5s)

### Out of memory during training
Edit `train_modal.py`:
```python
per_device_train_batch_size=2,  # Reduce from 4
gradient_accumulation_steps=8,  # Increase from 4
```

## Cost Breakdown

### Training (One-time)
- A10G GPU: ~$1.10/hour
- Training time: 0.3-0.5 hour (1B model is faster!)
- **Total: $0.33-$0.55**

### Inference (Ongoing)
- A10G GPU: ~$1.10/hour
- Auto-scales to zero when idle
- ~$0.01-$0.05 per 100 requests
- **Monthly: Varies by usage**

### Optimization Tips
1. **Reduce idle timeout** if cost is a concern:
   ```python
   container_idle_timeout=60  # 1 minute instead of 5
   ```

2. **Use smaller GPU** for inference:
   ```python
   gpu="T4"  # Cheaper but slower
   ```

3. **Batch requests** when possible

## Next Steps

### Improve the Model
1. **Add more data**: Expand `indian_recipes_500.json`
2. **Train longer**: Increase epochs in `train_modal.py`
3. **Adjust parameters**: Tune temperature, top_p for generation

### Integrate with Your App
1. **Frontend**: Build a recipe search UI
2. **Backend**: Integrate API into your meal planner
3. **Mobile**: Create a recipe suggestion app

### Advanced Features
1. **Add images**: Integrate with DALL-E or Stable Diffusion
2. **Nutritional info**: Calculate detailed nutrition facts
3. **Shopping lists**: Generate ingredient shopping lists
4. **Meal planning**: Weekly meal plan generation

## Getting Help

- **Modal docs**: https://modal.com/docs
- **Transformers**: https://huggingface.co/docs/transformers
- **This project**: Check README.md for detailed info

## Success Checklist

- [ ] Dependencies installed
- [ ] Modal authenticated
- [ ] Training data prepared
- [ ] Validation passed
- [ ] Model trained on Modal
- [ ] API deployed
- [ ] API tested successfully
- [ ] First recipe generated! 🎉

## Why NousResearch/Llama-3.2-1B?

✅ **No Token Required**: No Hugging Face account or token needed
✅ **No License**: No need to accept Meta's license agreement  
✅ **Faster**: 1B model trains faster than 3B (20-30 mins vs 40-60 mins)
✅ **Cheaper**: Lower training costs ($0.33-$0.55 vs $0.55-$1.10)
✅ **Open**: Fully open model from NousResearch
✅ **Capable**: Still excellent for recipe generation tasks

---

**Congratulations! You now have a working AI-powered Indian recipe generator!**

