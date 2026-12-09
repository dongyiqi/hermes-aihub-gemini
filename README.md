# Hermes AIHub Gemini provider

Install the directory as a model-provider plugin under each Hermes profile that needs it. Configure `AIHUB_GEMINI_BASE_URL` to the provider's Gemini-native API root (for example, `https://aihub.dghssoft.com/v1`) and `AIHUB_GEMINI_API_KEY` in that profile's secret scope. The provider deliberately lists only `gemini-4-neon` and `gemini-4-carbon`, the models verified with the current AIHub gateway. Never commit credentials.
