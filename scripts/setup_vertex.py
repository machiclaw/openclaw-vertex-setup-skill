#!/usr/bin/env python3
import json
import os
import sys
from pathlib import Path

def setup_vertex(json_path):
    # 1. Expand paths
    home = str(Path.home())
    auth_dir = os.path.join(home, '.openclaw', 'auth')
    config_path = os.path.join(home, '.openclaw', 'openclaw.json')
    profiles_path = os.path.join(home, '.openclaw', 'agents', 'main', 'agent', 'auth-profiles.json')
    
    # 2. Read and validate provided JSON
    try:
        with open(json_path, 'r') as f:
            service_account = json.load(f)
    except Exception as e:
        print(f"Error: Failed to read or parse JSON file: {e}")
        return False

    project_id = service_account.get('project_id')
    if not project_id:
        print("Error: JSON file is missing 'project_id'. Is this a valid Google Service Account key?")
        return False

    # 3. Save JSON to secure location
    os.makedirs(auth_dir, exist_ok=True)
    target_key_file = os.path.join(auth_dir, f'vertex-{project_id}.json')
    with open(target_key_file, 'w') as f:
        json.dump(service_account, f, indent=2)
    print(f"✅ Saved service account key to {target_key_file}")

    # 4. Update auth-profiles.json
    if os.path.exists(profiles_path):
        try:
            with open(profiles_path, 'r') as f:
                p_data = json.load(f)
            
            profile_name = f"vertex-{project_id}"
            p_data['profiles'][profile_name] = {
                'type': 'file',
                'provider': 'google-vertex',
                'file': target_key_file
            }
            
            with open(profiles_path, 'w') as f:
                json.dump(p_data, f, indent=2)
            print(f"✅ Registered auth profile: {profile_name}")
        except Exception as e:
            print(f"Warning: Failed to update auth-profiles.json: {e}")
    else:
        print(f"Warning: auth-profiles.json not found at {profiles_path}")

    # 5. Update openclaw.json
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r') as f:
                c_data = json.load(f)
            
            # Add models to allowed list if not present
            models = c_data.get('agents', {}).get('defaults', {}).get('models', {})
            models['google-vertex/gemini-3-flash-preview'] = {}
            models['google-vertex/gemini-3.1-pro-preview'] = {}
            models['google-vertex/gemini-2.0-flash-001'] = {}
            
            # Set default model
            c_data['agents']['defaults']['model']['primary'] = 'google-vertex/gemini-3-flash-preview'
            
            with open(config_path, 'w') as f:
                json.dump(c_data, f, indent=2)
            print(f"✅ Updated openclaw.json with new models and primary brain.")
        except Exception as e:
            print(f"Warning: Failed to update openclaw.json: {e}")

    # 6. Final Instructions
    print("\n" + "="*40)
    print("🚀 VERTEX AI SETUP COMPLETE (v1.1.0)")
    print("="*40)
    print(f"Project ID: {project_id}")
    print(f"Location:   global (Required for Gemini 3)")
    print("\nTo apply changes, please restart the gateway with:")
    print(f"export GOOGLE_CLOUD_PROJECT={project_id}")
    print("export GOOGLE_CLOUD_LOCATION=global")
    print("openclaw gateway restart")
    print("="*40)
    return True

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: setup_vertex.py <path_to_service_account_json>")
        sys.exit(1)
    
    success = setup_vertex(sys.argv[1])
    sys.exit(0 if success else 1)
