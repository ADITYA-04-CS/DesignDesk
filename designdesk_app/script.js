// ── GLOBAL CONFIGURATION ──
const API_BASE_URL = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1'
  ? 'http://localhost:3000'
  : ''; // In production, defaults to relative paths (Netlify rewrites). Change to your hosted backend URL if needed.
window.API_BASE_URL = API_BASE_URL;

// ── SECURITY AUTH GATE ──
(function checkSecurityGate() {
  const currentPath = window.location.pathname;
  const userStr = localStorage.getItem('user');
  const adminPages = ['designer.html', 'clients.html', 'projects.html', 'messages.html', 'inventory.html', 'reports.html', 'settings.html'];
  const isAdminPage = adminPages.some(p => currentPath.includes(p));

  if (isAdminPage) {
    if (!userStr) {
      alert('Access Denied: Please sign in as an administrator to access the Designer Studio.');
      window.location.href = 'auth.html';
    } else {
      try {
        const user = JSON.parse(userStr);
        if (user.role !== 'admin') {
          alert('Access Denied: Clients are not authorized to access the Designer Studio.');
          window.location.href = 'client.html';
        }
      } catch(e) {
        localStorage.removeItem('user');
        window.location.href = 'auth.html';
      }
    }
  }
})();

let activeProjectId = null;
let globalProjects = [];

/* PAGE NAV */
function showPage(id){
  const pageMap = {
    'page-home': 'index.html',
    'page-auth': 'auth.html',
    'page-client': 'client.html',
    'page-designer': 'designer.html',
    'page-progress': 'progress.html',
    'page-about': 'about.html'
  };
  if(pageMap[id]){
    window.location.href = pageMap[id];
  }
}

function scrollToAboutUs() {
  showPage('page-about');
}

/* AUTH TABS */
function authTab(tab){
  document.querySelectorAll('.auth-tab').forEach((t,i)=>{
    t.classList.toggle('active',(i===0&&tab==='login')||(i===1&&tab==='register'));
  });
  
  const loginForm = document.getElementById('auth-login');
  const registerForm = document.getElementById('auth-register');
  if(loginForm) loginForm.classList.toggle('active',tab==='login');
  if(registerForm) registerForm.classList.toggle('active',tab==='register');
}

/* ROLE SELECT */
function selectRole(el){
  el.parentElement.querySelectorAll('.role-card').forEach(r=>r.classList.remove('selected'));
  el.classList.add('selected');
}

