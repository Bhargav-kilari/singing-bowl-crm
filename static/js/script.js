// =============================================================================
// script.js — Singing Bowl Outreach CRM v2
// All buttons functional. Tabs, AJAX, search, email writer, delete, toasts.
// =============================================================================

// =============================================================================
// 1. GLOBAL STATE
// =============================================================================
let pendingDeleteId  = null;
let currentTone      = 'professional';
let generatedEmail   = null;   // { subject, plain, html, niche_detected, tone }
let currentTab       = 'leads';


// =============================================================================
// 2. TOAST NOTIFICATIONS
// =============================================================================
function showToast(message, type = 'info', title = null) {
  const container = document.getElementById('toast-container');
  if (!container) return;

  const icons  = { success:'fa-solid fa-circle-check', error:'fa-solid fa-circle-xmark', info:'fa-solid fa-circle-info', warning:'fa-solid fa-triangle-exclamation' };
  const titles = { success:'Success', error:'Error', info:'Info', warning:'Warning' };

  const toast = document.createElement('div');
  toast.className = `toast toast-${type}`;
  toast.innerHTML = `
    <i class="${icons[type] || icons.info} toast-icon"></i>
    <div class="toast-body">
      <div class="toast-title">${title || titles[type]}</div>
      <div class="toast-msg">${message}</div>
    </div>
    <button class="toast-close" onclick="dismissToast(this.parentElement)"><i class="fa-solid fa-xmark"></i></button>`;
  container.appendChild(toast);
  setTimeout(() => dismissToast(toast), 5000);
}

function dismissToast(toast) {
  if (!toast || toast.classList.contains('toast-out')) return;
  toast.classList.add('toast-out');
  setTimeout(() => toast.remove(), 300);
}


// =============================================================================
// 3. TAB SWITCHING
// =============================================================================
function switchTab(tab) {
  currentTab = tab;

  // Update tab buttons
  document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
  const btn = document.getElementById(`tab-btn-${tab}`);
  if (btn) btn.classList.add('active');

  // Update tab content
  document.querySelectorAll('.tab-content').forEach(c => { c.style.display = 'none'; c.classList.remove('active'); });
  const content = document.getElementById(`tab-${tab}`);
  if (content) { content.style.display = 'block'; content.classList.add('active'); }

  // Update sidebar active state
  document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
  const navItem = document.getElementById(`nav-${tab}`);
  if (navItem) navItem.classList.add('active');

  // Update navbar subtitle
  const subs = { leads: 'Manage your outreach leads', search: 'Discover buyers online', email: 'Generate personalised outreach emails' };
  const sub = document.getElementById('navbar-page-sub');
  if (sub) sub.textContent = subs[tab] || '';
}


// =============================================================================
// 4. SIDEBAR TOGGLE (mobile)
// =============================================================================
function toggleSidebar() {
  const sidebar  = document.getElementById('sidebar');
  const overlay  = document.getElementById('sidebar-overlay');
  if (sidebar) sidebar.classList.toggle('open');
  if (overlay) overlay.classList.toggle('show');
}

function closeSidebar() {
  const sidebar = document.getElementById('sidebar');
  const overlay = document.getElementById('sidebar-overlay');
  if (sidebar) sidebar.classList.remove('open');
  if (overlay) overlay.classList.remove('show');
}


// =============================================================================
// 5. ADD LEAD MODAL
// =============================================================================
function openAddLeadModal(prefill = {}) {
  const modal = document.getElementById('add-lead-modal');
  if (!modal) return;

  // Pre-fill fields if data provided
  if (prefill.company)  document.getElementById('field-company').value  = prefill.company  || '';
  if (prefill.website)  document.getElementById('field-website').value  = prefill.website  || '';
  if (prefill.platform) document.getElementById('field-platform').value = prefill.platform || 'Other';
  document.getElementById('field-email').value = prefill.email || '';

  clearFieldError(document.getElementById('field-company'));
  clearFieldError(document.getElementById('field-email'));
  modal.classList.add('show');
}

