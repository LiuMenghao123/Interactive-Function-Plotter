document.addEventListener("DOMContentLoaded", () => {
  function showAlert(titleText, message, isSuccess = false) {
    const overlay = document.createElement("div");
    overlay.className = "auth-alert-overlay";

    const box = document.createElement("div");
    box.className = "auth-alert-box";

    const title = document.createElement("div");
    title.className = "auth-alert-title";
    title.textContent = titleText;
    title.style.color = isSuccess ? "#d4af37" : "#ff6a6a";

    const text = document.createElement("div");
    text.className = "auth-alert-text";
    text.textContent = message;

    const btn = document.createElement("button");
    btn.className = "auth-alert-btn-cancel";
    btn.textContent = "DISMISS";
    btn.style.width = "100%";
    btn.onclick = () => document.body.removeChild(overlay);

    box.append(title, text, btn);
    overlay.appendChild(box);
    document.body.appendChild(overlay);
  }

  async function postJson(url, body) {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    return res.json();
  }

  const $ = (id) => document.getElementById(id);

  const els = {
    title: $("view-title"),
    username: $("username"),
    password: $("password"),
    secQSelect: $("sec-question"),
    secQDisplay: $("reset-question-display"),
    secAnswer: $("sec-answer"),
    loginOpts: $("login-options"),
    actLogin: $("action-login"),
    actReg: $("action-register"),
    actReset: $("action-reset"),
    btnFetchQ: $("btn-fetch-q"),
    btnDoReset: $("btn-do-reset"),
    manualBtn: $("manual-btn"),
    closeManualBtn: $("close-manual-btn"),
    manualOverlay: $("manual-overlay"),
    switchRegBtn: $("switch-reg-btn"),
    forgotPwdBtn: $("forgot-pwd-btn"),
    authLoginBtn: $("auth-login-btn"),
    authRegBtn: $("auth-reg-btn"),
  };

  if (els.manualBtn && els.manualOverlay) {
    els.manualBtn.onclick = () => (els.manualOverlay.style.display = "flex");
  }
  if (els.closeManualBtn && els.manualOverlay) {
    els.closeManualBtn.onclick = () =>
      (els.manualOverlay.style.display = "none");
  }

  function setMode(mode) {
    if (!els.username) return;

    els.username.value = "";
    els.password.value = "";
    if (els.secAnswer) els.secAnswer.value = "";
    if (els.secQSelect) els.secQSelect.value = "";

    const hidden = [
      els.secQSelect,
      els.secQDisplay,
      els.secAnswer,
      els.loginOpts,
      els.actLogin,
      els.actReg,
      els.actReset,
    ];
    hidden.forEach((e) => {
      if (e) e.style.display = "none";
    });

    if (els.password) els.password.style.display = "block";
    els.username.disabled = false;

    if (mode === "login") {
      if (els.title) els.title.textContent = "Secure Access Control";
      if (els.password) els.password.placeholder = "Password";
      if (els.loginOpts) els.loginOpts.style.display = "block";
      if (els.actLogin) els.actLogin.style.display = "flex";
    } else if (mode === "register") {
      if (els.title) els.title.textContent = "New User Registration";
      if (els.password) els.password.placeholder = "Password";
      if (els.secQSelect) els.secQSelect.style.display = "block";
      if (els.secAnswer) els.secAnswer.style.display = "block";
      if (els.actReg) els.actReg.style.display = "flex";
    } else if (mode === "reset_step1") {
      if (els.title) els.title.textContent = "Password Recovery Protocol";
      if (els.password) els.password.style.display = "none";
      if (els.btnFetchQ) els.btnFetchQ.style.display = "block";
      if (els.btnDoReset) els.btnDoReset.style.display = "none";
      if (els.actReset) els.actReset.style.display = "flex";
    }
  }

  if (els.switchRegBtn) els.switchRegBtn.onclick = () => setMode("register");
  if (els.forgotPwdBtn) els.forgotPwdBtn.onclick = () => setMode("reset_step1");
  document
    .querySelectorAll(".back-to-login")
    .forEach((btn) => (btn.onclick = () => setMode("login")));

  if (els.authLoginBtn) {
    els.authLoginBtn.onclick = async () => {
      const u = els.username.value;
      const p = els.password.value;
      if (!u || !p)
        return showAlert("Validation Error", "Please fill all fields");

      const rememberChk = $("remember-me");
      if (rememberChk?.checked) {
        localStorage.setItem("principia_u", u);
        localStorage.setItem("principia_p", p);
      } else {
        localStorage.removeItem("principia_u");
        localStorage.removeItem("principia_p");
      }

      try {
        const data = await postJson("/api/auth/login", {
          username: u,
          password: p,
        });
        if (data.ok) window.location.href = "/";
        else showAlert("Access Denied", data.error);
      } catch (e) {
        showAlert("Network Error", "Connection failed: " + e.message);
      }
    };
  }

  if (els.authRegBtn) {
    els.authRegBtn.onclick = async () => {
      const u = els.username.value;
      const p = els.password.value;
      const sq = els.secQSelect.value;
      const sa = els.secAnswer.value;
      if (!u || !p || !sq || !sa)
        return showAlert("Validation Error", "Please fill all fields");

      try {
        const data = await postJson("/api/auth/register", {
          username: u,
          password: p,
          security_question: sq,
          security_answer: sa,
        });
        if (data.ok) {
          showAlert(
            "System Initialized",
            "Registration successful! You may now login.",
            true,
          );
          setMode("login");
        } else {
          showAlert("Registration Failed", data.error);
        }
      } catch (e) {
        showAlert("Network Error", "Connection failed: " + e.message);
      }
    };
  }

  if (els.btnFetchQ) {
    els.btnFetchQ.onclick = async () => {
      const u = els.username.value;
      if (!u)
        return showAlert(
          "Validation Error",
          "Please enter your username first",
        );

      try {
        const data = await postJson("/api/auth/get_question", { username: u });
        if (data.ok) {
          els.username.disabled = true;
          els.secQDisplay.textContent = data.question;
          els.secQDisplay.style.display = "block";
          els.secAnswer.style.display = "block";
          els.password.style.display = "block";
          els.password.placeholder = "New Password";
          els.btnFetchQ.style.display = "none";
          els.btnDoReset.style.display = "block";
        } else {
          showAlert("User Not Found", data.error);
        }
      } catch (e) {
        showAlert("Network Error", "Connection failed: " + e.message);
      }
    };
  }

  if (els.btnDoReset) {
    els.btnDoReset.onclick = async () => {
      const u = els.username.value;
      const sa = els.secAnswer.value;
      const np = els.password.value;
      if (!sa || !np)
        return showAlert("Validation Error", "Please fill all fields");

      try {
        const data = await postJson("/api/auth/reset_password", {
          username: u,
          security_answer: sa,
          new_password: np,
        });
        if (data.ok) {
          showAlert(
            "Recovery Successful",
            "Password has been reset. You may now login.",
            true,
          );
          setMode("login");
        } else {
          showAlert("Recovery Failed", data.error);
        }
      } catch (e) {
        showAlert("Network Error", "Connection failed: " + e.message);
      }
    };
  }

  setMode("login");

  const rememberChk = $("remember-me");
  if (rememberChk && els.username && els.password) {
    const savedU = localStorage.getItem("principia_u");
    const savedP = localStorage.getItem("principia_p");
    if (savedU && savedP) {
      els.username.value = savedU;
      els.password.value = savedP;
      rememberChk.checked = true;
    }
  }

  const pwdInput = $("password");
  const togglePwd = $("toggle-pwd");
  if (togglePwd && pwdInput) {
    togglePwd.addEventListener("click", () => {
      const next = pwdInput.type === "password" ? "text" : "password";
      pwdInput.type = next;
      const icon = togglePwd.querySelector("i");
      icon.className =
        next === "password" ? "fa-regular fa-eye" : "fa-regular fa-eye-slash";
    });
  }
});

setInterval(() => {
  const pwd = document.getElementById("password");
  const toggle = document.getElementById("toggle-pwd");
  if (pwd && toggle) {
    toggle.style.display =
      window.getComputedStyle(pwd).display === "none" ? "none" : "block";
  }
}, 50);