/* LOGIN API */
async function handleLogin() {
  const email = document.getElementById('login-email').value.trim();
  const password = document.getElementById('login-password').value;

  if (!email || !password) {
    alert('Please enter both email and password');
    return;
  }

  try {
    const res = await fetch(`${API_BASE_URL}/api/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password })
    });

    const data = await res.json();
    if (!res.ok) {
      alert('Login failed: ' + (data.error || 'Unknown error'));
      return;
    }

    // Save user info and redirect based on role
    localStorage.setItem('user', JSON.stringify(data.user));
    if (data.user.role === 'admin') {
      showPage('page-designer');
    } else {
      showPage('page-client');
    }
  } catch (err) {
    console.error(err);
    alert('Error connecting to server. Is the backend running?');
  }
}

/* REGISTER API */
async function handleRegister() {
  const firstName = document.getElementById('reg-fname').value.trim();
  const lastName = document.getElementById('reg-lname').value.trim();
  const email = document.getElementById('reg-email').value.trim();
  const phone = document.getElementById('reg-phone').value.trim();
  const password = document.getElementById('reg-password').value;
  
  // Determine role based on which card is selected
  const selectedRoleEl = document.querySelector('#auth-register .role-card.selected .role-name');
  const role = selectedRoleEl && (selectedRoleEl.textContent === 'Designer' || selectedRoleEl.textContent === 'Administrator') ? 'admin' : 'user';

  if (!firstName || !email || !password) {
    alert('Please fill out all required fields');
    return;
  }

  try {
    const res = await fetch(`${API_BASE_URL}/api/register`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ firstName, lastName, email, phone, password, role })
    });

    const data = await res.json();
    if (!res.ok) {
      alert('Registration failed: ' + (data.error || 'Unknown error'));
      return;
    }

    alert('Registration successful! Please sign in.');
    authTab('login');
  } catch (err) {
    console.error(err);
    alert('Error connecting to server. Is the backend running?');
  }
}

/* SLIDE PANEL */
function openPanel(id){
  closePanel(false);
  const panel = document.getElementById(id);
  const overlay = document.getElementById('overlay');
  if(panel) panel.classList.add('open');
  if(overlay) overlay.classList.add('open');
  document.body.style.overflow='hidden';

  // Automatically reset inquiry form on open for a clean state
  if (id === 'inquiry-panel') {
    const nameEl     = document.getElementById('inq-name');
    const typeEl     = document.getElementById('inq-type');
    const locEl      = document.getElementById('inq-loc');
    const budgetEl   = document.getElementById('inq-budget');
    const timelineEl = document.getElementById('inq-timeline');
    const visionEl   = document.getElementById('inq-vision');

    if (nameEl) nameEl.value = '';
    if (typeEl) typeEl.selectedIndex = 0;
    if (locEl) locEl.value = '';
    if (budgetEl) budgetEl.value = '';
    if (timelineEl) timelineEl.selectedIndex = 0;
    if (visionEl) visionEl.value = '';
  }
}
function closePanel(restore=true){
  document.querySelectorAll('.detail-panel').forEach(p=>p.classList.remove('open'));
  const overlay = document.getElementById('overlay');
  if(overlay) overlay.classList.remove('open');
  if(restore) document.body.style.overflow='';
  if (chatPollInterval) clearInterval(chatPollInterval);
}

/* SIDEBAR LINKS */
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.sb-link').forEach(link=>{
    link.addEventListener('click',function(){
      if(!this.getAttribute('onclick')){
        this.closest('.dash-sidebar').querySelectorAll('.sb-link').forEach(l=>l.classList.remove('active'));
        this.classList.add('active');
      }
    });
  });
});

/* CHAT */
let chatPollInterval = null;

async function fetchUnreadCount() {
  const userStr = localStorage.getItem('user');
  if (!userStr) return;
  const user = JSON.parse(userStr);
  
  try {
    const res = await fetch(`${API_BASE_URL}/api/messages/unread?user_id=${user.id}&role=${user.role}`);
    if (res.ok) {
      const data = await res.json();
      const badges = document.querySelectorAll('.sb-badge-msg');
      badges.forEach(b => {
        if (data.unread > 0) {
          b.textContent = data.unread;
          b.style.display = 'flex';
        } else {
          b.style.display = 'none';
        }
      });
    }
  } catch(e) {
    console.error('Failed to fetch unread count', e);
  }
}

/* TOAST */
function showToast(msg){
  const t=document.getElementById('toast');
  if(!t) return;
  const toastMsg = document.getElementById('toast-msg');
  if(toastMsg) toastMsg.textContent=msg;
  t.style.transform='translateX(-50%) translateY(0)';
  setTimeout(()=>t.style.transform='translateX(-50%) translateY(80px)',3200);
}

/* GUEST MODE GATE MODAL TRIGGER */
function showGuestGateModal(actionDescription) {
  const modal = document.getElementById('guest-gate-modal');
  const textEl = document.getElementById('guest-modal-text');
  if (textEl && actionDescription) {
    textEl.innerHTML = `To <strong>${actionDescription}</strong> and experience the full potential of DesignDesk, please sign up or log in to your active client account.`;
  }
  if (modal) {
    modal.style.display = 'flex';
  }
}




/* FETCH ADMIN STATS */
async function fetchAdminStats() {
  const adminPages = ['designer.html', 'clients.html', 'projects.html', 'messages.html', 'inventory.html', 'reports.html', 'settings.html'];
  const isDesigner = adminPages.some(p => window.location.pathname.includes(p));
  if (!isDesigner) return;
  
  const userStr = localStorage.getItem('user');
  if (!userStr) return;
  const user = JSON.parse(userStr);
  
  try {
    const res = await fetch(`${API_BASE_URL}/api/admin/stats?user_id=${user.id}`);
    if (res.ok) {
      const data = await res.json();
      const stats = data.stats;
      
      const tc = document.getElementById('stat-total-clients');
      const ap = document.getElementById('stat-active-projects');
      const pa = document.getElementById('stat-pending-approvals');
      const rev = document.getElementById('stat-revenue');
      
      if (tc) tc.textContent = stats.total_clients;
      if (ap) ap.textContent = stats.active_projects;
      if (pa) pa.innerHTML = `${stats.pending_approvals}<span style="font-size:24px">●</span>`;
      if (rev) rev.textContent = stats.revenue;
    }
  } catch(e) {
    console.error('Failed to fetch admin stats', e);
  }
}


/* INQUIRY LOGIC */
let selectedInquiryPhotos = [];

function handleInquiryPhotos(event) {
  const files = Array.from(event.target.files);
  files.forEach(file => {
    if (!selectedInquiryPhotos.some(f => f.name === file.name && f.size === file.size)) {
      selectedInquiryPhotos.push(file);
    }
  });
  renderInquiryPhotosPreview();
  event.target.value = '';
}

function renderInquiryPhotosPreview() {
  const previewContainer = document.getElementById('inq-photos-preview');
  if (!previewContainer) return;
  
  if (selectedInquiryPhotos.length === 0) {
    previewContainer.innerHTML = '';
    return;
  }
  
  let html = '';
  selectedInquiryPhotos.forEach((file, index) => {
    const fileUrl = URL.createObjectURL(file);
    html += `
      <div style="position: relative; width: 100%; aspect-ratio: 1; border-radius: 8px; overflow: hidden; border: 1px solid rgba(255,255,255,0.2); box-shadow: 0 4px 12px rgba(0,0,0,0.15);">
        <img src="${fileUrl}" style="width: 100%; height: 100%; object-fit: cover;" />
        <div onclick="removeInquiryPhoto(${index})" style="position: absolute; top: 4px; right: 4px; width: 18px; height: 18px; border-radius: 50%; background: rgba(0,0,0,0.6); color: white; display: flex; align-items: center; justify-content: center; font-size: 10px; cursor: pointer; font-weight: 700; backdrop-filter: blur(4px);">✕</div>
      </div>
    `;
  });
  previewContainer.innerHTML = html;
}

function removeInquiryPhoto(index) {
  selectedInquiryPhotos.splice(index, 1);
  renderInquiryPhotosPreview();
}

let _inquirySubmitting = false;   // guard against duplicate clicks

async function submitInquiry() {
  // Prevent duplicate submissions
  if (_inquirySubmitting) return;

  const userStr = localStorage.getItem('user');
  if (!userStr) {
    showGuestGateModal('submit custom room requests');
    return;
  }
  const user = JSON.parse(userStr);

  const dAvatar = document.getElementById('designer-avatar');
  const dId = dAvatar ? dAvatar.dataset.designerId : null;
  if (!dId) return showToast('Error: No designer assigned');

  // Gather values
  const nameEl     = document.getElementById('inq-name');
  const typeEl     = document.getElementById('inq-type');
  const locEl      = document.getElementById('inq-loc');
  const budgetEl   = document.getElementById('inq-budget');
  const timelineEl = document.getElementById('inq-timeline');
  const visionEl   = document.getElementById('inq-vision');

  const name     = nameEl.value.trim();
  const type     = typeEl.value;
  const loc      = locEl.value.trim();
  const budget   = budgetEl.value.trim();
  const timeline = timelineEl.value;
  const vision   = visionEl.value.trim();

  // ── Validation ──
  if (!name)   return showToast('Please enter a Project Name');
  if (!loc)    return showToast('Please enter a Location');
  if (!budget) return showToast('Please enter a Budget');

  // Lock the button
  _inquirySubmitting = true;
  const submitBtn = document.querySelector('#inquiry-panel .btn-primary');
  let originalLabel = '';
  if (submitBtn) {
    originalLabel = submitBtn.innerHTML;
    submitBtn.innerHTML = 'Sending...';
    submitBtn.disabled = true;
    submitBtn.style.opacity = '0.6';
  }

  // Create Multipart FormData payload
  const formData = new FormData();
  formData.append('client_id', user.id);
  formData.append('designer_id', dId);
  formData.append('name', name);
  formData.append('type', type);
  formData.append('location', loc);
  formData.append('budget', budget.replace(/,/g, ''));
  formData.append('timeline', timeline);
  formData.append('vision', vision);

  selectedInquiryPhotos.forEach(file => {
    formData.append('images', file);
  });

  try {
    const res = await fetch(`${API_BASE_URL}/api/inquiries`, {
      method: 'POST',
      body: formData
    });
    if (res.ok) {
      // Reset ALL fields (including dropdowns)
      nameEl.value     = '';
      locEl.value      = '';
      budgetEl.value   = '';
      visionEl.value   = '';
      typeEl.selectedIndex     = 0;
      timelineEl.selectedIndex = 0;

      selectedInquiryPhotos = [];
      renderInquiryPhotosPreview();

      closePanel();
      showToast('Request sent successfully!');

      // Automated notification to designer
      sendEmailNotification(
        'admin@designdesk.com',
        `New Project Request: ${name}`,
        `You have received a new project request "${name}" from ${user.firstName}. Log into your dashboard to review and approve.`
      );
    } else {
      const err = await res.json().catch(() => ({}));
      showToast('Failed: ' + (err.error || 'Unknown error'));
    }
  } catch(e) {
    console.error(e);
    showToast('Network error. Is the server running?');
  } finally {
    // Unlock the button
    _inquirySubmitting = false;
    if (submitBtn) {
      submitBtn.innerHTML = originalLabel;
      submitBtn.disabled = false;
      submitBtn.style.opacity = '1';
    }
  }
}

async function fetchInquiries() {
  const adminPages = ['designer.html', 'clients.html', 'projects.html', 'messages.html', 'inventory.html', 'reports.html', 'settings.html'];
  const isDesigner = adminPages.some(p => window.location.pathname.includes(p));
  if (!isDesigner) return;
  const userStr = localStorage.getItem('user');
  if (!userStr) return;
  const user = JSON.parse(userStr);
  
  try {
    const res = await fetch(`${API_BASE_URL}/api/inquiries?user_id=${user.id}`);
    if (res.ok) {
      const data = await res.json();
      const container = document.getElementById('designer-inquiries-container');
      const badge = document.getElementById('pending-count-badge');
      if (badge) badge.textContent = `${data.inquiries.length} new`;
      
      if (container) {
        if (!data.inquiries || data.inquiries.length === 0) {
          container.innerHTML = `
            <div style="text-align:center; padding:30px 20px; color:var(--text-3);">
              <div style="font-size:24px; margin-bottom:8px;">📥</div>
              <div style="font-weight:500;">No pending inquiries</div>
              <div style="font-size:12px;">New requests from clients will appear here.</div>
            </div>`;
        } else {
          let html = '';
          data.inquiries.forEach(inq => {
            const initials = inq.client_name ? inq.client_name[0] : '?';
            html += `
            <div class="inquiry-item" id="inq-card-${inq.id}" style="transition: opacity 0.3s ease, transform 0.3s ease;">
              <div class="inq-avatar" style="background:linear-gradient(135deg,#7c5cfc,#c084fc)">${initials}</div>
              <div class="inq-info">
                <div class="inq-name">${inq.client_name} ${inq.client_last_name}</div>
                <div class="inq-project">${inq.name} — ${inq.type} · ${inq.location}</div>
              </div>
              <div class="inq-budget">₹${inq.budget}</div>
              <div class="inq-actions">
                <button class="btn btn-success btn-xs" onclick="approveInquiry('${inq.id}')">Approve</button>
                <button class="btn btn-danger btn-xs" onclick="declineInquiry('${inq.id}')">Decline</button>
                <button class="btn btn-xs" style="background:rgba(239,68,68,0.12);color:#ef4444;border:1px solid rgba(239,68,68,0.25);font-size:13px;padding:4px 8px;border-radius:6px;cursor:pointer;" onclick="deleteInquiryCard('${inq.id}')" title="Delete inquiry permanently">🗑</button>
              </div>
            </div>`;
          });
          container.innerHTML = html;
        }
      }
    }
  } catch(e) {
    console.error('Failed to fetch inquiries', e);
  }
}

/* ACTIVITY LOGIC */
function timeAgo(dateParam) {
  if (!dateParam) return null;
  const date = typeof dateParam === 'object' ? dateParam : new Date(dateParam);
  const now = new Date();
  const seconds = Math.round((now - date) / 1000);
  const minutes = Math.round(seconds / 60);
  const hours = Math.round(minutes / 60);
  const days = Math.round(hours / 24);

  if (seconds < 60) return 'just now';
  if (minutes < 60) return `${minutes}m ago`;
  if (hours < 24) return `${hours}h ago`;
  if (days === 1) return 'yesterday';
  return `${days}d ago`;
}

window.allActivities = [];
window.showAllActivities = false;

function toggleAllActivityView() {
  window.showAllActivities = !window.showAllActivities;
  renderRecentActivity();
}

async function fetchRecentActivity() {
  const adminPages = ['designer.html', 'clients.html', 'projects.html', 'messages.html', 'inventory.html', 'reports.html', 'settings.html'];
  const isDesigner = adminPages.some(p => window.location.pathname.includes(p));
  if (!isDesigner) return;
  const userStr = localStorage.getItem('user');
  if (!userStr) return;
  const user = JSON.parse(userStr);

  try {
    const res = await fetch(`${API_BASE_URL}/api/activity?user_id=${user.id}`);
    if (res.ok) {
      const data = await res.json();
      window.allActivities = data.activities || [];
      renderRecentActivity();
    }
  } catch(e) {
    console.error('Failed to fetch activity', e);
  }
}

function renderRecentActivity() {
  const container = document.getElementById('activity-timeline');
  if (!container) return;

  if (!window.allActivities || window.allActivities.length === 0) {
    container.innerHTML = `<div style="text-align:center;padding:20px;color:var(--text-3);font-size:12px">No recent activity</div>`;
    const footer = document.getElementById('activity-footer');
    if (footer) footer.style.display = 'none';
  } else {
    const limit = 5;
    const showAll = window.showAllActivities || false;
    let visible = showAll ? window.allActivities : window.allActivities.slice(0, limit);

    let html = '';
    visible.forEach(act => {
      const dotClass = act.type === 'project' ? 'tl-dot-accent' : '';
      const deleteBtn = act.type === 'inquiry' && act.id
        ? `<button onclick="deleteInquiry('${act.id}', this)" title="Delete inquiry" style="background:none;border:none;cursor:pointer;color:#ef4444;font-size:14px;opacity:0.6;padding:2px 4px;border-radius:4px;transition:opacity 0.2s;flex-shrink:0;" onmouseover="this.style.opacity='1'" onmouseout="this.style.opacity='0.6'">🗑</button>`
        : '';
      html += `
      <div class="tl-item" style="display:flex;align-items:flex-start;gap:10px;" id="activity-item-${act.id || ''}"> 
        <div class="tl-dot ${dotClass}">${act.icon}</div>
        <div class="tl-content" style="flex:1;">
          <div class="tl-text">${act.text}</div>
          <div class="tl-time">${timeAgo(act.time)}</div>
        </div>
        ${deleteBtn}
      </div>`;
    });
    container.innerHTML = html;

    // Handle View All / Show Less button footer in real-time
    const footer = document.getElementById('activity-footer');
    const toggleBtn = document.getElementById('toggle-all-activity-btn');
    if (footer && toggleBtn) {
      if (window.allActivities.length > limit) {
        footer.style.display = 'flex';
        toggleBtn.textContent = showAll ? 'Show Less' : `View All Activity (${window.allActivities.length})`;
      } else {
        footer.style.display = 'none';
      }
    }
  }
}

async function deleteInquiry(id, btnEl) {
  if (!id) return;
  // Animate out
  const item = document.getElementById('activity-item-' + id);
  if (item) {
    item.style.transition = 'opacity 0.3s ease, transform 0.3s ease';
    item.style.opacity = '0';
    item.style.transform = 'translateX(20px)';
    setTimeout(() => item.remove(), 300);
  }
  try {
    const res = await fetch(`${API_BASE_URL}/api/inquiries/${id}`, { method: 'DELETE' });
    if (res.ok) {
      showToast('🗑 Inquiry deleted successfully');
      fetchAdminStats();
    } else {
      const data = await res.json();
      showToast('Error: ' + (data.error || 'Could not delete inquiry'));
      if (item) { item.style.opacity = '1'; item.style.transform = 'none'; }
    }
  } catch(e) {
    console.error('Delete inquiry error:', e);
    showToast('Network error deleting inquiry.');
    if (item) { item.style.opacity = '1'; item.style.transform = 'none'; }
  }
}

async function deleteInquiryCard(id) {
  if (!id) return;
  const card = document.getElementById('inq-card-' + id);
  if (card) {
    card.style.opacity = '0';
    card.style.transform = 'translateX(20px)';
    setTimeout(() => card.remove(), 300);
  }
  try {
    const res = await fetch(`${API_BASE_URL}/api/inquiries/${id}`, { method: 'DELETE' });
    if (res.ok) {
      showToast('🗑 Inquiry deleted');
      fetchAdminStats();
      setTimeout(() => fetchInquiries(), 350);
    } else {
      const errData = await res.json();
      showToast('Error: ' + (errData.error || 'Could not delete'));
      if (card) { card.style.opacity = '1'; card.style.transform = 'none'; }
    }
  } catch(e) {
    console.error('Delete inquiry error:', e);
    showToast('Network error.');
    if (card) { card.style.opacity = '1'; card.style.transform = 'none'; }
  }
}

/* PROGRESS HELPERS */
async function approveInquiry(id) {
  try {
    await fetch(`${API_BASE_URL}/api/inquiries/${id}/approve`, { method: 'PUT' });
    showToast('✅ Inquiry Approved! Project created.');
    
    const user = JSON.parse(localStorage.getItem('user'));
    // Trigger automated email notification to client
    sendEmailNotification(
      'client@designdesk.com', 
      'Project Request Approved!', 
      `Good news! Your project request has been approved by ${user?.firstName || 'your designer'}. You can now log into your dashboard to view the project details and track progress.`
    );

    fetchInquiries();
    fetchProjects();
    fetchAdminStats();
  } catch(e) {}
}
async function declineInquiry(id) {
  try {
    await fetch(`${API_BASE_URL}/api/inquiries/${id}/decline`, { method: 'PUT' });
    showToast('❌ Inquiry Declined.');
    fetchInquiries();
  } catch(e) {}
}

/* PROGRESS HELPERS */
function getPhaseInfo(progress) {
  const p = parseInt(progress);
  if (p <= 20) return { name: "Phase 1: Initial Consultation", badge: "badge-new" };
  if (p <= 40) return { name: "Phase 2: Concept & Layout", badge: "badge-review" };
  if (p <= 60) return { name: "Phase 3: Material Selection", badge: "badge-approved" };
  if (p <= 80) return { name: "Phase 4: Procurement", badge: "badge-progress" };
  return { name: "Phase 5: Execution", badge: "badge-done" };
}
window.allProjects = [];
window.showAllProjects = false;
window.currentProjectsSort = 'newest';

function handleProjectsSort(val) {
  window.currentProjectsSort = val;
  renderActiveProjects();
}

function toggleAllProjectsView() {
  window.showAllProjects = !window.showAllProjects;
  renderActiveProjects();
}

async function fetchProjects() {
  const userStr = localStorage.getItem('user');
  let user = null;
  
  const isClient = window.location.pathname.includes('client.html') || window.location.pathname.includes('contracts.html') || window.location.pathname.includes('moodboards.html');
  const adminPages = ['designer.html', 'clients.html', 'projects.html', 'messages.html', 'inventory.html', 'reports.html', 'settings.html'];
  const isDesigner = adminPages.some(p => window.location.pathname.includes(p));

  if (!userStr) {
    if (isClient) {
      user = { id: 'guest-user', role: 'user', firstName: 'Guest', lastName: 'Explorer' };
      window.allProjects = [{
        id: 'guest-preview',
        name: 'Modern Luxury Penthouse Preview 🌟',
        location: 'Downtown Boulevard, Penthouse B',
        progress: 45,
        budget: 1500000,
        amount_paid: 650000,
        layout_status: 'Pending Review',
        layout_image_path: 'https://images.unsplash.com/photo-1618221195710-dd6b41faaea6?auto=format&fit=crop&q=80',
        client_name: 'Guest Explorer',
        designer_name: 'Tanvi J.'
      }];
      globalProjects = window.allProjects;
    } else {
      return;
    }
  } else {
    user = JSON.parse(userStr);
  }
  
  if (user.id !== 'guest-user') {
    try {
      const res = await fetch(`${API_BASE_URL}/api/projects?user_id=${user.id}&role=${user.role}`);
      if (res.ok) {
        const data = await res.json();
        window.allProjects = data.projects || [];
        globalProjects = window.allProjects;
      }
    } catch(e) {
      console.error('Failed to fetch projects:', e);
    }
  } else {
    window.allProjects = globalProjects;
  }
  
  try {
    renderActiveProjects();
    
    // Trigger guest tour assistant if this is a first-time visitor in preview mode
    if (user && user.id === 'guest-user') {
      setTimeout(initGuestTourAssistant, 500);
    }
  } catch(e) {
    console.error('Failed rendering projects:', e);
  }
}

function renderActiveProjects() {
  const isClient = window.location.pathname.includes('client.html');
  const adminPages = ['designer.html', 'clients.html', 'projects.html', 'messages.html', 'inventory.html', 'reports.html', 'settings.html'];
  const isDesigner = adminPages.some(p => window.location.pathname.includes(p));

  if (isClient) {
    const emptyState = document.getElementById('client-empty-state');
    const activeContent = document.getElementById('client-active-content');
    const mainTitle = document.getElementById('dash-main-title');
    const projects = window.allProjects;

    if (!projects || projects.length === 0) {
      if (emptyState) emptyState.style.display = 'block';
      if (activeContent) activeContent.style.display = 'none';
      if (mainTitle) mainTitle.textContent = 'Getting Started';
    } else {
      if (emptyState) emptyState.style.display = 'none';
      if (activeContent) activeContent.style.display = 'grid';
      if (mainTitle) mainTitle.textContent = 'My Home Project';
      
      const p = projects[0]; // Hero project
      const nameEl = document.getElementById('client-hero-name');
      const locEl = document.getElementById('client-hero-loc');
      const progFill = document.getElementById('client-hero-prog-fill');
      const progPct = document.getElementById('client-hero-prog-pct');
      const phaseEl = document.getElementById('client-hero-phase');
      
      if (nameEl) nameEl.textContent = p.name;
      if (locEl) locEl.textContent = p.location;
      if (progFill) progFill.style.width = p.progress + '%';
      if (progPct) progPct.textContent = p.progress + '%';
      
      if (phaseEl) {
        const phase = getPhaseInfo(p.progress);
        phaseEl.textContent = phase.name;
        phaseEl.className = `badge ${phase.badge}`;
      }

      // Update Pending Decisions
      const pendingContainer = document.getElementById('client-pending-container');
      const pendingBadge = document.getElementById('client-pending-badge');
      
      if (pendingContainer) {
        let pendingItems = [];
        
        if (p.layout_status === 'Pending Review') {
          pendingItems.push({
            title: 'Review 3D Layout Generation',
            desc: 'Your designer has generated an AI floorplan layout for your approval.',
            img: p.layout_image_path ? `${API_BASE_URL}${p.layout_image_path}` : 'https://images.unsplash.com/photo-1503602642458-232111445657?auto=format&fit=crop&q=80',
            action: `openPanel('project-panel-${p.id}'); switchPanelTab('layout'); event.stopPropagation();`
          });
        }

        if(pendingBadge) {
          if (pendingItems.length > 0) {
            pendingBadge.style.display = 'inline-block';
            pendingBadge.textContent = `${pendingItems.length} Action Item${pendingItems.length > 1 ? 's' : ''}`;
          } else {
            pendingBadge.style.display = 'none';
          }
        }
        
        if (pendingItems.length === 0) {
          pendingContainer.innerHTML = `<div style="text-align:center; padding: 20px; color: var(--text-3); font-size: 13px;">No pending decisions right now.</div>`;
        } else {
          let html = '';
          pendingItems.forEach(item => {
            html += `
            <div class="action-card" style="display:flex; gap: 16px; padding: 16px; background: rgba(255,255,255,0.08); border-radius: var(--r); border: 1px solid rgba(255,255,255,0.15); align-items: center; transition: all 0.3s ease; cursor: pointer;" onclick="${item.action}">
              <div style="width: 70px; height: 70px; border-radius: 12px; background: url('${item.img}') center/cover;"></div>
              <div style="flex: 1;">
                 <div style="font-weight: 600; font-size: 16px; margin-bottom: 4px;">${item.title}</div>
                 <div style="font-size: 13px; color: var(--text-2); line-height: 1.4;">${item.desc}</div>
              </div>
              <button class="btn btn-primary btn-sm" style="padding: 10px 20px;">Review →</button>
            </div>`;
          });
          pendingContainer.innerHTML = html;
        }
      }

      // Update Financial Summary for Client
      const budgetEl = document.getElementById('client-total-budget');
      const paidEl = document.getElementById('client-paid-sofar');
      const dueEl = document.getElementById('client-next-due');
      const extraRowEl = document.getElementById('client-extra-payment-row');
      const extraAmountEl = document.getElementById('client-extra-payment-amount');
      
      const budgetNum = parseFloat(p.budget) || 0;
      const paidNum = parseFloat(p.amount_paid) || 0;
      const remainingNum = Math.max(0, budgetNum - paidNum);
      
      if (budgetEl) budgetEl.textContent = `₹${budgetNum.toLocaleString('en-IN')}`;
      if (paidEl) paidEl.textContent = `₹${paidNum.toLocaleString('en-IN')}`;
      if (dueEl) dueEl.textContent = `₹${remainingNum.toLocaleString('en-IN')}`;

      if (paidNum > budgetNum) {
        const extraPaid = paidNum - budgetNum;
        if (extraRowEl) extraRowEl.style.display = 'flex';
        if (extraAmountEl) extraAmountEl.textContent = `₹${extraPaid.toLocaleString('en-IN')}`;
      } else {
        if (extraRowEl) extraRowEl.style.display = 'none';
      }

      // Update Message Buttons for Client
      const msgBtn = document.getElementById('designer-message-btn');
      const sbMsgLink = document.querySelector('.dash-sidebar .sb-link[href="messages.html"]');
      if (msgBtn) {
        msgBtn.removeAttribute('onclick');
        msgBtn.onclick = function(e) {
          e.preventDefault();
          openPanel('project-panel-' + p.id);
          switchPanelTab('messages');
        };
      }
      if (sbMsgLink) {
        sbMsgLink.removeAttribute('href');
        sbMsgLink.style.cursor = 'pointer';
        sbMsgLink.onclick = function(e) {
          e.preventDefault();
          openPanel('project-panel-' + p.id);
          switchPanelTab('messages');
        };
      }
    }
  }

  const isContracts = window.location.pathname.includes('contracts.html');
  if (isContracts) {
    const projects = window.allProjects;
    if (projects && projects.length > 0) {
      const p = projects[0];
      const progFill = document.querySelector('.prog-fill');
      if (progFill) progFill.style.width = p.progress + '%';
      
      const startDateEl = document.getElementById('contract-start-date');
      const deadlineEl = document.getElementById('contract-deadline');
      
      if (p.created_at) {
        const date = new Date(p.created_at);
        const options = { day: 'numeric', month: 'short', year: 'numeric' };
        if (startDateEl) startDateEl.textContent = date.toLocaleDateString('en-IN', options);
        if (deadlineEl) {
          const deadlineDate = new Date(date);
          deadlineDate.setMonth(deadlineDate.getMonth() + 3);
          deadlineEl.textContent = deadlineDate.toLocaleDateString('en-IN', options);
        }
      } else {
        if (startDateEl) startDateEl.textContent = 'May 5, 2026';
        if (deadlineEl) deadlineEl.textContent = 'Aug 15, 2026';
      }
    }
  }

  if (isDesigner) {
    const container = document.getElementById('designer-projects-container');
    if (container) {
      if (!window.allProjects || window.allProjects.length === 0) {
        container.innerHTML = `
          <div style="text-align:center; padding:40px 20px; color:var(--text-3);">
            <div style="font-size:32px; margin-bottom:12px;">📐</div>
            <div style="font-weight:500;">No active projects yet</div>
            <div style="font-size:12px; max-width:200px; margin:0 auto;">Approve a client inquiry to start a new project.</div>
          </div>`;
        const footer = document.getElementById('designer-projects-footer');
        if (footer) footer.style.display = 'none';
      } else {
        // 1. Sort the projects list in memory
        let sorted = [...window.allProjects];
        const sortBy = window.currentProjectsSort || 'newest';

        if (sortBy === 'newest') {
          sorted.sort((a, b) => new Date(b.created_at || 0) - new Date(a.created_at || 0));
        } else if (sortBy === 'oldest') {
          sorted.sort((a, b) => new Date(a.created_at || 0) - new Date(b.created_at || 0));
        } else if (sortBy === 'expensive') {
          sorted.sort((a, b) => parseFloat(b.budget || 0) - parseFloat(a.budget || 0));
        } else if (sortBy === 'cheap') {
          sorted.sort((a, b) => parseFloat(a.budget || 0) - parseFloat(b.budget || 0));
        }

        // 2. Limit the list dynamically (show top 3 unless toggled)
        const limit = 3;
        const showAll = window.showAllProjects || false;
        let visible = showAll ? sorted : sorted.slice(0, limit);

        // 3. Render HTML
        let html = '';
        visible.forEach(p => {
          const phase = getPhaseInfo(p.progress);
          const budgetVal = parseFloat(p.budget) || 0;
          const formattedBudget = budgetVal.toLocaleString('en-IN');
          
          html += `
          <div class="proj-item">
            <div class="proj-item-top" onclick="openPanel('project-panel-${p.id}')" style="cursor:pointer">
              <div>
                <div class="proj-item-name">${p.name} — ${p.client_name}</div>
                <div class="proj-item-meta">${p.location} · ₹${formattedBudget}</div>
                <div class="proj-item-phase" id="phase-label-${p.id}" style="font-size:11px; color:var(--accent); font-weight:600; margin-top:4px">${phase.name}</div>
              </div>
              <span class="badge badge-approved">${p.status}</span>
            </div>
            <div class="proj-progress-row">
              <input type="range" min="0" max="100" value="${p.progress}" class="progress-slider" 
                oninput="updateSliderUI(this, '${p.id}')"
                onchange="updateProjectProgress('${p.id}', this.value)"
                style="width: 100%; margin-right: 12px; appearance: none; height: 6px; border-radius: 4px; background: linear-gradient(to right, var(--accent) ${p.progress}%, rgba(255,255,255,0.2) ${p.progress}%); accent-color: var(--accent);">
              <div class="prog-pct" id="pct-label-${p.id}">${p.progress}%</div>
            </div>
          </div>`;
        });
        container.innerHTML = html;

        // 4. Update the View All / Show Less button footer in real-time
        const footer = document.getElementById('designer-projects-footer');
        const toggleBtn = document.getElementById('toggle-all-projects-btn');
        if (footer && toggleBtn) {
          if (window.allProjects.length > limit) {
            footer.style.display = 'flex';
            toggleBtn.textContent = showAll ? 'Show Less' : `View All Projects (${window.allProjects.length})`;
          } else {
            footer.style.display = 'none';
          }
        }
      }
    }
    
    // Update Quick Action Chat Button for Designer
    const chatBtn = document.querySelector('.btn-warm[onclick*="project-panel-p1"]');
    if (chatBtn && window.allProjects.length > 0) chatBtn.setAttribute('onclick', `openPanel('project-panel-${window.allProjects[0].id}')`);
    
    // Update Sidebar Message Link for Designer
    const sbMsgLink = document.querySelector('.sb-link[onclick*="openPanel(\'project-panel\')"]');
    if (sbMsgLink && window.allProjects.length > 0) sbMsgLink.setAttribute('onclick', `openPanel('project-panel-${window.allProjects[0].id}')`);
  }

  populateProjectDropdowns();
}

// Floating Design Assistant for Guest Explorers
function initGuestTourAssistant() {
  const user = JSON.parse(localStorage.getItem('user'));
  // Only show if the active user is the guest explorer
  if (user && user.id !== 'guest-user') return;
  if (document.getElementById('guest-tour-assistant')) return;

  const assistantHtml = `
    <div id="guest-tour-assistant" style="
      position: fixed;
      bottom: 24px;
      right: 24px;
      z-index: 9999;
      display: flex;
      flex-direction: column;
      align-items: flex-end;
      gap: 12px;
      font-family: var(--font-body);
      max-width: 320px;
      animation: assistantSlideIn 0.5s cubic-bezier(0.16, 1, 0.3, 1);
    ">
      <!-- Speech Bubble -->
      <div id="assistant-bubble" class="glass" style="
        background: rgba(255, 255, 255, 0.85);
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border: 1px solid rgba(255, 255, 255, 0.6);
        border-radius: 18px;
        padding: 16px 20px;
        box-shadow: 0 12px 36px rgba(80, 40, 120, 0.15);
        color: var(--text);
        font-size: 13px;
        line-height: 1.5;
        position: relative;
        transition: all 0.3s ease;
      ">
        <div style="font-weight: 700; color: var(--accent); margin-bottom: 6px; display: flex; align-items: center; justify-content: space-between;">
          <span>✨ DesignDesk Tour Guide</span>
          <span style="cursor: pointer; opacity: 0.6;" onclick="document.getElementById('guest-tour-assistant').style.display='none'">✕</span>
        </div>
        <span id="assistant-message-text">Welcome to DesignDesk! 👋 You are currently in <strong>Guest Preview Mode</strong>. Feel free to explore the interactive workflow a real client experiences. Try clicking around!</span>
      </div>
      
      <!-- Avatar & Glow -->
      <div style="display: flex; gap: 8px; align-items: center;">
        <div style="
          background: rgba(255, 255, 255, 0.9);
          border: 1px solid rgba(255,255,255,0.8);
          border-radius: var(--r-pill);
          padding: 6px 12px;
          box-shadow: 0 4px 12px rgba(0,0,0,0.05);
          font-size: 11px;
          font-weight: 700;
          color: var(--text-2);
        ">Guest Assistant</div>
        <div id="assistant-avatar" style="
          width: 56px;
          height: 56px;
          border-radius: 50%;
          background: linear-gradient(135deg, var(--accent), var(--accent-warm));
          display: flex;
          align-items: center;
          justify-content: center;
          font-size: 24px;
          color: white;
          box-shadow: 0 8px 24px rgba(0, 97, 138, 0.3);
          border: 2px solid white;
          cursor: pointer;
          position: relative;
        ">
          ✨
          <span style="
            position: absolute;
            top: 0;
            right: 0;
            width: 12px;
            height: 12px;
            background: #10b981;
            border: 2px solid white;
            border-radius: 50%;
          "></span>
        </div>
      </div>
    </div>
    
    <style>
      @keyframes assistantSlideIn {
        from { transform: translateY(40px) scale(0.95); opacity: 0; }
        to { transform: translateY(0) scale(1); opacity: 1; }
      }
      .g-hotspot {
        position: relative;
      }
      .g-hotspot::after {
        content: '';
        position: absolute;
        width: 100%;
        height: 100%;
        top: 0;
        left: 0;
        border-radius: inherit;
        box-shadow: 0 0 0 0 rgba(0, 97, 138, 0.6);
        animation: pulseGlow 1.8s infinite cubic-bezier(0.66, 0, 0, 1);
        pointer-events: none;
      }
      @keyframes pulseGlow {
        to { box-shadow: 0 0 0 12px rgba(0, 97, 138, 0); }
      }
    </style>
  `;

  const div = document.createElement('div');
  div.innerHTML = assistantHtml;
  document.body.appendChild(div.firstElementChild);
  
  // Add glowing hotspots to key elements
  const newRoomBtn = document.querySelector('button[onclick*="inquiry-panel"]');
  if (newRoomBtn) newRoomBtn.classList.add('g-hotspot');

  const updateGuidance = () => {
    const textEl = document.getElementById('assistant-message-text');
    if (!textEl) return;
    
    const pathname = window.location.pathname;
    if (pathname.includes('moodboards.html')) {
      textEl.innerHTML = "Welcome to the <strong>Visual Moodboards</strong> page! 🎨 Here you can explore real-time design concepts Tanvi J. uploaded. Click any thumbnail to expand or download high-res images!";
    } else if (pathname.includes('reports.html')) {
      textEl.innerHTML = "Here is the <strong>Payments & Invoice Portal</strong>! 💰 A client can see their paid and outstanding payment milestones, review payment details, and test mock-payment transactions instantly!";
    } else if (pathname.includes('contracts.html')) {
      textEl.innerHTML = "This is the <strong>Legal Contracts Section</strong>! 📋 DesignDesk allows clients to review, download, and sign digital agreements securely without ever leaving the platform.";
    } else if (pathname.includes('settings.html')) {
      textEl.innerHTML = "Manage your profile inside the <strong>Settings tab</strong>! ⚙️ In a real account, you can customize your details, email preferences, and upload a beautiful profile picture.";
    } else {
      textEl.innerHTML = "You are currently on the <strong>Client Overview Dashboard</strong>! 🏠 Review interactive 3D layout options, request visual revisions from Tanvi, or click on the glowing <strong>+ New Room</strong> button to submit a custom redesign request!";
    }
  };

  // Run immediately
  updateGuidance();

  // Watch slide-panel tab switches to explain them!
  const originalSwitchPanelTab = window.switchPanelTab;
  if (originalSwitchPanelTab) {
    window.switchPanelTab = function(tabName) {
      originalSwitchPanelTab(tabName);
      const textEl = document.getElementById('assistant-message-text');
      if (!textEl) return;

      if (tabName === 'messages') {
        textEl.innerHTML = "Welcome to the <strong>Direct Chatroom</strong>! 💬 Write a message and press send to experience instant communication with your lead designer.";
      } else if (tabName === 'layout') {
        textEl.innerHTML = "Check out the **Interactive Layout tool**! 📐 In this view, clients approve final layout options or click revision flags to specify styling updates.";
      } else if (tabName === 'budget') {
        textEl.innerHTML = "Track your finances using the <strong>Real-Time Project Budget</strong>! 💸 All material, labor, and installation costs are transparently detailed here.";
      } else if (tabName === 'moodboards') {
        textEl.innerHTML = "Browse the <strong>Project Moodboard Archive</strong>! 🎨 Tap any design asset card to download premium style inspiration.";
      } else {
        textEl.innerHTML = "Review your <strong>Project Milestones</strong>! 📝 Clients track every phase of creation from Initial Consultation up to final Execution.";
      }
    };
  }
}

function populateProjectDropdowns() {
  const panelSelect = document.getElementById('panel-inv-project-select');
  const mainSelect = document.getElementById('inv-project-select');
  if (panelSelect || mainSelect) {
    let selectHtml = '<option value="">🏠 Global Studio Stock</option>';
    if (globalProjects && globalProjects.length > 0) {
      globalProjects.forEach(p => {
        selectHtml += `<option value="${p.id}">📁 ${p.name} (${p.client_name || 'Client'})</option>`;
      });
    }
    if (panelSelect) {
      const currentVal = panelSelect.value;
      panelSelect.innerHTML = selectHtml;
      panelSelect.value = currentVal || '';
    }
    if (mainSelect) {
      const currentVal = mainSelect.value;
      mainSelect.innerHTML = selectHtml;
      mainSelect.value = currentVal || '';
    }
  }
}

function updateSliderUI(el, pid) {
  const val = el.value;
  el.style.background = `linear-gradient(to right, var(--accent) ${val}%, rgba(255,255,255,0.2) ${val}%)`;
  
  const pctLabel = document.getElementById(`pct-label-${pid}`);
  if (pctLabel) pctLabel.textContent = val + '%';
  
  const phaseLabel = document.getElementById(`phase-label-${pid}`);
  if (phaseLabel) {
    const info = getPhaseInfo(val);
    phaseLabel.textContent = info.name;
  }
}

async function updateProjectProgress(pid, val) {
  try {
    await fetch(`${API_BASE_URL}/api/projects/${pid}/progress`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ progress: val })
    });
    await fetchProjects(); // Re-fetch to get new progress
    
    // If the panel is open for this project, re-render it to sync milestones
    if (typeof activeProjectId !== 'undefined' && activeProjectId === pid) {
      openPanel('project-panel-' + pid);
    }
  } catch(e) {
    console.error(e);
  }
}

/* FETCH DESIGNER */
async function fetchAssignedDesigner() {
  const nameEl = document.getElementById('designer-name');
  const avatarEl = document.getElementById('designer-avatar');
  const btnEl = document.getElementById('designer-message-btn');
  const inqMeta = document.getElementById('inquiry-meta');
  
  if (!nameEl) return; // Not on client page

  const userStr = localStorage.getItem('user');
  if (!userStr) {
    nameEl.textContent = 'Tanvi J.';
    if (avatarEl) {
      avatarEl.textContent = 'T';
      avatarEl.dataset.designerId = 'guest-designer-id';
    }
    if (btnEl) btnEl.innerHTML = `💬 Message Tanvi`;
    if (inqMeta) inqMeta.textContent = `Tell Tanvi about your vision`;
    return;
  }
  
  const user = JSON.parse(userStr);
  try {
    const res = await fetch(`${API_BASE_URL}/api/my_designer?client_id=${user.id}`);
    if (res.ok) {
      const data = await res.json();
      const d = data.designer;
      const fullName = d.first_name + (d.last_name ? ' ' + d.last_name : '');
      const initial = d.first_name ? d.first_name.charAt(0).toUpperCase() : 'D';
      
      nameEl.textContent = fullName;
      if (avatarEl) {
        avatarEl.textContent = initial;
        avatarEl.dataset.designerId = d.id;  // Store designer ID for submitInquiry
      }
      // Sync chat panel header
      const chatNameEl = document.getElementById('chat-designer-name');
      const chatAvatarEl = document.getElementById('chat-designer-avatar');
      if (chatNameEl) chatNameEl.textContent = fullName;
      if (chatAvatarEl) chatAvatarEl.textContent = initial;

      if (inqMeta) inqMeta.textContent = `Tell ${d.first_name} about your vision`;

      // Rewire the Message button to open the local project panel chat tab
      if (btnEl) {
        btnEl.innerHTML = `💬 Message ${d.first_name}`;
        btnEl.removeAttribute('onclick');
        btnEl.onclick = function(e) {
          e.preventDefault();
          if (typeof globalProjects !== 'undefined' && globalProjects.length > 0) {
            openPanel('project-panel-' + globalProjects[0].id);
            setTimeout(() => switchPanelTab('messages'), 100);
          } else {
            openPanel('project-panel');
            switchPanelTab('messages');
          }
        };
      }

      // Also wire the sidebar Messages link
      const sbMsgLink = document.querySelector('.sb-link[onclick*="switchPanelTab"]') ||
                        document.querySelector('.dash-sidebar .sb-link[href="messages.html"]');
      if (sbMsgLink) {
        sbMsgLink.removeAttribute('href');
        sbMsgLink.removeAttribute('onclick');
        sbMsgLink.style.cursor = 'pointer';
        sbMsgLink.onclick = function(e) {
          e.preventDefault();
          if (typeof globalProjects !== 'undefined' && globalProjects.length > 0) {
            openPanel('project-panel-' + globalProjects[0].id);
            setTimeout(() => switchPanelTab('messages'), 100);
          } else {
            openPanel('project-panel');
            switchPanelTab('messages');
          }
        };
      }
    }
  } catch(e) {
    console.error('Failed to fetch designer', e);
  }
}


/* MILESTONE CLICK HANDLER */
async function handleMilestoneClick(ms_id, pid, isChecked) {
  if (pid === 'guest-preview') {
    showGuestGateModal('approve or update milestones');
    return;
  }
  try {
    await fetch(`${API_BASE_URL}/api/milestones/${ms_id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ is_completed: isChecked })
    });
    await fetchProjects();
    
    // Re-render the panel with updated milestones
    openPanel('project-panel-' + pid);
  } catch(e) {
    console.error(e);
  }
}

async function addMilestone(pid) {
  const input = document.getElementById('new-ms-input-' + pid);
  if (!input) return;
  const title = input.value.trim();
  if (!title) return;
  
  try {
    await fetch(`${API_BASE_URL}/api/projects/${pid}/milestones`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title })
    });
    await fetchProjects();
    openPanel('project-panel-' + pid);
  } catch(e) {
    console.error(e);
  }
}


