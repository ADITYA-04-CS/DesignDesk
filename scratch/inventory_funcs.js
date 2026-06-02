
/* INVENTORY MANAGEMENT */
async function fetchInventory() {
  const user = JSON.parse(localStorage.getItem('user'));
  if (!user || user.role !== 'admin') return;

  const container = document.getElementById('inventory-list-container');
  const widget = document.getElementById('designer-inventory-widget');
  
  try {
    const res = await fetch(`http://localhost:3000/api/inventory/${user.id}`);
    if (res.ok) {
      const data = await res.json();
      const items = data.inventory || [];
      
      let html = '';
      let widgetHtml = '';
      
      if (items.length === 0) {
        html = '<div style="color: var(--text-3); text-align: center; padding: 20px;">No materials added yet.</div>';
        widgetHtml = '<div style="color: var(--text-3); font-size: 13px;">No materials in stock.</div>';
      } else {
        items.forEach((item, index) => {
          // Determine colors based on status
          let statusColor = 'var(--text-2)';
          let barColor = 'var(--accent)';
          let barWidth = '100%';
          
          if (item.status === 'Low Stock') {
            statusColor = 'var(--accent-warm)';
            barColor = 'var(--accent-warm)';
            barWidth = '20%';
          } else if (item.status === 'Out of Stock') {
            statusColor = 'var(--danger)';
            barColor = 'var(--danger)';
            barWidth = '5%';
          }

          // Full list item for panel
          html += `
            <div class="d-card glass" style="padding: 12px 16px; display: flex; justify-content: space-between; align-items: center;">
              <div>
                <div style="font-weight: 500; font-size: 15px;">${item.item_name}</div>
                <div style="font-size: 12px; color: ${statusColor}; margin-top: 4px;">${item.quantity} ${item.unit} · ${item.status}</div>
              </div>
              <button class="btn btn-glass btn-sm" style="color: var(--danger); border-color: transparent;" onclick="deleteInventoryItem(${item.id})">Remove</button>
            </div>
          `;
          
          // Widget item for dashboard
          if (index < 4) {
            widgetHtml += `
              <div class="budget-item">
                <div class="bi-label">${item.item_name}</div>
                <div class="bi-bar">
                  <div class="bi-fill" style="width:${barWidth};background:${barColor}"></div>
                </div>
                <div class="bi-val" style="font-size:11px;color:${statusColor}">${item.quantity} ${item.unit}</div>
              </div>
            `;
          }
        });
      }
      
      if (container) container.innerHTML = html;
      if (widget) widget.innerHTML = widgetHtml;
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
  
  if (!nameInput || !qtyInput || !unitInput) return;
  
  const item_name = nameInput.value.trim();
  const quantity = qtyInput.value.trim() || 0;
  const unit = unitInput.value.trim() || 'units';
  
  if (!item_name) return showToast('Please enter an item name');
  
  try {
    const res = await fetch('http://localhost:3000/api/inventory', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        designer_id: user.id,
        item_name,
        quantity,
        unit
      })
    });
    
    if (res.ok) {
      nameInput.value = '';
      qtyInput.value = '';
      showToast('Item added to inventory!');
      fetchInventory();
    }
  } catch(e) {
    console.error(e);
  }
}

async function deleteInventoryItem(id) {
  try {
    const res = await fetch(`http://localhost:3000/api/inventory/${id}`, {
      method: 'DELETE'
    });
    if (res.ok) {
      showToast('Item removed!');
      fetchInventory();
    }
  } catch(e) {
    console.error(e);
  }
}
