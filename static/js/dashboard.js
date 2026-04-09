/* ===== SkyTrace Dashboard JS ===== */

// --- Mobile menu ---
function toggleMobileMenu() {
    document.getElementById('mobileMenu').classList.toggle('show');
}

// --- Modal ---
function openModal(id) {
    document.getElementById(id).classList.add('show');
    document.body.style.overflow = 'hidden';
}
function closeModal(id) {
    document.getElementById(id).classList.remove('show');
    document.body.style.overflow = '';
}
// Close modal on overlay click
document.addEventListener('click', function(e) {
    if (e.target.classList.contains('modal-overlay') && e.target.classList.contains('show')) {
        e.target.classList.remove('show');
        document.body.style.overflow = '';
    }
});

// --- Execution History Modal ---
function openExecutionHistoryModal() {
    openModal('executionHistoryModal');
}

// --- Log Preview Modal ---
function openLogPreviewModal(logId) {
    document.getElementById('logPreviewContent').textContent = 'Loading...';
    openModal('logPreviewModal');

    fetch('/api/log-preview/' + logId + '/')
        .then(r => r.json())
        .then(data => {
            document.getElementById('logPreviewTitle').textContent =
                'Log Preview: ' + data.qrf + ' ' + data.config + ' ' + data.script;
            document.getElementById('logPreviewContent').textContent = data.content;
        })
        .catch(() => {
            document.getElementById('logPreviewContent').textContent = 'Error loading log.';
        });
}

// --- Prerequisite Modal ---
function openPrereqModal() {
    openModal('prereqModal');
}

// --- Dropdown ---
function toggleDropdown(btn) {
    var menu = btn.nextElementSibling;
    document.querySelectorAll('.dropdown-menu.show').forEach(function(m) {
        if (m !== menu) m.classList.remove('show');
    });
    menu.classList.toggle('show');
}
document.addEventListener('click', function(e) {
    if (!e.target.closest('.dropdown')) {
        document.querySelectorAll('.dropdown-menu.show').forEach(function(m) {
            m.classList.remove('show');
        });
    }
});

// --- Table Select All ---
function toggleSelectAll() {
    var checked = document.getElementById('selectAll').checked;
    document.querySelectorAll('.row-checkbox').forEach(function(cb) { cb.checked = checked; });
    updateSelectedCount();
}
function updateSelectedCount() {
    var count = document.querySelectorAll('.row-checkbox:checked').length;
    var el = document.querySelector('.selected-count');
    if (el) el.textContent = count + ' selected';
}

// --- Table Sorting (client-side redirect) ---
function sortTable(col) {
    var params = new URLSearchParams(window.location.search);
    var currentSort = params.get('sort');
    var currentDir = params.get('dir') || 'asc';
    var newDir = (currentSort === col && currentDir === 'asc') ? 'desc' : 'asc';
    params.set('sort', col);
    params.set('dir', newDir);
    params.set('page', '1');
    window.location.search = params.toString();
}

// --- Wizard ---
var wizardCurrentStep = 1;
var wizardTotalSteps = 5;

function wizardNext() {
    if (wizardCurrentStep >= wizardTotalSteps) return;
    document.getElementById('wizardStep' + wizardCurrentStep).classList.add('hidden');
    wizardCurrentStep++;
    document.getElementById('wizardStep' + wizardCurrentStep).classList.remove('hidden');
    updateWizardSteps();
    if (wizardCurrentStep === 5) populateReview();
}
function wizardPrev() {
    if (wizardCurrentStep <= 1) return;
    document.getElementById('wizardStep' + wizardCurrentStep).classList.add('hidden');
    wizardCurrentStep--;
    document.getElementById('wizardStep' + wizardCurrentStep).classList.remove('hidden');
    updateWizardSteps();
}
function updateWizardSteps() {
    document.querySelectorAll('.wizard-step').forEach(function(el) {
        var step = parseInt(el.getAttribute('data-step'));
        el.classList.remove('active', 'completed');
        if (step === wizardCurrentStep) el.classList.add('active');
        else if (step < wizardCurrentStep) el.classList.add('completed');
    });
}
function populateReview() {
    var script = document.getElementById('scriptSelect');
    var qrf = document.getElementById('qrfSelect');
    var config = document.getElementById('configSelect');
    if (script) document.getElementById('reviewScript').textContent = script.value;
    if (qrf) document.getElementById('reviewQrf').textContent = qrf.value;
    if (config) document.getElementById('reviewConfig').textContent = config.value;
}