/* LOAD USER PROFILE */
function loadUserProfile() {
  renderDynamicSidebar();
  const userStr = localStorage.getItem('user');
  const dashGreeting = document.getElementById('dash-greeting');
  const sbName = document.getElementById('sb-user-name');
  const sbRole = document.getElementById('sb-user-role');
  const sbAvatar = document.getElementById('sb-avatar');

  if (userStr) {
    try {
      const user = JSON.parse(userStr);
      const name = user.firstName + (user.lastName ? ' ' + user.lastName : '');
      const initial = user.firstName ? user.firstName.charAt(0).toUpperCase() : 'U';

      if (sbName) sbName.textContent = name;
      if (sbRole) sbRole.textContent = user.role === 'admin' ? 'Designer' : 'Client';
      if (sbAvatar) {
        if (user.avatar_path) {
          sbAvatar.innerHTML = '';
          sbAvatar.style.backgroundImage = `url("${API_BASE_URL}/${user.avatar_path}")`;
          sbAvatar.style.backgroundSize = 'cover';
          sbAvatar.style.backgroundPosition = 'center';
        } else {
          sbAvatar.textContent = initial;
          sbAvatar.style.backgroundImage = 'none';
        }
      }
      if (dashGreeting) {
        const isClientPage = window.location.pathname.includes('client.html');
        if (user.role === 'admin' && !isClientPage) {
          dashGreeting.innerHTML = `Your studio overview, ${user.firstName} 🎨`;
        } else {
          dashGreeting.innerHTML = `Good morning, ${user.firstName} 👋`;
        }
      }
    } catch(e) { console.error(e); }
  } else {
    // Guest mode – generic welcome and hide user‑specific UI
    if (dashGreeting) dashGreeting.innerHTML = `Welcome, explore DesignDesk!`;
    if (sbName) sbName.textContent = 'Guest Explorer';
    if (sbRole) sbRole.textContent = 'Preview Mode';
    if (sbAvatar) sbAvatar.textContent = 'G';
    // Hide logout and settings links for guests
    const logoutLink = document.querySelector('.sb-link[onclick*="handleLogout"]');
    if (logoutLink) logoutLink.style.display = 'none';
    const settingsLink = document.querySelector('.sb-link[onclick*="settings-panel"]');
    if (settingsLink) settingsLink.style.display = 'none';
  }

  // ── DYNAMIC NAV LINKS BASED ON ROLE ──
  const navLinksContainer = document.querySelector('.home-nav-links');
  if (navLinksContainer) {
    if (userStr) {
      try {
        const user = JSON.parse(userStr);
        if (user.role === 'admin') {
          navLinksContainer.innerHTML = `
            <a onclick="showPage('page-home')">Home</a>
            <a onclick="showPage('page-designer')">Designer Studio</a>
            <a onclick="scrollToAboutUs()">About Us</a>
          `;
        } else {
          navLinksContainer.innerHTML = `
            <a onclick="showPage('page-home')">Home</a>
            <a onclick="showPage('page-client')">My Project</a>
            <a onclick="scrollToAboutUs()">About Us</a>
          `;
        }
      } catch(e) { console.error(e); }
    } else {
      navLinksContainer.innerHTML = `
        <a onclick="showPage('page-home')">Home</a>
        <a onclick="showPage('page-client')">Explore Client View</a>
        <a onclick="scrollToAboutUs()">About Us</a>
      `;
    }
  }
  
  // ── DYNAMIC HERO ACTIONS BASED ON ROLE ──
  const heroActions = document.querySelector('.hero-actions');
  if (heroActions) {
    if (userStr) {
      try {
        const user = JSON.parse(userStr);
        if (user.role === 'admin') {
          heroActions.innerHTML = `
            <button class="btn btn-primary" style="font-size:14px;padding:13px 28px" onclick="showPage('page-designer')">Go to Studio</button>
          `;
        } else {
          heroActions.innerHTML = `
            <button class="btn btn-primary" style="font-size:14px;padding:13px 28px" onclick="showPage('page-client')">Go to My Project</button>
          `;
        }
      } catch(e) { console.error(e); }
    } else {
      heroActions.innerHTML = `
        <button class="btn btn-primary" style="font-size:14px;padding:13px 28px" onclick="showPage('page-auth')">Get Started</button>
        <button class="btn btn-glass" style="font-size:14px;padding:13px 28px" onclick="showPage('page-client')">Explore Client View</button>
      `;
    }
  }

  // Update Navbar Actions dynamically based on login state
  const navbarActions = document.getElementById('navbar-actions');
  if (navbarActions) {
    if (userStr) {
      try {
        const user = JSON.parse(userStr);
        navbarActions.innerHTML = `
          <div style="display:flex;align-items:center;gap:16px;">
            <span style="font-size:13px;font-weight:600;color:var(--text);display:flex;align-items:center;gap:6px;">
              <span class="logo-dot" style="width:6px;height:6px;display:inline-block;"></span>
              Hi, ${user.firstName}
            </span>
            <button class="btn btn-glass btn-sm" onclick="handleLogout()">Logout</button>
          </div>
        `;
      } catch(e) { console.error(e); }
    } else {
      navbarActions.innerHTML = `
        <button class="btn btn-glass btn-sm" onclick="showPage('page-auth')">Sign In</button>
      `;
    }
  }

  // Highlight the current active path in the navbar links
  const currentPath = window.location.pathname;
  document.querySelectorAll('.home-nav-links a').forEach(a => {
    const onclickAttr = a.getAttribute('onclick');
    if (onclickAttr) {
      if ((currentPath.endsWith('index.html') || currentPath === '/' || currentPath.endsWith('designdesk_app/')) && onclickAttr.includes('page-home')) {
        a.style.background = 'rgba(0, 0, 0, 0.06)';
        a.style.color = 'var(--text)';
        a.style.fontWeight = '600';
      } else if (currentPath.includes('client.html') && onclickAttr.includes('page-client')) {
        a.style.background = 'rgba(0, 0, 0, 0.06)';
        a.style.color = 'var(--text)';
        a.style.fontWeight = '600';
      } else if (currentPath.includes('designer.html') && onclickAttr.includes('page-designer')) {
        a.style.background = 'rgba(0, 0, 0, 0.06)';
        a.style.color = 'var(--text)';
        a.style.fontWeight = '600';
      } else if (currentPath.includes('auth.html') && onclickAttr.includes('page-auth')) {
        a.style.background = 'rgba(0, 0, 0, 0.06)';
        a.style.color = 'var(--text)';
        a.style.fontWeight = '600';
      } else if (currentPath.includes('about.html') && onclickAttr.includes('scrollToAboutUs')) {
        a.style.background = 'rgba(0, 0, 0, 0.06)';
        a.style.color = 'var(--text)';
        a.style.fontWeight = '600';
      } else {
        a.style.background = '';
        a.style.color = '';
        a.style.fontWeight = '';
      }
    }
  });

  // ── DYNAMIC FOOTER PLATFORM LINKS BASED ON ROLE ──
  document.querySelectorAll('.footer-platform-links').forEach(container => {
    if (userStr) {
      try {
        const user = JSON.parse(userStr);
        if (user.role === 'admin') {
          container.innerHTML = `
            <li><a onclick="showPage('page-home')">Home Page</a></li>
            <li><a onclick="showPage('page-designer')">Designer Studio</a></li>
            <li><a onclick="handleLogout()">Sign Out</a></li>
          `;
        } else {
          container.innerHTML = `
            <li><a onclick="showPage('page-home')">Home Page</a></li>
            <li><a onclick="showPage('page-client')">My Project</a></li>
            <li><a onclick="handleLogout()">Sign Out</a></li>
          `;
        }
      } catch(e) { console.error(e); }
    } else {
      container.innerHTML = `
        <li><a onclick="showPage('page-home')">Home Page</a></li>
        <li><a onclick="showPage('page-client')">Explore Client View</a></li>
        <li><a onclick="showPage('page-auth')">Sign In / Join</a></li>
      `;
    }
  });
}

async function uploadAvatar(event) {
  const file = event.target.files[0];
  if (!file) return;
  
  const userStr = localStorage.getItem('user');
  if (!userStr) return;
  const user = JSON.parse(userStr);
  
  const formData = new FormData();
  formData.append('file', file);
  
  try {
    const res = await fetch(`${API_BASE_URL}/api/users/${user.id}/avatar`, {
      method: 'POST',
      body: formData
    });
    if (res.ok) {
      const data = await res.json();
      user.avatar_path = data.avatar_path;
      localStorage.setItem('user', JSON.stringify(user));
      showToast('Avatar updated!');
      loadUserProfile(); // refresh sidebar
      if (document.getElementById('settings-panel').classList.contains('open')) {
        const preview = document.getElementById('settings-avatar-preview');
        if (preview) {
          preview.innerHTML = '';
          preview.style.backgroundImage = `url("${API_BASE_URL}/${user.avatar_path}")`;
        }
      }
    } else {
      showToast('Failed to upload avatar');
    }
  } catch(e) {
    console.error(e);
    showToast('Error uploading avatar');
  } finally {
    event.target.value = '';
  }
}

function handleLogout() {
  localStorage.removeItem('user');
  showPage('page-auth');
}

// Ensure loadUserProfile is called when DOM loads
document.addEventListener('DOMContentLoaded', () => {
  loadUserProfile();
  fetchAssignedDesigner();
  fetchProjects();
  fetchAdminStats();
  fetchInquiries();
  fetchRecentActivity();
  fetchUnreadCount();
  fetchInventory();

  // ─── DYNAMIC RESPONSIVE MOBILE NAV OVERLAY & SIDEBAR TOGGLE ───
  const sidebar = document.querySelector('.dash-sidebar');
  const nav = document.querySelector('.home-nav');
  const navLinks = document.querySelector('.home-nav-links');

  if (nav && navLinks) {
    if (sidebar) {
      // 1. Create hamburger button
      const toggleBtn = document.createElement('button');
      toggleBtn.className = 'sb-toggle-btn';
      toggleBtn.innerHTML = '☰';
      toggleBtn.setAttribute('aria-label', 'Toggle Navigation Menu');
      nav.insertBefore(toggleBtn, nav.firstChild);

      // 2. Create sidebar overlay
      const overlay = document.createElement('div');
      overlay.className = 'dash-sidebar-overlay';
      document.body.appendChild(overlay);

      // 3. Create close button inside sidebar
      const sbClose = document.createElement('div');
      sbClose.className = 'sb-mobile-close';
      sbClose.innerHTML = '✕';
      sidebar.insertBefore(sbClose, sidebar.firstChild);

      // 4. Set up toggle event handlers
      const toggleMenu = () => {
        sidebar.classList.toggle('open');
        overlay.classList.toggle('open');
      };

      const closeMenu = () => {
        sidebar.classList.remove('open');
        overlay.classList.remove('open');
      };

      toggleBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        toggleMenu();
      });

      overlay.addEventListener('click', closeMenu);
      sbClose.addEventListener('click', closeMenu);

      // Close menu when a link inside sidebar is clicked
      sidebar.querySelectorAll('.sb-link').forEach(link => {
        link.addEventListener('click', closeMenu);
      });
    } else {
      // Create Hamburger trigger for static/landing page menu
      const toggleBtn = document.createElement('button');
      toggleBtn.className = 'sb-toggle-btn';
      toggleBtn.innerHTML = '☰';
      toggleBtn.setAttribute('aria-label', 'Toggle Navigation Menu');
      nav.insertBefore(toggleBtn, nav.firstChild);

      // Create mobile nav overlay
      const mobileOverlay = document.createElement('div');
      mobileOverlay.className = 'mobile-nav-overlay';
      
      const closeBtn = document.createElement('div');
      closeBtn.className = 'mobile-nav-close';
      closeBtn.innerHTML = '✕';
      mobileOverlay.appendChild(closeBtn);

      const linksContainer = document.createElement('div');
      linksContainer.className = 'mobile-nav-links-container';
      
      // Clone all links inside navLinks
      navLinks.querySelectorAll('a').forEach(a => {
        const clone = a.cloneNode(true);
        clone.addEventListener('click', () => {
          mobileOverlay.classList.remove('open');
          a.click();
        });
        linksContainer.appendChild(clone);
      });

      mobileOverlay.appendChild(linksContainer);
      document.body.appendChild(mobileOverlay);

      toggleBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        mobileOverlay.classList.add('open');
      });

      closeBtn.addEventListener('click', () => {
        mobileOverlay.classList.remove('open');
      });

      mobileOverlay.addEventListener('click', (e) => {
        if (e.target === mobileOverlay) {
          mobileOverlay.classList.remove('open');
        }
      });
    }
  }
  
  // Auto-scroll to About Us if redirected with hash
  if (window.location.hash === '#about-us') {
    setTimeout(() => {
      const aboutSec = document.getElementById('about-us');
      if (aboutSec) {
        aboutSec.scrollIntoView({ behavior: 'smooth' });
      }
    }, 400);
  }

  projectPollInterval = setInterval(() => {
    fetchProjects();
    fetchInquiries();
    fetchAdminStats(); // Sync stats in real-time
    fetchRecentActivity();
    fetchUnreadCount();
    fetchInventory();
  }, 3000);

  // ─── CURRENCY FORMATTING LOGIC (Indian Numbering System) ───
  const formatCurrencyInput = (id) => {
    const input = document.getElementById(id);
    if (!input) return;
    
    input.addEventListener('input', (e) => {
      let value = e.target.value.replace(/\D/g, '');
      if (value === '') {
        e.target.value = '';
        return;
      }
      const num = parseInt(value, 10);
      e.target.value = num.toLocaleString('en-IN');
    });
  };

  formatCurrencyInput('inq-budget');
  formatCurrencyInput('exp-amount');
  formatCurrencyInput('client-pay-amount');
  formatCurrencyInput('payment-amount');
  formatCurrencyInput('report-payment-amount');
});


/* SLIDE PANEL REDESIGN LOGIC */
function switchPanelTab(tab) {
  const layoutBtn = document.getElementById('tab-btn-layout');
  const tabLayout = document.getElementById('tab-layout');
  const budgetBtn = document.getElementById('tab-btn-budget');
  const tabBudget = document.getElementById('tab-budget');
  const invoicesBtn = document.getElementById('tab-btn-invoices');
  const tabInvoices = document.getElementById('tab-invoices');

  document.getElementById('tab-btn-details').classList.remove('active');
  if (layoutBtn) layoutBtn.classList.remove('active');
  if (budgetBtn) budgetBtn.classList.remove('active');
  if (invoicesBtn) invoicesBtn.classList.remove('active');
  document.getElementById('tab-btn-moodboards').classList.remove('active');
  document.getElementById('tab-btn-messages').classList.remove('active');
  
  document.getElementById('tab-details').style.display = 'none';
  if (tabLayout) tabLayout.style.display = 'none';
  if (tabBudget) tabBudget.style.display = 'none';
  if (tabInvoices) tabInvoices.style.display = 'none';
  document.getElementById('tab-moodboards').style.display = 'none';
  document.getElementById('tab-messages').style.display = 'none';
  
  if (tab === 'details') {
    document.getElementById('tab-btn-details').classList.add('active');
    document.getElementById('tab-details').style.display = 'block';
  } else if (tab === 'layout') {
    if (layoutBtn) layoutBtn.classList.add('active');
    if (tabLayout) tabLayout.style.display = 'block';
  } else if (tab === 'budget') {
    if (budgetBtn) budgetBtn.classList.add('active');
    if (tabBudget) tabBudget.style.display = 'block';
  } else if (tab === 'invoices') {
    if (invoicesBtn) invoicesBtn.classList.add('active');
    if (tabInvoices) tabInvoices.style.display = 'block';
  } else if (tab === 'moodboards') {
    document.getElementById('tab-btn-moodboards').classList.add('active');
    document.getElementById('tab-moodboards').style.display = 'block';
  } else {
    document.getElementById('tab-btn-messages').classList.add('active');
    document.getElementById('tab-messages').style.display = 'flex';
    // scroll to bottom
    const chat = document.getElementById('chat-messages-container');
    if(chat) chat.scrollTop = chat.scrollHeight;
  }
}

function updatePaymentProjectDetails() {
  const select = document.getElementById('payment-project-select');
  const detailsCard = document.getElementById('payment-project-details-card');
  if (!select || !detailsCard) return;
  
  const projectId = select.value;
  if (!projectId || !globalProjects) {
    detailsCard.style.display = 'none';
    return;
  }
  
  const p = globalProjects.find(item => item.id == projectId);
  if (!p) {
    detailsCard.style.display = 'none';
    return;
  }
  
  detailsCard.style.display = 'block';
  
  const budgetNum = parseFloat(p.budget) || 0;
  const paidNum = parseFloat(p.amount_paid) || 0;
  const dueNum = Math.max(0, budgetNum - paidNum);
  
  const budgetEl = document.getElementById('payment-card-budget');
  const paidEl = document.getElementById('payment-card-paid');
  const dueEl = document.getElementById('payment-card-due');
  
  if (budgetEl) budgetEl.textContent = '₹' + budgetNum.toLocaleString('en-IN');
  if (paidEl) paidEl.textContent = '₹' + paidNum.toLocaleString('en-IN');
  if (dueEl) {
    if (paidNum > budgetNum) {
      dueEl.textContent = 'Extra: ₹' + (paidNum - budgetNum).toLocaleString('en-IN');
      dueEl.style.color = '#e47911';
    } else {
      dueEl.textContent = '₹' + dueNum.toLocaleString('en-IN');
      dueEl.style.color = 'var(--accent)';
    }
  }
}

