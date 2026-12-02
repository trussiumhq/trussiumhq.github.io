# Configure Hybrid Cloud and Local Providers

Trussium abstracts AI providers behind a single runtime API so applications and agent harnesses can mix **cloud providers** (OpenAI, Anthropic, Gemini) and **local / self-hosted models** (Ollama, vLLM) without changing client code.

## Built-in OpenAI-compatible configuration

Any provider exposing an OpenAI-compatible `/v1` endpoint can be configured with `ProviderSettings`:

```bash
export TRUSSIUM_PROVIDER__NAME=openai
export TRUSSIUM_PROVIDER__BASE_URL=https://provider.example/v1
export TRUSSIUM_PROVIDER__API_KEY=replace-with-a-secret
```

### Local Ollama

Ollama uses the built-in `ollama` provider name and defaults to the local Ollama endpoint:

```bash
export TRUSSIUM_PROVIDER__NAME=ollama
export TRUSSIUM_PROVIDER__BASE_URL=http://127.0.0.1:11434/v1
```

### Google Gemini (OpenAI-compatible endpoint)

While a dedicated `trussium-provider-gemini` adapter is not yet published, Gemini models can be used through Google's OpenAI-compatible endpoint by configuring `TRUSSIUM_PROVIDER__NAME=openai` with the Gemini OpenAI-compatible base URL and your Gemini API key injected via environment variables or a Kubernetes Secret.

For native Gemini-only features outside the OpenAI-compatible surface, implement a `Provider` + `ChatCapability` adapter following the [Provider Development Guide](runtime/PROVIDER_DEVELOPMENT.md).

## Standalone provider adapters

For providers with non-OpenAI APIs or dedicated capability packages, install and register the standalone adapter explicitly in your runtime composition:

| Provider / Runner | Repository | Capability |
| --- | --- | --- |
| **Anthropic** | [`trussium-provider-anthropic`](https://github.com/trussiumhq/trussium-provider-anthropic) | `ChatCapability` (Messages API + SSE + vision) |
| **Gemini** | [`trussium-provider-gemini`](https://github.com/trussiumhq/trussium-provider-gemini) | `ChatCapability` (Gemini API + vision + tool calls) |
| **vLLM** | [`trussium-provider-vllm`](https://github.com/trussiumhq/trussium-provider-vllm) | `ChatCapability` (self-hosted vLLM + vision) |
| **LibreTranslate** | [`trussium-provider-libretranslate`](https://github.com/trussiumhq/trussium-provider-libretranslate) | `TranslationCapability` |
| **Piper** | [`trussium-provider-piper`](https://github.com/trussiumhq/trussium-provider-piper) | `SpeechCapability` (WAV TTS) |

> **Note:** Dynamic plugin scanning is not enabled. New adapters must be registered explicitly in `ProviderRegistry` before runtime startup.
