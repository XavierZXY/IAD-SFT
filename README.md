# SFT Data Generation for Visual Defect Detection

Generate high-quality SFT (Supervised Fine-Tuning) training data using OpenAI Vision API for visual defect detection tasks.

## 🎯 Key Features

- 🤖 **GPT-4V Powered**: Leverages OpenAI's vision model for detailed reasoning
- 📍 **Region-Based Localization**: Simple 9-region grid system (easier than bounding boxes)
- 💭 **Detailed Reasoning**: Natural language descriptions in `<think>` tags
- 📦 **ShareGPT Format**: Ready for visual-language model training
- 🔄 **Resume Capability**: Automatic checkpoint and resume
- ⚙️ **Flexible API**: Support for OpenAI, proxies, Azure, and local services
- 📊 **Rich Logging**: Progress bars and detailed statistics

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements_sft.txt
```

### 2. Configure

Edit `src/sft_config.toml`:

```toml
api_key = "sk-proj-..."
dataset_root = "/path/to/mvtec"
model = "gpt-4o"
```

### 3. Generate Data

```bash
# Test with 10 samples first
python src/generate_sft.py  # (set limit=10 in config)

# Full dataset
python src/generate_sft.py  # (remove limit)
```

### 4. Validate

```bash
python src/validate_sft_data.py data/mvtec_sft.jsonl
```

## 📋 Output Format

### Example with Defect

```json
{
  "conversations": [
    {
      "from": "human",
      "value": "<image>\nAnalyze this image for defects..."
    },
    {
      "from": "gpt",
      "value": "<think>\nThis is a glass bottle. Common defects include cracks, chips, and breaks. I can see a large broken area on the upper left portion of the bottle body...\n</think>\n<region>\ntop-left\n</region>\n<type>\nbroken_large\n</type>\n<answer>\nYes. There has been a defect detected.\n</answer>"
    }
  ],
  "image": "bottle/test/broken_large/000.png"
}
```

### Response Structure

```xml
<think>
[Detailed step-by-step reasoning with natural location description]
</think>
<region>
[One of: top-left, top-center, top-right, middle-left, center, 
 middle-right, bottom-left, bottom-center, bottom-right, or N/A]
</region>
<type>
[Defect type (e.g., "crack", "broken_large") or "good"]
</type>
<answer>
[Yes. There has been a defect detected. OR No. There is no defect detected.]
</answer>
```

### 9-Region Grid System

```
┌─────────────┬─────────────┬─────────────┐
│  top-left   │ top-center  │  top-right  │
├─────────────┼─────────────┼─────────────┤
│ middle-left │   center    │middle-right │
├─────────────┼─────────────┼─────────────┤
│bottom-left  │bottom-center│bottom-right │
└─────────────┴─────────────┴─────────────┘
```

## 📁 Project Structure

```
IAD-SFT/
├── src/
│   ├── generate_sft.py       # Main generation script
│   ├── validate_sft_data.py  # Validation tool
│   └── sft_config.toml       # Configuration
├── docs/
│   ├── OUTPUT_FORMAT.md      # Detailed format docs
│   ├── API_EXAMPLES.md       # API configuration examples
│   └── QUICKSTART.md         # Quick start guide
├── examples/
│   └── example_output.jsonl  # Example outputs
├── data/
│   └── mvtec_sft.jsonl       # Generated data (output)
├── CHANGELOG.md              # Version history
├── README.md                 # This file
└── requirements_sft.txt      # Dependencies
```

## 🎨 Why Region Labels?

We use region labels instead of precise bounding boxes because:

1. **Easier for Models**: Simpler target = better learning
2. **Natural Description**: Models describe location naturally in `<think>`
3. **Sufficient Precision**: Knowing the general area is often enough
4. **Better Reasoning**: Focus on understanding rather than coordinate prediction

## 💰 Cost Estimation

- **Model**: GPT-4o
- **Per image**: ~$0.01-0.03
- **Full MVTec (1823 images)**: ~$18-55
- **Tip**: Start with `limit = 10` for testing

## 🔧 Configuration Options

### Basic Config

```toml
api_key = "your-api-key"
dataset_root = "/path/to/mvtec"
input = "rl-data/data/mvtec.jsonl"
output = "data/mvtec_sft.jsonl"
model = "gpt-4o"
```

### API Endpoint Customization

```toml
# Default: OpenAI official
api_url = "https://api.openai.com/v1/chat/completions"

