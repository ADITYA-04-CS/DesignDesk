import re
import os

script_path = r"d:\MY PROJECT\SEM 2\designdesk_app\script.js"
settings_path = r"d:\MY PROJECT\SEM 2\designdesk_app\settings.html"

# Read script.js
with open(script_path, "r", encoding="utf-8") as f:
    script_content = f.read()

# Define the config block to prepend
config_block = """// ── GLOBAL CONFIGURATION ──
const API_BASE_URL = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1'
  ? 'http://localhost:3000'
  : ''; // In production, defaults to relative paths (Netlify rewrites). Change to your hosted backend URL if needed.
window.API_BASE_URL = API_BASE_URL;

"""

# Replace all occurrences of http://localhost:3000 with the template literal variable
# We want to replace http://localhost:3000 with ${API_BASE_URL}
# Wait, let's see: some places are:
# 'http://localhost:3000/api/...' -> `${API_BASE_URL}/api/...`
# `http://localhost:3000/api/...` -> `${API_BASE_URL}/api/...`
# `http://localhost:3000${p.layout_image_path}` -> `${API_BASE_URL}${p.layout_image_path}`
# `url('http://localhost:3000/${user.avatar_path}')` -> `url('${API_BASE_URL}/${user.avatar_path}')`

# Let's do regex replacements for quotes:
# If it's single quotes: 'http://localhost:3000/...' -> `${API_BASE_URL}/...`
# If it's double quotes: "http://localhost:3000/..." -> `${API_BASE_URL}/...`
# If it's inside template literal backticks: `http://localhost:3000/...` -> `${API_BASE_URL}/...`

def replacer(match):
    quote = match.group(1) # ' or " or `
    path = match.group(2)
    # Convert whatever quote was used into template literal backticks since we are inserting a variable
    return f"`${{API_BASE_URL}}{path}`"

# Match 'http://localhost:3000...' or "http://localhost:3000..." or `http://localhost:3000...`
pattern = r"(['\"`])http://localhost:3000(.*?)\1"
replaced_content, count = re.subn(pattern, replacer, script_content)

print(f"Replaced {count} absolute localhost URL patterns in script.js")

# Prepend the config block to script.js
final_script_content = config_block + replaced_content

with open(script_path, "w", encoding="utf-8") as f:
    f.write(final_script_content)

print("Prepend API_BASE_URL config to script.js successfully")

# Now let's handle settings.html
with open(settings_path, "r", encoding="utf-8") as f:
    settings_content = f.read()

# Replace hardcoded localhost in settings.html with window.API_BASE_URL
# In settings.html:
# Line 88: preview.style.backgroundImage = `url('http://localhost:3000/${user.avatar_path}')`;
# Line 107: const res = await fetch(`http://localhost:3000/api/users/${user.id}`, {

settings_replaced = settings_content.replace(
    "url('http://localhost:3000/${user.avatar_path}')",
    "url(`${window.API_BASE_URL || ''}/${user.avatar_path}`)"
)
settings_replaced = settings_replaced.replace(
    "http://localhost:3000/api/users/${user.id}",
    "${window.API_BASE_URL || ''}/api/users/${user.id}"
)

if settings_replaced != settings_content:
    with open(settings_path, "w", encoding="utf-8") as f:
        f.write(settings_replaced)
    print("Replaced localhost URLs in settings.html successfully")
else:
    print("No changes needed or matching patterns not found in settings.html")