// --- Generate JSON ---
function generateJSON() {
    showToast('JSON generated successfully!');
}

// --- Run Execution ---
function runExecution() {
    var consoleEl = document.getElementById('consoleOutput');
    var progressEl = document.getElementById('executionProgress');
    var progressText = document.getElementById('progressText');
    var prereqCheck = document.getElementById('prereqCheck');

    consoleEl.innerHTML = '';
    var lines = [
        { text: '[INFO] ' + getTimestamp() + ' Checking script prerequisites...', cls: 'info', delay: 0 },
        { text: '[SUCCESS] ' + getTimestamp() + ' All prerequisites passed! You may now generate JSON and run.', cls: 'success', delay: 1500 },
        { text: '[INFO] ' + getTimestamp() + ' Checking script availability...', cls: 'info', delay: 2500 },
        { text: '[SUCCESS] ' + getTimestamp() + ' Proceeding with 1 of 1 scripts.', cls: 'success', delay: 3000 },
        { text: '[INFO] ' + getTimestamp() + ' Starting script execution...', cls: 'info', delay: 3500 },
        { text: '[INFO] ' + getTimestamp() + ' Script Name: ' + (document.getElementById('reviewScript')?.textContent || 'ILO_FW_Display'), cls: 'info', delay: 4000 },
        { text: '[ERROR] ' + getTimestamp() + ' Error streaming script output', cls: 'error', delay: 5000 },
        { text: '[INFO] ' + getTimestamp() + ' Waiting 2 minutes before checking host connectivity...', cls: 'info', delay: 5500 },
        { text: '[ERROR] ' + getTimestamp() + ' Host not reachable after script. Stopping further executions.', cls: 'error', delay: 7000 },
    ];

    // Show prereq after a delay
    setTimeout(function() { prereqCheck.style.display = 'block'; }, 1500);

    // Animate progress
    var progress = 0;
    var interval = setInterval(function() {
        progress += 2;
        if (progress > 100) { clearInterval(interval); return; }
        progressEl.style.width = progress + '%';
        progressText.textContent = (progress >= 100 ? '1' : '0') + ' / 1 scripts (' + Math.min(progress, 100) + '%)';
    }, 150);

    // Add console lines
    lines.forEach(function(line) {
        setTimeout(function() {
            var div = document.createElement('div');
            div.className = 'console-line ' + line.cls;
            div.textContent = line.text;
            consoleEl.appendChild(div);
            consoleEl.scrollTop = consoleEl.scrollHeight;
        }, line.delay);
    });
}

function getTimestamp() {
    var d = new Date();
    return d.getFullYear() + '-' +
        String(d.getMonth()+1).padStart(2,'0') + '-' +
        String(d.getDate()).padStart(2,'0') + ' ' +
        String(d.getHours()).padStart(2,'0') + ':' +
        String(d.getMinutes()).padStart(2,'0') + ':' +
        String(d.getSeconds()).padStart(2,'0');
}

// --- Toast ---
function showToast(message) {
    var container = document.querySelector('.toast-container');
    if (!container) {
        container = document.createElement('div');
        container.className = 'toast-container';
        document.body.appendChild(container);
    }
    var toast = document.createElement('div');
    toast.className = 'toast';
    toast.textContent = message;
    container.appendChild(toast);
    setTimeout(function() { toast.remove(); }, 3000);
}