const originalOpenPanelObj = openPanel;
openPanel = function(id) {
  let pid = null;
  if (id.startsWith('project-panel-')) {
    pid = id.replace('project-panel-', '');
  } else if (id === 'project-panel') {
    // If just 'project-panel' is called, default to the first project
    if (globalProjects && globalProjects.length > 0) {
      pid = globalProjects[0].id;
    } else {
      // No projects available yet
      originalOpenPanelObj(id);
      return;
    }
  } else if (id === 'settings-panel') {
    const userStr = localStorage.getItem('user');
    if (userStr) {
      const user = JSON.parse(userStr);
      const fnameInput = document.getElementById('settings-fname');
      const emailInput = document.getElementById('settings-email');
      const preview = document.getElementById('settings-avatar-preview');
      
      if (fnameInput) fnameInput.value = user.firstName + (user.lastName ? ' ' + user.lastName : '');
      if (emailInput) emailInput.value = user.email;
      if (preview) {
        if (user.avatar_path) {
          preview.innerHTML = '';
          preview.style.backgroundImage = `url("${API_BASE_URL}/${user.avatar_path}")`;
        } else {
          preview.style.backgroundImage = 'none';
          preview.textContent = user.firstName ? user.firstName.charAt(0).toUpperCase() : 'U';
        }
      }
    }
    originalOpenPanelObj(id);
    return;
  } else if (id === 'inbox-panel') {
    const container = document.getElementById('inbox-list-container');
    if (container) {
      if (!globalProjects || globalProjects.length === 0) {
        container.innerHTML = '<div style="color: var(--text-3); text-align: center; padding: 20px;">No active chats found.</div>';
      } else {
        let html = '';
        globalProjects.forEach(p => {
          const clientName = p.client_name || 'Client';
          const initial = clientName.charAt(0).toUpperCase();
          html += `
            <div class="d-card glass" style="padding: 16px; cursor: pointer; transition: transform 0.2s;" onmouseover="this.style.transform='scale(1.02)'" onmouseout="this.style.transform='scale(1)'" onclick="openPanel('project-panel-${p.id}'); switchPanelTab('messages');">
              <div style="display: flex; gap: 12px; align-items: center;">
                <div style="width: 40px; height: 40px; border-radius: 50%; background: var(--accent); color: white; display: flex; align-items: center; justify-content: center; font-weight: bold;">
                  ${initial}
                </div>
                <div style="flex: 1;">
                  <div style="font-weight: 500; font-size: 15px; color: var(--text);">${clientName}</div>
                  <div style="font-size: 12px; color: var(--accent); margin-top: 2px;">${p.name}</div>
                </div>
                <div style="color: var(--text-3); font-size: 20px;">›</div>
              </div>
            </div>
          `;
        });
        container.innerHTML = html;
      }
    }
    originalOpenPanelObj(id);
    return;
  } else if (id === 'projects-list-panel') {
    const container = document.getElementById('projects-list-container');
    if (container) {
      if (!globalProjects || globalProjects.length === 0) {
        container.innerHTML = '<div style="color: var(--text-3); text-align: center; padding: 20px;">No active projects found.</div>';
      } else {
        let html = '';
        globalProjects.forEach(p => {
          const clientName = p.client_name || 'Client';
          const info = getPhaseInfo(p.progress);
          html += `
            <div class="d-card glass" style="padding: 16px; cursor: pointer; transition: transform 0.2s;" onmouseover="this.style.transform='scale(1.02)'" onmouseout="this.style.transform='scale(1)'" onclick="openPanel('project-panel-${p.id}'); switchPanelTab('details');">
              <div style="display: flex; gap: 12px; align-items: center;">
                <div style="flex: 1;">
                  <div style="font-weight: 500; font-size: 15px; color: var(--text);">${p.name}</div>
                  <div style="font-size: 12px; color: var(--text-2); margin-top: 4px;">Client: ${clientName}</div>
                  <div style="margin-top: 8px;">
                    <div style="display: flex; justify-content: space-between; font-size: 11px; color: var(--text-2); margin-bottom: 4px;">
                      <span>${info.name}</span>
                      <span>${p.progress}%</span>
                    </div>
                    <div style="height: 4px; background: rgba(255,255,255,0.1); border-radius: 2px; overflow: hidden;">
                      <div style="height: 100%; width: ${p.progress}%; background: var(--accent);"></div>
                    </div>
                  </div>
                </div>
                <div style="color: var(--text-3); font-size: 20px;">›</div>
              </div>
            </div>
          `;
        });
        container.innerHTML = html;
      }
    }
    originalOpenPanelObj(id);
    return;
  } else if (id === 'payment-panel') {
    const select = document.getElementById('payment-project-select');
    if (select) {
      if (!globalProjects || globalProjects.length === 0) {
        select.innerHTML = '<option disabled>No active projects found</option>';
      } else {
        let html = '';
        globalProjects.forEach(p => {
          html += `<option value="${p.id}">${p.name} — ${p.client_name || 'Client'}</option>`;
        });
        select.innerHTML = html;
      }
      
      // Bind selection change
      select.onchange = updatePaymentProjectDetails;
      // Trigger initial card render
      setTimeout(updatePaymentProjectDetails, 50);
    }
    originalOpenPanelObj(id);
    return;
  } else if (id === 'reports-panel') {
    fetchReports();
    originalOpenPanelObj(id);
    return;
  }

  if (pid) {
    activeProjectId = pid;
    
    if (pid === 'guest-preview') {
      activeProjectId = pid;
      
      // Populate layout
      document.getElementById('panel-title').textContent = 'Modern Luxury Penthouse Preview 🌟';
      document.getElementById('panel-meta').textContent = 'Tanvi J. (Lead Designer) · Downtown Boulevard, Penthouse B · ₹15,00,000 · Concept & Layout';
      const sBadge = document.getElementById('panel-status-badge');
      if (sBadge) {
        sBadge.textContent = 'In Progress';
        sBadge.className = 'badge badge-progress';
      }
      
      // Render Milestones
      const milestones = [
        { title: 'Conceptual Design & Layout', is_completed: true },
        { title: 'Material Selection & Sourcing', is_completed: true },
        { title: 'Lighting & False Ceiling Framing', is_completed: false },
        { title: 'Modular Woodwork & Cabinetry', is_completed: false },
        { title: 'Finishing, Polishing & Handover', is_completed: false }
      ];
      let stepsHtml = '';
      let msHtml = '';
      for(let i=0; i<milestones.length; i++) {
        const ms = milestones[i];
        let circleClass = ms.is_completed ? 'done' : '';
        const isFirstIncomplete = !ms.is_completed && (i === 0 || milestones[i-1].is_completed);
        if (isFirstIncomplete) circleClass = 'active';
        
        let lineClass = (i < milestones.length - 1 && milestones[i].is_completed) ? 'done' : '';
        let msClass = ms.is_completed ? 'done' : '';
        let checked = ms.is_completed ? 'checked' : '';
        
        stepsHtml += `
          <div class="step-item">
            <div class="step-circle ${circleClass}">${circleClass === 'done' ? '✓' : (i+1)}</div>
            ${i < milestones.length - 1 ? `<div class="step-line ${lineClass}"></div>` : ''}
          </div>
        `;
        
        msHtml += `
          <label class="task-item ${msClass}">
            <input type="checkbox" ${checked} onchange="showGuestGateModal('approve or update milestones')" style="transform: scale(1.2); accent-color: var(--success); cursor: pointer;">
            <span style="font-weight: 500; font-size: 15px;">${ms.title}</span>
          </label>
        `;
      }
      
      document.getElementById('panel-stepper').innerHTML = stepsHtml;
      document.getElementById('panel-milestones').innerHTML = msHtml;
      
      // Hide actions bar
      const actBar = document.getElementById('panel-action-bar');
      if (actBar) actBar.style.display = 'none';
      
      // Populate Layout Panel
      const previewContainer = document.getElementById('layout-preview-container');
      const emptyState = document.getElementById('layout-empty-state');
      const layoutImg = document.getElementById('layout-image-preview');
      const layoutDims = document.getElementById('layout-dimensions-display');
      const layoutStatusBadge = document.getElementById('layout-status-badge');
      
      if (previewContainer) {
        previewContainer.style.display = 'block';
        if (emptyState) emptyState.style.display = 'none';
        if (layoutImg) {
          layoutImg.src = 'https://images.unsplash.com/photo-1618221195710-dd6b41faaea6?auto=format&fit=crop&q=80';
          layoutImg.style.display = 'block';
        }
        if (layoutDims) {
          layoutDims.textContent = '4,200 sq. ft. (3 BHK Penthouse)';
          layoutDims.style.display = 'block';
        }
        if (layoutStatusBadge) {
          layoutStatusBadge.textContent = 'Pending Review';
          layoutStatusBadge.className = 'badge badge-progress';
        }
      }
      
      originalOpenPanelObj('project-panel');
      
      // Populate chat locally
      const chat = document.getElementById('chat-messages-container');
      if (chat) {
        chat.innerHTML = `
          <div class="msg-bubble incoming">
            <div class="msg-sender">Tanvi J.</div>
            <div class="msg-text">Hi! Welcome to your design preview. I have uploaded the conceptual floor plan of your luxury dining hall and living room layout. Feel free to explore this workspace!</div>
            <div class="msg-time">10:00 AM</div>
          </div>
          <div class="msg-bubble outgoing">
            <div class="msg-sender">You (Guest Mode)</div>
            <div class="msg-text">It looks wonderful! Can we make the dining area slightly larger?</div>
            <div class="msg-time">10:05 AM</div>
          </div>
        `;
        chat.scrollTop = chat.scrollHeight;
      }
      
      // Populate files locally
      const filesContainer = document.getElementById('files-list-container');
      if (filesContainer) {
        filesContainer.innerHTML = `
          <div class="file-row" style="display: flex; justify-content: space-between; align-items: center; padding: 12px; background: rgba(255,255,255,0.06); border-radius: 8px; margin-bottom: 8px;">
            <div style="display: flex; align-items: center; gap: 12px;">
              <div style="font-size: 24px;">📄</div>
              <div>
                <div style="font-weight: 500; font-size: 14px;">dining_hall_layout_v1.pdf</div>
                <div style="font-size: 11px; color: var(--text-2);">4.2 MB · Added 1 day ago</div>
              </div>
            </div>
            <a class="btn btn-glass btn-xs" style="padding: 4px 10px; cursor: pointer;" onclick="showGuestGateModal('download project files')">Download</a>
          </div>
          <div class="file-row" style="display: flex; justify-content: space-between; align-items: center; padding: 12px; background: rgba(255,255,255,0.06); border-radius: 8px; margin-bottom: 8px;">
            <div style="display: flex; align-items: center; gap: 12px;">
              <div style="font-size: 24px;">🖼️</div>
              <div>
                <div style="font-weight: 500; font-size: 14px;">material_sourcing_moodboard.jpg</div>
                <div style="font-size: 11px; color: var(--text-2);">1.8 MB · Added 2 days ago</div>
              </div>
            </div>
            <a class="btn btn-glass btn-xs" style="padding: 4px 10px; cursor: pointer;" onclick="showGuestGateModal('download project files')">Download</a>
          </div>
        `;
      }
      
      // Populate expenses locally
      const expensesContainer = document.getElementById('expenses-list-container');
      if (expensesContainer) {
        expensesContainer.innerHTML = `
          <div style="display: flex; justify-content: space-between; align-items: center; padding: 10px 0; border-bottom: 1px solid rgba(255,255,255,0.1);">
            <div>
              <div style="font-weight: 500; font-size: 14px;">Teak Wood Framing & Planks</div>
              <div style="font-size: 11px; color: var(--text-2);">Category: Material</div>
            </div>
            <div style="font-weight: 600; font-size: 14px;">₹3,50,000</div>
          </div>
          <div style="display: flex; justify-content: space-between; align-items: center; padding: 10px 0; border-bottom: 1px solid rgba(255,255,255,0.1);">
            <div>
              <div style="font-weight: 500; font-size: 14px;">False Ceiling Framing & Pop</div>
              <div style="font-size: 11px; color: var(--text-2);">Category: Installation</div>
            </div>
            <div style="font-weight: 600; font-size: 14px;">₹2,00,000</div>
          </div>
          <div style="display: flex; justify-content: space-between; align-items: center; padding: 10px 0;">
            <div>
              <div style="font-weight: 500; font-size: 14px;">Labor Charges (Foundational Carpenter Team)</div>
              <div style="font-size: 11px; color: var(--text-2);">Category: Labor</div>
            </div>
            <div style="font-weight: 600; font-size: 14px;">₹1,00,000</div>
          </div>
        `;
      }
      
      return;
    }

    // Populate panel
    const p = globalProjects.find(x => x.id == pid);
    if (p) {
      document.getElementById('panel-title').textContent = p.name;

      // Populate client project panel billing cards if present
      const billTotalEl = document.getElementById('client-billing-total');
      const billPaidEl = document.getElementById('client-billing-paid');
      const billRemainingEl = document.getElementById('client-billing-remaining');
      if (billTotalEl || billPaidEl || billRemainingEl) {
        const budgetVal = parseFloat(p.budget) || 0;
        const paidVal = parseFloat(p.amount_paid) || 0;
        const remainingVal = Math.max(0, budgetVal - paidVal);
        if (billTotalEl) billTotalEl.textContent = `₹${budgetVal.toLocaleString('en-IN')}`;
        if (billPaidEl) billPaidEl.textContent = `₹${paidVal.toLocaleString('en-IN')}`;
        if (billRemainingEl) billRemainingEl.textContent = `₹${remainingVal.toLocaleString('en-IN')}`;

        // Toggle extra payment alert
        const extraPaymentAlert = document.getElementById('client-extra-payment-alert');
        const extraPaymentVal = document.getElementById('client-extra-payment-val');
        if (extraPaymentAlert && extraPaymentVal) {
          if (paidVal > budgetVal) {
            const extraAmt = paidVal - budgetVal;
            extraPaymentVal.textContent = `₹${extraAmt.toLocaleString('en-IN')}`;
            extraPaymentAlert.style.display = 'flex';
          } else {
            extraPaymentAlert.style.display = 'none';
          }
        }
      }
      const adminPages = ['designer.html', 'clients.html', 'projects.html', 'messages.html', 'inventory.html', 'reports.html', 'settings.html'];
      const isDesigner = adminPages.some(p => window.location.pathname.includes(p));
      
      const phaseInfo = getPhaseInfo(p.progress);
      const budgetNum = parseFloat(p.budget);
      const budgetStr = isNaN(budgetNum) ? p.budget : `₹${budgetNum.toLocaleString('en-IN')}`;
      
      document.getElementById('panel-meta').textContent = `${isDesigner ? p.client_name : p.designer_name} · ${p.location} · ${budgetStr} · ${phaseInfo.name}`;
      const statusBadge = document.getElementById('panel-status-badge');
      if (statusBadge) {
        statusBadge.textContent = p.status;
        statusBadge.className = `badge ${phaseInfo.badge}`;
      }      

      // Set state of designer extra payment toggle
      const extraPaymentToggle = document.getElementById('designer-request-extra-payment-toggle');
      if (extraPaymentToggle) {
        const isRequested = p.request_extra_payment === 1 || p.request_extra_payment === '1';
        extraPaymentToggle.checked = isRequested;
        updateToggleVisualState(isRequested);
      }
      // Fetch dynamic milestones
      fetch(`${API_BASE_URL}/api/projects/${pid}/milestones`)
        .then(r => r.json())
        .then(data => {
          if (!data.milestones) return;
          const milestones = data.milestones;
          const total = milestones.length;
          
          let stepsHtml = '';
          let msHtml = '';
          
          for(let i=0; i<total; i++) {
            const ms = milestones[i];
            let circleClass = ms.is_completed ? 'done' : '';
            const isFirstIncomplete = !ms.is_completed && (i === 0 || milestones[i-1].is_completed);
            if (isFirstIncomplete) circleClass = 'active';
            
            let lineClass = (i < total - 1 && milestones[i].is_completed) ? 'done' : '';
            let msClass = ms.is_completed ? 'done' : '';
            let checked = ms.is_completed ? 'checked' : '';
            
            stepsHtml += `
              <div class="step-item">
                <div class="step-circle ${circleClass}">${circleClass === 'done' ? '✓' : (i+1)}</div>
                ${i < total - 1 ? `<div class="step-line ${lineClass}"></div>` : ''}
              </div>
            `;
            
            msHtml += `
              <label class="task-item ${msClass}">
                <input type="checkbox" ${checked} onchange="handleMilestoneClick('${ms.id}', '${pid}', this.checked)" style="transform: scale(1.2); accent-color: var(--success); cursor: pointer;">
                <span style="font-weight: 500; font-size: 15px;">${ms.title}</span>
              </label>
            `;
          }
          
          if (isDesigner) {
            msHtml += `
              <div style="margin-top: 12px; display:flex; gap: 8px;">
                <input type="text" id="new-ms-input-${pid}" placeholder="Add a new milestone..." style="flex:1; padding: 8px 12px; background: rgba(255,255,255,0.4); color: var(--text); border: 1px solid rgba(255,255,255,0.6); border-radius: var(--r);">
                <button class="btn btn-primary btn-sm" onclick="addMilestone('${pid}')">+ Add</button>
              </div>
            `;
          }
          
          document.getElementById('panel-stepper').innerHTML = stepsHtml;
          document.getElementById('panel-milestones').innerHTML = msHtml;
        });
      
      // Hide action bar for client (element only exists on designer pages)
      const actionBar = document.getElementById('panel-action-bar');
      if (!isDesigner && actionBar) {
        actionBar.style.display = 'none';
      }
      
      // Populate Layout Panel
      const previewContainer = document.getElementById('layout-preview-container');
      const emptyState = document.getElementById('layout-empty-state');
      const layoutImg = document.getElementById('layout-image-preview');
      const layoutDims = document.getElementById('layout-dimensions-display');
      const layoutStatusBadge = document.getElementById('layout-status-badge');
      const layoutInputDims = document.getElementById('layout-dimensions');
      
      if (previewContainer) {
        if (p.layout_image_path || p.layout_dimensions) {
          previewContainer.style.display = 'block';
          if (emptyState) emptyState.style.display = 'none';
          
          if (p.layout_image_path) {
            layoutImg.src = `${API_BASE_URL}${p.layout_image_path}`;
            layoutImg.style.display = 'block';
          } else {
            layoutImg.style.display = 'none';
          }
          
          if (p.layout_dimensions) {
            layoutDims.textContent = p.layout_dimensions;
            layoutDims.style.display = 'block';
            if (layoutInputDims) layoutInputDims.value = p.layout_dimensions;
          } else {
            layoutDims.style.display = 'none';
          }
          
          if (layoutStatusBadge) {
            layoutStatusBadge.textContent = p.layout_status || 'Pending Review';
            if (p.layout_status === 'Approved') {
              layoutStatusBadge.className = 'badge badge-approved';
            } else if (p.layout_status === 'Needs Revision') {
              layoutStatusBadge.className = 'badge badge-revision';
            } else {
              layoutStatusBadge.className = 'badge badge-progress';
            }
          }

          const layoutActionsBar = document.getElementById('layout-actions-bar');
          if (layoutActionsBar) {
            if (!isDesigner && p.layout_status === 'Pending Review') {
              layoutActionsBar.style.display = 'flex';
            } else {
              layoutActionsBar.style.display = 'none';
            }
          }
        } else {
          previewContainer.style.display = 'none';
          if (emptyState) emptyState.style.display = 'block';
          if (layoutInputDims) layoutInputDims.value = '';
          const layoutActionsBar = document.getElementById('layout-actions-bar');
          if (layoutActionsBar) layoutActionsBar.style.display = 'none';
        }
      }
    }
    
    // Call generic open
    originalOpenPanelObj('project-panel');
    
    // Fetch chat
    fetchMessagesDynamic(pid);
    if (chatPollInterval) clearInterval(chatPollInterval);
    chatPollInterval = setInterval(() => fetchMessagesDynamic(pid), 3000);
    
    // Fetch files, expenses & payments
    fetchFilesDynamic(pid);
    fetchExpenses(pid);
    fetchProjectPayments(pid);
    
  } else {
    originalOpenPanelObj(id);
  }
}

async function fetchMessagesDynamic(pid) {
  const chat = document.getElementById('chat-messages-container');
  if (!chat) return;
  
  const userStr = localStorage.getItem('user');
  const user = userStr ? JSON.parse(userStr) : null;
  
  // Also mark messages as read when fetching if the tab is open
  const isMessagesTabOpen = document.getElementById('tab-messages').classList.contains('active');
  if (isMessagesTabOpen && user) {
    try {
      await fetch(`${API_BASE_URL}/api/messages/read`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ user_id: user.id, project_id: pid })
      });
      fetchUnreadCount();
    } catch(e) {}
  }
  
  try {
    const res = await fetch(`${API_BASE_URL}/api/messages?project_id=${pid}`);
    if (!res.ok) return;
    const data = await res.json();
    
    let html = '';
    
    if (!data.messages || data.messages.length === 0) {
      html = `
        <div style="text-align:center; padding: 40px 20px; color:var(--text-3); flex: 1; display: flex; flex-direction: column; justify-content: center; align-items: center;">
          <div style="font-size:32px; margin-bottom:12px;">💬</div>
          <div style="font-weight:600; font-size:15px; color:var(--text); margin-bottom:4px;">No messages yet</div>
          <div style="font-size:13px; max-width:240px;">Send a message to start the conversation!</div>
        </div>
      `;
    } else {
      html = `<div style="text-align:center;font-size:11px;color:var(--text-3);padding:4px 0 16px;">Start of Conversation</div>`;
      data.messages.forEach(m => {
        const isMe = user && m.sender_id === user.id;
        const msgRole = m.role === 'admin' ? 'Designer' : 'Client';
        const msgClass = m.role === 'admin' ? 'msg-designer' : 'msg-client';
        const senderPrefix = m.role === 'admin' ? '🎨' : '👤';
        const date = new Date(m.created_at);
        const timeStr = date.toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'});
        
        if (isMe) {
          html += `
          <div style="align-self:flex-end; display:flex; flex-direction:column; align-items:flex-end; margin-bottom: 6px; width: 100%;">
            <div class="msg-sender" style="text-align:right;">Me</div>
            <div class="msg-bubble ${msgClass}" style="border-bottom-right-radius: 4px; text-align:left;">${m.text}</div>
            <div class="msg-time" style="text-align:right">${timeStr}</div>
          </div>`;
        } else {
          html += `
          <div style="align-self:flex-start; display:flex; flex-direction:column; align-items:flex-start; margin-bottom: 6px; width: 100%;">
            <div class="msg-sender">${senderPrefix} ${m.first_name} — ${msgRole}</div>
            <div class="msg-bubble ${msgClass}" style="border-bottom-left-radius: 4px; text-align:left;">${m.text}</div>
            <div class="msg-time">${timeStr}</div>
          </div>`;
        }
      });
    }
    
    const wasAtBottom = chat.scrollHeight - chat.scrollTop <= chat.clientHeight + 10;
    
    // Only update innerHTML if it has changed to prevent flickers
    if (chat.innerHTML !== html) {
      chat.innerHTML = html;
      if (wasAtBottom) {
        chat.scrollTop = chat.scrollHeight;
      }
    }
  } catch(e) {}
}

async function sendMsgDynamic(){
  if (!activeProjectId) return;
  const input = document.getElementById('chat-input-dynamic');
  if (!input) return;
  const text = input.value.trim();
  if (!text) return;
  const userStr = localStorage.getItem('user');
  if (!userStr || activeProjectId === 'guest-preview') {
    showGuestGateModal('send real-time messages');
    return;
  }
  const user = JSON.parse(userStr);
  
  // Clear input immediately for better perceived performance
  input.value = '';
  
  try {
    const res = await fetch(`${API_BASE_URL}/api/messages`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ sender_id: user.id, project_id: activeProjectId, text: text })
    });
    if (res.ok) {
      await fetchMessagesDynamic(activeProjectId);
      const chat = document.getElementById('chat-messages-container');
      if (chat) chat.scrollTop = chat.scrollHeight; // Force scroll on send
    }
  } catch(e) {}
}

/* REPORTS & PAYMENTS */
function getBadgeHtml(value) {
  if (!value) return '';
  const text = value.trim();
  const valLower = text.toLowerCase();
  
  let bg = '';
  let color = '';
  
  if (['approved', 'in stock', 'completed', 'paid', 'active', 'delivered', 'yes', 'read'].includes(valLower)) {
    bg = 'rgba(16, 185, 129, 0.15)';
    color = '#10b981';
  } else if (['in progress', 'bank transfer', 'upi', 'shipped'].includes(valLower)) {
    bg = 'rgba(59, 130, 246, 0.15)';
    color = '#3b82f6';
  } else if (['pending review', 'low stock', 'needs revision', 'unread', 'pending', 'no', 'high stock'].includes(valLower)) {
    bg = 'rgba(245, 158, 11, 0.15)';
    color = '#f59e0b';
  }
  
  if (bg) {
    return `<span style="padding: 4px 10px; border-radius: 9999px; font-size: 11px; font-weight: 600; background: ${bg}; color: ${color}; text-transform: uppercase; letter-spacing: 0.05em; display: inline-block;">${text}</span>`;
  }
  return text;
}

function generateCSVReport(typeLabel, headers, dataRows, type) {
  let csvContent = "data:text/csv;charset=utf-8,";
  
  // Add UTF-8 BOM for Excel compatibility
  csvContent += "\uFEFF";
  
  // Add headers
  csvContent += headers.map(h => `"${h.replace(/"/g, '""')}"`).join(",") + "\n";
  
  // Add rows
  dataRows.forEach(row => {
    csvContent += row.map(cell => `"${cell.replace(/"/g, '""')}"`).join(",") + "\n";
  });
  
  const encodedUri = encodeURI(csvContent);
  const link = document.createElement("a");
  link.setAttribute("href", encodedUri);
  link.setAttribute("download", `DesignDesk_${type}_Report_${new Date().toISOString().slice(0,10)}.csv`);
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  showToast('CSV downloaded successfully!');
}

function generatePDFReport(typeLabel, headers, dataRows, type) {
  const dateStr = new Date().toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' });
  
  // Create wrapper offscreen but in-viewport so browser lay it out perfectly
  const wrapper = document.createElement('div');
  wrapper.style.position = 'fixed';
  wrapper.style.top = '0';
  wrapper.style.left = '0';
  wrapper.style.width = '1000px';
  wrapper.style.zIndex = '-9999';
  wrapper.style.background = 'white';
  wrapper.style.pointerEvents = 'none';
  wrapper.style.overflow = 'hidden';

  const reportContainer = document.createElement('div');
  reportContainer.style.padding = '40px';
  reportContainer.style.background = 'white';
  reportContainer.style.color = '#111';
  reportContainer.style.fontFamily = '"Plus Jakarta Sans", "Outfit", Helvetica, Arial, sans-serif';
  
  // Dynamic header style
  let headerHtml = `
    <div style="border-bottom: 2px solid #00618a; padding-bottom: 20px; margin-bottom: 24px; display: flex; justify-content: space-between; align-items: flex-end;">
      <div>
        <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 4px;">
          <div style="width: 12px; height: 12px; border-radius: 50%; background: #00618a;"></div>
          <span style="font-weight: 800; font-size: 24px; color: #00618a; letter-spacing: -0.02em;">DesignDesk</span>
        </div>
        <div style="font-size: 16px; font-weight: 600; color: #4b5563;">${typeLabel}</div>
      </div>
      <div style="text-align: right; font-size: 12px; color: #6b7280; line-height: 1.5;">
        <div><strong>Studio Audit Report</strong></div>
        <div>Generated: ${dateStr}</div>
        <div>Scope: active projects & pipeline</div>
      </div>
    </div>
  `;

  const isClientSummary = (type === 'client_summary');
  let clientTitle = '';
  let clientContact = '';
  let projectsHeaders = [];
  let projectsData = [];
  let paymentsHeaders = [];
  let paymentsData = [];

  if (isClientSummary) {
    clientTitle = headers[0] || 'Individual Client Portfolio Ledger';
    clientContact = (dataRows[0] && dataRows[0][0]) || '';
    
    const fullRows = [headers].concat(dataRows);
    
    let activeProjIndex = -1;
    let paymentsIndex = -1;
    
    fullRows.forEach((r, idx) => {
      if (r.length > 0 && r[0].includes('--- ACTIVE PROJECTS ---')) {
        activeProjIndex = idx;
      }
      if (r.length > 0 && r[0].includes('--- PROJECT PAYMENTS & LEDGER ---')) {
        paymentsIndex = idx;
      }
    });
    
    if (activeProjIndex !== -1) {
      projectsHeaders = fullRows[activeProjIndex + 1] || [];
      let idx = activeProjIndex + 2;
      while (idx < fullRows.length && idx !== paymentsIndex) {
        let row = fullRows[idx];
        if (row.length === 0 || row.join('').trim() === '') {
          idx++;
          continue;
        }
        projectsData.push(row);
        idx++;
      }
    }
    
    if (paymentsIndex !== -1) {
      paymentsHeaders = fullRows[paymentsIndex + 1] || [];
      let idx = paymentsIndex + 2;
      while (idx < fullRows.length) {
        let row = fullRows[idx];
        if (row.length === 0 || row.join('').trim() === '') {
          idx++;
          continue;
        }
        paymentsData.push(row);
        idx++;
      }
    }
  }
  
  // Table headers for default reports
  let tableHeadersHtml = '<tr>';
  headers.forEach(h => {
    tableHeadersHtml += `<th style="padding: 12px 10px; text-align: left; border-bottom: 2px solid #e5e7eb; background-color: #f9fafb; font-weight: 700; font-size: 11px; color: #374151; text-transform: uppercase; letter-spacing: 0.05em;">${h}</th>`;
  });
  tableHeadersHtml += '</tr>';
  
  // Table rows for default reports
  let tableRowsHtml = '';
  dataRows.forEach((row, rIndex) => {
    const bg = rIndex % 2 === 0 ? '#ffffff' : '#f9fafb';
    tableRowsHtml += `<tr style="background-color: ${bg};">`;
    row.forEach(cell => {
      let formattedCell = getBadgeHtml(cell);
      tableRowsHtml += `<td style="padding: 10px 10px; border-bottom: 1px solid #f3f4f6; font-size: 11px; color: #4b5563; line-height: 1.4; vertical-align: middle;">${formattedCell}</td>`;
    });
    tableRowsHtml += '</tr>';
  });

  // Client Summary custom PDF rendering block
  let customPDFBodyHtml = '';
  if (isClientSummary) {
    let clientCardHtml = `
      <div style="background: #f0f8ff; border: 1px solid #cce3f0; border-radius: 12px; padding: 16px 20px; margin-bottom: 20px;">
        <h4 style="margin: 0; font-size: 16px; font-weight: 700; color: #00618a;">${clientTitle.replace('Individual Client Portfolio Ledger - ', '')}</h4>
        <p style="margin: 4px 0 0 0; font-size: 11px; color: #4b5563; font-weight: 500;">${clientContact}</p>
      </div>
    `;
    
    let projectsTableHtml = '';
    if (projectsData.length === 0) {
      projectsTableHtml = `<div style="padding: 15px; text-align: center; color: #6b7280; font-size: 11px; border: 1px dashed #e5e7eb; border-radius: 8px; margin-bottom: 20px;">No active projects assigned.</div>`;
    } else {
      let pHeadersHtml = '<tr>';
      projectsHeaders.forEach(h => {
        pHeadersHtml += `<th style="padding: 10px 12px; text-align: left; border-bottom: 2px solid #e5e7eb; background-color: #f9fafb; font-weight: 700; font-size: 10px; color: #374151; text-transform: uppercase;">${h}</th>`;
      });
      pHeadersHtml += '</tr>';
      
      let pRowsHtml = '';
      projectsData.forEach((row, idx) => {
        const bg = idx % 2 === 0 ? '#ffffff' : '#f9fafb';
        pRowsHtml += `<tr style="background-color: ${bg};">`;
        row.forEach(cell => {
          let formattedCell = getBadgeHtml(cell);
          pRowsHtml += `<td style="padding: 10px 12px; border-bottom: 1px solid #f3f4f6; font-size: 10px; color: #4b5563; vertical-align: middle;">${formattedCell}</td>`;
        });
        pRowsHtml += '</tr>';
      });
      
      projectsTableHtml = `
        <table style="width: 100%; border-collapse: collapse; margin-bottom: 24px; border: 1px solid #e5e7eb; border-radius: 8px; overflow: hidden;">
          <thead>${pHeadersHtml}</thead>
          <tbody>${pRowsHtml}</tbody>
        </table>
      `;
    }
    
    let paymentsTableHtml = '';
    if (paymentsData.length === 0) {
      paymentsTableHtml = `<div style="padding: 15px; text-align: center; color: #6b7280; font-size: 11px; border: 1px dashed #e5e7eb; border-radius: 8px; margin-bottom: 20px;">No payment transactions recorded yet.</div>`;
    } else {
      let payHeadersHtml = '<tr>';
      paymentsHeaders.forEach(h => {
        payHeadersHtml += `<th style="padding: 10px 12px; text-align: left; border-bottom: 2px solid #e5e7eb; background-color: #f9fafb; font-weight: 700; font-size: 10px; color: #374151; text-transform: uppercase;">${h}</th>`;
      });
      payHeadersHtml += '</tr>';
      
      let payRowsHtml = '';
      paymentsData.forEach((row, idx) => {
        const bg = idx % 2 === 0 ? '#ffffff' : '#f9fafb';
        payRowsHtml += `<tr style="background-color: ${bg};">`;
        row.forEach(cell => {
          let formattedCell = getBadgeHtml(cell);
          payRowsHtml += `<td style="padding: 10px 12px; border-bottom: 1px solid #f3f4f6; font-size: 10px; color: #4b5563; vertical-align: middle;">${formattedCell}</td>`;
        });
        payRowsHtml += '</tr>';
      });
      
      paymentsTableHtml = `
        <table style="width: 100%; border-collapse: collapse; margin-bottom: 24px; border: 1px solid #e5e7eb; border-radius: 8px; overflow: hidden;">
          <thead>${payHeadersHtml}</thead>
          <tbody>${payRowsHtml}</tbody>
        </table>
      `;
    }
    
    customPDFBodyHtml = `
      ${clientCardHtml}
      <div style="margin-bottom: 8px;"><strong style="font-size: 12px; color: #00618a; text-transform: uppercase; letter-spacing: 0.05em;">📂 Active Projects Portfolio</strong></div>
      ${projectsTableHtml}
      <div style="margin-bottom: 8px;"><strong style="font-size: 12px; color: #e47911; text-transform: uppercase; letter-spacing: 0.05em;">💳 Project Payments & Ledger</strong></div>
      ${paymentsTableHtml}
    `;
  }
  
  // Dynamic footer
  let footerHtml = `
    <div style="margin-top: 40px; border-top: 1px solid #e5e7eb; padding-top: 15px; display: flex; justify-content: space-between; font-size: 10px; color: #9ca3af;">
      <span>DesignDesk Workspace Internal Intelligence Audit</span>
      <span>Confidential · Generated via DesignDesk Admin Panel</span>
    </div>
  `;
  
  reportContainer.innerHTML = `
    ${headerHtml}
    ${isClientSummary ? customPDFBodyHtml : `
    <table style="width: 100%; border-collapse: collapse; margin-top: 10px; table-layout: fixed; word-wrap: break-word;">
      <thead>${tableHeadersHtml}</thead>
      <tbody>${tableRowsHtml}</tbody>
    </table>
    `}
    ${footerHtml}
  `;
  
  wrapper.appendChild(reportContainer);
  document.body.appendChild(wrapper);
  
  const opt = {
    margin:       0.4,
    filename:     `DesignDesk_${type}_Report_${new Date().toISOString().slice(0,10)}.pdf`,
    image:        { type: 'jpeg', quality: 0.98 },
    html2canvas:  { scale: 2, useCORS: true, logging: false },
    jsPDF:        { unit: 'in', format: 'letter', orientation: 'landscape' }
  };
  
  showToast('Generating PDF file...');
  
  html2pdf().set(opt).from(reportContainer).save().then(() => {
    showToast('PDF downloaded successfully!');
    if (wrapper.parentNode) {
      wrapper.parentNode.removeChild(wrapper);
    }
  }).catch(err => {
    console.error('html2pdf error:', err);
    showToast('Error generating PDF.');
    if (wrapper.parentNode) {
      wrapper.parentNode.removeChild(wrapper);
    }
  });
}