# Proxy service
api_url = "https://your-proxy.com/v1/chat/completions"

# Azure OpenAI
api_url = "https://your-resource.openai.azure.com/..."

# Local service
api_url = "http://localhost:8000/v1/chat/completions"
```

See `docs/API_EXAMPLES.md` for more examples.

### Testing & Development

```toml
# Process only first 10 items
limit = 10

# Disable resume (start fresh)
resume = false
```

## 📊 Dataset Statistics

- **Total samples**: 1,823
- **Object classes**: 15 (bottle, cable, capsule, etc.)
- **Defect types**: ~70 unique types
- **Defect ratio**: ~40% defective, ~60% good

## 🛠️ Advanced Usage

### Resume from Interruption

The script automatically resumes:
```bash
# Interrupted at sample 500
# Simply run again - it will skip first 500
python src/generate_sft.py
```

### Custom Prompts

Edit prompts in `src/generate_sft.py`:
```python
DEFECT_PROMPT = """Your custom prompt..."""
GOOD_PROMPT = """Your custom prompt..."""
```

### Batch Processing

```bash
# Process in batches
# Batch 1: Set limit=500
python src/generate_sft.py

# Batch 2: Update input to skip first 500
# (or use resume feature)
```

## 📖 Documentation

- **[QUICKSTART.md](docs/QUICKSTART.md)**: Get started in 3 steps
- **[OUTPUT_FORMAT.md](docs/OUTPUT_FORMAT.md)**: Detailed format specification
- **[API_EXAMPLES.md](docs/API_EXAMPLES.md)**: API configuration examples
- **[CHANGELOG.md](CHANGELOG.md)**: Version history and migration guide

## 🔍 Validation

```bash
# Validate generated data
python src/validate_sft_data.py data/mvtec_sft.jsonl

# Check for:
# ✓ Format correctness
# ✓ Valid region labels
# ✓ Tag structure
# ✓ Data distribution
# ✓ Examples display
```

## 🐛 Troubleshooting

### API Key Error
```
ERROR: API key not found
```
**Solution**: Set `api_key` in `src/sft_config.toml`

### Image Not Found
```
WARNING: Image not found: /path/to/image.png
```
**Solution**: Check `dataset_root` path in config

### Region Parse Error
```
WARNING: Unexpected region value
```
**Solution**: The model occasionally outputs invalid regions. The script will log and continue.

### Rate Limit
The script has built-in retry logic. If you still hit limits:
- Use higher-tier API key
- Increase sleep time in code
- Process in smaller batches

## 🎓 Training Usage

Use the generated data for:

1. **SFT Pre-training**: Warm up your model before RL
2. **Baseline Model**: Compare against RL-trained models
3. **Reasoning Dataset**: Teach detailed visual analysis
4. **Region Localization**: Train coarse defect localization

## 🔄 Integration with RL

```
SFT Generation → SFT Training → RL Training
  (this tool)    (your model)   (existing pipeline)
```

The SFT phase provides:
- Better initialization for RL
- Structured reasoning ability
- Spatial understanding basics

## 🤝 Contributing

Suggestions for improvement:
- Support for multiple defects per image
- Severity level annotations
- Multi-language reasoning
- Fine-grained region grids (16/25 regions)

## 📄 License

Same as parent project.

## 🙏 Acknowledgments

- MVTec AD Dataset
- OpenAI Vision API
- Rich library for beautiful terminal output

---

**Version**: 2.0.0 (Region-Based)  
**Last Updated**: 2025

For detailed changes, see [CHANGELOG.md](CHANGELOG.md)

