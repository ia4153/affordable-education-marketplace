document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("scholarship-form");
  const results = document.getElementById("scholarship-results");
  const emptyState = document.getElementById("scholarship-empty");

  if (!form || !results || !emptyState) return;

  form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const params = Object.fromEntries(new FormData(form).entries());
    try {
      toggleLoading(true);
      const query = buildQueryString(params);
      const { scholarships } = await apiRequest(
        `/api/scholarships${query}`
      );
      renderScholarships(scholarships);
    } catch (error) {
      results.innerHTML = `<p class="empty-state">${escapeHtml(
        error.message || "Unable to load scholarships"
      )}</p>`;
      emptyState.hidden = true;
    } finally {
      toggleLoading(false);
    }
  });

  function renderScholarships(items) {
    results.innerHTML = "";
    if (!items.length) {
      emptyState.hidden = false;
      return;
    }

    emptyState.hidden = true;
    items.forEach((item) => {
      const card = document.createElement("article");
      card.className = "scholarship-card";
      card.innerHTML = `
        <h3>${escapeHtml(item.name)}</h3>
        <p>${escapeHtml(item.description || "")}</p>
        <p><strong>Amount:</strong> ${
          item.amount ? formatCurrency(item.amount) : "Varies"
        }</p>
        <p><strong>Eligibility:</strong> ${
          item.eligibility
            ? `${escapeHtml(item.eligibility.level || "Any level")} · ${escapeHtml(
                item.eligibility.subject || "Any subject"
              )}`
            : "Open"
        }</p>
        <a class="btn secondary" href="${escapeHtml(
          item.applicationUrl
        )}" target="_blank" rel="noopener">Apply</a>
      `;
      results.appendChild(card);
    });
  }

  function toggleLoading(isLoading) {
    const button = form.querySelector("button[type='submit']");
    if (button) {
      if (!button.dataset.label) {
        button.dataset.label = button.textContent;
      }
      button.disabled = isLoading;
      button.textContent = isLoading ? "Finding..." : button.dataset.label;
    }
  }

  function escapeHtml(value) {
    const span = document.createElement("span");
    span.textContent = value ?? "";
    return span.innerHTML;
  }
});

