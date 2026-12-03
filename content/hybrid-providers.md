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

### Google Gemini

With [`trussium-provider-gemini`](https://github.com/trussiumhq/trussium-provider-gemini) installed alongside `trussium`, configure Gemini directly via `TRUSSIUM_PROVIDER` and `GEMINI_API_KEY`:

```bash
export TRUSSIUM_PROVIDER='{"name":"gemini","default_model":"gemini-3.5-flash-lite"}'
export GEMINI_API_KEY=replace-with-a-secret
trussium serve
```

You can also use nested environment variables (`TRUSSIUM_PROVIDER__NAME=gemini` and `GEMINI_API_KEY` or `GOOGLE_API_KEY`). For custom runtime composition, register `GeminiChatCapability` directly following the [Provider Development Guide](runtime/PROVIDER_DEVELOPMENT.md).

### Auto Multi-Provider Routing (Ollama + Gemini + OpenAI)

To serve local Ollama models and cloud Gemini/OpenAI models simultaneously from one `trussium serve` instance, set `TRUSSIUM_PROVIDER='{"name":"auto"}'` (or `TRUSSIUM_PROVIDER__NAME=auto`). Requests for `gemini-*` (or `gemini/<model>`) route to Gemini, `gpt-*`/`o1*`/`o3*`/`o4*` (or `openai/<model>`) route to OpenAI, and all other models (or `ollama/<model>`) route to local Ollama.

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