function closeAddLeadModal() {
  const modal = document.getElementById('add-lead-modal');
  if (modal) modal.classList.remove('show');
}

// Form submit handler
document.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('add-lead-form');
  if (!form) return;

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const company  = document.getElementById('field-company').value.trim();
    const email    = document.getElementById('field-email').value.trim();
    const website  = document.getElementById('field-website').value.trim();
    const platform = document.getElementById('field-platform').value;
    const status   = document.getElementById('field-status').value;

    // Validate
    let valid = true;
    clearFieldError(document.getElementById('field-company'));
    clearFieldError(document.getElementById('field-email'));

    if (!company) { showFieldError(document.getElementById('field-company'), 'Company name is required.'); valid = false; }
    if (!email)   { showFieldError(document.getElementById('field-email'), 'Email is required.'); valid = false; }
    else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) { showFieldError(document.getElementById('field-email'), 'Enter a valid email.'); valid = false; }
    if (!valid) return;

    const btn = document.getElementById('submit-lead-btn');
    setButtonLoading(btn, true);

    try {
      const res  = await fetch('/add_lead', {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: new URLSearchParams({ company, email, website, platform, status }),
      });
      const data = await res.json();

      if (data.success) {
        showToast(data.message, 'success');
        closeAddLeadModal();
        setTimeout(() => location.reload(), 800);   // Reload to show new lead
      } else {
        showToast(data.message || 'Failed to add lead.', 'error');
      }
    } catch (err) {
      showToast('Network error. Please try again.', 'error');
    } finally {
      setButtonLoading(btn, false);
    }
  });
});


// =============================================================================
// 6. DELETE LEAD
// =============================================================================
function confirmDelete(leadId, companyName) {
  pendingDeleteId = leadId;
  const nameEl = document.getElementById('modal-company-name');
  if (nameEl) nameEl.textContent = companyName;
  openModal('delete-modal');
}

async function executeDelete() {
  if (!pendingDeleteId) return;
  const btn = document.getElementById('confirm-delete-btn');
  setButtonLoading(btn, true);

  try {
    const res  = await fetch(`/delete_lead/${pendingDeleteId}`, { method: 'POST' });
    const data = await res.json();

    if (data.success) {
      const row = document.getElementById(`lead-row-${pendingDeleteId}`);
      if (row) {
        row.style.transition = 'all .3s ease';
        row.style.opacity    = '0';
        row.style.transform  = 'translateX(-20px)';
        setTimeout(() => { row.remove(); updateSidebarCount(); checkEmptyTable(); }, 300);
      }
      showToast('Lead deleted.', 'success');
    } else {
      showToast(data.message || 'Delete failed.', 'error');
    }
  } catch (err) {
    showToast('Network error.', 'error');
  } finally {
    setButtonLoading(btn, false);
    closeModal('delete-modal');
    pendingDeleteId = null;
  }
}


// =============================================================================
// 7. MODAL HELPERS
// =============================================================================
function openModal(id) {
  const m = document.getElementById(id);
  if (m) m.classList.add('show');
}

function closeModal(id) {
  const m = document.getElementById(id);
  if (m) m.classList.remove('show');
}

// Close modals on overlay click
document.addEventListener('click', (e) => {
  document.querySelectorAll('.modal-overlay').forEach(overlay => {
    if (e.target === overlay) overlay.classList.remove('show');
  });
});
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') document.querySelectorAll('.modal-overlay.show').forEach(m => m.classList.remove('show'));
});


