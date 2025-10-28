# API Configuration Examples

This document shows how to configure `api_url` for different API providers and scenarios.

## 🌐 Official OpenAI API (Default)

```toml
api_key = "sk-proj-..."
api_url = "https://api.openai.com/v1/chat/completions"
model = "gpt-4o"
```

**When to use:**
- Direct access to OpenAI API
- Best reliability and latest features
- Standard pricing

## 🔄 OpenAI Compatible Proxy Services

### Example: API Forwarding Service

```toml
api_key = "your-proxy-key"
api_url = "https://api.your-proxy.com/v1/chat/completions"
model = "gpt-4o"
```

**When to use:**
- Better network access in restricted regions
- Potentially lower cost
- Batch processing discounts

### Example: Self-hosted Proxy

```toml
api_key = "any-key"
api_url = "http://localhost:8080/v1/chat/completions"
model = "gpt-4o"
```

**When to use:**
- Enterprise internal proxy
- Custom rate limiting
- Request logging and monitoring

## ☁️ Azure OpenAI Service

```toml
api_key = "your-azure-key"
api_url = "https://your-resource.openai.azure.com/openai/deployments/gpt-4o/chat/completions?api-version=2024-02-15-preview"
model = "gpt-4o"  # Should match your deployment name
```

**Important notes:**
- Replace `your-resource` with your Azure resource name
- Replace `gpt-4o` in URL with your deployment name
- API version may vary
- Authentication header format might differ (may need code modification)

## 🏠 Local LLM Services

### Example: vLLM with OpenAI-compatible API

```toml
api_key = "EMPTY"  # Some local services don't check key
api_url = "http://localhost:8000/v1/chat/completions"
model = "your-local-model-name"
```

**When to use:**
- Self-hosted vision models
- Privacy requirements
- Development and testing
- Cost optimization for large volumes

### Example: LM Studio

```toml
api_key = "lm-studio"
api_url = "http://localhost:1234/v1/chat/completions"
model = "local-model"
```

## 🌏 Chinese API Providers

### Example: OpenAI Compatible Service (Generic)

```toml
api_key = "your-key"
api_url = "https://api.your-provider.com/v1/chat/completions"
model = "gpt-4o"
```

**Common providers** (check their documentation for exact URLs):
- Various Chinese cloud providers offer OpenAI-compatible APIs
- Check provider documentation for authentication method
- Some may use different header formats (may need code modification)

## 🔧 Testing and Development

### Mock API for Testing

```toml
api_key = "test"
api_url = "http://localhost:5000/mock/completions"
model = "mock-model"
```

**When to use:**
- Testing data pipeline without API costs
- Development and debugging
- CI/CD pipelines

## 📋 Compatibility Checklist

When using a non-OpenAI endpoint, verify:

✅ **API Format**
- Accepts base64 encoded images
- Supports OpenAI message format
- Returns response in OpenAI format

✅ **Authentication**
- Uses `Authorization: Bearer <key>` header
- Or document custom auth (may need code modification)

✅ **Model Support**
- Supports vision models (image understanding)
- Handles high-resolution images
- Returns structured text responses

✅ **Rate Limits**
- Know your rate limits
- Adjust sleep time in code if needed
- Consider using `limit` parameter for testing

## 🔐 Security Notes

**API Key Management:**
- Never commit `sft_config.toml` with real API keys
- Use environment variables for production
- Rotate keys regularly

**Local vs Remote:**
- Local endpoints: Less security concern
- Remote endpoints: Ensure HTTPS
- Proxy services: Verify trustworthiness

## 🐛 Troubleshooting

### Connection Error
```
Failed to connect to API endpoint
```
**Solutions:**
- Check URL spelling
- Verify network connectivity
- Check firewall settings
- Test with curl first

### Authentication Error
```
401 Unauthorized
```
**Solutions:**
- Verify API key is correct
- Check if key has required permissions
- Some services need custom headers (modify code)

### Format Error
```
Unexpected response format
```
**Solutions:**
- Verify endpoint is OpenAI-compatible
- Check model name is correct
- May need to modify parsing logic in code

## 📝 Custom Modifications

If your API provider has a different format, you may need to modify:

1. **Authentication** (in `call_vision_api` method):
   ```python
   headers = {
       "Authorization": f"Bearer {self.api_key}",
       # Add custom headers here
   }
   ```

2. **Request payload** (in `call_vision_api` method):
   ```python
   payload = {
       "model": self.model,
       # Adjust payload structure if needed
   }
   ```

3. **Response parsing** (in `parse_model_response` method):
   ```python
   # Adjust if response structure differs
   ```

## 💡 Best Practices

1. **Start with official API** to verify everything works
2. **Test with limit=10** before full run
3. **Monitor costs** across different providers
4. **Document your configuration** for team members
5. **Keep backup configs** for different environments

## 📚 Additional Resources

- OpenAI API Documentation: https://platform.openai.com/docs/api-reference
- Azure OpenAI Documentation: https://learn.microsoft.com/en-us/azure/ai-services/openai/
- vLLM OpenAI Server: https://docs.vllm.ai/en/latest/serving/openai_compatible_server.html