function showInteractiveReportModal(type, typeLabel, headers, dataRows, user) {
  // Remove existing modal if any
  const existing = document.getElementById('report-preview-modal');
  if (existing) existing.remove();
  
  const modal = document.createElement('div');
  modal.id = 'report-preview-modal';
  modal.style.position = 'fixed';
  modal.style.top = '0';
  modal.style.left = '0';
  modal.style.width = '100%';
  modal.style.height = '100%';
  modal.style.backgroundColor = 'rgba(15, 23, 42, 0.75)';
  modal.style.backdropFilter = 'blur(16px)';
  modal.style.webkitBackdropFilter = 'blur(16px)';
  modal.style.display = 'flex';
  modal.style.alignItems = 'center';
  modal.style.justifyContent = 'center';
  modal.style.zIndex = '10000';
  modal.style.opacity = '0';
  modal.style.transition = 'opacity 0.25s cubic-bezier(0.4, 0, 0.2, 1)';
  modal.style.fontFamily = '"Outfit", "Plus Jakarta Sans", sans-serif';
  modal.style.padding = '20px';
  modal.style.boxSizing = 'border-box';

  let isClientSummary = (type === 'client_summary');
  let clientTitle = '';
  let clientContact = '';
  let projectsHeaders = [];
  let projectsData = [];
  let paymentsHeaders = [];
  let paymentsData = [];

  if (isClientSummary) {
    clientTitle = headers[0] || 'Individual Client Portfolio Ledger';
    clientContact = (dataRows[0] && dataRows[0][0]) || '';
    
    const fullRows = [headers].concat(dataRows);
    
    let activeProjIndex = -1;
    let paymentsIndex = -1;
    
    fullRows.forEach((r, idx) => {
      if (r.length > 0 && r[0].includes('--- ACTIVE PROJECTS ---')) {
        activeProjIndex = idx;
      }
      if (r.length > 0 && r[0].includes('--- PROJECT PAYMENTS & LEDGER ---')) {
        paymentsIndex = idx;
      }
    });
    
    if (activeProjIndex !== -1) {
      projectsHeaders = fullRows[activeProjIndex + 1] || [];
      let idx = activeProjIndex + 2;
      while (idx < fullRows.length && idx !== paymentsIndex) {
        let row = fullRows[idx];
        if (row.length === 0 || row.join('').trim() === '') {
          idx++;
          continue;
        }
        projectsData.push(row);
        idx++;
      }
    }
    
    if (paymentsIndex !== -1) {
      paymentsHeaders = fullRows[paymentsIndex + 1] || [];
      let idx = paymentsIndex + 2;
      while (idx < fullRows.length) {
        let row = fullRows[idx];
        if (row.length === 0 || row.join('').trim() === '') {
          idx++;
          continue;
        }
        paymentsData.push(row);
        idx++;
      }
    }
  }

  // Build headers for default table
  let tableHeadersHtml = '<tr>';
  headers.forEach(h => {
    tableHeadersHtml += `<th style="padding: 14px 16px; text-align: left; border-bottom: 2px solid rgba(0,0,0,0.06); background-color: #f8fafc; font-weight: 600; font-size: 13px; color: #475569; white-space: nowrap;">${h}</th>`;
  });
  tableHeadersHtml += '</tr>';
  
  // Build rows for default table
  let tableRowsHtml = '';
  dataRows.forEach((row) => {
    tableRowsHtml += `<tr style="transition: background-color 0.2s;">`;
    row.forEach(cell => {
      let formattedCell = getBadgeHtml(cell);
      tableRowsHtml += `<td style="padding: 12px 16px; border-bottom: 1px solid rgba(0,0,0,0.04); font-size: 13px; color: #334155; vertical-align: middle; white-space: nowrap; max-width: 300px; overflow: hidden; text-overflow: ellipsis;">${formattedCell}</td>`;
    });
    tableRowsHtml += '</tr>';
  });

  // Client Summary custom HTML layout
  let customBodyHtml = '';
  if (isClientSummary) {
    let clientCardHtml = `
      <div style="background: linear-gradient(135deg, rgba(0, 97, 138, 0.05) 0%, rgba(0, 170, 255, 0.03) 100%); border: 1px solid rgba(0, 97, 138, 0.1); border-radius: 16px; padding: 20px 24px; margin: 24px; display: flex; align-items: center; gap: 20px; box-shadow: 0 4px 15px rgba(0,0,0,0.01);">
        <div style="width: 56px; height: 56px; border-radius: 50%; background: #00618a; display: flex; align-items: center; justify-content: center; font-size: 24px; color: white; box-shadow: 0 4px 10px rgba(0,97,138,0.15);">👤</div>
        <div>
          <h4 style="margin: 0; font-size: 18px; font-weight: 700; color: #0f172a;">${clientTitle.replace('Individual Client Portfolio Ledger - ', '')}</h4>
          <p style="margin: 4px 0 0 0; font-size: 13px; color: #475569; font-weight: 500;">${clientContact}</p>
        </div>
      </div>
    `;
    
    let projectsTableHtml = '';
    if (projectsData.length === 0) {
      projectsTableHtml = `<div style="padding: 24px; text-align: center; color: #64748b; font-size: 13px; background: rgba(0,0,0,0.01); border-radius: 12px; margin: 0 24px 24px 24px; border: 1px dashed rgba(0,0,0,0.08);">No active projects assigned.</div>`;
    } else {
      let pHeadersHtml = '<tr>';
      projectsHeaders.forEach(h => {
        pHeadersHtml += `<th style="padding: 12px 16px; text-align: left; border-bottom: 2px solid rgba(0,0,0,0.06); background-color: #f8fafc; font-weight: 600; font-size: 13px; color: #475569;">${h}</th>`;
      });
      pHeadersHtml += '</tr>';
      
      let pRowsHtml = '';
      projectsData.forEach((row, idx) => {
        const bg = idx % 2 === 0 ? '#ffffff' : '#f8fafc';
        pRowsHtml += `<tr style="background-color: ${bg}; transition: background-color 0.2s;">`;
        row.forEach(cell => {
          let formattedCell = getBadgeHtml(cell);
          pRowsHtml += `<td style="padding: 12px 16px; border-bottom: 1px solid rgba(0,0,0,0.04); font-size: 13px; color: #334155; vertical-align: middle;">${formattedCell}</td>`;
        });
        pRowsHtml += '</tr>';
      });
      
      projectsTableHtml = `
        <div style="margin: 0 24px 24px 24px; border: 1px solid rgba(0,0,0,0.06); border-radius: 12px; overflow: hidden; box-shadow: 0 4px 12px rgba(0,0,0,0.02);">
          <table style="width: 100%; border-collapse: collapse;">
            <thead>${pHeadersHtml}</thead>
            <tbody>${pRowsHtml}</tbody>
          </table>
        </div>
      `;
    }
    
    let paymentsTableHtml = '';
    if (paymentsData.length === 0) {
      paymentsTableHtml = `<div style="padding: 24px; text-align: center; color: #64748b; font-size: 13px; background: rgba(0,0,0,0.01); border-radius: 12px; margin: 0 24px 24px 24px; border: 1px dashed rgba(0,0,0,0.08);">No payment transactions recorded yet.</div>`;
    } else {
      let payHeadersHtml = '<tr>';
      paymentsHeaders.forEach(h => {
        payHeadersHtml += `<th style="padding: 12px 16px; text-align: left; border-bottom: 2px solid rgba(0,0,0,0.06); background-color: #f8fafc; font-weight: 600; font-size: 13px; color: #475569;">${h}</th>`;
      });
      payHeadersHtml += '</tr>';
      
      let payRowsHtml = '';
      paymentsData.forEach((row, idx) => {
        const bg = idx % 2 === 0 ? '#ffffff' : '#f8fafc';
        payRowsHtml += `<tr style="background-color: ${bg}; transition: background-color 0.2s;">`;
        row.forEach(cell => {
          let formattedCell = getBadgeHtml(cell);
          payRowsHtml += `<td style="padding: 12px 16px; border-bottom: 1px solid rgba(0,0,0,0.04); font-size: 13px; color: #334155; vertical-align: middle;">${formattedCell}</td>`;
        });
        payRowsHtml += '</tr>';
      });
      
      paymentsTableHtml = `
        <div style="margin: 0 24px 24px 24px; border: 1px solid rgba(0,0,0,0.06); border-radius: 12px; overflow: hidden; box-shadow: 0 4px 12px rgba(0,0,0,0.02);">
          <table style="width: 100%; border-collapse: collapse;">
            <thead>${payHeadersHtml}</thead>
            <tbody>${payRowsHtml}</tbody>
          </table>
        </div>
      `;
    }
    
    customBodyHtml = `
      ${clientCardHtml}
      
      <div style="margin: 0 24px 10px 24px;">
        <h4 style="margin: 0 0 10px 0; font-size: 14px; font-weight: 700; color: #00618a; text-transform: uppercase; letter-spacing: 0.05em; display: flex; align-items: center; gap: 6px;">
          <span>📂</span> Active Projects Portfolio
        </h4>
      </div>
      ${projectsTableHtml}
      
      <div style="margin: 24px 24px 10px 24px;">
        <h4 style="margin: 0 0 10px 0; font-size: 14px; font-weight: 700; color: #e47911; text-transform: uppercase; letter-spacing: 0.05em; display: flex; align-items: center; gap: 6px;">
          <span>💳</span> Project Payments & Ledger
        </h4>
      </div>
      ${paymentsTableHtml}
    `;
  }

  modal.innerHTML = `
    <div id="report-preview-card" style="
      background: rgba(255, 255, 255, 0.95);
      border: 1px solid rgba(255, 255, 255, 0.6);
      border-radius: 24px;
      width: 100%;
      max-width: 1050px;
      max-height: 85vh;
      display: flex;
      flex-direction: column;
      box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.25);
      transform: scale(0.95);
      transition: transform 0.25s cubic-bezier(0.4, 0, 0.2, 1);
      box-sizing: border-box;
      overflow: hidden;
    ">
      <!-- Modal Header -->
      <div style="padding: 24px 28px; border-bottom: 1px solid rgba(0, 0, 0, 0.05); display: flex; justify-content: space-between; align-items: center; background: rgba(255,255,255,0.4);">
        <div>
          <div style="font-size: 12px; font-weight: 700; color: #00618a; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 2px;">DesignDesk Intelligence</div>
          <div style="font-size: 22px; font-weight: 700; color: #0f172a; display: flex; align-items: center; gap: 8px;">
            <span>📊</span> ${typeLabel} Preview
          </div>
        </div>
        <button id="close-modal-x" style="background: rgba(0,0,0,0.05); border: none; width: 36px; height: 36px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 18px; color: #64748b; cursor: pointer; transition: all 0.2s;" onmouseover="this.style.background='rgba(0,0,0,0.1)'; this.style.color='#0f172a'" onmouseout="this.style.background='rgba(0,0,0,0.05)'; this.style.color='#64748b'">✕</button>
      </div>

      <!-- Controls & Summary bar -->
      <div style="padding: 16px 28px; border-bottom: 1px solid rgba(0, 0, 0, 0.05); background: rgba(248, 250, 252, 0.5); display: flex; justify-content: space-between; align-items: center; gap: 20px; flex-wrap: wrap;">
        <!-- Search bar -->
        <div style="position: relative; flex: 1; min-width: 280px; max-width: 400px;">
          <span style="position: absolute; left: 14px; top: 50%; transform: translateY(-50%); font-size: 14px; color: #94a3b8;">🔍</span>
          <input type="text" id="report-modal-search" placeholder="Type here to search & filter rows..." style="
            width: 100%;
            padding: 10px 16px 10px 38px;
            border: 1px solid rgba(0,0,0,0.12);
            border-radius: 12px;
            background: white;
            font-family: inherit;
            font-size: 14px;
            color: #0f172a;
            outline: none;
            transition: all 0.2s;
            box-sizing: border-box;
          " onfocus="this.style.borderColor='#00618a'; this.style.boxShadow='0 0 0 3px rgba(0,97,138,0.1)'" onblur="this.style.borderColor='rgba(0,0,0,0.12)'; this.style.boxShadow='none'">
        </div>
        
        <!-- Summary Chip -->
        <div style="display: flex; align-items: center; gap: 12px;">
          <div style="padding: 6px 14px; background: rgba(0,97,138,0.08); border-radius: 9999px; font-size: 12px; font-weight: 600; color: #00618a;" id="report-modal-counter">
            Total records: ${isClientSummary ? (projectsData.length + paymentsData.length) : dataRows.length}
          </div>
          <div style="font-size: 12px; color: #64748b;">
            Date: ${new Date().toLocaleDateString('en-IN')}
          </div>
        </div>
      </div>

      <!-- Scrollable Table -->
      <div id="report-table-scroll-container" style="
        overflow: auto;
        flex: 1;
        background: #ffffff;
        margin: 0;
      ">
        ${isClientSummary ? customBodyHtml : `
        <table id="report-preview-table" style="
          width: 100%;
          border-collapse: collapse;
          border-spacing: 0;
        ">
          <thead>
            ${tableHeadersHtml}
          </thead>
          <tbody>
            ${tableRowsHtml}
          </tbody>
        </table>
        `}
      </div>

      <!-- Modal Footer -->
      <div style="padding: 20px 28px; border-top: 1px solid rgba(0, 0, 0, 0.05); display: flex; justify-content: space-between; align-items: center; background: rgba(248, 250, 252, 0.8);">
        <button id="close-modal-btn" class="btn btn-glass" style="padding: 12px 24px; border-radius: 12px; font-size: 14px; font-weight: 600; cursor: pointer;">Cancel</button>
        <div style="display: flex; gap: 12px;">
          <button id="download-pdf-modal" class="btn btn-warm" style="padding: 12px 24px; border-radius: 12px; font-size: 14px; font-weight: 600; cursor: pointer; display: flex; align-items: center; gap: 8px; background: linear-gradient(135deg, #e47911 0%, #ff9900 100%); border: none; box-shadow: 0 4px 14px rgba(228,121,17,0.3);">
            <span>📄</span> Download PDF
          </button>
        </div>
      </div>
    </div>
  `;

  document.body.appendChild(modal);

  // Trigger animations
  setTimeout(() => {
    modal.style.opacity = '1';
    modal.querySelector('#report-preview-card').style.transform = 'scale(1)';
  }, 10);

  // Close functionality
  const closeModal = () => {
    modal.style.opacity = '0';
    modal.querySelector('#report-preview-card').style.transform = 'scale(0.95)';
    setTimeout(() => {
      modal.remove();
    }, 250);
  };

  modal.querySelector('#close-modal-x').onclick = closeModal;
  modal.querySelector('#close-modal-btn').onclick = closeModal;
  
  modal.querySelector('#download-pdf-modal').onclick = () => {
    generatePDFReport(typeLabel, headers, dataRows, type);
    closeModal();
  };

  // Real-time search handler
  const searchInput = modal.querySelector('#report-modal-search');
  searchInput.oninput = (e) => {
    const query = e.target.value.toLowerCase();
    const trs = modal.querySelectorAll('#report-preview-table tbody tr');
    let visible = 0;
    
    trs.forEach(tr => {
      const text = tr.innerText.toLowerCase();
      if (text.includes(query)) {
        tr.style.display = '';
        visible++;
      } else {
        tr.style.display = 'none';
      }
    });
    
    modal.querySelector('#report-modal-counter').textContent = `Showing ${visible} of ${dataRows.length}`;
  };
  
  // Row hover coloring & striping
  const tableRows = modal.querySelectorAll('#report-preview-table tbody tr');
  tableRows.forEach((tr, index) => {
    tr.style.backgroundColor = index % 2 === 0 ? '#ffffff' : '#f8fafc';
    tr.onmouseover = () => {
      tr.style.backgroundColor = 'rgba(0,97,138,0.04)';
    };
    tr.onmouseout = () => {
      tr.style.backgroundColor = index % 2 === 0 ? '#ffffff' : '#f8fafc';
    };
  });
}

function handleReportTypeChange(val) {
  const filterDiv = document.getElementById('secondary-report-filter');
  if (filterDiv) {
    if (val === 'client_summary') {
      filterDiv.style.display = 'block';
    } else {
      filterDiv.style.display = 'none';
    }
  }
}

async function searchReportClients(val) {
  const select = document.getElementById('report-client-select');
  if (!select) return;
  
  const query = val.trim();
  if (!query) {
    // Restore default active clients
    if (window.reportProjects) {
      select.innerHTML = '';
      const seenClients = new Set();
      window.reportProjects.forEach(p => {
        if (p.client_id && !seenClients.has(p.client_id)) {
          seenClients.add(p.client_id);
          const cName = p.client_name || 'Client';
          select.innerHTML += `<option value="${p.client_id}">${cName}</option>`;
        }
      });
      if (seenClients.size === 0) {
        select.innerHTML = '<option value="">No active clients found</option>';
      }
    }
    return;
  }
  
  try {
    const res = await fetch(`${API_BASE_URL}/api/users/search?q=${encodeURIComponent(query)}`);
    if (!res.ok) return;
    const data = await res.json();
    
    select.innerHTML = '';
    const clients = data.users.filter(u => u.role === 'user');
    
    if (clients.length === 0) {
      select.innerHTML = '<option value="">No matching clients found</option>';
    } else {
      clients.forEach(c => {
        const fullName = `${c.first_name} ${c.last_name || ''}`.trim() || c.email;
        select.innerHTML += `<option value="${c.id}">${fullName} (${c.email})</option>`;
      });
    }
  } catch (e) {
    console.error('Error searching report clients:', e);
  }
}

function downloadReport(format = 'pdf') {
  const user = JSON.parse(localStorage.getItem('user'));
  if (!user || user.role !== 'admin') return;
  
  const select = document.getElementById('report-type-select');
  if (!select) return;
  
  const type = select.value;
  let url = `${API_BASE_URL}/api/reports/download?user_id=${user.id}&type=${type}`;
  
  if (type === 'client_summary') {
    const clientSelect = document.getElementById('report-client-select');
    if (clientSelect && clientSelect.value) {
      url += `&client_id=${clientSelect.value}`;
    }
  }
  
  const typeLabel = select.options[select.selectedIndex].text;

  showToast('Fetching report dataset...');
  
  fetch(url).then(async (res) => {
    if (!res.ok) throw new Error('Failed to fetch CSV data');
    const csvText = await res.text();
    
    // Parse CSV Text
    let rows = [];
    let row = [];
    let col = '';
    let inQuotes = false;
    for(let i=0; i<csvText.length; i++) {
      let c = csvText[i];
      if (inQuotes) {
        if (c === '"') {
          if (csvText[i+1] === '"') { col += '"'; i++; }
          else { inQuotes = false; }
        } else { col += c; }
      } else {
        if (c === '"') { inQuotes = true; }
        else if (c === ',') { row.push(col); col = ''; }
        else if (c === '\n') { row.push(col); rows.push(row); row = []; col = ''; }
        else if (c !== '\r') { col += c; }
      }
    }
    if (col || row.length > 0) { row.push(col); rows.push(row); }
    
    rows = rows.filter(r => r.join('').trim() !== '');
    if (rows.length === 0) {
      showToast('No records found for this report.');
      return;
    }
    
    const headers = rows[0];
    const dataRows = rows.slice(1);
    
    // Launch dynamic interactive preview modal!
    showInteractiveReportModal(type, typeLabel, headers, dataRows, user);
    
  }).catch(e => {
    console.error('Fetch error:', e);
    showToast('Error loading report dataset.');
  });
}
async function fetchReports() {
  const user = JSON.parse(localStorage.getItem('user'));
  if (!user) return;
  
  // Update title for client
  const dashTitle = document.getElementById('reports-dash-title');
  if (dashTitle && user.role !== 'admin') {
    dashTitle.textContent = 'My Payments & Financials';
    const greeting = document.querySelector('.dash-greeting');
    if (greeting) greeting.textContent = 'Your project transaction history & budget tracking 📊';
  }

  try {
    const res = await fetch(`${API_BASE_URL}/api/reports?user_id=${user.id}`);
    if (!res.ok) return;
    const data = await res.json();
    
    // Update summary
    document.getElementById('report-total-budget').textContent = `₹${data.total_budget.toLocaleString('en-IN')}`;
    document.getElementById('report-total-rev').textContent = `₹${data.total_revenue.toLocaleString('en-IN')}`;
    document.getElementById('report-pending-bal').textContent = `₹${data.pending_balances.toLocaleString('en-IN')}`;

    // Populate Payment Dropdown in Reports Panel
    const paySelect = document.getElementById('report-payment-project-select');
    if (paySelect) {
      paySelect.innerHTML = '<option value="">Select Project...</option>';
      data.projects.forEach(p => {
        paySelect.innerHTML += `<option value="${p.id}">${p.name} (${p.client_name})</option>`;
      });
    }

    // Save dynamic datasets globally on window
    window.reportProjects = data.projects || [];
    window.reportPayments = data.payments || [];
    
    // Call modular renders
    renderReportBalances();
    renderReportTransactions();

    // Populate Client Select for individual client reports
    const clientSelect = document.getElementById('report-client-select');
    if (clientSelect) {
      clientSelect.innerHTML = '';
      const seenClients = new Set();
      data.projects.forEach(p => {
        if (p.client_id && !seenClients.has(p.client_id)) {
          seenClients.add(p.client_id);
          const cName = p.client_name || 'Client';
          clientSelect.innerHTML += `<option value="${p.client_id}">${cName}</option>`;
        }
      });
      if (seenClients.size === 0) {
        clientSelect.innerHTML = '<option value="">No active clients found</option>';
      }
    }
  } catch(e) {
    console.error('Fetch Reports Error:', e);
  }
}

