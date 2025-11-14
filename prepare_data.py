"""
Data preparation script for Indian Recipe LLM fine-tuning.
Converts JSON recipes into instruction-tuning format.
"""
import json
import random
from pathlib import Path


def create_instruction_format(recipe_data):
    """Convert a recipe entry into instruction-tuning format."""
    ingredients_str = ", ".join(recipe_data["ingredients"])
    cuisine = recipe_data.get("cuisine", "Indian")
    meal_type = recipe_data.get("mealType", "lunch")
    
    # Determine diet preference from allergies (simplified logic)
    diet = "veg"  # Default to veg for Indian recipes
    
    # Create instruction prompt
    instruction = (
        f"Given ingredients: {ingredients_str}, "
        f"cuisine: {cuisine}, "
        f"mealType: {meal_type}, "
        f"diet: {diet}, "
        f"suggest an Indian recipe."
    )
    
    # Create formatted output
    recipe_name = recipe_data["output"]["name"]
    recipe_steps = recipe_data["output"]["recipe"]
    calories = recipe_data["output"]["calories"]
    
    # Format steps with numbering
    steps_formatted = "\n".join([f"{i+1}. {step}" for i, step in enumerate(recipe_steps)])
    
    output = (
        f"Recipe Name: {recipe_name}\n"
        f"Steps:\n{steps_formatted}\n"
        f"Calories: {calories} calories"
    )
    
    return {
        "instruction": instruction,
        "output": output,
        "input": ""  # Empty for instruction-only format
    }


def prepare_dataset(input_file="indian_recipes_500.json", train_ratio=0.9):
    """
    Load recipes and split into train/validation sets.
    
    Args:
        input_file: Path to input JSON file
        train_ratio: Ratio of data to use for training (default 0.9 = 90%)
    """
    print(f"Loading recipes from {input_file}...")
    with open(input_file, 'r', encoding='utf-8') as f:
        recipes = json.load(f)
    
    print(f"Total recipes loaded: {len(recipes)}")
    
    # Convert to instruction format
    formatted_data = []
    for recipe in recipes:
        try:
            formatted = create_instruction_format(recipe)
            formatted_data.append(formatted)
        except Exception as e:
            print(f"Error processing recipe: {e}")
            continue
    
    print(f"Successfully formatted {len(formatted_data)} recipes")
    
    # Shuffle data for random split
    random.seed(42)
    random.shuffle(formatted_data)
    
    # Split into train and validation
    split_idx = int(len(formatted_data) * train_ratio)
    train_data = formatted_data[:split_idx]
    val_data = formatted_data[split_idx:]
    
    print(f"Train set: {len(train_data)} recipes")
    print(f"Validation set: {len(val_data)} recipes")
    
    # Save as JSONL files
    with open("train_data.jsonl", 'w', encoding='utf-8') as f:
        for item in train_data:
            f.write(json.dumps(item) + '\n')
    
    with open("val_data.jsonl", 'w', encoding='utf-8') as f:
        for item in val_data:
            f.write(json.dumps(item) + '\n')
    
    print("\nData preparation complete!")
    print("Created: train_data.jsonl, val_data.jsonl")
    
    # Print example
    print("\n" + "="*80)
    print("Example training sample:")
    print("="*80)
    print(f"Instruction: {train_data[0]['instruction']}")
    print(f"\nOutput: {train_data[0]['output']}")
    print("="*80)


if __name__ == "__main__":
    prepare_dataset()

