/* Basic helper to auto-hide flash messages after 5 seconds */
document.addEventListener("DOMContentLoaded", () => {
  const alerts = document.querySelectorAll(".alert");
  setTimeout(() => {
    alerts.forEach((alert) => (alert.style.display = "none"));
  }, 5000);
});
