#!/usr/bin/env python3
"""
Test script for SFT data generator.

This script validates the configuration and shows example output.
"""

import json
import sys
from pathlib import Path

try:
    import tomllib
except ImportError:
    try:
        import tomli as tomllib
    except ImportError:
        print("❌ Error: tomli package not installed")
        print("   Install with: pip install tomli")
        sys.exit(1)


def check_dependencies():
    """Check if all required dependencies are installed."""
    print("🔍 Checking dependencies...")
    
    missing = []
    try:
        import requests
        print("  ✓ requests")
    except ImportError:
        missing.append("requests")
        print("  ✗ requests")
    
    try:
        import PIL
        print("  ✓ Pillow")
    except ImportError:
        missing.append("Pillow")
        print("  ✗ Pillow")
    
    try:
        import rich
        print("  ✓ rich")
    except ImportError:
        missing.append("rich")
        print("  ✗ rich")
    
    try:
        import tenacity
        print("  ✓ tenacity")
    except ImportError:
        missing.append("tenacity")
        print("  ✗ tenacity")
    
    if missing:
        print(f"\n❌ Missing dependencies: {', '.join(missing)}")
        print("   Install with: pip install -r requirements_sft.txt")
        return False
    
    print("✓ All dependencies installed\n")
    return True


def check_config():
    """Check if configuration file is valid."""
    print("🔍 Checking configuration...")
    
    config_path = Path("sft_config.toml")
    if not config_path.exists():
        print(f"❌ Configuration file not found: {config_path}")
        print("   Create it from template: cp sft_config.toml.example sft_config.toml")
        return False
    
    try:
        with open(config_path, "rb") as f:
            config = tomllib.load(f)
        print("  ✓ Configuration file loaded")
    except Exception as e:
        print(f"❌ Failed to parse configuration: {e}")
        return False
    
    # Check required fields
    issues = []
    
    api_key = config.get("api_key", "")
    if not api_key or api_key == "your-openai-api-key-here":
        issues.append("API key not set or using placeholder")
    else:
        print(f"  ✓ API key: {api_key[:8]}...")
    
    dataset_root = config.get("dataset_root", "")
    if not dataset_root or dataset_root == "/path/to/mvtec/dataset":
        issues.append("Dataset root not set or using placeholder")
    else:
        root_path = Path(dataset_root)
        if root_path.exists():
            print(f"  ✓ Dataset root: {dataset_root}")
        else:
            issues.append(f"Dataset root does not exist: {dataset_root}")
    
    input_file = config.get("input", "")
    if input_file:
        input_path = Path(input_file)
        if input_path.exists():
            print(f"  ✓ Input file: {input_file}")
        else:
            issues.append(f"Input file does not exist: {input_file}")
    
    model = config.get("model", "gpt-4o")
    print(f"  ℹ Model: {model}")
    
    api_url = config.get("api_url", "https://api.openai.com/v1/chat/completions")
    print(f"  ℹ API URL: {api_url}")
    
    limit = config.get("limit")
    if limit:
        print(f"  ℹ Processing limit: {limit} items")
    else:
        print(f"  ℹ Processing: all items")
    
    if issues:
        print("\n⚠️  Configuration issues:")
        for issue in issues:
            print(f"  - {issue}")
        print("\nPlease update sft_config.toml with correct values")
        return False
    
    print("✓ Configuration valid\n")
    return True


def show_example_output():
    """Show example of expected output format."""
    print("📋 Example output format (ShareGPT):")
    print("=" * 70)
    
    example = {
        "conversations": [
            {
                "from": "human",
                "value": "<image>\nAnalyze this image for defects. If there is no defect, answer 'no'. If there is defect, answer 'yes'.",
            },
            {
                "from": "gpt",
                "value": """<think>
This is a glass bottle. Common defects for glass bottles include cracks, chips, broken areas, and contamination. Looking at this image, I observe a large broken area on the upper left portion of the bottle body. The glass appears to be fractured with irregular edges and missing material.
</think>
<location>
[{"bbox_2d": [120, 80, 280, 240]}]
</location>
<type>
broken_large
</type>
<answer>
Yes. There has been a defect detected.
</answer>""",
            },
        ],
        "image": "bottle/test/broken_large/000.png",
        "metadata": {
            "clsname": "bottle",
            "label": 1,
            "label_name": "broken_large",
        },
    }
    
    print(json.dumps(example, indent=2, ensure_ascii=False))
    print("=" * 70)
    print()


def check_input_file():
    """Check and show statistics of input file."""
    print("🔍 Checking input data...")
    
    try:
        with open("sft_config.toml", "rb") as f:
            config = tomllib.load(f)
        input_file = config.get("input", "data/mvtec.jsonl")
    except:
        input_file = "data/mvtec.jsonl"
    
    input_path = Path(input_file)
    if not input_path.exists():
        print(f"⚠️  Input file not found: {input_file}")
        return
    
    # Read and analyze
    items = []
    with open(input_path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                items.append(json.loads(line))
    
    print(f"  ✓ Total items: {len(items)}")
    
    # Statistics
    defect_count = sum(1 for item in items if item.get("label") == 1)
    good_count = len(items) - defect_count
    
    print(f"  ℹ Good samples: {good_count}")
    print(f"  ℹ Defect samples: {defect_count}")
    
    # Class distribution
    classes = {}
    for item in items:
        clsname = item.get("clsname", "unknown")
        classes[clsname] = classes.get(clsname, 0) + 1
    
    print(f"  ℹ Object classes: {len(classes)}")
    for cls, count in sorted(classes.items()):
        print(f"    - {cls}: {count}")
    
    print()


def main():
    """Main test function."""
    print("=" * 70)
    print("SFT Data Generator - Configuration Test")
    print("=" * 70)
    print()
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Check configuration
    if not check_config():
        sys.exit(1)
    
    # Show example output
    show_example_output()
    
    # Check input file
    check_input_file()
    
    print("✅ All checks passed! Ready to generate SFT data.")
    print()
    print("To start generation:")
    print("  python generate_sft.py")
    print()
    print("For testing with limited data, set 'limit = 10' in sft_config.toml")


if __name__ == "__main__":
    main()

