# Renderspace for Hermes Agent

Turn a job-site photo into a photorealistic design concept render in about 30 seconds.

This plugin connects [Hermes Agent](https://hermes-agent.nousresearch.com) to the [Renderspace API](https://www.renderspace.ai/developers), so the agent can show a client the finished project — a pool, backyard, patio, remodel, or room — from a photo of the actual site, before anyone quotes or builds.

Built for pool builders, landscape and outdoor-living contractors, remodelers and home builders, and interior designers who lose bids when clients can't picture the finished project.

## Tools

| Tool | What it does | API |
| --- | --- | --- |
| `renderspace_create_render` | Create a concept render from a job-site photo URL and an optional plain-language brief. Synchronous; returns the completed render with its `image_url`. | `POST /renders` |
| `renderspace_get_render` | Fetch one render by ID — status, result `image_url`, credits charged. | `GET /renders/{id}` |
| `renderspace_list_renders` | List recent renders (1–100, default 20). | `GET /renders` |
| `renderspace_get_credits` | Check plan and credit balance. Does not consume credits. | `GET /credits` |

Space types: `landscape`, `exterior`, `interior`. Rate limit: 60 requests/minute per API key.

## Install

From the Hermes Plugin Catalog (once listed):

```
hermes plugins install renderspace
hermes plugins enable renderspace
```

From this repository:

```
hermes plugins install guju9898/hermes-renderspace
hermes plugins enable renderspace
```

## Setup — API key

The plugin needs a Renderspace API key from a **Professional or Business** account:

1. In the Renderspace web app, go to **Profile → API Keys** and create a key (`rs_live_…`).
2. Give it to Hermes when prompted at install time, or later with `hermes plugins config renderspace`.

The key is declared as `requires_env: RENDERSPACE_API_KEY` and is read only through Hermes's secret scope (`agent.secret_scope.get_secret`), so it follows the active profile. The plugin never reads `.env` files, `auth.json`, or any other credential store, and never logs the key. The tools stay hidden until a key is configured.

## Costs

Each **successful** render charges **2 credits** to your Renderspace account. Failed validation or auth errors do not charge. `renderspace_get_credits` is free — call it before a batch.

## Disclosures

- **Network:** the tools make HTTPS calls to `www.renderspace.ai` (the Renderspace API) only. Requests carry your API key and, for `renderspace_create_render`, the image URL and design brief you asked for.
- **Credentials:** one secret, `RENDERSPACE_API_KEY`, obtained and stored through Hermes as described above. Nothing else is stored; the plugin keeps no state, writes no files, and has no telemetry.
- **No** shell commands, background processes, hooks, self-updating code, or overrides of Hermes core. Python standard library only — no third-party dependencies.

## What renders are (and are not)

Renders are photorealistic **concept visualisations** for sales and design conversations. Renderspace does not produce construction documents, permit plans, or build-ready drawings.

## Links

- Developer docs: https://www.renderspace.ai/developers
- OpenAPI spec: https://www.renderspace.ai/openapi/v1.yaml
- Website: https://renderspace.ai
- Support: frank@renderspace.ai

## License

MIT — see [LICENSE](LICENSE).
