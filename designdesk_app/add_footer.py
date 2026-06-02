import os
import re

old_footer_html = '''
  <!-- Global Footer -->
  <footer style="padding: 12px 24px; font-size: 11.5px; color: var(--text-3); text-align: center; border-top: 1px solid rgba(255,255,255,0.05); width: 100%; display: flex; justify-content: center; gap: 24px; align-items: center; z-index: 10; margin-top: auto;">
    <div style="display:flex; align-items:center; gap:6px;">
      <div class="logo-dot" style="width:6px; height:6px;"></div> <b style="color:var(--text)">DesignDesk</b>
    </div>
    <span>&copy; 2026 MCA Project</span>
    <span>Aditya Jangouda &amp; Tanvi Sutar</span>
  </footer>
'''

new_footer_html = '''
  <!-- Global Footer -->
  <footer style="padding: 12px 24px; font-size: 11.5px; color: var(--text-3); text-align: center; border-top: 1px solid rgba(255,255,255,0.05); width: 100%; display: flex; justify-content: center; gap: 24px; align-items: center; z-index: 10; margin-top: auto;">
    <div style="display:flex; align-items:center; gap:6px;">
      <div class="logo-dot" style="width:6px; height:6px;"></div> <b style="color:var(--text)">DesignDesk</b>
    </div>
    <span>&copy; 2026 DesignDesk Inc. All rights reserved.</span>
  </footer>
'''

files = ['index.html', 'auth.html', 'client.html', 'designer.html']

for file in files:
    with open(file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Simple string replace
    if old_footer_html in content:
        content = content.replace(old_footer_html, new_footer_html)
    elif new_footer_html not in content:
        print(f"Warning: Could not find old footer in {file} to replace!")
        
    with open(file, 'w', encoding='utf-8') as f:
        f.write(content)

print("Replacement complete.")
