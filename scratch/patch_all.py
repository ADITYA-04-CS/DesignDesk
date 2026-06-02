import os
import glob
import re

app_dir = r"d:\MY PROJECT\SEM 2\designdesk_app"
html_files = glob.glob(os.path.join(app_dir, "*.html"))

client_sidebar = """    <div class="sb-section-label">My Home</div>
    <a href="client.html" class="sb-link active"><span class="sb-icon">⊞</span>Overview</a>
    <a href="moodboards.html" class="sb-link"><span class="sb-icon">📸</span>Moodboards</a>
    <a class="sb-link" style="cursor:pointer;" onclick="openPanel('project-panel'); switchPanelTab('messages');"><span class="sb-icon">💬</span>Messages<span class="sb-badge sb-badge-msg" style="display:none">0</span></a>
    <div class="sb-section-label">Docs & Finance</div>
    <a href="reports.html" class="sb-link"><span class="sb-icon">💰</span>Payments</a>
    <a href="contracts.html" class="sb-link"><span class="sb-icon">📋</span>Contracts</a>
    <a href="settings.html" class="sb-link"><span class="sb-icon">⚙️</span>Settings</a>
  </nav>"""

designer_sidebar = """    <div class="sb-section-label">Studio</div>
    <a href="designer.html" class="sb-link active"><span class="sb-icon">⊞</span>Dashboard</a>
    <a href="clients.html" class="sb-link"><span class="sb-icon">👥</span>Clients</a>
    <a href="projects.html" class="sb-link"><span class="sb-icon">📐</span>Projects<span class="sb-badge sb-badge-proj" style="display:none">0</span></a>
    <a href="messages.html" class="sb-link"><span class="sb-icon">💬</span>Messages<span class="sb-badge sb-badge-msg" style="display:none">0</span></a>
    <a href="inventory.html" class="sb-link"><span class="sb-icon">📦</span>Inventory</a>
    <div class="sb-section-label">Analytics</div>
    <a href="reports.html" class="sb-link"><span class="sb-icon">📊</span>Reports</a>
    <a href="settings.html" class="sb-link"><span class="sb-icon">⚙️</span>Settings</a>
  </nav>"""

for fpath in html_files:
    fname = os.path.basename(fpath)
    with open(fpath, "r", encoding="utf-8") as f:
        content = f.read()

    # Update script version
    content = re.sub(r'script\.js\?v=1\.\d+', 'script.js?v=1.4', content)
    content = content.replace('src="script.js"', 'src="script.js?v=1.4"')

    # Fix client sidebar
    if fname in ["client.html", "moodboards.html", "contracts.html", "reports.html", "settings.html"]:
        # If it's a client page, it has 'My Home'
        if '<div class="sb-section-label">My Home</div>' in content:
            # We need to replace everything from 'My Home' to '</nav>'
            parts = content.split('<div class="sb-section-label">My Home</div>')
            if len(parts) > 1:
                before = parts[0]
                after_nav = parts[1].split('</nav>', 1)
                if len(after_nav) > 1:
                    new_sidebar = client_sidebar.replace('sb-link active', 'sb-link')
                    # Make current page active
                    if fname == 'client.html': new_sidebar = new_sidebar.replace('href="client.html" class="sb-link"', 'href="client.html" class="sb-link active"')
                    elif fname == 'moodboards.html': new_sidebar = new_sidebar.replace('href="moodboards.html" class="sb-link"', 'href="moodboards.html" class="sb-link active"')
                    elif fname == 'reports.html': new_sidebar = new_sidebar.replace('href="reports.html" class="sb-link"', 'href="reports.html" class="sb-link active"')
                    elif fname == 'contracts.html': new_sidebar = new_sidebar.replace('href="contracts.html" class="sb-link"', 'href="contracts.html" class="sb-link active"')
                    elif fname == 'settings.html': new_sidebar = new_sidebar.replace('href="settings.html" class="sb-link"', 'href="settings.html" class="sb-link active"')
                    
                    content = before + new_sidebar + after_nav[1]

    # Fix designer sidebar
    if fname in ["designer.html", "clients.html", "projects.html", "messages.html", "inventory.html", "reports.html", "settings.html"]:
        if '<div class="sb-section-label">Studio</div>' in content:
            parts = content.split('<div class="sb-section-label">Studio</div>')
            if len(parts) > 1:
                before = parts[0]
                after_nav = parts[1].split('</nav>', 1)
                if len(after_nav) > 1:
                    new_sidebar = designer_sidebar.replace('sb-link active', 'sb-link')
                    # Make current page active
                    new_sidebar = new_sidebar.replace(f'href="{fname}" class="sb-link"', f'href="{fname}" class="sb-link active"')
                    content = before + new_sidebar + after_nav[1]

    with open(fpath, "w", encoding="utf-8") as f:
        f.write(content)

print("HTML pages successfully linked and updated!")

# Now optimize script.js
script_path = os.path.join(app_dir, "script.js")
with open(script_path, "r", encoding="utf-8") as f:
    s_content = f.read()

# Add caching to fetchInquiries
inq_target = """      if (res.ok) {
        const data = await res.json();
        inquiries = data.inquiries;
        
        // Render pending inquiries"""
inq_repl = """      if (res.ok) {
        const data = await res.json();
        const newCache = JSON.stringify(data.inquiries);
        if (window._inquiriesCache === newCache) { inquiries = data.inquiries; return; }
        window._inquiriesCache = newCache;
        inquiries = data.inquiries;
        
        // Render pending inquiries"""
s_content = s_content.replace(inq_target, inq_repl)
s_content = s_content.replace(inq_target.replace('\\n', '\\r\\n'), inq_repl)

# Add caching to fetchRecentActivity
act_target = """      if (res.ok) {
        const data = await res.json();
        const activityList = document.getElementById('designer-activity-list');"""
act_repl = """      if (res.ok) {
        const data = await res.json();
        const newCache = JSON.stringify(data.activity);
        if (window._activityCache === newCache) return;
        window._activityCache = newCache;
        const activityList = document.getElementById('designer-activity-list');"""
s_content = s_content.replace(act_target, act_repl)
s_content = s_content.replace(act_target.replace('\\n', '\\r\\n'), act_repl)

# Add caching to fetchAdminStats
stat_target = """      if (res.ok) {
        const data = await res.json();
        const stats = data.stats;"""
stat_repl = """      if (res.ok) {
        const data = await res.json();
        const newCache = JSON.stringify(data.stats);
        if (window._statsCache === newCache) return;
        window._statsCache = newCache;
        const stats = data.stats;"""
s_content = s_content.replace(stat_target, stat_repl)
s_content = s_content.replace(stat_target.replace('\\n', '\\r\\n'), stat_repl)

with open(script_path, "w", encoding="utf-8") as f:
    f.write(s_content)

print("script.js optimized successfully!")
