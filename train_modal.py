"""
Modal script for fine-tuning Llama 3.2 3B with QLoRA on Indian recipes.
This script runs the training on Modal's GPU infrastructure.
"""
import modal
from pathlib import Path

# Define Modal app
app = modal.App("indian-recipe-llm-training")

# Create a Modal volume for persistent storage
volume = modal.Volume.from_name("recipe-model-vol", create_if_missing=True)

# Define the container image with all dependencies
image = (
    modal.Image.debian_slim(python_version="3.11")
    .pip_install(
        "numpy<2.0",  # Pin to 1.x to avoid compatibility issues
        "pyarrow==14.0.1",  # Specific compatible version
    )
    .pip_install(
        "torch==2.1.2",
        "transformers==4.45.0",  # Updated to support Llama 3.2 models
        "peft==0.13.0",  # Updated for compatibility
        "bitsandbytes==0.44.1",  # Updated version
        "accelerate==0.34.0",  # Updated for better compatibility
        "datasets==2.16.0",
        "scipy",
        "sentencepiece",
        "protobuf",
        "trl==0.11.0",  # Updated version
    )
    .add_local_file("train_data.jsonl", remote_path="/root/train_data.jsonl")
    .add_local_file("val_data.jsonl", remote_path="/root/val_data.jsonl")
)

# Training configuration
VOLUME_PATH = "/vol"
MODEL_NAME = "NousResearch/Llama-3.2-1B"  # Open model, no token required
OUTPUT_DIR = f"{VOLUME_PATH}/llama-recipe-model"


@app.function(
    image=image,
    gpu="A10G",  # A10G is cost-effective for this task
    volumes={VOLUME_PATH: volume},
    timeout=7200,  # 2 hour timeout
    # No secrets needed - using open model NousResearch/Llama-3.2-1B
)
def train_model():
    """Fine-tune Llama model with QLoRA on recipe data."""
    import torch
    from transformers import (
        AutoModelForCausalLM,
        AutoTokenizer,
        TrainingArguments,
        BitsAndBytesConfig,
    )
    from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
    from datasets import load_dataset
    from trl import SFTTrainer
    
    print("="*80)
    print("Starting Indian Recipe LLM Training with QLoRA")
    print("="*80)
    
    # Load tokenizer
    print(f"\nLoading tokenizer: {MODEL_NAME}")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME, trust_remote_code=True)
    tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "right"
    
    # Configure 4-bit quantization for QLoRA
    print("\nConfiguring 4-bit quantization...")
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.float16,
        bnb_4bit_use_double_quant=True,
    )
    
    # Load model in 4-bit
    print(f"Loading model in 4-bit: {MODEL_NAME}")
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_NAME,
        quantization_config=bnb_config,
        device_map="auto",
        trust_remote_code=True,
    )
    
    # Prepare model for k-bit training
    model = prepare_model_for_kbit_training(model)
    
    # Configure LoRA
    print("\nConfiguring LoRA adapters...")
    lora_config = LoraConfig(
        r=16,  # Rank
        lora_alpha=32,  # Alpha scaling
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],  # Which layers to adapt
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
    )
    
    # Apply LoRA to model
    model = get_peft_model(model, lora_config)
    model.print_trainable_parameters()
    
    # Load training data
    print("\nLoading training dataset...")
    dataset = load_dataset("json", data_files={
        "train": "/root/train_data.jsonl",
        "validation": "/root/val_data.jsonl"
    })
    
    print(f"Train samples: {len(dataset['train'])}")
    print(f"Validation samples: {len(dataset['validation'])}")
    
    # Format data for training
    def format_prompt(example):
        """Format instruction and output into a single prompt."""
        prompt = f"""### Instruction:
{example['instruction']}

### Response:
{example['output']}"""
        return {"text": prompt}
    
    dataset = dataset.map(format_prompt)
    
    # Training arguments
    print("\nSetting up training configuration...")
    training_args = TrainingArguments(
        output_dir=OUTPUT_DIR,
        num_train_epochs=7,  # Increased from 3 for better learning (7 is optimal)
        per_device_train_batch_size=4,
        gradient_accumulation_steps=4,
        learning_rate=2e-4,
        fp16=True,
        save_strategy="epoch",
        logging_steps=10,
        evaluation_strategy="epoch",
        warmup_steps=50,
        save_total_limit=2,
        report_to="none",
    )
    
    # Initialize trainer
    print("\nInitializing SFT Trainer...")
    trainer = SFTTrainer(
        model=model,
        train_dataset=dataset["train"],
        eval_dataset=dataset["validation"],
        peft_config=lora_config,
        dataset_text_field="text",
        max_seq_length=512,
        tokenizer=tokenizer,
        args=training_args,
    )
    
    # Start training
    print("\n" + "="*80)
    print("Starting training...")
    print("="*80 + "\n")
    trainer.train()
    
    # Save final model
    print("\nSaving final model and adapters...")
    trainer.save_model(OUTPUT_DIR)
    tokenizer.save_pretrained(OUTPUT_DIR)
    
    # Commit volume changes
    volume.commit()
    
    print("\n" + "="*80)
    print("Training complete! Model saved to Modal volume.")
    print("="*80)
    
    return "Training completed successfully!"




@app.local_entrypoint()
def main():
    """Main entry point for training."""
    import subprocess
    import sys
    from pathlib import Path
    
    print("="*80)
    print("Indian Recipe LLM Training Pipeline")
    print("="*80)
    
    # Check if data files exist
    data_files = ["train_data.jsonl", "val_data.jsonl"]
    missing_files = [f for f in data_files if not Path(f).exists()]
    
    if missing_files:
        print("\nStep 1: Preparing training data...")
        result = subprocess.run([sys.executable, "prepare_data.py"], check=True)
    else:
        print("\nStep 1: Training data already prepared ✓")
        for file in data_files:
            size = Path(file).stat().st_size / 1024
            print(f"  - {file} ({size:.1f} KB)")
    
    print("\nStep 2: Starting training on Modal GPU...")
    print("This will take approximately 20-30 minutes...")
    print("Data files will be automatically mounted in the container.")
    print("-"*80)
    
    result = train_model.remote()
    
    print("\n" + "="*80)
    print(result)
    print("="*80)


if __name__ == "__main__":
    main()