window.reportProjects = [];
window.reportPayments = [];
window.showAllReportBalances = false;
window.showAllReportTransactions = false;

function toggleAllBalancesView() {
  window.showAllReportBalances = !window.showAllReportBalances;
  renderReportBalances();
}

function toggleAllTransactionsView() {
  window.showAllReportTransactions = !window.showAllReportTransactions;
  renderReportTransactions();
}

function renderReportBalances() {
  const projContainer = document.getElementById('report-projects-progress-list') || document.getElementById('report-projects-container');
  if (!projContainer) return;
  
  if (!window.reportProjects || window.reportProjects.length === 0) {
    projContainer.innerHTML = '<div style="color: var(--text-3); font-size: 13px;">No projects yet.</div>';
    const footer = document.getElementById('report-balances-footer');
    if (footer) footer.style.display = 'none';
  } else {
    const limit = 5;
    const showAll = window.showAllReportBalances || false;
    let visible = showAll ? window.reportProjects : window.reportProjects.slice(0, limit);
    
    let html = '';
    visible.forEach(p => {
      const budget = parseFloat(p.budget) || 0;
      const paid = parseFloat(p.amount_paid) || 0;
      const progress = budget > 0 ? (paid / budget) * 100 : 0;
      html += `
        <div style="background: rgba(255,255,255,0.05); padding: 12px; border-radius: 8px;">
          <div style="display: flex; justify-content: space-between; font-size: 13px; font-weight: 500; margin-bottom: 4px; color: var(--text);">
            <span>${p.name}</span>
            <span>₹${paid.toLocaleString('en-IN')} / ₹${budget.toLocaleString('en-IN')}</span>
          </div>
          <div style="font-size: 11px; color: var(--text-3); margin-bottom: 8px;">Client: ${p.client_name}</div>
          <div style="height: 4px; background: rgba(255,255,255,0.1); border-radius: 2px; overflow: hidden;">
            <div style="height: 100%; width: ${progress}%; background: var(--success);"></div>
          </div>
        </div>
      `;
    });
    projContainer.innerHTML = html;
    
    // Update the footer in real-time
    const footer = document.getElementById('report-balances-footer');
    const toggleBtn = document.getElementById('toggle-all-balances-btn');
    if (footer && toggleBtn) {
      if (window.reportProjects.length > limit) {
        footer.style.display = 'flex';
        toggleBtn.textContent = showAll ? 'Show Less' : `View All Balances (${window.reportProjects.length})`;
      } else {
        footer.style.display = 'none';
      }
    }
  }
}

function renderReportTransactions() {
  const payContainer = document.getElementById('report-recent-transactions');
  if (!payContainer) return;
  
  if (!window.reportPayments || window.reportPayments.length === 0) {
    payContainer.innerHTML = '<div style="color: var(--text-3); font-size: 13px;">No payments recorded yet.</div>';
    const footer = document.getElementById('report-transactions-footer');
    if (footer) footer.style.display = 'none';
  } else {
    const limit = 5;
    const showAll = window.showAllReportTransactions || false;
    let visible = showAll ? window.reportPayments : window.reportPayments.slice(0, limit);
    
    let html = '';
    visible.forEach(pay => {
      const date = new Date(pay.created_at).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' });
      html += `
        <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid rgba(0,0,0,0.05); padding-bottom: 8px; margin-bottom: 8px;">
          <div>
            <div style="font-size: 13px; font-weight: 500; color: #111;">${pay.project_name}</div>
            <div style="font-size: 11px; color: #6b7280; margin-top: 2px;">
              ${date} · ${pay.payment_method || 'Payment'} ${pay.notes ? ' · ' + pay.notes : ''}
            </div>
          </div>
          <div style="font-weight: 600; color: #008800;">+₹${parseFloat(pay.amount).toLocaleString('en-IN')}</div>
        </div>
      `;
    });
    payContainer.innerHTML = html;
    
    // Update the footer in real-time
    const footer = document.getElementById('report-transactions-footer');
    const toggleBtn = document.getElementById('toggle-all-transactions-btn');
    if (footer && toggleBtn) {
      if (window.reportPayments.length > limit) {
        footer.style.display = 'flex';
        toggleBtn.textContent = showAll ? 'Show Less' : `View All Transactions (${window.reportPayments.length})`;
      } else {
        footer.style.display = 'none';
      }
    }
  }
}

async function submitPayment() {
  const isReportsOpen = document.getElementById('reports-panel').classList.contains('open');
  const prefix = isReportsOpen ? 'report-' : '';

  const select = document.getElementById(prefix + 'payment-project-select');
  const amountInput = document.getElementById(prefix + 'payment-amount');
  const notesInput = document.getElementById(prefix + 'payment-notes');

  if (!select || !amountInput) return;

  const projectId = select.value;
  const amount = amountInput.value.trim();
  const notes = notesInput ? notesInput.value.trim() : '';

  if (!projectId || !amount) {
    showToast('Please select a project and enter an amount.');
    return;
  }

  const methodInput = document.getElementById(prefix + 'payment-method');
  const method = methodInput ? methodInput.value : 'Other';

  try {
    const res = await fetch(`${API_BASE_URL}/api/payments`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ 
        project_id: projectId, 
        amount: amount.replace(/,/g, ''), 
        notes: notes,
        payment_method: method 
      })
    });
    
    if (res.ok) {
      showToast('🎉 Payment recorded successfully!');
      fetchProjects(); // Refresh to show new budget/amount paid if applicable
      fetchAdminStats(); // Refresh revenue stats
      fetchReports(); // Sync Reports panel immediately
      amountInput.value = '';
      if(notesInput) notesInput.value = '';
    } else {
      const data = await res.json();
      showToast('Error: ' + (data.error || 'Failed to record payment.'));
    }
  } catch(e) {
    console.error('Payment Error:', e);
    showToast('Network error recording payment.');
  }
}

/* FILES & MOODBOARDS */
async function fetchFilesDynamic(pid) {
  const grid = document.getElementById('panel-moodboards-grid');
  if (!grid) return;
  try {
    const res = await fetch(`${API_BASE_URL}/api/projects/${pid}/files`);
    if (!res.ok) return;
    const data = await res.json();
    let html = '';
    
    if (!data.files || data.files.length === 0) {
      html = `<div style="grid-column: 1/-1; padding: 40px; text-align: center; color: var(--text-3); font-size: 14px;">No files uploaded yet.</div>`;
    } else {
      data.files.forEach(f => {
        // Build absolute url for file
        const url = `${API_BASE_URL}/${f.filepath}`;
        const ext = f.filename.split('.').pop().toLowerCase();
        
        let contentHtml = '';
        if (['jpg', 'jpeg', 'png', 'gif', 'webp'].includes(ext)) {
          contentHtml = `<div style="width: 100%; height: 100%; border-radius: 10px; background: url('${url}') center/cover;"></div>`;
        } else if (ext === 'pdf') {
          contentHtml = `<div style="width: 100%; height: 100%; border-radius: 10px; background: rgba(255,255,255,0.05); display: flex; flex-direction: column; align-items: center; justify-content: center; color: var(--text);">
            <div style="font-size: 32px; margin-bottom: 8px; color: #ff5252;">📄</div>
            <div style="font-size: 12px; text-align: center; word-break: break-all; padding: 0 10px; opacity: 0.8;">${f.filename}</div>
          </div>`;
        } else {
          contentHtml = `<div style="width: 100%; height: 100%; border-radius: 10px; background: rgba(255,255,255,0.05); display: flex; flex-direction: column; align-items: center; justify-content: center; color: var(--text);">
            <div style="font-size: 32px; margin-bottom: 8px; color: var(--accent);">📁</div>
            <div style="font-size: 12px; text-align: center; word-break: break-all; padding: 0 10px; opacity: 0.8;">${f.filename}</div>
          </div>`;
        }
        
        html += `
          <div style="aspect-ratio: 1; border-radius: 10px; border: 1px solid rgba(255,255,255,0.1); cursor: pointer; transition: transform 0.2s;" onmouseover="this.style.transform='scale(1.03)'" onmouseout="this.style.transform='scale(1)'" onclick="window.open('${url}','_blank')" title="${f.filename}">
            ${contentHtml}
          </div>
        `;
      });
    }
    grid.innerHTML = html;
  } catch(e) {
    console.error(e);
  }
}

async function handleFileUpload(event) {
  const file = event.target.files[0];
  if (!file || !activeProjectId) return;
  if (activeProjectId === 'guest-preview') {
    showGuestGateModal('upload project files and layouts');
    return;
  }
  
  const user = JSON.parse(localStorage.getItem('user'));
  if (!user) return;
  
  const formData = new FormData();
  formData.append('file', file);
  formData.append('uploader_id', user.id);
  
  try {
    const res = await fetch(`${API_BASE_URL}/api/projects/${activeProjectId}/files`, {
      method: 'POST',
      body: formData
    });
    if (res.ok) {
      showToast('File uploaded successfully!');
      fetchFilesDynamic(activeProjectId);
    } else {
      showToast('Failed to upload file.');
    }
  } catch(e) {
    console.error(e);
    showToast('Upload error.');
  }
}

async function fetchInventory() {
  const user = JSON.parse(localStorage.getItem('user'));
  if (!user || user.role !== 'admin') return;

  const container = document.getElementById('inventory-list-container');
  const widget = document.getElementById('designer-inventory-widget');
  const panelContainer = document.getElementById('panel-inventory-list-container');
  const panelTotalBadge = document.getElementById('panel-inv-total-badge');
  
  try {
    const res = await fetch(`${API_BASE_URL}/api/inventory/${user.id}`);
    if (res.ok) {
      const data = await res.json();
      const items = data.inventory || [];
      
      window.inventoryItems = items;
      renderInventoryList();
      
      let widgetHtml = '';
      let panelHtml = '';
      let lowCount = 0;
      
      if (items.length === 0) {
        widgetHtml = '<div style="color: var(--text-3); font-size: 13px;">No materials in stock.</div>';
        panelHtml = '<div style="color: var(--text-3); text-align: center; padding: 40px; font-size: 14px;">No materials currently tracked. Use the form above to add your first item.</div>';
      } else {
        // Group items by project/client
        const groups = {};
        items.forEach(item => {
          const key = item.project_id || 'global';
          const name = item.project_name ? `📁 Project: ${item.project_name}` : '🏠 Global Studio Stock';
          if (!groups[key]) {
            groups[key] = {
              name: name,
              items: []
            };
          }
          groups[key].items.push(item);
        });

        // Generate HTML for dashboard side panel list
        Object.keys(groups).forEach(key => {
          const group = groups[key];
          panelHtml += `
            <div class="project-stock-section" style="margin-bottom: 24px;">
              <div style="font-size: 12px; font-weight: 700; color: var(--accent); background: rgba(0, 97, 138, 0.05); padding: 8px 14px; border-radius: 8px; margin-bottom: 12px; display: flex; align-items: center; justify-content: space-between;">
                <span>${group.name}</span>
                <span style="opacity: 0.7; font-size: 10px; font-weight: 600;">${group.items.length} items</span>
              </div>
              <div style="display: flex; flex-direction: column; gap: 10px;">
          `;
          
          group.items.forEach(item => {
            let statusBadgeColor = 'rgba(0,170,255,0.1)';
            let statusTextColor = 'var(--accent)';
            if (item.status === 'Low Stock') {
              statusBadgeColor = 'rgba(228,121,17,0.1)';
              statusTextColor = 'var(--accent-warm)';
              lowCount++;
            } else if (item.status === 'Out of Stock') {
              statusBadgeColor = 'rgba(255,82,82,0.1)';
              statusTextColor = 'var(--danger)';
              lowCount++;
            }
            
            const uprice = parseFloat(item.unit_price) || 0;
            
            panelHtml += `
              <div class="d-card glass" style="padding: 14px 18px; display: flex; justify-content: space-between; align-items: center; border-radius: 12px; border: 1px solid rgba(0,0,0,0.04); background: white; box-shadow: 0 2px 8px rgba(0,0,0,0.01); gap: 10px;">
                <div style="flex: 1; min-width: 0;">
                  <div style="font-weight: 600; font-size: 14px; color: var(--text); overflow: hidden; text-overflow: ellipsis; white-space: nowrap;" title="${item.item_name}">${item.item_name}</div>
                  <div style="display: flex; gap: 8px; align-items: center; margin-top: 4px; flex-wrap: wrap;">
                    <span class="badge" style="background: ${statusBadgeColor}; color: ${statusTextColor}; font-size: 9px; padding: 2px 6px; border-radius: var(--r-pill); font-weight: 600;">${item.status}</span>
                    <span style="font-size: 11px; color: var(--text-2); font-weight: 500;">${item.quantity} ${item.unit}</span>
                    ${uprice > 0 ? `<span style="font-size: 11px; color: var(--accent); font-weight: 600;">₹${uprice.toLocaleString('en-IN')}/unit</span>` : ''}
                  </div>
                </div>
                
                <!-- Real-time Quick Adjuster -->
                <div style="display: flex; align-items: center; gap: 6px; background: rgba(0,0,0,0.03); padding: 3px 6px; border-radius: 8px; border: 1px solid rgba(0,0,0,0.04);">
                  <button class="btn btn-sm" style="min-width: 24px; height: 24px; padding: 0; display: flex; align-items: center; justify-content: center; background: white; border: 1px solid rgba(0,0,0,0.08); border-radius: 5px; font-weight: 700; color: var(--text-2); cursor: pointer;" onclick="adjustInventoryQty(${item.id}, ${item.quantity - 1})">-</button>
                  <span style="font-size: 12px; font-weight: 700; color: var(--text); min-width: 24px; text-align: center;">${item.quantity}</span>
                  <button class="btn btn-sm" style="min-width: 24px; height: 24px; padding: 0; display: flex; align-items: center; justify-content: center; background: white; border: 1px solid rgba(0,0,0,0.08); border-radius: 5px; font-weight: 700; color: var(--text-2); cursor: pointer;" onclick="adjustInventoryQty(${item.id}, ${item.quantity + 1})">+</button>
                </div>
                
                <button class="btn btn-glass btn-sm" style="color: var(--danger); border-color: transparent; padding: 4px 8px; font-weight: 600; font-size: 11px;" onclick="deleteInventoryItem(${item.id})">✕</button>
              </div>
            `;
          });
          
          panelHtml += `
              </div>
            </div>
          `;
        });

        // Top 5 materials summary for dashboard widget
        items.forEach((item, index) => {
          let statusColor = 'var(--text-2)';
          let barColor = 'var(--success)';
          let barWidth = '80%';
          if (item.status === 'Low Stock') {
            statusColor = 'var(--accent-warm)';
            barColor = 'var(--accent-warm)';
            barWidth = '20%';
          } else if (item.status === 'Out of Stock') {
            statusColor = 'var(--danger)';
            barColor = 'var(--danger)';
            barWidth = '5%';
          }
          if (index < 5) {
            widgetHtml += `
              <div class="budget-item">
                <div class="bi-label" style="display:flex; justify-content:space-between; width:100%">
                  <span>${item.item_name}</span>
                  <span style="font-size: 9px; opacity:0.6">${item.project_name ? '📁 ' + item.project_name.substring(0, 12) + '...' : '🏠 Studio'}</span>
                </div>
                <div class="bi-bar">
                  <div class="bi-fill" style="width:${barWidth};background:${barColor}"></div>
                </div>
                <div class="bi-val" style="font-size:11px;color:${statusColor}">${item.quantity} ${item.unit} ${item.status !== 'In Stock' ? '⚠' : ''}</div>
              </div>
            `;
          }
        });
      }
      
      if (widget) widget.innerHTML = widgetHtml;
      if (panelContainer) panelContainer.innerHTML = panelHtml;
      if (panelTotalBadge) panelTotalBadge.textContent = `${items.length} items`;
      
      const badge = document.getElementById('inv-low-badge');
      if (badge) {
        if (lowCount > 0) {
          badge.textContent = `${lowCount} low`;
          badge.style.display = 'inline-block';
        } else {
          badge.style.display = 'none';
        }
      }
    }
  } catch(e) {
    console.error(e);
  }
}

window.inventoryItems = [];
window.showAllInventory = false;

function toggleAllInventoryView() {
  window.showAllInventory = !window.showAllInventory;
  renderInventoryList();
}

function renderInventoryList() {
  const container = document.getElementById('inventory-list-container');
  if (!container) return;

  if (!window.inventoryItems || window.inventoryItems.length === 0) {
    container.innerHTML = '<div style="color: var(--text-3); text-align: center; padding: 20px;">No materials added yet.</div>';
    const footer = document.getElementById('inventory-footer');
    if (footer) footer.style.display = 'none';
    return;
  }

  // Group items by project/client
  const groups = {};
  window.inventoryItems.forEach(item => {
    const key = item.project_id || 'global';
    const name = item.project_name ? `📁 Project: ${item.project_name}` : '🏠 Global Studio Stock';
    if (!groups[key]) {
      groups[key] = {
        name: name,
        items: []
      };
    }
    groups[key].items.push(item);
  });

  const groupKeys = Object.keys(groups);
  const limit = 3;
  const showAll = window.showAllInventory || false;
  const visibleKeys = showAll ? groupKeys : groupKeys.slice(0, limit);

  let html = '';
  visibleKeys.forEach(key => {
    const group = groups[key];
    html += `
      <div class="project-stock-section" style="margin-bottom: 28px; background: rgba(255,255,255,0.4); border-radius: 16px; padding: 16px; border: 1px solid rgba(0,0,0,0.03);">
        <div style="font-size: 14px; font-weight: 700; color: var(--accent); background: rgba(0, 97, 138, 0.05); padding: 10px 16px; border-radius: 10px; margin-bottom: 14px; display: flex; align-items: center; justify-content: space-between;">
          <span>${group.name}</span>
          <span style="opacity: 0.8; font-size: 11px; font-weight: 600; background: var(--accent); color: white; padding: 2px 8px; border-radius: 10px;">${group.items.length} items</span>
        </div>
        <div style="display: flex; flex-direction: column; gap: 12px;">
    `;
    
    group.items.forEach(item => {
      let statusColor = 'var(--text-2)';
      if (item.status === 'Low Stock') {
        statusColor = 'var(--accent-warm)';
      } else if (item.status === 'Out of Stock') {
        statusColor = 'var(--danger)';
      }
      
      const uprice = parseFloat(item.unit_price) || 0;
      const totalCost = uprice * parseInt(item.quantity);
      
      html += `
        <div class="d-card glass" style="padding: 16px 20px; display: flex; justify-content: space-between; align-items: center; background: white; border: 1px solid rgba(0,0,0,0.03);">
          <div>
            <div style="font-weight: 600; font-size: 15px; color: var(--text);">${item.item_name}</div>
            <div style="font-size: 12px; color: ${statusColor}; margin-top: 4px; font-weight: 500;">
              ${item.quantity} ${item.unit} · ${item.status}
              ${uprice > 0 ? ` · ₹${uprice.toLocaleString('en-IN', {minimumFractionDigits: 2})}/unit (Total Cost: ₹${totalCost.toLocaleString('en-IN', {minimumFractionDigits: 2})})` : ''}
            </div>
          </div>
          <button class="btn btn-glass btn-sm" style="color: var(--danger); border-color: transparent;" onclick="deleteInventoryItem(${item.id})">Remove</button>
        </div>
      `;
    });
    
    html += `
        </div>
      </div>
    `;
  });

  container.innerHTML = html;

  // Handle footer toggle button
  const footer = document.getElementById('inventory-footer');
  const toggleBtn = document.getElementById('toggle-all-inventory-btn');
  if (footer && toggleBtn) {
    if (groupKeys.length > limit) {
      footer.style.display = 'flex';
      toggleBtn.textContent = showAll ? 'Show Less' : `View All Materials (${groupKeys.length} projects)`;
    } else {
      footer.style.display = 'none';
    }
  }
}

