import re

with open('client.html', 'r', encoding='utf-8') as f:
    content = f.read()

pattern = re.compile(r'<!-- CONTRACTS TAB -->.*?<!-- BUDGET TAB -->', re.DOTALL)
match = pattern.search(content)

if match:
    contracts_html = match.group(0).replace('<!-- BUDGET TAB -->', '').strip()
    
    # Remove from original
    content = content[:match.start()] + '<!-- BUDGET TAB -->' + content[match.end():]
    
    # Now we need to convert it into a sliding panel.
    panel_html = f'''
<!-- CONTRACTS PANEL -->
<div class="detail-panel" id="contracts-panel">
  <div class="detail-head">
    <div>
      <div class="detail-title">Project Contracts</div>
      <div class="detail-meta">Timeline & Official Documents</div>
    </div>
    <button class="close-btn" onclick="closePanel()">✕</button>
  </div>
  <div style="padding: 24px; overflow-y: auto; height: calc(100vh - 80px);">
    {contracts_html.replace('<div id="tab-contracts" class="panel-tab-content" style="display:none; padding: 24px; overflow-y:auto;">', '<div>')}
  </div>
</div>
'''
    
    # insert panel_html right before <!-- Inquiry Panel -->
    content = content.replace('<!-- Inquiry Panel', panel_html + '\n<!-- Inquiry Panel')
    
    # Update sidebar link
    content = content.replace("onclick=\"openPanel('project-panel'); switchPanelTab('contracts')\"", "onclick=\"openPanel('contracts-panel')\"")
    
    with open('client.html', 'w', encoding='utf-8') as f:
        f.write(content)
    print('done')
else:
    print('not found')
