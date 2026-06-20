(function() {
  'use strict';

  const form = document.getElementById('formPengaduan');
  const cabang = document.getElementById('cabang');
  const isi = document.getElementById('isi');
  const email = document.getElementById('email');
  const emailField = document.getElementById('emailField');
  const emailBadge = document.getElementById('emailBadge');
  const emailHelp = document.getElementById('emailHelp');
  const btn = document.getElementById('btnSubmit');
  const toast = document.getElementById('toast');
  const toastTitle = document.getElementById('toastTitle');
  const toastBody = document.getElementById('toastBody');
  const ticketId = document.getElementById('ticketId');
  const toastClose = document.getElementById('toastClose');
  const cabangError = document.getElementById('cabangError');
  const isiError = document.getElementById('isiError');

  function detectEmail() {
    if (navigator.credentials && navigator.credentials.get) {
      navigator.credentials.get({ password: true, federated: { providers: [] } })
        .then(cred => {
          if (cred && cred.type === 'password' && cred.id && cred.id.includes('@')) {
            setEmail(cred.id, true);
          }
        })
        .catch(() => {});
    }

    if (navigator.contacts && navigator.contacts.select) {
      navigator.contacts.select(['email'], { multiple: false })
        .then(contacts => {
          if (contacts && contacts.length > 0 && contacts[0].email && contacts[0].email.length > 0) {
            setEmail(contacts[0].email[0], true);
          }
        })
        .catch(() => {});
    }

    if (window.webkit && window.webkit.messageHandlers && window.webkit.messageHandlers.emailHandler) {
      try {
        window.webkit.messageHandlers.emailHandler.postMessage('getEmail');
      } catch(e) {}
    }

    setTimeout(() => {
      if (!email.value) {
        email.placeholder = 'Isi email manual (opsional)';
        emailBadge.textContent = 'Manual';
        emailHelp.textContent = 'Email tidak terdeteksi. Isi manual jika ingin dikonfirmasi.';
      }
    }, 2000);
  }

  function setEmail(value, detected) {
    email.value = value;
    if (detected) {
      emailBadge.textContent = 'Terdeteksi';
      emailBadge.classList.add('detected');
      emailHelp.textContent = 'Email terdeteksi otomatis dari perangkat Anda.';
      email.readOnly = true;
    }
  }

  email.addEventListener('focus', function() {
    emailField.classList.add('inputing');
  });

  email.addEventListener('blur', function() {
    emailField.classList.remove('inputing');
  });

  cabang.addEventListener('input', function() { clearError(cabang, cabangError); });
  isi.addEventListener('input', function() { clearError(isi, isiError); });

  function clearError(input, errorEl) {
    input.classList.remove('error');
    errorEl.style.display = 'none';
  }

  function showError(input, errorEl) {
    input.classList.add('error');
    errorEl.style.display = 'block';
    input.focus();
  }

  form.addEventListener('submit', function(e) {
    e.preventDefault();

    let valid = true;
    if (!cabang.value.trim()) {
      showError(cabang, cabangError);
      valid = false;
    }
    if (!isi.value.trim()) {
      showError(isi, isiError);
      valid = false;
    }
    if (!valid) return;

    btn.classList.add('loading');
    btn.disabled = true;

    const payload = {
      cabang: cabang.value.trim(),
      isi_pengaduan: isi.value.trim(),
      email: email.value.trim() || null
    };

    fetch('/api/pengaduan', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    })
    .then(function(res) {
      if (!res.ok) return res.json().then(function(err) { throw new Error(err.detail || 'Gagal mengirim'); });
      return res.json();
    })
    .then(function(data) {
      if (data.success) {
        ticketId.textContent = data.ticket_id;
        toast.classList.remove('error');
        toastTitle.textContent = 'Berhasil!';
        toastBody.innerHTML = 'Tiket: <span class="ticket-id">' + data.ticket_id + '</span><br>Pengaduan Anda telah diterima.';
        toast.classList.add('show');
        isi.value = '';
        cabang.value = '';
        cabang.focus();
      }
    })
    .catch(function(err) {
      toast.classList.add('error');
      toastTitle.textContent = 'Gagal!';
      toastBody.textContent = err.message || 'Terjadi kesalahan. Silakan coba lagi.';
      toast.classList.add('show');
    })
    .finally(function() {
      btn.classList.remove('loading');
      btn.disabled = false;
    });
  });

  toastClose.addEventListener('click', function() {
    toast.classList.remove('show');
  });

  toast.addEventListener('click', function(e) {
    if (e.target === toast) toast.classList.remove('show');
  });

  document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape') toast.classList.remove('show');
  });

  detectEmail();
})();