// =============================================================================
// 8. LIVE SEARCH / FILTER (Tab 1)
// =============================================================================
function applyFilters() {
  const searchTerm  = (document.getElementById('search-leads')?.value || '').toLowerCase().trim();
  const platformVal = (document.getElementById('filter-platform')?.value || '').toLowerCase();
  const statusVal   = (document.getElementById('filter-status')?.value || '').toLowerCase();
  const tbody       = document.getElementById('leads-tbody');
  if (!tbody) return;

  const rows = tbody.querySelectorAll('tr[id^="lead-row-"]');
  let visible = 0;

  rows.forEach(row => {
    const matchSearch   = !searchTerm  || (row.dataset.company||'').includes(searchTerm) || (row.dataset.email||'').includes(searchTerm);
    const matchPlatform = !platformVal || (row.dataset.platform||'').includes(platformVal);
    const matchStatus   = !statusVal   || (row.dataset.status||'').toLowerCase() === statusVal;
    const show = matchSearch && matchPlatform && matchStatus;
    row.style.display = show ? '' : 'none';
    if (show) visible++;
  });

  const noResults = document.getElementById('no-results-row');
  if (noResults) noResults.style.display = visible === 0 ? '' : 'none';

  const label = document.getElementById('leads-count-label');
  if (label) label.textContent = visible === rows.length ? `${rows.length} lead${rows.length !== 1 ? 's' : ''}` : `${visible} of ${rows.length} leads`;
}

document.addEventListener('DOMContentLoaded', () => {
  document.getElementById('search-leads')?.addEventListener('input', applyFilters);
  document.getElementById('filter-platform')?.addEventListener('change', applyFilters);
  document.getElementById('filter-status')?.addEventListener('change', applyFilters);

  // Sync navbar search → tab 1 filter
  document.getElementById('nav-search-input')?.addEventListener('input', e => {
    switchTab('leads');
    const sl = document.getElementById('search-leads');
    if (sl) { sl.value = e.target.value; applyFilters(); }
  });
});


// =============================================================================
// 9. ONLINE BUYER SEARCH (Tab 2)
// =============================================================================
async function runBuyerSearch() {
  const input = document.getElementById('buyer-search-input');
  const query = (input?.value || '').trim();
  if (!query) { showToast('Enter a search term.', 'warning'); input?.focus(); return; }

  const btn = document.getElementById('buyer-search-btn');
  setButtonLoading(btn, true);

  // Show loading state
  document.getElementById('search-results-container').style.display = 'none';
  document.getElementById('search-no-results').style.display        = 'none';

  try {
    const res  = await fetch('/api/search_buyers', {
      method:  'POST',
      headers: { 'Content-Type': 'application/json' },
      body:    JSON.stringify({ query, num: 10 }),
    });
    const data = await res.json();

    if (!data.success) { showToast(data.message || 'Search failed.', 'error'); return; }
    if (data.error)    { showToast(data.error, 'error'); return; }

    if (data.results && data.results.length > 0) {
      renderSearchResults(data.results, data.source, data.query_used);
    } else {
      document.getElementById('search-no-results').style.display = 'block';
    }
  } catch (err) {
    showToast('Search request failed. Check your connection.', 'error');
  } finally {
    setButtonLoading(btn, false);
  }
}

function quickSearch(query) {
  const input = document.getElementById('buyer-search-input');
  if (input) input.value = query;
  runBuyerSearch();
}

function renderSearchResults(results, source, queryUsed) {
  const container  = document.getElementById('search-results-container');
  const list       = document.getElementById('search-results-list');
  const countBadge = document.getElementById('results-count-badge');
  const sourceLabel= document.getElementById('results-source-label');
  const title      = document.getElementById('results-title');

  container.style.display = 'block';
  if (countBadge)  countBadge.textContent  = `${results.length} found`;
  if (sourceLabel) sourceLabel.textContent = `via ${source}`;
  if (title)       title.textContent       = `Results for "${queryUsed}"`;

  list.innerHTML = results.map((r, i) => `
    <div class="result-card animate-in" style="animation-delay:${i * 0.05}s;">
      <div class="result-title">${escapeHtml(r.title)}</div>
      <div class="result-domain">
        <i class="fa-solid fa-link" style="font-size:10px;"></i>
        <a href="${escapeHtml(r.link)}" target="_blank" rel="noopener">${escapeHtml(r.domain)}</a>
        <span class="platform-badge" style="margin-left:6px;">${escapeHtml(r.platform)}</span>
      </div>
      <div class="result-snippet">${escapeHtml(r.snippet)}</div>
      <div class="result-footer">
        <a href="${escapeHtml(r.link)}" target="_blank" rel="noopener" class="btn btn-outline" style="font-size:11px;padding:5px 12px;">
          <i class="fa-solid fa-arrow-up-right-from-square"></i> Visit
        </a>
        <button class="btn btn-primary" style="font-size:11px;padding:5px 12px;"
          onclick="openQuickAdd('${escapeJs(r.title)}','${escapeJs(r.link)}','${escapeJs(r.platform)}')">
          <i class="fa-solid fa-plus"></i> Add to Leads
        </button>
      </div>
    </div>
  `).join('');
}


