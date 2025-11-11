document.addEventListener("DOMContentLoaded", () => {
  const params = new URLSearchParams(window.location.search);
  const teacherId = params.get("id");

  const nameEl = document.getElementById("teacher-name");
  const subjectsEl = document.getElementById("teacher-subjects");
  const rateEl = document.getElementById("teacher-rate");
  const ratingEl = document.getElementById("teacher-rating");
  const locationEl = document.getElementById("teacher-location");
  const bioEl = document.getElementById("teacher-bio");
  const courseList = document.getElementById("course-list");
  const reviewList = document.getElementById("review-list");
  const reviewEmptyState = document.getElementById("review-empty-state");
  const reviewForm = document.getElementById("review-form");
  const reviewFeedback = document.getElementById("review-feedback");
  const inquiryButton = document.getElementById("inquiry-button");
  const inquiryDialog = document.getElementById("inquiry-dialog");
  const inquiryForm = document.getElementById("inquiry-form");
  const closeInquiryBtn = document.getElementById("close-inquiry");

  const currentUser = getStoredUser();

  if (!teacherId) {
    displayError("No teacher selected.");
    return;
  }

  if (!currentUser || currentUser.role !== "student") {
    reviewForm.hidden = true;
    reviewEmptyState.insertAdjacentHTML(
      "beforebegin",
      `<p class="hint">Sign in as a student to share a review.</p>`
    );
  }

  loadTeacher(teacherId);

  inquiryButton.addEventListener("click", () => {
    if (!currentUser) {
      redirectToAuth();
      return;
    }
    inquiryDialog.showModal();
  });

  closeInquiryBtn.addEventListener("click", () => {
    inquiryDialog.close();
  });

  inquiryForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (!currentUser) {
      redirectToAuth();
      return;
    }

    const message = inquiryForm.message.value.trim();
    if (!message) {
      return;
    }

    try {
      await apiRequest(`/api/teachers/${teacherId}/inquiries`, {
        method: "POST",
        body: { message },
      });
      inquiryForm.reset();
      inquiryDialog.close();
      alert("Inquiry sent! The teacher will get in touch soon.");
    } catch (error) {
      alert(error.message || "Unable to send inquiry at this time.");
    }
  });

  reviewForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    reviewFeedback.textContent = "";

    if (!currentUser) {
      redirectToAuth();
      return;
    }

    const formData = new FormData(reviewForm);
    const rating = formData.get("rating");
    const comment = formData.get("comment");

    if (!rating) {
      reviewFeedback.textContent = "Please select a rating.";
      reviewFeedback.style.color = "#dc2626";
      return;
    }

    try {
      setReviewLoading(true);
      const { review } = await apiRequest(
        `/api/teachers/${teacherId}/reviews`,
        {
          method: "POST",
          body: { rating, comment },
        }
      );
      reviewFeedback.textContent = "Thank you for your review!";
      reviewFeedback.style.color = "#16a34a";
      reviewForm.reset();
      prependReview(review);
      reviewEmptyState.hidden = true;
    } catch (error) {
      reviewFeedback.textContent =
        error.message || "Unable to submit review right now.";
      reviewFeedback.style.color = "#dc2626";
    } finally {
      setReviewLoading(false);
    }
  });

  async function loadTeacher(id) {
    try {
      const { teacher } = await apiRequest(`/api/teachers/${id}`);
      renderTeacher(teacher);
      renderCourses(teacher.courses || []);
      renderReviews(teacher.reviews || []);
    } catch (error) {
      displayError(error.message || "Unable to load teacher profile.");
    }
  }

  function renderTeacher(teacher) {
    nameEl.textContent = teacher.teacherName;
    subjectsEl.textContent = teacher.subjects || "Subjects unavailable";
    rateEl.textContent = `Hourly Rate: ${formatCurrency(teacher.hourlyRate)}`;
    ratingEl.textContent = `Rating: ${formatRating(teacher.averageRating)}`;
    locationEl.textContent = `Location: ${
      teacher.location?.city
        ? `${teacher.location.city}, ${teacher.location.state ?? ""}`.trim()
        : "—"
    }`;
    bioEl.textContent =
      teacher.biography ||
      "This teacher has not added a biography yet. Check back soon!";
  }

  function renderCourses(courses) {
    courseList.innerHTML = "";
    if (!courses.length) {
      courseList.innerHTML = `<p class="empty-state">No courses listed yet.</p>`;
      return;
    }

    courses.forEach((course) => {
      const card = document.createElement("article");
      card.className = "course-card";
      card.innerHTML = `
        <h4>${escapeHtml(course.title)}</h4>
        <p>${escapeHtml(course.description || "No description provided.")}</p>
        <p><strong>Mode:</strong> ${course.mode || "—"}</p>
        <p><strong>Fee:</strong> ${formatCurrency(course.fee)}</p>
        <p><strong>Duration:</strong> ${
          course.durationWeeks ? `${course.durationWeeks} weeks` : "—"
        }</p>
      `;
      courseList.appendChild(card);
    });
  }

  function renderReviews(reviews) {
    reviewList.innerHTML = "";
    if (!reviews.length) {
      reviewEmptyState.hidden = false;
      return;
    }

    reviewEmptyState.hidden = true;
    reviews.forEach((review) => prependReview(review, false));
  }

  function prependReview(review, animate = true) {
    const item = document.createElement("article");
    item.className = "card";
    item.innerHTML = `
      <h4>${escapeHtml(review.studentName || "Student")}</h4>
      <p><strong>Rating:</strong> ${review.rating} ★</p>
      <p>${escapeHtml(review.comment || "No comment provided.")}</p>
      <p class="hint">${formatDate(review.createdAt)}</p>
    `;
    if (animate) {
      item.style.animation = "fade-in 0.4s ease";
    }
    reviewList.prepend(item);
  }

  function setReviewLoading(isLoading) {
    const submitButton = reviewForm.querySelector("button[type='submit']");
    if (submitButton) {
      if (!submitButton.dataset.label) {
        submitButton.dataset.label = submitButton.textContent;
      }
      submitButton.disabled = isLoading;
      submitButton.textContent = isLoading
        ? "Submitting..."
        : submitButton.dataset.label;
    }
  }

  function getStoredUser() {
    try {
      const raw = localStorage.getItem("aem_current_user");
      return raw ? JSON.parse(raw) : null;
    } catch (error) {
      console.warn("Unable to read stored user", error);
      return null;
    }
  }

  function redirectToAuth() {
    window.location.href = "auth.html";
  }

  function displayError(message) {
    const container = document.querySelector(".profile-layout");
    container.innerHTML = `<p class="empty-state">${escapeHtml(
      message
    )}</p>`;
  }

  function escapeHtml(value) {
    const span = document.createElement("span");
    span.textContent = value ?? "";
    return span.innerHTML;
  }

  function formatDate(value) {
    if (!value) return "";
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return "";
    return date.toLocaleDateString(undefined, {
      year: "numeric",
      month: "short",
      day: "numeric",
    });
  }
});

