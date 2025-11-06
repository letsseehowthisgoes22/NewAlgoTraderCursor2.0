# LLM-Native Integration Setup (Simplified API Keys)

This guide shows how to use LLM providers with built-in integrations to avoid managing multiple separate API keys.

## Option 1: Grok API (xAI) - Built-in Twitter Access

### Benefits:
- ✅ **No Twitter API key needed** - Grok has native Twitter/X access
- ✅ Can query Twitter directly in prompts
- ✅ Real-time Twitter data access

### Setup Steps:

1. **Get Grok API Key:**
   - Go to: https://x.ai/api
   - Sign up for xAI API access
   - Get your API key from the dashboard

2. **Configure in config.json:**
```json
{
  "llm": {
    "provider": "grok",
    "model": "grok-beta"
  },
  "api_keys": {
    "grok": "your-grok-api-key-here"
  }
}
```

3. **How It Works:**
   - The Sentiment Analyst agent will automatically use Grok's Twitter access
   - You can query Twitter in prompts like: "Search Twitter for recent mentions of $SPY"
   - No separate Twitter API setup needed

### Cost:
- Check xAI pricing at https://x.ai/pricing

---

## Option 2: Claude API with Connections

### Benefits:
- ✅ **Connect to multiple services** through Claude
- ✅ Can connect Reddit, Twitter, databases, etc.
- ✅ Single API key for multiple data sources

### Setup Steps:

1. **Get Anthropic API Key:**
   - Go to: https://console.anthropic.com/
   - Sign up and get your API key

2. **Set Up Claude Connections:**
   - In Anthropic Console, go to "Connections"
   - Add connections for:
     - Reddit (if available)
     - Twitter/X (if available)
     - Other data sources you need
   - Each connection gets a connection ID

3. **Configure in config.json:**
```json
{
  "llm": {
    "provider": "anthropic",
    "model": "claude-sonnet-4"
  },
  "api_keys": {
    "anthropic": "your-anthropic-api-key-here",
    "anthropic_connections": [
      "connection-id-1",
      "connection-id-2"
    ]
  }
}
```

4. **How It Works:**
   - Agents can access connected services through Claude
   - Example: "Query Reddit for posts about $SPY in r/stocks"
   - Claude handles the API calls to connected services

### Cost:
- Claude API: ~$3-15 per million tokens
- Connections may have additional costs

---

## Option 3: OpenAI with Function Calling

### Benefits:
- ✅ Can use OpenAI's function calling for structured data
- ✅ Access to GPT-4o with vision for chart analysis

### Setup Steps:

1. **Get OpenAI API Key:**
   - Go to: https://platform.openai.com/api-keys
   - Create an API key

2. **Configure in config.json:**
```json
{
  "llm": {
    "provider": "openai",
    "model": "gpt-4o"
  },
  "api_keys": {
    "openai": "sk-your-openai-key-here"
  }
}
```

3. **Note:**
   - OpenAI doesn't have built-in Twitter/Reddit access
   - You'd still need separate API keys for those
   - But GPT-4o is excellent for analysis and chart reading

---

## Quick Comparison

| Provider | Twitter Access | Reddit Access | Other Services | Cost |
|----------|---------------|---------------|----------------|------|
| **Grok** | ✅ Built-in | ❌ No | ❌ No | Check xAI |
| **Claude + Connections** | ✅ Via Connection | ✅ Via Connection | ✅ Multiple | ~$3-15/M tokens |
| **OpenAI** | ❌ No | ❌ No | ❌ No | ~$3-15/M tokens |

---

## Recommended Setup

### For Maximum Simplicity:
1. **Use Grok** for Twitter sentiment (no Twitter API needed)
2. **Use Claude with Connections** for Reddit and other sources
3. **Or use Claude** for everything if Connections support all your needs

### Configuration Example (Grok + Claude):
```json
{
  "llm": {
    "provider": "anthropic",
    "model": "claude-sonnet-4"
  },
  "api_keys": {
    "anthropic": "sk-ant-...",
    "grok": "xai-...",
    "anthropic_connections": ["reddit-conn-id"]
  },
  "agents": {
    "sentiment_analyst": {
      "use_grok_for_twitter": true,
      "use_claude_for_reddit": true
    }
  }
}
```

---

## What You Still Need

Even with LLM-native integrations, you may still need:

- **IBKR Account** - For trading execution (required)
- **Options Data** - ThetaData or IBKR's data (for accurate pricing)
- **GEX Data** - SpotGamma/Tanuki (for 0DTE strategies)
- **News APIs** - Finnhub (free tier available) or Benzinga

But you can **eliminate**:
- ❌ Twitter API key (use Grok)
- ❌ Reddit API credentials (use Claude Connections)
- ❌ Potentially other services (if Claude Connections supports them)

---

## Testing Your Setup

After configuring, test with:

```python
from utils.llm_provider import LLMProvider
from config.config import Config

config = Config()
llm = LLMProvider({
    'api_keys': config.get('api_keys', {}),
    'llm': config.get('llm', {})
})

# Test Grok with Twitter
response = await llm.call(
    "Search Twitter for recent mentions of $SPY and summarize sentiment",
    provider='grok'
)

# Test Claude with Connections
response = await llm.call(
    "Query Reddit for posts about $SPY in r/stocks",
    provider='anthropic'
)
```

---

## Need Help?

- **Grok API Docs**: https://docs.x.ai/
- **Claude Connections**: https://docs.anthropic.com/claude/docs/connections
- **OpenAI Docs**: https://platform.openai.com/docs

