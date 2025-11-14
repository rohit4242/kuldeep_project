"""
Test script for the deployed Indian Recipe LLM API.
"""
import requests
import json


def get_user_input():
    """Get recipe preferences from user input."""
    print("="*80)
    print("Indian Recipe Finder")
    print("="*80)
    print()
    
    # Get ingredients
    print("Enter ingredients you have (comma-separated):")
    print("Example: potato, tomato, onion, cabbage")
    ingredients_input = input("Ingredients: ").strip()
    ingredients = [ing.strip() for ing in ingredients_input.split(",") if ing.strip()]
    
    if not ingredients:
        print("⚠️  No ingredients provided, using example ingredients")
        ingredients = ["potato", "tomato", "onion"]
    
    print()
    
    # Get cuisine
    print("Select cuisine:")
    print("  1. Indian")
    print("  2. Punjabi")
    print("  3. South Indian")
    print("  4. Bengali")
    print("  5. Mughlai")
    print("  6. Other (specify)")
    cuisine_choice = input("Choice (1-6) [default: 1]: ").strip() or "1"
    
    cuisine_map = {
        "1": "Indian",
        "2": "Punjabi",
        "3": "South Indian",
        "4": "Bengali",
        "5": "Mughlai",
        "6": input("Enter cuisine name: ").strip() or "Indian"
    }
    cuisine = cuisine_map.get(cuisine_choice, "Indian")
    
    print()
    
    # Get meal type
    print("Select meal type:")
    print("  1. Breakfast")
    print("  2. Lunch")
    print("  3. Dinner")
    meal_choice = input("Choice (1-3) [default: 2]: ").strip() or "2"
    
    meal_map = {
        "1": "breakfast",
        "2": "lunch",
        "3": "dinner"
    }
    meal_type = meal_map.get(meal_choice, "lunch")
    
    print()
    
    # Get diet preference
    print("Select diet preference:")
    print("  1. Vegetarian (veg)")
    print("  2. Non-vegetarian (non-veg)")
    diet_choice = input("Choice (1-2) [default: 1]: ").strip() or "1"
    
    diet_map = {
        "1": "veg",
        "2": "non-veg"
    }
    diet = diet_map.get(diet_choice, "veg")
    
    return {
        "ingredients": ingredients,
        "cuisine": cuisine,
        "mealType": meal_type,
        "diet": diet
    }


def test_api(api_url: str):
    """Test the deployed API with user input."""
    
    # Get user input
    user_request = get_user_input()
    
    print("\n" + "="*80)
    print("Searching for recipes...")
    print("="*80)
    print(f"\nRequest: {json.dumps(user_request, indent=2)}")
    print(f"\n⏳ Generating recipes (this may take 10-30 seconds for first request)...\n")
    
    try:
        response = requests.post(
            f"{api_url}/generate-recipe",
            json=user_request,
            timeout=60  # Increased timeout for cold start
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✓ Success!")
            
            # Display multiple recipes
            recipes = result.get('recipes', [])
            total = result.get('totalRecipes', 0)
            print(f"\n🍽️  Found {total} recipe(s):\n")
            
            for idx, recipe in enumerate(recipes, 1):
                print(f"{'='*70}")
                print(f"  Recipe {idx}: {recipe.get('recipeName', 'N/A')}")
                print(f"{'='*70}")
                print(f"  📊 Calories: {recipe.get('calories', 'N/A')} calories")
                print(f"\n  📝 Steps:")
                for i, step in enumerate(recipe.get('steps', []), 1):
                    print(f"     {i}. {step}")
                print()
        else:
            print(f"\n✗ Failed with status code: {response.status_code}")
            print(f"Response: {response.text}")
    
    except requests.exceptions.Timeout:
        print("\n✗ Request timed out")
        print("   The model may still be loading (cold start takes ~20-30 seconds)")
        print("   Please try again in a moment.")
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
    
    # Optional: Test health check
    print(f"\n{'='*70}")
    print("Testing Health Check")
    print(f"{'='*70}")
    try:
        response = requests.get(f"{api_url}/health-check", timeout=10)
        if response.status_code == 200:
            print("✓ API is healthy!")
        else:
            print(f"⚠️  Health check returned: {response.status_code}")
    except Exception as e:
        print(f"⚠️  Health check error: {str(e)}")
    
    print(f"\n{'='*70}")
    print("Thank you for using Indian Recipe Finder! 🍛")
    print(f"{'='*70}\n")


def test_local():
    """Test with example data (without actual API call)."""
    print("="*80)
    print("Local Test - Example Output Format (Multiple Recipes)")
    print("="*80)
    
    example_response = {
        "recipes": [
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
            },
            {
                "recipeName": "Aloo Gobi (Potato and Cabbage Dry Curry)",
                "steps": [
                    "Heat oil and add cumin seeds.",
                    "Add diced potatoes and cook until slightly golden.",
                    "Add chopped cabbage, turmeric, and spices.",
                    "Cook covered until vegetables are tender.",
                    "Garnish with coriander leaves."
                ],
                "calories": "380"
            },
            {
                "recipeName": "Mixed Vegetable Sabzi",
                "steps": [
                    "Chop all vegetables into uniform pieces.",
                    "Heat oil in a pan with mustard seeds.",
                    "Add vegetables and stir-fry.",
                    "Add spices and cook until done.",
                    "Serve hot with roti."
                ],
                "calories": "320"
            }
        ],
        "totalRecipes": 3
    }
    
    print(f"\nFound {example_response['totalRecipes']} recipes:\n")
    for idx, recipe in enumerate(example_response['recipes'], 1):
        print(f"{'='*60}")
        print(f"Recipe {idx}: {recipe['recipeName']}")
        print(f"{'='*60}")
        print(f"Calories: {recipe['calories']} calories")
        print(f"\nSteps:")
        for i, step in enumerate(recipe['steps'], 1):
            print(f"  {i}. {step}")
        print()
    print("="*80)


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        # Test deployed API with user input
        api_url = sys.argv[1]
        test_api(api_url)
    else:
        # Show usage
        print("="*70)
        print("Indian Recipe LLM - API Test Script")
        print("="*70)
        print("\nUsage: python test_api.py <API_URL>")
        print("\nExample:")
        print("  python test_api.py https://your-app.modal.run")
        print("\nThe script will prompt you to enter:")
        print("  • Ingredients you have")
        print("  • Cuisine preference")
        print("  • Meal type (breakfast/lunch/dinner)")
        print("  • Diet preference (veg/non-veg)")
        print("\nThen it will generate 3 recipe suggestions for you!")
        print("\n" + "="*70)
        print("\nShowing local example output format:\n")
        test_local()

