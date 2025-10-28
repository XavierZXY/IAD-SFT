# Quick Start Guide

Generate SFT training data in 3 steps:

## Step 1: Install Dependencies

```bash
cd rl-data
pip install -r requirements_sft.txt
```

## Step 2: Configure

Edit `sft_config.toml`:

```toml
# Set your OpenAI API key
api_key = "sk-proj-..."

# Set the path to your MVTec dataset
dataset_root = "/path/to/your/mvtec"

# (Optional) Customize API endpoint if using proxy/compatible service
api_url = "https://api.openai.com/v1/chat/completions"

# For testing, uncomment and set a small limit
# limit = 10
```

**Note**: The `api_url` parameter is optional. You can:
- Leave it as default for OpenAI official API
- Change it to use a proxy service
- Point it to Azure OpenAI or other compatible endpoints

## Step 3: Test Configuration

```bash
python test_sft_generator.py
```

This will check:
- ✓ All dependencies installed
- ✓ Configuration file valid
- ✓ API key set
- ✓ Dataset path exists
- ✓ Input file readable

## Step 4: Generate Data

### Test Run (10 samples)
```bash
# Edit sft_config.toml: set limit = 10
python generate_sft.py
```

### Full Run (all 1823 samples)
```bash
# Edit sft_config.toml: remove or comment out 'limit'
python generate_sft.py
```

## Output

Generated data will be saved to `data/mvtec_sft.jsonl` in ShareGPT format:

```json
{
  "conversations": [...],
  "image": "bottle/test/broken_large/000.png",
  "metadata": {...}
}
```

## Resume from Interruption

If the process is interrupted, simply run again:
```bash
python generate_sft.py
```

The script automatically skips already processed images.

## Cost Estimation

- **Test run (10 samples)**: ~$0.10-0.30
- **Full dataset (1823 samples)**: ~$18-55
- **Model**: GPT-4o (recommended)
- **Lower cost option**: Change `model = "gpt-4o-mini"` in config

## Troubleshooting

### "API key not found"
→ Set `api_key` in `sft_config.toml`

### "Image not found"
→ Check `dataset_root` path matches your MVTec location

### "Rate limit exceeded"
→ Script has auto-retry, just wait. Or use higher tier API key.

## Next Steps

After generation:
1. Validate output with sample inspection
2. Use the data for SFT training
3. The trained model can then be used for RL training

## Support

See `README_SFT.md` for detailed documentation.

