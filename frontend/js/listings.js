document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("filter-form");
  const grid = document.getElementById("teacher-grid");
  const count = document.getElementById("results-count");
  const emptyState = document.getElementById("teacher-empty-state");

  if (!form || !grid || !count || !emptyState) return;

  async function loadTeachers() {
    setLoading(true);

    const params = Object.fromEntries(new FormData(form).entries());
    try {
      const query = buildQueryString(params);
      const { teachers } = await apiRequest(`/api/teachers${query}`);
      renderTeachers(teachers);
    } catch (error) {
      renderTeachers([]);
      emptyState.hidden = false;
      emptyState.textContent =
        error.message || "Unable to load teachers right now.";
    } finally {
      setLoading(false);
    }
  }

  function renderTeachers(teachers) {
    grid.innerHTML = "";
    if (!teachers.length) {
      count.textContent = "Showing 0 results";
      emptyState.hidden = false;
      return;
    }

    emptyState.hidden = true;
    count.textContent = `Showing ${teachers.length} result${
      teachers.length === 1 ? "" : "s"
    }`;

    teachers.forEach((teacher) => {
      const card = document.createElement("article");
      card.className = "teacher-card";

      const subjects = teacher.subjects
        ? teacher.subjects.split(",").map((s) => s.trim())
        : [];

      card.innerHTML = `
        <header>
          <h3>${escapeHtml(teacher.teacherName)}</h3>
          <p class="chip">${formatRating(
            typeof teacher.averageRating === "number"
              ? Number(teacher.averageRating)
              : teacher.averageRating
          )}</p>
        </header>
        <p><strong>Hourly Rate:</strong> ${formatCurrency(
          teacher.hourlyRate
        )}</p>
        <p><strong>Experience:</strong> ${
          teacher.experienceYears ? `${teacher.experienceYears} yrs` : "—"
        }</p>
        <p><strong>Mode:</strong> ${teacher.availableOnline ? "Online" : "In-person"}</p>
        ${
          teacher.distanceKm
            ? `<p><strong>Distance:</strong> ${teacher.distanceKm} km</p>`
            : ""
        }
        <p><strong>Location:</strong> ${
          teacher.location?.city ? escapeHtml(teacher.location.city) : "—"
        }</p>
        ${
          subjects.length
            ? `<div>${subjects
                .map(
                  (subject) =>
                    `<span class="chip">${escapeHtml(subject)}</span>`
                )
                .join(" ")}</div>`
            : ""
        }
        <button class="btn secondary view-profile">View Profile</button>
      `;

      card
        .querySelector(".view-profile")
        .addEventListener(
          "click",
          () => (window.location.href = `profile.html?id=${teacher.id}`)
        );

      grid.appendChild(card);
    });
  }

  function setLoading(isLoading) {
    if (isLoading) {
      grid.classList.add("loading");
      count.textContent = "Loading results...";
    } else {
      grid.classList.remove("loading");
    }
  }

  function escapeHtml(value) {
    const span = document.createElement("span");
    span.textContent = value ?? "";
    return span.innerHTML;
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    loadTeachers();
  });

  loadTeachers();
});

