# SFT Data Generation Project Structure

## 📁 File Overview

```
rl-data/
├── 🔧 Core Scripts
│   ├── generate_sft.py          # Main data generation script
│   ├── test_sft_generator.py    # Configuration validator
│   └── validate_sft_data.py     # Output data validator
│
├── ⚙️ Configuration
│   ├── sft_config.toml           # Main configuration file
│   └── data.toml                 # RL training config (existing)
│
├── 📦 Dependencies
│   ├── requirements_sft.txt      # SFT generation dependencies
│   └── convert.py                # RL data converter (existing)
│
├── 📖 Documentation
│   ├── QUICKSTART.md             # Quick start guide
│   ├── README_SFT.md             # Detailed documentation
│   ├── API_EXAMPLES.md           # API endpoint configuration examples
│   └── PROJECT_STRUCTURE.md      # This file
│
└── 📊 Data (to be generated)
    ├── data/mvtec.jsonl          # Input: MVTec annotations
    └── data/mvtec_sft.jsonl      # Output: ShareGPT format
```

## 🔧 Core Scripts

### `generate_sft.py`
**Purpose**: Generate SFT training data using OpenAI Vision API

**Key Features**:
- Reads MVTec JSONL annotations
- Calls GPT-4V to generate visual reasoning
- Extracts bounding boxes for defects
- Outputs ShareGPT format data
- Automatic resume from interruption
- Rich progress bars and logging

**Usage**:
```bash
python generate_sft.py
```

**Main Classes**:
- `SFTDataGenerator`: Main generator class
  - `call_vision_api()`: OpenAI API calls
  - `parse_model_response()`: Response parsing
  - `build_assistant_response()`: Format assembly
  - `generate_all()`: Batch processing

### `test_sft_generator.py`
**Purpose**: Validate configuration before running

**Checks**:
- ✓ All dependencies installed
- ✓ Configuration file valid
- ✓ API key set
- ✓ Dataset path exists
- ✓ Input file readable
- ✓ Data statistics

**Usage**:
```bash
python test_sft_generator.py
```

### `validate_sft_data.py`
**Purpose**: Validate generated data quality

**Checks**:
- ✓ ShareGPT format correctness
- ✓ Required fields present
- ✓ Tag structure valid
- ✓ Bounding box format correct
- ✓ Statistics and distribution

**Usage**:
```bash
python validate_sft_data.py data/mvtec_sft.jsonl
```

## ⚙️ Configuration

### `sft_config.toml`
Main configuration file with settings:

```toml
api_key = "sk-..."              # OpenAI API key
dataset_root = "/path/to/data"  # Dataset location
input = "data/mvtec.jsonl"      # Input file
output = "data/mvtec_sft.jsonl" # Output file
model = "gpt-4o"                # Model selection
limit = 10                      # Optional: limit for testing
resume = true                   # Resume capability
```

## 📊 Data Flow

```
┌─────────────────┐
│ mvtec.jsonl     │  Input: MVTec annotations
│ (1823 items)    │  - filename, clsname, label, label_name
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ generate_sft.py │  Process each item:
│                 │  1. Load image
│                 │  2. Call GPT-4V
│                 │  3. Parse response
│                 │  4. Format output
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ mvtec_sft.jsonl │  Output: ShareGPT format
│                 │  - conversations
│                 │  - image path
│                 │  - metadata
└─────────────────┘
```

## 📖 Documentation

### `QUICKSTART.md`
3-step quick start guide for new users

### `README_SFT.md`
Comprehensive documentation including:
- Features overview
- Installation instructions
- Configuration guide
- Usage examples
- Output format specification
- Cost estimation
- Troubleshooting
- Development tips

### `API_EXAMPLES.md`
API endpoint configuration examples for:
- Official OpenAI API
- Proxy services
- Azure OpenAI
- Local LLM services
- Chinese providers
- Testing and development setups
- Troubleshooting guide

### `PROJECT_STRUCTURE.md`
This file - complete project structure and file descriptions

## 🚀 Workflow

### 1. Setup Phase
```bash
# Install dependencies
pip install -r requirements_sft.txt

# Configure
vim sft_config.toml

# Test configuration
python test_sft_generator.py
```

### 2. Generation Phase
```bash
# Test run (10 samples)
python generate_sft.py  # with limit=10 in config

# Full run (all samples)
python generate_sft.py  # with limit removed
```

### 3. Validation Phase
```bash
# Validate output
python validate_sft_data.py

# Inspect examples
python validate_sft_data.py data/mvtec_sft.jsonl
```

## 📋 Output Format

Each line in `mvtec_sft.jsonl`:

```json
{
  "conversations": [
    {
      "from": "human",
      "value": "<image>\nAnalyze this image..."
    },
    {
      "from": "gpt",
      "value": "<think>...</think>\n<location>...</location>\n<type>...</type>\n<answer>...</answer>"
    }
  ],
  "image": "bottle/test/broken_large/000.png",
  "metadata": {
    "clsname": "bottle",
    "label": 1,
    "label_name": "broken_large"
  }
}
```

## 💡 Key Features

### Resume Capability
If interrupted, the script automatically:
- Reads existing output file
- Skips already processed items
- Continues from where it stopped

### Error Handling
- Automatic retry with exponential backoff
- Graceful failure handling
- Detailed error logging
- Progress tracking

### Validation
- Pre-generation: config validation
- Post-generation: output validation
- Format checking
- Statistics generation

## 🔄 Integration with RL Training

```
SFT Data Generation → SFT Training → RL Training
     (this tool)      (your model)   (convert.py)
```

The generated data can be used to:
1. Pre-train the model (SFT phase)
2. Warm up before RL training
3. Provide baseline for comparison

## 📞 Support

For issues or questions:
1. Check `README_SFT.md` for detailed docs
2. Run `test_sft_generator.py` for diagnostics
3. Use `validate_sft_data.py` to check output

## 📝 Notes

- Estimated cost: ~$18-55 for full dataset
- Recommended model: GPT-4o
- Processing time: ~30-60 minutes for full dataset
- Output size: ~5-10MB for full dataset

