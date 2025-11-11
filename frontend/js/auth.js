document.addEventListener("DOMContentLoaded", () => {
  const loginForm = document.getElementById("login-form");
  const signupForm = document.getElementById("signup-form");
  const loginFeedback = document.getElementById("login-feedback");
  const signupFeedback = document.getElementById("signup-feedback");
  const roleSelect = signupForm?.querySelector('select[name="role"]');
  const teacherFieldset = document.getElementById("teacher-fields");

  if (!loginForm || !signupForm) return;

  if (roleSelect && teacherFieldset) {
    roleSelect.addEventListener("change", () => {
      teacherFieldset.hidden = roleSelect.value !== "teacher";
    });
    teacherFieldset.hidden = roleSelect.value !== "teacher";
  }

  loginForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    loginFeedback.textContent = "";

    const formData = new FormData(loginForm);
    const payload = {
      email: formData.get("email"),
      password: formData.get("password"),
    };

    try {
      setLoading(loginForm, true);
      const { user } = await apiRequest("/auth/login", {
        method: "POST",
        body: payload,
      });
      persistUser(user);
      loginFeedback.textContent = "Signed in successfully. Redirecting...";
      loginFeedback.style.color = "#16a34a";
      redirectAfterDelay();
    } catch (error) {
      loginFeedback.textContent = error.message || "Login failed.";
      loginFeedback.style.color = "#dc2626";
    } finally {
      setLoading(loginForm, false);
    }
  });

  signupForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    signupFeedback.textContent = "";

    const formData = new FormData(signupForm);
    const payload = Object.fromEntries(formData.entries());

    if (payload.role !== "teacher") {
      delete payload.subjects;
      delete payload.hourlyRate;
      delete payload.qualification;
    }

    try {
      setLoading(signupForm, true);
      const { user } = await apiRequest("/auth/signup", {
        method: "POST",
        body: payload,
      });
      persistUser(user);
      signupFeedback.textContent =
        "Account created! You're signed in. Redirecting...";
      signupFeedback.style.color = "#16a34a";
      redirectAfterDelay();
    } catch (error) {
      signupFeedback.textContent = error.message || "Unable to create account.";
      signupFeedback.style.color = "#dc2626";
    } finally {
      setLoading(signupForm, false);
    }
  });

  function setLoading(form, isLoading) {
    const button = form.querySelector("button[type='submit']");
    if (button) {
      if (!button.dataset.label) {
        button.dataset.label = button.textContent;
      }
      button.disabled = isLoading;
      button.textContent = isLoading
        ? "Please wait..."
        : button.dataset.label;
    }
  }

  function persistUser(user) {
    try {
      localStorage.setItem("aem_current_user", JSON.stringify(user));
    } catch (error) {
      console.warn("Unable to persist user session", error);
    }
  }

  function redirectAfterDelay() {
    setTimeout(() => {
      window.location.href = "listings.html";
    }, 1200);
  }
});