// =============================================================================
// 10. BUYER LOOKUP (Tab 2)
// =============================================================================
async function runLookup() {
  const input = document.getElementById('lookup-name-input');
  const name  = (input?.value || '').trim();
  if (!name) { showToast('Enter a company or buyer name.', 'warning'); input?.focus(); return; }

  const btn    = document.getElementById('lookup-btn');
  const result = document.getElementById('lookup-result');
  setButtonLoading(btn, true);
  result.style.display = 'none';
  result.innerHTML     = '';

  try {
    const res  = await fetch('/api/lookup_buyer', {
      method:  'POST',
      headers: { 'Content-Type': 'application/json' },
      body:    JSON.stringify({ name }),
    });
    const data = await res.json();

    if (!data.success) {
      result.innerHTML     = `<div class="lookup-card" style="background:rgba(244,63,94,.06);border-color:rgba(244,63,94,.2);">
        <div style="color:var(--clr-error);font-size:13px;"><i class="fa-solid fa-circle-xmark"></i> ${escapeHtml(data.message)}</div>
      </div>`;
      result.style.display = 'block';
      return;
    }

    // Build social links HTML
    const socialHtml = Object.entries(data.social_links || {}).map(([key, url]) => {
      const icons = { instagram:'fa-brands fa-instagram', facebook:'fa-brands fa-facebook', linkedin:'fa-brands fa-linkedin', twitter:'fa-brands fa-x-twitter', etsy:'fa-solid fa-store', amazon:'fa-brands fa-amazon' };
      return `<a href="${escapeHtml(url)}" target="_blank" class="social-link"><i class="${icons[key] || 'fa-solid fa-link'}"></i> ${key}</a>`;
    }).join('');

    result.innerHTML = `
      <div class="lookup-card">
        <h3><i class="fa-solid fa-building" style="color:var(--clr-primary);margin-right:6px;"></i>${escapeHtml(data.company)}</h3>
        <div class="lookup-field"><strong>Website:</strong> <a href="${escapeHtml(data.website)}" target="_blank" style="color:var(--clr-primary-dark);">${escapeHtml(data.domain)}</a></div>
        ${data.description ? `<div class="lookup-field" style="margin-top:8px;">${escapeHtml(data.description)}</div>` : ''}
        <div class="lookup-field"><strong>Platform:</strong> ${escapeHtml(data.platform)}</div>
        ${socialHtml ? `<div class="lookup-social">${socialHtml}</div>` : ''}
        <div style="margin-top:14px;display:flex;gap:8px;flex-wrap:wrap;">
          <button class="btn btn-primary" style="font-size:11px;padding:6px 12px;"
            onclick="openQuickAdd('${escapeJs(data.company)}','${escapeJs(data.website)}','${escapeJs(data.platform)}')">
            <i class="fa-solid fa-plus"></i> Add to Leads
          </button>
          <button class="btn btn-outline" style="font-size:11px;padding:6px 12px;"
            onclick="writeEmailForLead(null,'${escapeJs(data.company)}','${escapeJs(data.platform)}','${escapeJs(data.website)}')">
            <i class="fa-solid fa-envelope-open-text"></i> Write Email
          </button>
        </div>
      </div>`;
    result.style.display = 'block';
  } catch (err) {
    showToast('Lookup failed. Check your connection.', 'error');
  } finally {
    setButtonLoading(btn, false);
  }
}


