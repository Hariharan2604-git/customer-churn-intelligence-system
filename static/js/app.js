"use strict";
document.addEventListener("DOMContentLoaded", () => {
  const form = document.querySelector("[data-assessment-form]");
  if (!form) return;
  form.addEventListener("submit", () => {
    const button = form.querySelector('button[type="submit"]');
    if (button && !button.disabled) {
      button.disabled = true;
      button.textContent = "Processing assessment…";
    }
  });
});