async function adjustInventoryQty(id, newQty) {
  if (newQty < 0) return;
  try {
    const res = await fetch(`${API_BASE_URL}/api/inventory/${id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ quantity: newQty })
    });
    if (res.ok) {
      fetchInventory();
    }
  } catch(e) {
    console.error(e);
  }
}

async function addInventoryItemFromPanel() {
  const user = JSON.parse(localStorage.getItem('user'));
  if (!user || user.role !== 'admin') return;

  const nameInput = document.getElementById('panel-inv-name');
  const qtyInput = document.getElementById('panel-inv-qty');
  const unitInput = document.getElementById('panel-inv-unit');
  const priceInput = document.getElementById('panel-inv-price');
  const projSelect = document.getElementById('panel-inv-project-select');
  
  if (!nameInput || !qtyInput || !unitInput) return;
  
  const item_name = nameInput.value.trim();
  const quantity = qtyInput.value.trim() || 0;
  const unit = unitInput.value.trim() || 'units';
  const unit_price = priceInput ? parseFloat(priceInput.value) || 0 : 0;
  const project_id = projSelect ? projSelect.value : null;
  
  if (!item_name) return showToast('Please enter an item name');
  
  try {
    const res = await fetch(`${API_BASE_URL}/api/inventory`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        designer_id: user.id,
        item_name,
        quantity,
        unit,
        unit_price,
        project_id: project_id || null
      })
    });
    
    if (res.ok) {
      nameInput.value = '';
      qtyInput.value = '';
      if (priceInput) priceInput.value = '';
      showToast('Item added to inventory & synced with project spending!');
      fetchInventory();
    }
  } catch(e) {
    console.error(e);
  }
}

async function addInventoryItem() {
  const user = JSON.parse(localStorage.getItem('user'));
  if (!user || user.role !== 'admin') return;

  const nameInput = document.getElementById('inv-name');
  const qtyInput = document.getElementById('inv-qty');
  const unitInput = document.getElementById('inv-unit');
  const priceInput = document.getElementById('inv-price');
  const projSelect = document.getElementById('inv-project-select');
  
  if (!nameInput || !qtyInput || !unitInput) return;
  
  const item_name = nameInput.value.trim();
  const quantity = qtyInput.value.trim() || 0;
  const unit = unitInput.value.trim() || 'units';
  const unit_price = priceInput ? parseFloat(priceInput.value) || 0 : 0;
  const project_id = projSelect ? projSelect.value : null;
  
  if (!item_name) return showToast('Please enter an item name');
  
  try {
    const res = await fetch(`${API_BASE_URL}/api/inventory`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        designer_id: user.id,
        item_name,
        quantity,
        unit,
        unit_price,
        project_id: project_id || null
      })
    });
    
    if (res.ok) {
      nameInput.value = '';
      qtyInput.value = '';
      if (priceInput) priceInput.value = '';
      showToast('Item added to inventory & synced with project spending!');
      fetchInventory();
    }
  } catch(e) {
    console.error(e);
  }
}

async function deleteInventoryItem(id) {
  try {
    const res = await fetch(`${API_BASE_URL}/api/inventory/${id}`, {
      method: 'DELETE'
    });
    if (res.ok) {
      showToast('Item removed & synced with project spending!');
      fetchInventory();
    }
  } catch(e) {
    console.error(e);
  }
}

async function uploadLayout() {
  if (!activeProjectId) return;
  const fileInput = document.getElementById('layout-file');
  const dimsInput = document.getElementById('layout-dimensions');
  
  const formData = new FormData();
  if (fileInput && fileInput.files[0]) {
    formData.append('layout_image', fileInput.files[0]);
  }
  if (dimsInput) {
    formData.append('dimensions', dimsInput.value);
  }
  
  try {
    const res = await fetch(`${API_BASE_URL}/api/projects/${activeProjectId}/layout`, {
      method: 'POST',
      body: formData
    });
    
    if (res.ok) {
      showToast('Layout saved successfully!');
      fetchProjects(); // Re-fetch data
      setTimeout(() => openPanel('project-panel-' + activeProjectId), 500); // Re-open panel to update view
    } else {
      showToast('Failed to save layout.');
    }
  } catch (e) {
    console.error(e);
    showToast('Error saving layout.');
  }
}

async function updateLayoutStatus(status) {
  if (!activeProjectId) return;
  if (activeProjectId === 'guest-preview') {
    if (window.allProjects && window.allProjects.length > 0) {
      window.allProjects[0].layout_status = status;
    }
    showToast(`Layout ${status === 'Approved' ? 'Approved ✓' : 'Revision Requested ✏️'}! Decision synced.`);
    renderActiveProjects();
    closePanel();
    return;
  }
  
  try {
    const res = await fetch(`${API_BASE_URL}/api/projects/${activeProjectId}/layout/status`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ status })
    });
    
    if (res.ok) {
      showToast(`Layout ${status === 'Approved' ? 'Approved ✓' : 'Revision Requested ✏️'}! Decision synced.`);
      await fetchProjects(); // Re-fetch data
      renderActiveProjects();
      closePanel();
    } else {
      showToast('Failed to update status.');
    }
  } catch (e) {
    console.error(e);
    showToast('Error updating status.');
  }
}

async function generateAILayout() {
  if (!activeProjectId) return;
  
  const btn = document.getElementById('ai-generate-btn');
  if (btn) {
    btn.disabled = true;
    btn.innerHTML = '✨ Generating...';
  }
  
  const dimsInput = document.getElementById('layout-dimensions');
  const notes = dimsInput ? dimsInput.value.trim() : '';
  
  try {
    const res = await fetch(`${API_BASE_URL}/api/projects/${activeProjectId}/generate-layout`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ notes })
    });
    
    if (res.ok) {
      showToast('AI Layout generated successfully!');
      fetchProjects(); // Re-fetch data
      setTimeout(() => openPanel('project-panel-' + activeProjectId), 500); // Re-open panel
    } else {
      showToast('Failed to generate AI layout.');
    }
  } catch (e) {
    console.error(e);
    showToast('Error generating AI layout.');
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.innerHTML = '✨ Generate with AI';
    }
  }
}

async function fetchExpenses(pid) {
  try {
    const res = await fetch(`${API_BASE_URL}/api/projects/${pid}/expenses`);
    if (res.ok) {
      const data = await res.json();
      
      const elTotal = document.getElementById('budget-total');
      const elSpent = document.getElementById('budget-spent');
      const elRemaining = document.getElementById('budget-remaining');
      
      if (elTotal) elTotal.textContent = '₹' + parseFloat(data.budget).toLocaleString('en-IN');
      if (elSpent) elSpent.textContent = '₹' + parseFloat(data.total_spent).toLocaleString('en-IN');
      if (elRemaining) elRemaining.textContent = '₹' + parseFloat(data.remaining).toLocaleString('en-IN');
      
      const elMat = document.getElementById('bdg-mat');
      const elLab = document.getElementById('bdg-lab');
      const elInst = document.getElementById('bdg-inst');
      const elOth = document.getElementById('bdg-oth');
      
      if (elMat) elMat.textContent = `Material: ₹${parseFloat(data.category_totals.Material || 0).toLocaleString('en-IN')}`;
      if (elLab) elLab.textContent = `Labor: ₹${parseFloat(data.category_totals.Labor || 0).toLocaleString('en-IN')}`;
      if (elInst) elInst.textContent = `Installation: ₹${parseFloat(data.category_totals.Installation || 0).toLocaleString('en-IN')}`;
      if (elOth) elOth.textContent = `Other: ₹${parseFloat(data.category_totals.Other || 0).toLocaleString('en-IN')}`;
      
      const list = document.getElementById('expense-list');
      if (list) {
        if (!data.expenses || data.expenses.length === 0) {
          list.innerHTML = '<div style="color:var(--text-3); text-align:center; padding: 20px;">No expenses logged yet.</div>';
        } else {
          let html = '';
          const adminPages = ['designer.html', 'clients.html', 'projects.html', 'messages.html', 'inventory.html', 'reports.html', 'settings.html'];
          const isDesigner = adminPages.some(p => window.location.pathname.includes(p));
          data.expenses.forEach(exp => {
            const date = timeAgo(exp.created_at);
            const amt = '₹' + parseFloat(exp.amount).toLocaleString('en-IN');
            
            let catColor = 'var(--text)';
            if (exp.category === 'Material') catColor = 'var(--accent)';
            if (exp.category === 'Labor') catColor = 'var(--accent-warm)';
            if (exp.category === 'Installation') catColor = 'var(--success)';
            
            html += `
              <div style="background: rgba(255,255,255,0.05); padding: 12px 16px; border-radius: 8px; border: 1px solid rgba(255,255,255,0.1); display: flex; justify-content: space-between; align-items: center;">
                <div>
                  <div style="font-weight: 500; font-size: 14px; margin-bottom: 4px;">${exp.description}</div>
                  <div style="font-size: 12px; color: ${catColor};">${exp.category} &bull; <span style="color:var(--text-3);">${date}</span></div>
                </div>
                <div style="display: flex; align-items: center; gap: 12px;">
                  <div style="font-weight: 600;">${amt}</div>
                  ${isDesigner ? `<button class="btn-icon" style="color: var(--accent-warm); font-size: 16px;" onclick="deleteExpense('${exp.id}', '${pid}')">&times;</button>` : ''}
                </div>
              </div>
            `;
          });
          list.innerHTML = html;
        }
      }
    }
  } catch(e) {
    console.error(e);
  }
}

async function addExpense() {
  if (!activeProjectId) return;
  
  const cat = document.getElementById('exp-category').value;
  const desc = document.getElementById('exp-desc').value.trim();
  const amt = document.getElementById('exp-amount').value.trim();
  
  if (!desc || !amt) {
    showToast('Please provide description and amount');
    return;
  }
  
  try {
    const res = await fetch(`${API_BASE_URL}/api/projects/${activeProjectId}/expenses`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ category: cat, description: desc, amount: parseFloat(amt) })
    });
    
    if (res.ok) {
      showToast('Expense logged successfully!');
      document.getElementById('exp-desc').value = '';
      document.getElementById('exp-amount').value = '';
      fetchExpenses(activeProjectId);
    } else {
      showToast('Failed to log expense.');
    }
  } catch(e) {
    console.error(e);
    showToast('Error logging expense.');
  }
}

async function deleteExpense(expId, pid) {
  if (!confirm('Are you sure you want to delete this expense?')) return;
  try {
    const res = await fetch(`${API_BASE_URL}/api/expenses/${expId}`, {
      method: 'DELETE'
    });
    if (res.ok) {
      showToast('Expense deleted.');
      fetchExpenses(pid);
    }
  } catch(e) {
    console.error(e);
  }
}

async function uploadLayout() {
  if (!activeProjectId) return;
  const fileInput = document.getElementById('layout-file');
  const dimsInput = document.getElementById('layout-dimensions');
  
  const formData = new FormData();
  if (fileInput && fileInput.files[0]) {
    formData.append('layout_image', fileInput.files[0]);
  }
  if (dimsInput) {
    formData.append('dimensions', dimsInput.value);
  }
  
  try {
    const res = await fetch(`${API_BASE_URL}/api/projects/${activeProjectId}/layout`, {
      method: 'POST',
      body: formData
    });
    
    if (res.ok) {
      showToast('Layout saved successfully!');
      fetchProjects(); // Re-fetch data
      setTimeout(() => openPanel('project-panel-' + activeProjectId), 500); // Re-open panel to update view
    } else {
      showToast('Failed to save layout.');
    }
  } catch (e) {
    console.error(e);
    showToast('Error saving layout.');
  }
}

async function updateLayoutStatus(status) {
  if (!activeProjectId) return;
  if (activeProjectId === 'guest-preview') {
    showGuestGateModal('approve layouts and request revisions');
    return;
  }
  
  try {
    const res = await fetch(`${API_BASE_URL}/api/projects/${activeProjectId}/layout/status`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ status })
    });
    
    if (res.ok) {
      showToast(`Layout ${status}!`);
      fetchProjects(); // Re-fetch data
      setTimeout(() => openPanel('project-panel-' + activeProjectId), 500); // Re-open panel
    } else {
      showToast('Failed to update status.');
    }
  } catch (e) {
    console.error(e);
    showToast('Error updating status.');
  }
}

async function generateAILayout() {
  if (!activeProjectId) return;
  
  const btn = document.getElementById('ai-generate-btn');
  if (btn) {
    btn.disabled = true;
    btn.innerHTML = '✨ Generating...';
  }
  
  const dimsInput = document.getElementById('layout-dimensions');
  const notes = dimsInput ? dimsInput.value.trim() : '';
  
  try {
    const res = await fetch(`${API_BASE_URL}/api/projects/${activeProjectId}/generate-layout`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ notes })
    });
    
    if (res.ok) {
      showToast('AI Layout generated successfully!');
      fetchProjects(); // Re-fetch data
      setTimeout(() => openPanel('project-panel-' + activeProjectId), 500); // Re-open panel
    } else {
      showToast('Failed to generate AI layout.');
    }
  } catch (e) {
    console.error(e);
    showToast('Error generating AI layout.');
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.innerHTML = '✨ Generate with AI';
    }
  }
}

async function fetchExpenses(pid) {
  try {
    const res = await fetch(`${API_BASE_URL}/api/projects/${pid}/expenses`);
    if (res.ok) {
      const data = await res.json();
      
      const elTotal = document.getElementById('budget-total');
      const elSpent = document.getElementById('budget-spent');
      const elRemaining = document.getElementById('budget-remaining');
      
      if (elTotal) elTotal.textContent = '₹' + parseFloat(data.budget).toLocaleString('en-IN');
      if (elSpent) elSpent.textContent = '₹' + parseFloat(data.total_spent).toLocaleString('en-IN');
      if (elRemaining) elRemaining.textContent = '₹' + parseFloat(data.remaining).toLocaleString('en-IN');
      
      const elMat = document.getElementById('bdg-mat');
      const elLab = document.getElementById('bdg-lab');
      const elInst = document.getElementById('bdg-inst');
      const elOth = document.getElementById('bdg-oth');
      
      if (elMat) elMat.textContent = `Material: ₹${parseFloat(data.category_totals.Material || 0).toLocaleString('en-IN')}`;
      if (elLab) elLab.textContent = `Labor: ₹${parseFloat(data.category_totals.Labor || 0).toLocaleString('en-IN')}`;
      if (elInst) elInst.textContent = `Installation: ₹${parseFloat(data.category_totals.Installation || 0).toLocaleString('en-IN')}`;
      if (elOth) elOth.textContent = `Other: ₹${parseFloat(data.category_totals.Other || 0).toLocaleString('en-IN')}`;
      
      const list = document.getElementById('expense-list');
      if (list) {
        if (!data.expenses || data.expenses.length === 0) {
          list.innerHTML = '<div style="color:var(--text-3); text-align:center; padding: 20px;">No expenses logged yet.</div>';
        } else {
          let html = '';
          const adminPages = ['designer.html', 'clients.html', 'projects.html', 'messages.html', 'inventory.html', 'reports.html', 'settings.html'];
          const isDesigner = adminPages.some(p => window.location.pathname.includes(p));
          data.expenses.forEach(exp => {
            const date = timeAgo(exp.created_at);
            const amt = '₹' + parseFloat(exp.amount).toLocaleString('en-IN');
            
            let catColor = 'var(--text)';
            if (exp.category === 'Material') catColor = 'var(--accent)';
            if (exp.category === 'Labor') catColor = 'var(--accent-warm)';
            if (exp.category === 'Installation') catColor = 'var(--success)';
            
            html += `
              <div style="background: rgba(255,255,255,0.05); padding: 12px 16px; border-radius: 8px; border: 1px solid rgba(255,255,255,0.1); display: flex; justify-content: space-between; align-items: center;">
                <div>
                  <div style="font-weight: 500; font-size: 14px; margin-bottom: 4px;">${exp.description}</div>
                  <div style="font-size: 12px; color: ${catColor};">${exp.category} &bull; <span style="color:var(--text-3);">${date}</span></div>
                </div>
                <div style="display: flex; align-items: center; gap: 12px;">
                  <div style="font-weight: 600;">${amt}</div>
                  ${isDesigner ? `<button class="btn-icon" style="color: var(--accent-warm); font-size: 16px;" onclick="deleteExpense('${exp.id}', '${pid}')">&times;</button>` : ''}
                </div>
              </div>
            `;
          });
          list.innerHTML = html;
        }
      }
    }
  } catch(e) {
    console.error(e);
  }
}

async function addExpense() {
  if (!activeProjectId) return;
  
  const cat = document.getElementById('exp-category').value;
  const desc = document.getElementById('exp-desc').value.trim();
  const amt = document.getElementById('exp-amount').value.trim();
  
  if (!desc || !amt) {
    showToast('Please provide description and amount');
    return;
  }
  
  try {
    const res = await fetch(`${API_BASE_URL}/api/projects/${activeProjectId}/expenses`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ category: cat, description: desc, amount: parseFloat(amt.replace(/,/g, '')) })
    });
    
    if (res.ok) {
      showToast('Expense logged successfully!');
      document.getElementById('exp-desc').value = '';
      document.getElementById('exp-amount').value = '';
      fetchExpenses(activeProjectId);
    } else {
      showToast('Failed to log expense.');
    }
  } catch(e) {
    console.error(e);
    showToast('Error logging expense.');
  }
}

async function deleteExpense(expId, pid) {
  if (!confirm('Are you sure you want to delete this expense?')) return;
  try {
    const res = await fetch(`${API_BASE_URL}/api/expenses/${expId}`, {
      method: 'DELETE'
    });
    if (res.ok) {
      showToast('Expense deleted.');
      fetchExpenses(pid);
    }
  } catch(e) {
    console.error(e);
  }
}

async function fetchProjectPayments(pid) {
  const container = document.getElementById('client-payment-history');
  if (!container) return;
  
  try {
    const res = await fetch(`${API_BASE_URL}/api/projects/${pid}/payments`);
    if (res.ok) {
      const data = await res.json();
      const user = JSON.parse(localStorage.getItem('user'));
      const isDesigner = user && user.role === 'admin';
      const label = isDesigner ? 'Payment Received' : 'Payment Paid';
      
      if (!data.payments || data.payments.length === 0) {
        container.innerHTML = '<div style="color: var(--text-3); font-size: 13px; text-align: center; padding: 10px;">No payments recorded yet.</div>';
      } else {
        let html = '';
        data.payments.forEach(pay => {
          const date = new Date(pay.created_at).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' });
          html += `
            <div style="background: rgba(255,255,255,0.05); padding: 12px 16px; border-radius: 8px; border: 1px solid rgba(255,255,255,0.1); display: flex; justify-content: space-between; align-items: center;">
              <div>
                <div style="font-weight: 500; font-size: 14px; margin-bottom: 4px;">${label}</div>
                <div style="font-size: 12px; color: var(--text-2);">${date} &bull; <span style="color:var(--success);">${pay.payment_method || 'Payment'}</span></div>
              </div>
              <div style="font-weight: 600; color: var(--success);">+₹${parseFloat(pay.amount).toLocaleString('en-IN')}</div>
            </div>
          `;
        });
        container.innerHTML = html;
      }
    }
  } catch (e) {
    console.error('Fetch Project Payments Error:', e);
  }
}

async function generateInvoicePDF() {
  if (!activeProjectId || !globalProjects) return;
  const p = globalProjects.find(x => x.id === activeProjectId);
  if (!p) return;

  let expenses = [];
  let payments = [];
  try {
    const [expRes, payRes] = await Promise.all([
      fetch(`${API_BASE_URL}/api/projects/${activeProjectId}/expenses`),
      fetch(`${API_BASE_URL}/api/projects/${activeProjectId}/payments`)
    ]);
    if (expRes.ok) {
      const data = await expRes.json();
      expenses = data.expenses || [];
    }
    if (payRes.ok) {
      const data = await payRes.json();
      payments = data.payments || [];
    }
  } catch(e) {}

  const invoiceDiv = document.createElement('div');
  invoiceDiv.style.position = 'fixed';
  invoiceDiv.style.left = '0';
  invoiceDiv.style.top = '0';
  invoiceDiv.style.width = '800px';
  invoiceDiv.style.zIndex = '-9999';
  invoiceDiv.style.padding = '40px';
  invoiceDiv.style.background = 'white';
  invoiceDiv.style.color = 'black';
  invoiceDiv.style.pointerEvents = 'none';
  invoiceDiv.style.overflow = 'hidden';
  invoiceDiv.style.fontFamily = 'Helvetica, Arial, sans-serif';
  invoiceDiv.id = 'temp-invoice-pdf';

  const dateStr = new Date().toLocaleDateString();
  const totalBudget = parseFloat(p.budget) || 0;
  const totalPaid = payments.reduce((sum, pay) => sum + parseFloat(pay.amount), 0);
  const balanceDue = Math.max(0, totalBudget - totalPaid);

  let expensesHtml = '';
  expenses.forEach(e => {
    expensesHtml += `
      <tr>
        <td style="padding: 10px; border-bottom: 1px solid #ddd;">${e.category}</td>
        <td style="padding: 10px; border-bottom: 1px solid #ddd;">${e.description}</td>
        <td style="padding: 10px; border-bottom: 1px solid #ddd; text-align: right;">₹${parseFloat(e.amount).toLocaleString('en-IN')}</td>
      </tr>
    `;
  });

  let paymentsHtml = '';
  payments.forEach(pay => {
    const payDate = new Date(pay.created_at).toLocaleDateString();
    paymentsHtml += `
      <tr>
        <td style="padding: 10px; border-bottom: 1px solid #ddd;">${payDate}</td>
        <td style="padding: 10px; border-bottom: 1px solid #ddd;">${pay.payment_method || 'Payment'}</td>
        <td style="padding: 10px; border-bottom: 1px solid #ddd; text-align: right;">₹${parseFloat(pay.amount).toLocaleString('en-IN')}</td>
      </tr>
    `;
  });

  invoiceDiv.innerHTML = `
    <div style="display: flex; justify-content: space-between; border-bottom: 2px solid #00618a; padding-bottom: 20px; margin-bottom: 30px;">
      <div>
        <h1 style="color: #00618a; margin: 0; font-size: 32px;">DesignDesk</h1>
        <p style="margin: 5px 0 0 0; color: #555;">Professional Interior Design Services</p>
      </div>
      <div style="text-align: right;">
        <h2 style="margin: 0; color: #333;">INVOICE / RECEIPT</h2>
        <p style="margin: 5px 0 0 0; color: #555;">Date: ${dateStr}</p>
        <p style="margin: 5px 0 0 0; color: #555;">Project ID: #${p.id}</p>
      </div>
    </div>

    <div style="display: flex; justify-content: space-between; margin-bottom: 40px;">
      <div>
        <h3 style="margin: 0 0 10px 0; color: #333; font-size: 16px;">Billed To:</h3>
        <p style="margin: 0; color: #555;"><strong>${p.client_name || 'Client'}</strong></p>
        <p style="margin: 5px 0 0 0; color: #555;">Project: ${p.name}</p>
        <p style="margin: 5px 0 0 0; color: #555;">Location: ${p.location}</p>
      </div>
      <div style="text-align: right;">
        <h3 style="margin: 0 0 10px 0; color: #333; font-size: 16px;">Designer:</h3>
        <p style="margin: 0; color: #555;"><strong>${p.designer_name || 'Designer'}</strong></p>
      </div>
    </div>

    <h3 style="color: #333; margin-bottom: 15px; font-size: 18px;">Payments Received</h3>
    <table style="width: 100%; border-collapse: collapse; margin-bottom: 30px;">
      <thead>
        <tr style="background-color: #f5f6f8;">
          <th style="padding: 12px 10px; text-align: left; border-bottom: 2px solid #ddd;">Date</th>
          <th style="padding: 12px 10px; text-align: left; border-bottom: 2px solid #ddd;">Method</th>
          <th style="padding: 12px 10px; text-align: right; border-bottom: 2px solid #ddd;">Amount</th>
        </tr>
      </thead>
      <tbody>
        ${paymentsHtml || '<tr><td colspan="3" style="padding:10px; text-align:center;">No payments recorded.</td></tr>'}
      </tbody>
    </table>

    <div style="display: flex; justify-content: flex-end; margin-bottom: 40px;">
      <div style="width: 300px;">
        <div style="display: flex; justify-content: space-between; padding: 10px 0; border-bottom: 1px solid #ddd;">
          <span style="font-weight: bold; color: #555;">Total Project Budget:</span>
          <span style="color: #333;">₹${totalBudget.toLocaleString('en-IN')}</span>
        </div>
        <div style="display: flex; justify-content: space-between; padding: 10px 0; border-bottom: 1px solid #ddd;">
          <span style="font-weight: bold; color: #555;">Total Amount Paid:</span>
          <span style="color: #008800;">₹${totalPaid.toLocaleString('en-IN')}</span>
        </div>
        <div style="display: flex; justify-content: space-between; padding: 15px 0; border-bottom: 2px solid #00618a;">
          <span style="font-weight: bold; font-size: 18px; color: #333;">Outstanding Balance:</span>
          <span style="font-weight: bold; font-size: 18px; color: #e47911;">₹${balanceDue.toLocaleString('en-IN')}</span>
        </div>
      </div>
    </div>

    <h3 style="color: #333; margin-bottom: 15px; font-size: 16px;">Project Expense Reference</h3>
    <table style="width: 100%; border-collapse: collapse; margin-bottom: 40px; font-size: 12px;">
      <thead>
        <tr style="background-color: #fcfcfc;">
          <th style="padding: 8px 10px; text-align: left; border-bottom: 1px solid #ddd;">Category</th>
          <th style="padding: 8px 10px; text-align: left; border-bottom: 1px solid #ddd;">Description</th>
          <th style="padding: 8px 10px; text-align: right; border-bottom: 1px solid #ddd;">Amount</th>
        </tr>
      </thead>
      <tbody>
        ${expensesHtml || '<tr><td colspan="3" style="padding:8px; text-align:center;">No expenses logged.</td></tr>'}
      </tbody>
    </table>

    <div style="margin-top: 40px; text-align: center; color: #777; font-size: 12px;">
      <p>Thank you for your business!</p>
      <p>This is a computer-generated financial document and does not require a physical signature.</p>
    </div>
  `;

  showToast('Generating PDF...');

  document.body.appendChild(invoiceDiv);

  const opt = {
    margin:       0,
    filename:     `Invoice_${p.name.replace(/\s+/g, '_')}_${dateStr.replace(/\//g, '-')}.pdf`,
    image:        { type: 'jpeg', quality: 0.98 },
    html2canvas:  { scale: 2 },
    jsPDF:        { unit: 'in', format: 'letter', orientation: 'portrait' }
  };

  html2pdf().set(opt).from(invoiceDiv).save().then(() => {
    showToast('PDF downloaded successfully!');
    if (invoiceDiv.parentNode) {
      invoiceDiv.parentNode.removeChild(invoiceDiv);
    }
    // Trigger automated email
    const designerEmail = JSON.parse(localStorage.getItem('user'))?.email || 'admin@designdesk.com';
    sendEmailNotification(
      designerEmail, 
      `Invoice Generated: ${p.name}`, 
      `An invoice for project "${p.name}" has been generated and downloaded to your device.\nClient: ${p.client_name || 'Client'}\nTotal Budget: ${totalBudget.toLocaleString('en-IN')}\nRemaining Balance: ${remaining.toLocaleString('en-IN')}`
    );
  }).catch(err => {
    console.error('Invoice PDF error:', err);
    showToast('Error generating invoice PDF.');
    if (invoiceDiv.parentNode) {
      invoiceDiv.parentNode.removeChild(invoiceDiv);
    }
  });
}

async function sendEmailNotification(email, subject, message) {
  try {
    const res = await fetch(`${API_BASE_URL}/api/notify`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, subject, message })
    });
    if (res.ok) {
      console.log('Automated email notification triggered.');
    }
  } catch (e) {
    console.error('Failed to trigger email notification:', e);
  }
}

// Designer Toggle for Extra Payment Request
function updateToggleVisualState(checked) {
  const slider = document.getElementById('designer-request-extra-payment-slider');
  const knob = document.getElementById('designer-request-extra-payment-knob');
  if (slider && knob) {
    if (checked) {
      slider.style.backgroundColor = '#7c5cfc';
      knob.style.transform = 'translateX(24px)';
    } else {
      slider.style.backgroundColor = '#cbd5e1';
      knob.style.transform = 'none';
    }
  }
}

async function toggleExtraPaymentRequest(checked) {
  if (!activeProjectId) {
    showToast('No active project to update.');
    return;
  }
  try {
    const res = await fetch(`${API_BASE_URL}/api/projects/${activeProjectId}/extra-payment`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ request_extra_payment: checked ? 1 : 0 })
    });
    if (res.ok) {
      showToast(checked ? '🔔 Extra payment requested from client!' : 'Checked: Extra payment request removed.');
      updateToggleVisualState(checked);
      // Refresh local projects list
      fetchProjects();
    } else {
      showToast('Error updating extra payment status.');
      // Revert checkbox
      document.getElementById('designer-request-extra-payment-toggle').checked = !checked;
      updateToggleVisualState(!checked);
    }
  } catch (e) {
    console.error(e);
    showToast('Network error updating extra payment request.');
    document.getElementById('designer-request-extra-payment-toggle').checked = !checked;
    updateToggleVisualState(!checked);
  }
}

// Client Payment Integration
function openClientPaymentModal() {
  if (activeProjectId === 'guest-preview' || !localStorage.getItem('user')) {
    showGuestGateModal('make secure payments');
    return;
  }
  document.getElementById('client-payment-modal').style.display = 'flex';
  document.getElementById('client-pay-amount').value = '';
}