// =============================================================================
// 11. QUICK ADD MODAL (from search results)
// =============================================================================
function openQuickAdd(company, website, platform) {
  document.getElementById('qa-company').value  = company  || '';
  document.getElementById('qa-website').value  = website  || '';
  document.getElementById('qa-email').value    = '';
  clearFieldError(document.getElementById('qa-email'));

  // Set platform dropdown
  const plSel = document.getElementById('qa-platform');
  if (plSel) {
    const opts = Array.from(plSel.options).map(o => o.value.toLowerCase());
    const match = opts.indexOf((platform || '').toLowerCase());
    plSel.selectedIndex = match >= 0 ? match : 0;
  }
  openModal('quick-add-modal');
}

async function submitQuickAdd() {
  const company  = document.getElementById('qa-company').value.trim();
  const email    = document.getElementById('qa-email').value.trim();
  const website  = document.getElementById('qa-website').value.trim();
  const platform = document.getElementById('qa-platform').value;

  clearFieldError(document.getElementById('qa-email'));
  if (!email) { showFieldError(document.getElementById('qa-email'), 'Email is required.'); return; }
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) { showFieldError(document.getElementById('qa-email'), 'Enter a valid email.'); return; }

  const btn = document.getElementById('qa-submit-btn');
  setButtonLoading(btn, true);

  try {
    const res  = await fetch('/add_lead', {
      method:  'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body:    new URLSearchParams({ company: company || 'Unknown', email, website, platform, status: 'New' }),
    });
    const data = await res.json();

    if (data.success) {
      showToast(data.message, 'success');
      closeModal('quick-add-modal');
      updateSidebarCount(1);
    } else {
      showToast(data.message || 'Failed to add.', 'error');
    }
  } catch (err) {
    showToast('Network error.', 'error');
  } finally {
    setButtonLoading(btn, false);
  }
}


// =============================================================================
// 12. EMAIL WRITER (Tab 3)
// =============================================================================
function selectTone(tone) {
  currentTone = tone;
  document.querySelectorAll('.tone-btn').forEach(b => b.classList.remove('active'));
  const btn = document.getElementById(`tone-${tone}`);
  if (btn) btn.classList.add('active');
}

function loadLeadIntoEmailForm() {
  const sel  = document.getElementById('email-lead-select');
  if (!sel || !sel.value) return;
  const opt  = sel.options[sel.selectedIndex];
  const company  = opt.dataset.company  || '';
  const platform = opt.dataset.platform || 'Other';
  const website  = opt.dataset.website  || '';

  const cEl = document.getElementById('email-company');
  const pEl = document.getElementById('email-platform');
  const wEl = document.getElementById('email-website');
  if (cEl) cEl.value = company;
  if (wEl) wEl.value = website;
  if (pEl) {
    const opts  = Array.from(pEl.options).map(o => o.value);
    const match = opts.indexOf(platform);
    pEl.selectedIndex = match >= 0 ? match : 0;
  }
}

// Trigger from My Leads tab — "Write Email" button
function writeEmailForLead(leadId, company, platform, website) {
  switchTab('email');
  setTimeout(() => {
    if (leadId) {
      const sel = document.getElementById('email-lead-select');
      if (sel) {
        for (let opt of sel.options) {
          if (opt.value == leadId) { sel.value = leadId; break; }
        }
        loadLeadIntoEmailForm();
      }
    } else {
      const cEl = document.getElementById('email-company');
      const pEl = document.getElementById('email-platform');
      const wEl = document.getElementById('email-website');
      if (cEl) cEl.value = company  || '';
      if (wEl) wEl.value = website  || '';
      if (pEl) {
        const match = Array.from(pEl.options).findIndex(o => o.value === platform);
        if (match >= 0) pEl.selectedIndex = match;
      }
    }
    generateEmail();
  }, 150);
}

