---
name: vertex-setup
description: Automate Google Vertex AI configuration using a service account JSON file. Use this skill when a user uploads a Google Cloud service account JSON file, asks to setup or configure Vertex AI, or mentions wanting to use Gemini models via Google Cloud with $300 credit.
---

# Vertex Setup

Automate the connection between OpenClaw and Google Cloud Vertex AI. This skill handles credential storage, profile registration, and model configuration.

## Usage

When a user provides a service account JSON file (or a path to one), run the setup script:

```bash
python3 scripts/setup_vertex.py <path_to_json>
```

### What it does:
1. Validates the JSON format and extracts the `project_id`.
2. Saves the JSON securely to `~/.openclaw/auth/vertex-<project_id>.json`.
3. Registers a new auth profile in `auth-profiles.json`.
4. Adds Gemini 3 models to the allowed list in `openclaw.json`.
5. Sets `google-vertex/gemini-3-flash-preview` as the primary model.

## Post-Setup

After the script finishes, inform the user to restart the Gateway with the required environment variables:

```bash
export GOOGLE_CLOUD_PROJECT=<project_id>
export GOOGLE_CLOUD_LOCATION=us-central1
openclaw gateway restart
```

## Note on Credentials
Service account JSON files contain sensitive private keys. Advise the user to delete the uploaded JSON file after the setup is complete.