async function submitClientPayment() {
  const amountStr = document.getElementById('client-pay-amount').value;
  const method = document.getElementById('client-pay-method').value;
  
  // Clean amount string for validation
  const cleanAmount = amountStr.replace(/,/g, '');
  
  if (!cleanAmount || isNaN(cleanAmount) || Number(cleanAmount) <= 0) {
    showToast('Please enter a valid amount.');
    return;
  }
  
  // Find project id: use globalProjects for client, fallback to panel ID
  let projectId = null;
  if (typeof globalProjects !== 'undefined' && globalProjects.length > 0) {
    projectId = globalProjects[0].id;
  } else if (document.getElementById('p-id')) {
    projectId = document.getElementById('p-id').textContent;
  }
  
  if(!projectId) {
    showToast('No active project found.');
    return;
  }

  let isExtraPayment = false;
  let remainingVal = 0;
  let budgetVal = 0;

  // Validate that client is not paying over budget (unless requested by designer)
  if (typeof globalProjects !== 'undefined' && globalProjects.length > 0) {
    const proj = globalProjects.find(x => x.id == projectId);
    if (proj) {
      budgetVal = parseFloat(proj.budget) || 0;
      const paidVal = parseFloat(proj.amount_paid) || 0;
      remainingVal = Math.max(0, budgetVal - paidVal);
      const isExtraAllowed = proj.request_extra_payment === 1 || proj.request_extra_payment === '1';
      
      const cleanVal = Number(cleanAmount);
      if (cleanVal > remainingVal) {
        if (!isExtraAllowed) {
          showToast(`❌ Cannot pay over budget! Remaining balance is ₹${remainingVal.toLocaleString('en-IN')}. Ask your designer to allow extra payment if needed.`, 'error');
          return;
        } else {
          isExtraPayment = true;
        }
      }
    }
  }

  showToast('Processing payment securely...', 'info');
  
  try {
    const res = await fetch(`${API_BASE_URL}/api/payments`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        project_id: projectId,
        amount: Number(cleanAmount),
        payment_method: method,
        notes: `Client Self-Service Payment`
      })
    });
    
    if (res.ok) {
      document.getElementById('client-payment-modal').style.display = 'none';
      showToast('Payment successful! Updating dashboard...');
      
      const user = JSON.parse(localStorage.getItem('user'));
      
      // Send regular confirmation email
      sendEmailNotification(
        user.email,
        'Payment Confirmation Receipt',
        `Dear ${user.first_name},\n\nWe have successfully received your payment of ₹${Number(amountStr).toLocaleString('en-IN')} via ${method} for your active project.\n\nThank you for choosing DesignDesk!`
      );

      // Notify if extra amount is paid
      if (isExtraPayment) {
        const extraAmt = Number(cleanAmount) - remainingVal;
        
        // Notify client
        sendEmailNotification(
          user.email,
          'Extra Payment Acknowledged',
          `Dear ${user.first_name},\n\nThank you for your extra payment of ₹${Number(amountStr).toLocaleString('en-IN')} for your project. An extra amount of ₹${extraAmt.toLocaleString('en-IN')} has been successfully credited to your project balance.\n\nBest Regards,\nDesignDesk Team`
        );
        
        // Notify designer/admin
        sendEmailNotification(
          'admin@designdesk.com',
          'Urgent: Client Extra Payment Received',
          `Hello Admin,\n\nClient ${user.first_name} ${user.last_name} has paid ₹${Number(amountStr).toLocaleString('en-IN')} for project ID: ${projectId}, which exceeds the remaining budget of ₹${remainingVal.toLocaleString('en-IN')} by ₹${extraAmt.toLocaleString('en-IN')}.\n\nPlease review the financial details in your dashboard.`
        );
      }
      
      setTimeout(() => {
        fetchProjectPayments(projectId);
        fetchExpenses(projectId);
      }, 500);
      
      setTimeout(() => {
        location.reload();
      }, 1500);
    } else {
      showToast('Error processing payment.');
    }
  } catch (err) {
    console.error(err);
    showToast('Network error while processing payment.');
  }
}



async function sendEmailNotification(email, subject, message) {
  try {
    const res = await fetch(`${API_BASE_URL}/api/notify`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, subject, message })
    });
    if (res.ok) {
      console.log('Automated email notification triggered.');
    }
  } catch (e) {
    console.error('Failed to trigger email notification:', e);
  }
}

// Client Payment Integration
function openClientPaymentModal() {
  if (activeProjectId === 'guest-preview' || !localStorage.getItem('user')) {
    showGuestGateModal('make secure payments');
    return;
  }
  document.getElementById('client-payment-modal').style.display = 'flex';
  document.getElementById('client-pay-amount').value = '';
}

async function submitClientPayment() {
  const amountStr = document.getElementById('client-pay-amount').value;
  const method = document.getElementById('client-pay-method').value;
  
  // Clean amount string for validation
  const cleanAmount = amountStr.replace(/,/g, '');
  
  if (!cleanAmount || isNaN(cleanAmount) || Number(cleanAmount) <= 0) {
    showToast('Please enter a valid amount.');
    return;
  }
  
  // Find project id: use globalProjects for client, fallback to panel ID
  let projectId = null;
  if (typeof globalProjects !== 'undefined' && globalProjects.length > 0) {
    projectId = globalProjects[0].id;
  } else if (document.getElementById('p-id')) {
    projectId = document.getElementById('p-id').textContent;
  }
  
  if(!projectId) {
    showToast('No active project found.');
    return;
  }

  let isExtraPayment = false;
  let remainingVal = 0;
  let budgetVal = 0;

  // Validate that client is not paying over budget (unless requested by designer)
  if (typeof globalProjects !== 'undefined' && globalProjects.length > 0) {
    const proj = globalProjects.find(x => x.id == projectId);
    if (proj) {
      budgetVal = parseFloat(proj.budget) || 0;
      const paidVal = parseFloat(proj.amount_paid) || 0;
      remainingVal = Math.max(0, budgetVal - paidVal);
      const isExtraAllowed = proj.request_extra_payment === 1 || proj.request_extra_payment === '1';
      
      const cleanVal = Number(cleanAmount);
      if (cleanVal > remainingVal) {
        if (!isExtraAllowed) {
          showToast(`❌ Cannot pay over budget! Remaining balance is ₹${remainingVal.toLocaleString('en-IN')}. Ask your designer to allow extra payment if needed.`, 'error');
          return;
        } else {
          isExtraPayment = true;
        }
      }
    }
  }

  showToast('Processing payment securely...', 'info');
  
  try {
    const res = await fetch(`${API_BASE_URL}/api/payments`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        project_id: projectId,
        amount: Number(cleanAmount),
        payment_method: method,
        notes: `Client Self-Service Payment`
      })
    });
    
    if (res.ok) {
      document.getElementById('client-payment-modal').style.display = 'none';
      showToast('Payment successful! Updating dashboard...');
      
      const user = JSON.parse(localStorage.getItem('user'));
      
      // Send regular confirmation email
      sendEmailNotification(
        user.email,
        'Payment Confirmation Receipt',
        `Dear ${user.first_name},\n\nWe have successfully received your payment of ₹${Number(amountStr).toLocaleString('en-IN')} via ${method} for your active project.\n\nThank you for choosing DesignDesk!`
      );

      // Notify if extra amount is paid
      if (isExtraPayment) {
        const extraAmt = Number(cleanAmount) - remainingVal;
        
        // Notify client
        sendEmailNotification(
          user.email,
          'Extra Payment Acknowledged',
          `Dear ${user.first_name},\n\nThank you for your extra payment of ₹${Number(amountStr).toLocaleString('en-IN')} for your project. An extra amount of ₹${extraAmt.toLocaleString('en-IN')} has been successfully credited to your project balance.\n\nBest Regards,\nDesignDesk Team`
        );
        
        // Notify designer/admin
        sendEmailNotification(
          'admin@designdesk.com',
          'Urgent: Client Extra Payment Received',
          `Hello Admin,\n\nClient ${user.first_name} ${user.last_name} has paid ₹${Number(amountStr).toLocaleString('en-IN')} for project ID: ${projectId}, which exceeds the remaining budget of ₹${remainingVal.toLocaleString('en-IN')} by ₹${extraAmt.toLocaleString('en-IN')}.\n\nPlease review the financial details in your dashboard.`
        );
      }
      
      setTimeout(() => {
        fetchProjectPayments(projectId);
        fetchExpenses(projectId);
      }, 500);
      
      setTimeout(() => {
        location.reload();
      }, 1500);
    } else {
      showToast('Error processing payment.');
    }
  } catch (err) {
    console.error(err);
    showToast('Network error while processing payment.');
  }
}

// Download Contract PDF
function downloadContractPDF() {
  showToast('Generating Contract PDF...');
  
  const wrapper = document.createElement('div');
  wrapper.style.position = 'fixed';
  wrapper.style.top = '0';
  wrapper.style.left = '0';
  wrapper.style.width = '1000px';
  wrapper.style.zIndex = '-9999';
  wrapper.style.background = 'white';
  wrapper.style.pointerEvents = 'none';
  wrapper.style.overflow = 'hidden';
  
  const container = document.createElement('div');
  container.style.padding = '50px';
  container.style.fontFamily = '"Plus Jakarta Sans", "Outfit", Helvetica, Arial, sans-serif';
  container.style.color = '#2d3748';
  container.style.background = '#fff';
  
  // Find project details
  let projectName = 'Interior Design Project';
  let clientName = 'Valued Client';
  let designerName = 'Tanvi Sutar';
  let budgetStr = '₹15,00,000';
  let paidStr = '₹0';
  let progressPct = '0%';
  
  if (typeof globalProjects !== 'undefined' && globalProjects.length > 0) {
    const p = globalProjects[0];
    projectName = p.name;
    clientName = p.client_name || clientName;
    designerName = p.designer_name || designerName;
    budgetStr = '₹' + (parseFloat(p.budget) || 0).toLocaleString('en-IN');
    paidStr = '₹' + (parseFloat(p.amount_paid) || 0).toLocaleString('en-IN');
    progressPct = (p.progress || 0) + '%';
  } else if (document.getElementById('panel-title')) {
    projectName = document.getElementById('panel-title').innerText;
  }
  
  const userStr = localStorage.getItem('user');
  if (userStr) {
    try {
      const u = JSON.parse(userStr);
      clientName = u.firstName + (u.lastName ? ' ' + u.lastName : '');
    } catch(e) { console.error(e); }
  }

  const requestDate = document.getElementById('contract-req-date') ? document.getElementById('contract-req-date').innerText : 'May 1, 2026';
  const startDate = document.getElementById('contract-start-date') ? document.getElementById('contract-start-date').innerText : 'May 5, 2026';
  const deadline = document.getElementById('contract-deadline') ? document.getElementById('contract-deadline').innerText : 'Aug 15, 2026';
  const completion = document.getElementById('contract-completion') ? document.getElementById('contract-completion').innerText : 'TBD';
  const duration = document.getElementById('contract-duration') ? document.getElementById('contract-duration').innerText : 'Standard (3-4 Months)';
  
  container.innerHTML = `
    <!-- Top Accent Bar -->
    <div style="height: 6px; background: linear-gradient(to right, #00618a, #e47911); margin-bottom: 30px;"></div>

    <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 40px; border-bottom: 2px solid rgba(0, 97, 138, 0.1); padding-bottom: 30px;">
      <div>
        <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 6px;">
          <div style="width: 14px; height: 14px; border-radius: 50%; background: #00618a;"></div>
          <h1 style="font-size: 34px; margin: 0; color: #00618a; font-family: Outfit, sans-serif; font-weight: 800; letter-spacing: -0.03em;">DesignDesk</h1>
        </div>
        <p style="font-size: 13px; color: #718096; margin: 4px 0 0; font-family: Outfit, sans-serif; font-weight: 500;">Premium Interior Architecture & Bespoke Spaces</p>
      </div>
      <div style="text-align: right; font-family: Outfit, sans-serif;">
        <h2 style="font-size: 20px; margin: 0; color: #1a202c; font-weight: 700; letter-spacing: -0.01em;">MASTER SERVICE AGREEMENT</h2>
        <p style="font-size: 12px; color: #e47911; margin: 4px 0 0; font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em;">Initial Design & Execution Contract</p>
      </div>
    </div>

    <!-- Metadata Section -->
    <div style="margin-bottom: 40px; background: rgba(0, 97, 138, 0.02); padding: 24px; border-radius: 12px; border: 1px solid rgba(0, 97, 138, 0.06); display: flex; justify-content: space-between; flex-wrap: wrap; gap: 20px;">
      <div style="flex: 1; min-width: 250px;">
        <div style="font-size: 11px; color: #a0aec0; text-transform: uppercase; letter-spacing: 0.05em; font-weight: 700; margin-bottom: 6px;">Client Details</div>
        <div style="font-size: 18px; font-weight: 700; color: #2d3748; margin-bottom: 4px;">${clientName}</div>
        <div style="font-size: 13px; color: #718096;">Project Site: ${projectName}</div>
      </div>
      <div style="flex: 1; min-width: 250px; border-left: 2px dashed rgba(0, 97, 138, 0.1); padding-left: 24px;">
        <div style="font-size: 11px; color: #a0aec0; text-transform: uppercase; letter-spacing: 0.05em; font-weight: 700; margin-bottom: 6px;">Studio Lead</div>
        <div style="font-size: 18px; font-weight: 700; color: #2d3748; margin-bottom: 4px;">${designerName}</div>
        <div style="font-size: 13px; color: #718096;">Studio Representative · DesignDesk Corp.</div>
      </div>
    </div>

    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 24px; margin-bottom: 40px;">
      <div style="background: #fafcfd; padding: 24px; border: 1px solid rgba(0, 97, 138, 0.08); border-radius: 10px; box-shadow: 0 4px 12px rgba(0,0,0,0.01);">
        <div style="font-size: 12px; color: #00618a; font-weight: 700; text-transform: uppercase; margin-bottom: 14px; letter-spacing: 0.05em;">Project Schedule & Progress</div>
        <div style="display: flex; justify-content: space-between; margin-bottom: 10px; font-size: 13px;">
          <span style="color: #718096;">Agreement Execution:</span>
          <span style="font-weight: 600; color: #2d3748;">${requestDate}</span>
        </div>
        <div style="display: flex; justify-content: space-between; margin-bottom: 10px; font-size: 13px;">
          <span style="color: #718096;">Site Mobilization Start:</span>
          <span style="font-weight: 600; color: #2d3748;">${startDate}</span>
        </div>
        <div style="display: flex; justify-content: space-between; margin-bottom: 10px; font-size: 13px;">
          <span style="color: #718096;">Target Commission Deadline:</span>
          <span style="font-weight: 600; color: #2d3748;">${deadline}</span>
        </div>
        <div style="display: flex; justify-content: space-between; font-size: 13px;">
          <span style="color: #718096;">Timeline Progress:</span>
          <span style="font-weight: 700; color: #00618a;">${progressPct} Completed</span>
        </div>
      </div>
      <div style="background: #fafcfd; padding: 24px; border: 1px solid rgba(0, 97, 138, 0.08); border-radius: 10px; box-shadow: 0 4px 12px rgba(0,0,0,0.01);">
        <div style="font-size: 12px; color: #e47911; font-weight: 700; text-transform: uppercase; margin-bottom: 14px; letter-spacing: 0.05em;">Financial Terms Overview</div>
        <div style="display: flex; justify-content: space-between; margin-bottom: 10px; font-size: 13px;">
          <span style="color: #718096;">Approved Project Budget:</span>
          <span style="font-weight: 700; color: #2d3748;">${budgetStr}</span>
        </div>
        <div style="display: flex; justify-content: space-between; margin-bottom: 10px; font-size: 13px;">
          <span style="color: #718096;">Total Paid to Date:</span>
          <span style="font-weight: 700; color: #2ecc71;">${paidStr}</span>
        </div>
        <div style="display: flex; justify-content: space-between; margin-bottom: 10px; font-size: 13px;">
          <span style="color: #718096;">Operational Duration:</span>
          <span style="font-weight: 600; color: #2d3748;">${duration}</span>
        </div>
        <div style="display: flex; justify-content: space-between; font-size: 13px;">
          <span style="color: #718096;">Estimated Completion:</span>
          <span style="font-weight: 600; color: #e47911;">${completion}</span>
        </div>
      </div>
    </div>

    <!-- Contract Body (Detailed Legal Sections) -->
    <div style="font-family: 'Plus Jakarta Sans', sans-serif; color: #4a5568; font-size: 12px; line-height: 1.6; margin-bottom: 40px;">
      <h3 style="font-size: 14px; font-weight: 700; color: #2d3748; margin: 0 0 10px 0; border-left: 3px solid #00618a; padding-left: 8px;">1. Professional Scope & Design Services</h3>
      <p style="margin: 0 0 20px 0;">The Designer agrees to deliver top-tier architectural interior design services for "${projectName}". Deliverables include bespoke conceptual moodboards, material selection, space layouts, full 3D visualizations, detailed construction blueprints, and material procurement support. All work will adhere to high industry benchmarks and client specifications.</p>
      
      <h3 style="font-size: 14px; font-weight: 700; color: #2d3748; margin: 0 0 10px 0; border-left: 3px solid #00618a; padding-left: 8px;">2. Financial Disbursements & Retainer Policy</h3>
      <p style="margin: 0 0 20px 0;">The Client agrees to fulfill the financial framework laid out in the DesignDesk dashboard. Disbursements must be made according to project milestone clearances. Any modifications or custom upgrades requested outside of the agreed scope will require the prior digital approval of the Administrator and designer.</p>
      
      <h3 style="font-size: 14px; font-weight: 700; color: #2d3748; margin: 0 0 10px 0; border-left: 3px solid #00618a; padding-left: 8px;">3. Timeline Execution & Mutual Agreements</h3>
      <p style="margin: 0 0 20px 0;">While DesignDesk is committed to completing all phases by the targeted deadline of ${deadline}, the timeline remains subject to material lead times, third-party logistics, and municipal approvals. Dynamic updates will be shared weekly inside the dashboard.</p>
    </div>

    <!-- Signature Block with official stamp style -->
    <div style="display: flex; justify-content: space-between; margin-top: 60px; font-family: Outfit, sans-serif; align-items: flex-end;">
      <div style="text-align: center;">
        <div style="width: 240px; border-bottom: 1.5px solid #a0aec0; margin-bottom: 8px; height: 45px; display: flex; align-items: flex-end; justify-content: center; font-family: 'Brush Script MT', cursive; font-size: 24px; color: rgba(0,97,138,0.7); font-weight: 500;">
          ${clientName}
        </div>
        <p style="color: #718096; font-size: 11px; text-transform: uppercase; font-weight: 600; margin: 0; letter-spacing: 0.05em;">Client Digital Signature</p>
        <p style="color: #a0aec0; font-size: 9px; margin: 2px 0 0 0;">Authorized Date: ${requestDate}</p>
      </div>
      
      <!-- Official Stamp -->
      <div style="border: 2px solid rgba(228, 121, 17, 0.3); border-radius: 50%; width: 90px; height: 90px; display: flex; flex-direction: column; align-items: center; justify-content: center; font-size: 9px; color: #e47911; font-weight: 700; transform: rotate(-8deg); text-transform: uppercase; font-family: Outfit, sans-serif; background: rgba(228, 121, 17, 0.02); letter-spacing: 0.03em; border-style: double;">
        <div>DesignDesk</div>
        <div style="height: 1px; width: 60px; background: rgba(228,121,17,0.3); margin: 3px 0;"></div>
        <div>OFFICIAL SEAL</div>
        <div style="font-size: 7px; color: #a0aec0; margin-top: 2px;">SECURE DIGITAL</div>
      </div>

      <div style="text-align: center;">
        <div style="width: 240px; border-bottom: 1.5px solid #a0aec0; margin-bottom: 8px; font-family: 'Brush Script MT', cursive; font-size: 24px; color: #e47911; height: 45px; display: flex; align-items: flex-end; justify-content: center; font-weight: 500;">
          ${designerName}
        </div>
        <p style="color: #718096; font-size: 11px; text-transform: uppercase; font-weight: 600; margin: 0; letter-spacing: 0.05em;">Studio Lead Signature</p>
        <p style="color: #a0aec0; font-size: 9px; margin: 2px 0 0 0;">DesignDesk Corporate Stamp</p>
      </div>
    </div>

    <!-- Dynamic footer -->
    <div style="margin-top: 60px; border-top: 1px solid #edf2f7; padding-top: 15px; display: flex; justify-content: space-between; font-size: 10px; color: #a0aec0; font-family: Outfit, sans-serif;">
      <span>DesignDesk Master Service Agreement ID: DD-MS-${projectName.substring(0,3).toUpperCase()}-2026</span>
      <span>Confidential · DesignDesk Corporate Interior Group</span>
    </div>
  `;

  wrapper.appendChild(container);
  document.body.appendChild(wrapper);
  
  if (typeof html2pdf !== 'undefined') {
    const opt = {
      margin:       0.4,
      filename:     `Design_Contract_${projectName.replace(/\s+/g, '_')}.pdf`,
      image:        { type: 'jpeg', quality: 0.98 },
      html2canvas:  { scale: 2, useCORS: true, logging: false },
      jsPDF:        { unit: 'in', format: 'letter', orientation: 'portrait' }
    };
    
    html2pdf().set(opt).from(container).save().then(() => {
      showToast('✅ Contract downloaded successfully!');
      if (wrapper.parentNode) {
        wrapper.parentNode.removeChild(wrapper);
      }
    }).catch(err => {
      console.error('Contract PDF error:', err);
      showToast('Error generating contract PDF.');
      if (wrapper.parentNode) {
        wrapper.parentNode.removeChild(wrapper);
      }
    });
  } else {
    showToast('Error: PDF generator library not loaded.');
    if (wrapper.parentNode) {
      wrapper.parentNode.removeChild(wrapper);
    }
  }
}

function renderDynamicSidebar() {
  const sidebar = document.querySelector('.dash-sidebar');
  if (!sidebar) return;

  const userStr = localStorage.getItem('user');
  let user = null;
  if (!userStr) {
    user = { firstName: 'Guest', lastName: 'Explorer', role: 'user' };
  } else {
    user = JSON.parse(userStr);
  }

  const isDesigner = user.role === 'admin';
  const currentPath = window.location.pathname;

  let html = `
    <div class="sb-logo" onclick="window.location.href='index.html'" style="cursor:pointer">
      <div class="logo-dot"></div>DesignDesk
    </div>
  `;

  if (isDesigner) {
    html += `
      <div class="sb-section-label">My Studio</div>
      <a href="designer.html" class="sb-link ${currentPath.includes('designer.html') ? 'active' : ''}"><span class="sb-icon">⊞</span>Dashboard</a>
      <a href="clients.html" class="sb-link ${currentPath.includes('clients.html') ? 'active' : ''}"><span class="sb-icon">👥</span>My Clients</a>
      <a href="projects.html" class="sb-link ${currentPath.includes('projects.html') ? 'active' : ''}"><span class="sb-icon">📐</span>Projects</a>
      <a href="messages.html" class="sb-link ${currentPath.includes('messages.html') ? 'active' : ''}"><span class="sb-icon">💬</span>Messages<span class="sb-badge sb-badge-msg" style="display:none">0</span></a>
      
      <div class="sb-section-label">Manage</div>
      <a href="inventory.html" class="sb-link ${currentPath.includes('inventory.html') ? 'active' : ''}"><span class="sb-icon">📦</span>Inventory</a>
      <a href="reports.html" class="sb-link ${currentPath.includes('reports.html') ? 'active' : ''}"><span class="sb-icon">📊</span>Reports</a>
    `;
  } else {
    html += `
      <div class="sb-section-label">My Home</div>
      <a href="client.html" class="sb-link ${currentPath.includes('client.html') ? 'active' : ''}"><span class="sb-icon">⊞</span>Overview</a>
      <a href="moodboards.html" class="sb-link ${currentPath.includes('moodboards.html') ? 'active' : ''}"><span class="sb-icon">📸</span>Moodboards</a>
      
      <div class="sb-section-label">Docs & Finance</div>
      <a href="contracts.html" class="sb-link ${currentPath.includes('contracts.html') ? 'active' : ''}"><span class="sb-icon">📋</span>Contracts</a>
    `;
  }

  html += `
    <div class="sb-section-label">Account</div>
    ${isDesigner ? `<a href="settings.html" class="sb-link ${currentPath.includes('settings.html') ? 'active' : ''}"><span class="sb-icon">⚙</span>Settings</a>` : ''}
    <a class="sb-link" onclick="handleLogout()" style="cursor:pointer"><span class="sb-icon">🚪</span>Logout</a>
    
    <div class="sb-user">
      <div class="sb-user-row">
        <div class="sb-avatar av-${isDesigner ? 'Designer' : 'Client'}" id="sb-avatar">${user.firstName.charAt(0)}</div>
        <div>
          <div class="sb-user-name" id="sb-user-name">${user.firstName} ${user.lastName || ''}</div>
          <div class="sb-user-role" id="sb-user-role">${isDesigner ? 'Designer' : 'Client'}</div>
        </div>
      </div>
    </div>
  `;

  sidebar.innerHTML = html;
}