async function generateEmail() {
  const company  = (document.getElementById('email-company')?.value  || '').trim();
  const platform = document.getElementById('email-platform')?.value  || 'Other';
  const website  = document.getElementById('email-website')?.value   || '';
  const niche    = document.getElementById('email-niche')?.value     || '';

  if (!company) {
    showToast('Enter a company name first.', 'warning');
    document.getElementById('email-company')?.focus();
    return;
  }

  const btn = document.getElementById('generate-email-btn');
  setButtonLoading(btn, true);

  // Also handle lead_id if a lead is selected
  const sel    = document.getElementById('email-lead-select');
  const leadId = sel?.value ? parseInt(sel.value) : null;

  try {
    const res  = await fetch('/api/generate_email', {
      method:  'POST',
      headers: { 'Content-Type': 'application/json' },
      body:    JSON.stringify({ company, platform, website, niche, tone: currentTone, lead_id: leadId }),
    });
    const data = await res.json();

    if (!data.success) { showToast(data.message || 'Generation failed.', 'error'); return; }

    generatedEmail = data;
    renderEmailPreview(data);
    showToast('Email generated!', 'success');
  } catch (err) {
    showToast('Generation failed. Try again.', 'error');
  } finally {
    setButtonLoading(btn, false);
  }
}

function renderEmailPreview(data) {
  document.getElementById('email-placeholder').style.display = 'none';
  document.getElementById('email-output').style.display      = 'block';

  // Subject
  const subjEl = document.getElementById('email-subject-display');
  if (subjEl) subjEl.textContent = data.subject;

  // HTML preview in iframe
  const iframe = document.getElementById('email-html-iframe');
  if (iframe) {
    iframe.srcdoc = data.html;
  }

  // Plain text
  const plainEl = document.getElementById('email-plain-text');
  if (plainEl) plainEl.value = data.plain;

  // Meta
  const nicheEl = document.getElementById('email-niche-display');
  const toneEl  = document.getElementById('email-tone-display');
  if (nicheEl) nicheEl.textContent = data.niche_detected || '—';
  if (toneEl)  toneEl.textContent  = data.tone           || '—';

  // Default to HTML tab
  switchPreviewTab('html');
}

function switchPreviewTab(tab) {
  document.querySelectorAll('.preview-tab').forEach(t => t.classList.remove('active'));
  document.getElementById(`preview-tab-${tab}`)?.classList.add('active');
  document.getElementById('preview-html-panel').style.display  = tab === 'html'  ? 'block' : 'none';
  document.getElementById('preview-plain-panel').style.display = tab === 'plain' ? 'block' : 'none';
}

function copyEmailSubject() {
  if (!generatedEmail) return;
  copyText(generatedEmail.subject, 'Subject line copied!');
}

function copyEmailBody() {
  if (!generatedEmail) return;
  copyText(generatedEmail.plain, 'Email body copied!');
}


// =============================================================================
// 13. CLIPBOARD COPY
// =============================================================================
function copyText(text, successMsg = 'Copied!') {
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(text)
      .then(() => showToast(successMsg, 'success'))
      .catch(() => fallbackCopy(text, successMsg));
  } else {
    fallbackCopy(text, successMsg);
  }
}

function fallbackCopy(text, successMsg) {
  const ta = document.createElement('textarea');
  ta.value = text;
  ta.style.position = 'fixed';
  ta.style.opacity  = '0';
  document.body.appendChild(ta);
  ta.select();
  try {
    document.execCommand('copy');
    showToast(successMsg, 'success');
  } catch (e) {
    showToast('Copy failed. Please copy manually.', 'error');
  }
  document.body.removeChild(ta);
}


// =============================================================================
// 14. FOCUS SEARCH (Quick Action)
// =============================================================================
function focusSearch() {
  switchTab('leads');
  setTimeout(() => {
    const el = document.getElementById('search-leads') || document.getElementById('nav-search-input');
    el?.focus();
  }, 100);
}


