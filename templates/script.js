"use strict";

//Tab switching
function switchTab(name) {
  document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.tab-btn').forEach(b => {
    b.classList.remove('active');
    b.setAttribute('aria-selected', 'false');
  });
  document.getElementById('tab-panel-' + name).classList.add('active');
  const btn = document.getElementById('tab-btn-' + name);
  btn.classList.add('active');
  btn.setAttribute('aria-selected', 'true');
}

//Drag-and-drop helpers
function dzDragOver(e, zoneId) {
  e.preventDefault();
  document.getElementById(zoneId).classList.add('drag-over');
}
function dzDragLeave(zoneId) {
  document.getElementById(zoneId).classList.remove('drag-over');
}
function dzDrop(e, inputId) {
  e.preventDefault();
  e.currentTarget.classList.remove('drag-over');
  const file = e.dataTransfer.files[0];
  if (!file) return;
  const input = document.getElementById(inputId);
  const dt = new DataTransfer();
  dt.items.add(file);
  input.files = dt.files;
  input.dispatchEvent(new Event('change', { bubbles: true }));
}

//File selection handlers
function onEncodeFileSelected(input) {
  const file = input.files[0];
  if (!file) return;
  showPreview(file, 'encode-preview', 'encode-preview-img');
  clearEncodeResults();
}

function onDecodeFileSelected(input) {
  const file = input.files[0];
  if (!file) return;
  showPreview(file, 'decode-preview', 'decode-preview-img');
  clearDecodeResults();
}

function showPreview(file, previewId, imgId) {
  const reader = new FileReader();
  reader.onload = e => {
    document.getElementById(imgId).src = e.target.result;
    document.getElementById(previewId).classList.remove('hidden');
  };
  reader.readAsDataURL(file);
}

// Alert helpers
function showAlert(containerId, type, icon, message) {
  document.getElementById(containerId).innerHTML =
    `<div class="alert ${type}">
       <span class="alert-icon">${icon}</span>
       <span>${message}</span>
     </div>`;
}
function clearAlerts(containerId) {
  document.getElementById(containerId).innerHTML = '';
}

//Clear result areas 
function clearEncodeResults() {
  clearAlerts('encode-alerts');
  document.getElementById('encode-stats').classList.add('hidden');
  document.getElementById('encode-result').classList.add('hidden');
}
function clearDecodeResults() {
  clearAlerts('decode-alerts');
  document.getElementById('decode-result').classList.add('hidden');
}

//Encode: POST to encode
async function runEncode() {
  const fileInput = document.getElementById('encode-file-input');
  const message = document.getElementById('encode-message').value.trim();

  // Client-side validation
  if (!fileInput.files.length) {
    showAlert('encode-alerts', 'error', '⚠️', 'Please upload a cover image first.');
    return;
  }
  if (!message) {
    showAlert('encode-alerts', 'error', '⚠️', 'Please enter a message to hide.');
    return;
  }

  clearEncodeResults();

  // Show spinner, disable button
  document.getElementById('encode-spinner').classList.remove('hidden');
  document.getElementById('encode-btn').disabled = true;

  const formData = new FormData();
  formData.append('image', fileInput.files[0]);
  formData.append('message', message);

  try {
    const resp = await fetch('/encode', { method: 'POST', body: formData });

    if (!resp.ok) {
      const err = await resp.json();
      showAlert('encode-alerts', 'error', '❌', err.error || 'Encoding failed.');
      return;
    }

    // Read stats from custom headers
    const capacity = resp.headers.get('X-Capacity-Bits');
    const used = resp.headers.get('X-Bits-Used');
    const pct = resp.headers.get('X-Percent-Used');

    if (capacity && used && pct) {
      document.getElementById('encode-stat-capacity').textContent = Number(capacity).toLocaleString() + ' bits';
      document.getElementById('encode-stat-used').textContent = Number(used).toLocaleString() + ' bits';
      document.getElementById('encode-stat-pct').textContent = pct + '%';
      document.getElementById('encode-stats').classList.remove('hidden');
    }

    // Create a blob URL for download and preview
    const blob = await resp.blob();
    const url = URL.createObjectURL(blob);

    document.getElementById('encode-download-link').href = url;
    document.getElementById('encode-result-img').src = url;
    document.getElementById('encode-result').classList.remove('hidden');

    showAlert('encode-alerts', 'success', '✅', 'Message encoded successfully! Download your stego image below.');

  } catch (e) {
    showAlert('encode-alerts', 'error', '❌', 'Network error: ' + e.message);
  } finally {
    document.getElementById('encode-spinner').classList.add('hidden');
    document.getElementById('encode-btn').disabled = false;
  }
}

//Decode: POST to /decode
async function runDecode() {
  const fileInput = document.getElementById('decode-file-input');

  if (!fileInput.files.length) {
    showAlert('decode-alerts', 'error', '⚠️', 'Please upload a stego image first.');
    return;
  }

  clearDecodeResults();

  document.getElementById('decode-spinner').classList.remove('hidden');
  document.getElementById('decode-btn').disabled = true;

  const formData = new FormData();
  formData.append('image', fileInput.files[0]);

  try {
    const resp = await fetch('/decode', { method: 'POST', body: formData });
    const data = await resp.json();

    if (!resp.ok) {
      showAlert('decode-alerts', 'error', '❌', data.error || 'Decoding failed.');
      return;
    }

    if (data.message === '') {
      showAlert('decode-alerts', 'warning', '⚠️', 'No hidden message found in this image.');
      return;
    }

    document.getElementById('decode-output').value = data.message;
    document.getElementById('decode-result').classList.remove('hidden');
    showAlert('decode-alerts', 'success', '✅', 'Hidden message recovered successfully!');

  } catch (e) {
    showAlert('decode-alerts', 'error', '❌', 'Network error: ' + e.message);
  } finally {
    document.getElementById('decode-spinner').classList.add('hidden');
    document.getElementById('decode-btn').disabled = false;
  }
}