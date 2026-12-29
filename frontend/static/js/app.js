/* ==========================================================================
   EduReserve front-end behaviour (vanilla JavaScript, no build step)
   1. Toast notifications      4. Client-side form validation
   2. Confirmation dialogs     5. Password strength meter
   3. Mobile navigation        6. Live seat availability (calls the Flask JSON API)
   ========================================================================== */
(function () {
  "use strict";

  /* ---------- 1. Toasts: auto-dismiss flashed messages ---------- */
  function dismiss(toast) {
    toast.classList.add("hide");
    setTimeout(function () { toast.remove(); }, 300);
  }
  document.querySelectorAll(".toast").forEach(function (toast, i) {
    toast.querySelector(".close").addEventListener("click", function () { dismiss(toast); });
    if (!toast.classList.contains("danger")) {
      setTimeout(function () { dismiss(toast); }, 5000 + i * 600);
    }
  });

  /* ---------- 2. Confirmation dialog for important actions ----------
     Any <form data-confirm="message"> opens the modal before submitting. */
  var modal = document.getElementById("confirm-modal");
  var pendingForm = null;
  function openModal(form) {
    pendingForm = form;
    modal.querySelector("[data-title]").textContent = form.dataset.confirmTitle || "Are you sure?";
    modal.querySelector("[data-message]").textContent = form.dataset.confirm;
    var ok = modal.querySelector("[data-ok]");
    ok.textContent = form.dataset.confirmOk || "Confirm";
    var danger = form.dataset.confirmTone === "danger";
    ok.className = "btn " + (danger ? "btn-danger" : "btn-primary");
    modal.querySelector(".stat-icon").className = "stat-icon " + (danger ? "tone-danger" : "tone-primary");
    modal.classList.add("open");
    ok.focus();
  }
  function closeModal() { modal.classList.remove("open"); pendingForm = null; }
  if (modal) {
    document.addEventListener("submit", function (e) {
      var form = e.target;
      if (form.dataset.confirm && !form.dataset.confirmed) {
        e.preventDefault();
        openModal(form);
      }
    });
    modal.querySelector("[data-ok]").addEventListener("click", function () {
      if (pendingForm) {
        var form = pendingForm;
        form.dataset.confirmed = "1";
        closeModal();
        form.submit();
      }
    });
    modal.querySelectorAll("[data-cancel]").forEach(function (btn) { btn.addEventListener("click", closeModal); });
    modal.addEventListener("click", function (e) { if (e.target === modal) closeModal(); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") closeModal(); });
  }

  /* ---------- 3. Mobile navigation toggle ---------- */
  var toggle = document.querySelector(".nav-toggle");
  if (toggle) {
    toggle.addEventListener("click", function () {
      document.querySelector(".navbar").classList.toggle("open");
    });
  }

  /* ---------- 4. Client-side validation (server re-validates everything) ---------- */
  var rules = {
    email: function (v) { return /^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$/.test(v) || "Enter a valid email address."; },
    name: function (v) { return (/^[A-Za-z][A-Za-z .'-]*$/.test(v) && v.length >= 3 && v.length <= 100) || "3-100 letters, spaces, dots or hyphens."; },
    phone: function (v) { return v === "" || /^[6-9]\d{9}$/.test(v) || "Enter a valid 10-digit mobile number."; },
    password: function (v) { return passwordChecks(v).every(Boolean) || "Password does not meet the requirements."; },
    match: function (v, input) {
      var other = document.getElementById(input.dataset.match);
      return (other && v === other.value) || "Passwords do not match.";
    },
    required: function (v) { return v.trim() !== "" || "This field is required."; }
  };
  function validateInput(input) {
    var rule = input.dataset.validate;
    if (!rule) return true;
    var result = rules[rule](input.value.trim(), input);
    var errorEl = input.parentElement.querySelector(".field-error") ||
                  input.closest(".form-group").querySelector(".field-error");
    if (result === true) {
      input.classList.remove("is-invalid");
      return true;
    }
    input.classList.add("is-invalid");
    if (errorEl) errorEl.textContent = result;
    return false;
  }
  document.querySelectorAll("form[data-validate-form]").forEach(function (form) {
    form.querySelectorAll("[data-validate]").forEach(function (input) {
      input.addEventListener("blur", function () { validateInput(input); });
      input.addEventListener("input", function () {
        if (input.classList.contains("is-invalid")) validateInput(input);
      });
    });
    form.addEventListener("submit", function (e) {
      var ok = true;
      form.querySelectorAll("[data-validate]").forEach(function (input) { ok = validateInput(input) && ok; });
      if (!ok) {
        e.preventDefault();
        e.stopImmediatePropagation();
        var first = form.querySelector(".is-invalid");
        if (first) first.focus();
      }
    }, true);
  });

  /* ---------- 5. Password strength meter + show/hide ---------- */
  function passwordChecks(v) {
    return [v.length >= 8 && v.length <= 64, /[A-Z]/.test(v), /[a-z]/.test(v), /\d/.test(v), /[^A-Za-z0-9]/.test(v)];
  }
  document.querySelectorAll("[data-strength]").forEach(function (input) {
    var bar = document.querySelector(input.dataset.strength + " span");
    var list = document.querySelectorAll(input.dataset.strength + "-list li");
    var colors = ["#c81e1e", "#c81e1e", "#f59e0b", "#f59e0b", "#2547d0", "#15803d"];
    input.addEventListener("input", function () {
      var checks = passwordChecks(input.value);
      var score = checks.filter(Boolean).length;
      bar.style.width = (score * 20) + "%";
      bar.style.background = colors[score];
      list.forEach(function (li, i) { li.classList.toggle("ok", checks[i]); });
    });
  });
  document.querySelectorAll(".pw-toggle").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var input = btn.parentElement.querySelector("input");
      input.type = input.type === "password" ? "text" : "password";
      btn.setAttribute("aria-label", input.type === "password" ? "Show password" : "Hide password");
    });
  });

  /* ---------- 6. Live seat availability (frontend -> Flask JSON API -> MySQL) ---------- */
  var seatBox = document.querySelector("[data-availability-url]");
  function refreshSeats() {
    fetch(seatBox.dataset.availabilityUrl, { headers: { "Accept": "application/json" } })
      .then(function (r) { return r.ok ? r.json() : Promise.reject(r.status); })
      .then(function (data) {
        seatBox.querySelectorAll("[data-seats]").forEach(function (el) { el.textContent = data.available_seats; });
        var pct = Math.round((data.max_seats - data.available_seats) * 100 / data.max_seats);
        var meter = seatBox.querySelector(".meter");
        if (meter) {
          meter.firstElementChild.style.width = pct + "%";
          meter.classList.toggle("full", data.available_seats === 0);
          meter.classList.toggle("warn", data.available_seats > 0 && pct >= 75);
        }
        var stamp = seatBox.querySelector("[data-checked]");
        if (stamp) stamp.textContent = "Updated " + new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" });
        var btn = document.querySelector("[data-reserve-btn]");
        if (btn && !data.reservable) { btn.setAttribute("disabled", "disabled"); }
      })
      .catch(function () { /* network hiccup: keep showing the last known value */ });
  }
  if (seatBox) {
    var checkBtn = seatBox.querySelector("[data-check-seats]");
    if (checkBtn) checkBtn.addEventListener("click", refreshSeats);
    setInterval(refreshSeats, 15000);
  }

  /* Auto-submit filter forms when a select changes */
  document.querySelectorAll("form[data-autosubmit] select").forEach(function (sel) {
    sel.addEventListener("change", function () { sel.form.submit(); });
  });
})();