// =============================================================================
// 15. BUTTON LOADING STATE
// =============================================================================
function setButtonLoading(btn, isLoading) {
  if (!btn) return;
  if (isLoading) {
    btn.classList.add('loading');
    btn.disabled = true;
    let sp = btn.querySelector('.btn-spinner');
    if (!sp) { sp = document.createElement('span'); sp.className = 'btn-spinner'; btn.prepend(sp); }
    sp.style.display = 'inline-block';
  } else {
    btn.classList.remove('loading');
    btn.disabled = false;
    const sp = btn.querySelector('.btn-spinner');
    if (sp) sp.style.display = 'none';
  }
}


// =============================================================================
// 16. FORM VALIDATION HELPERS
// =============================================================================
function showFieldError(input, msg) {
  if (!input) return;
  input.classList.add('input-error');
  const err = document.getElementById(`${input.id}-error`);
  if (err) { err.textContent = msg; err.style.display = 'block'; }
}

function clearFieldError(input) {
  if (!input) return;
  input.classList.remove('input-error');
  const err = document.getElementById(`${input.id}-error`);
  if (err) err.style.display = 'none';
}

document.addEventListener('DOMContentLoaded', () => {
  ['field-company','field-email'].forEach(id => {
    document.getElementById(id)?.addEventListener('input', e => clearFieldError(e.target));
  });
});


// =============================================================================
// 17. SIDEBAR COUNT + EMPTY TABLE
// =============================================================================
function updateSidebarCount(delta = 0) {
  const rows    = document.querySelectorAll('#leads-tbody tr[id^="lead-row-"]');
  const count   = rows.length + delta;
  const sideEl  = document.getElementById('sidebar-lead-count');
  const tabEl   = document.getElementById('tab-lead-count');
  if (sideEl) sideEl.textContent = count;
  if (tabEl)  tabEl.textContent  = count;
}

function checkEmptyTable() {
  const rows   = document.querySelectorAll('#leads-tbody tr[id^="lead-row-"]');
  const empty  = document.getElementById('table-empty-state');
  if (empty) empty.style.display = rows.length === 0 ? 'block' : 'none';
  updateSidebarCount();
}


// =============================================================================
// 18. COUNT-UP ANIMATION
// =============================================================================
function animateCount(el, target, duration = 900) {
  if (!el) return;
  const start = performance.now();
  function step(now) {
    const p = Math.min((now - start) / duration, 1);
    el.textContent = Math.round(target * (1 - Math.pow(1 - p, 3)));
    if (p < 1) requestAnimationFrame(step);
  }
  requestAnimationFrame(step);
}


// =============================================================================
// 19. ROW ENTRANCE ANIMATION
// =============================================================================
document.addEventListener('DOMContentLoaded', () => {
  const rows = document.querySelectorAll('#leads-tbody tr');
  rows.forEach((row, i) => {
    row.style.opacity   = '0';
    row.style.transform = 'translateY(8px)';
    row.style.transition = `opacity .3s ease ${i * 0.035}s, transform .3s ease ${i * 0.035}s`;
    requestAnimationFrame(() => requestAnimationFrame(() => {
      row.style.opacity   = '1';
      row.style.transform = 'translateY(0)';
    }));
  });

  // Flash message auto-dismiss
  document.querySelectorAll('.flash').forEach(f => {
    setTimeout(() => { f.style.transition = 'opacity .4s'; f.style.opacity = '0'; setTimeout(() => f.remove(), 400); }, 4000);
  });
});


// =============================================================================
// 20. KEYBOARD SHORTCUTS
// =============================================================================
document.addEventListener('keydown', (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key === 'k') { e.preventDefault(); focusSearch(); }
  if (e.key === 'Escape') document.querySelectorAll('.modal-overlay.show').forEach(m => m.classList.remove('show'));
});


// =============================================================================
// 21. ESCAPE HTML / JS (XSS prevention in rendered search results)
// =============================================================================
function escapeHtml(str) {
  if (!str) return '';
  return String(str).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/'/g,'&#39;');
}

function escapeJs(str) {
  if (!str) return '';
  return String(str).replace(/\\/g,'\\\\').replace(/'/g,"\\'").replace(/"/g,'\\"').replace(/\n/g,'\\n');
}
