"""
Validation script to check if everything is set up correctly before training.
"""
import sys
import subprocess
from pathlib import Path


def check_python_version():
    """Check if Python version is compatible."""
    print("Checking Python version...")
    version = sys.version_info
    if version.major == 3 and version.minor >= 11:
        print(f"  ✓ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"  ✗ Python {version.major}.{version.minor}.{version.micro} (requires 3.11+)")
        return False


def check_dependencies():
    """Check if required packages are installed."""
    print("\nChecking dependencies...")
    required = [
        "modal",
        "transformers",
        "torch",
        "peft",
        "datasets",
    ]
    
    all_installed = True
    for package in required:
        try:
            __import__(package)
            print(f"  ✓ {package}")
        except ImportError:
            print(f"  ✗ {package} (not installed)")
            all_installed = False
    
    return all_installed


def check_data_files():
    """Check if training data files exist."""
    print("\nChecking training data...")
    files = ["train_data.jsonl", "val_data.jsonl"]
    
    all_exist = True
    for file in files:
        if Path(file).exists():
            size = Path(file).stat().st_size / 1024  # KB
            print(f"  ✓ {file} ({size:.1f} KB)")
        else:
            print(f"  ✗ {file} (missing)")
            all_exist = False
    
    return all_exist


def check_modal_auth():
    """Check if Modal is authenticated."""
    print("\nChecking Modal authentication...")
    try:
        result = subprocess.run(
            ["modal", "token", "show"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            print("  ✓ Modal authenticated")
            return True
        else:
            print("  ✗ Modal not authenticated")
            print("    Run: modal token new")
            return False
    except FileNotFoundError:
        print("  ✗ Modal CLI not found")
        print("    Run: pip install modal")
        return False
    except Exception as e:
        print(f"  ✗ Error checking Modal: {e}")
        return False


def check_model_info():
    """Show model information."""
    print("\nModel Information:")
    print("  ✓ Using NousResearch/Llama-3.2-1B")
    print("  ✓ No Hugging Face token required (open model)")
    print("  ✓ No license acceptance needed")
    return True


def main():
    """Run all validation checks."""
    print("="*80)
    print("Indian Recipe LLM - Setup Validation")
    print("="*80 + "\n")
    
    checks = [
        ("Python version", check_python_version()),
        ("Dependencies", check_dependencies()),
        ("Training data", check_data_files()),
        ("Modal authentication", check_modal_auth()),
        ("Model info", check_model_info()),
    ]
    
    print("\n" + "="*80)
    print("Summary")
    print("="*80)
    
    all_passed = all(result for _, result in checks)
    
    if all_passed:
        print("\n✓ All checks passed! You're ready to start training.")
        print("\nNext steps:")
        print("  1. modal run train_modal.py        # Start training")
        print("  2. modal deploy deploy_modal.py    # Deploy the model")
        print("  3. python test_api.py <API_URL>    # Test the API")
    else:
        print("\n✗ Some checks failed. Please fix the issues above.")
        print("\nQuick setup:")
        print("  1. pip install -r requirements.txt")
        print("  2. python prepare_data.py")
        print("  3. modal token new")
    
    print("\n" + "="*80 + "\n")
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())

