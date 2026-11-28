document.addEventListener("DOMContentLoaded", () => {
  // Auto-dismiss flash alerts after 4.5 seconds
  const alerts = document.querySelectorAll(".flash-banner");
  alerts.forEach(alert => {
    setTimeout(() => {
      alert.style.transition = "opacity 0.5s ease";
      alert.style.opacity = "0";
      setTimeout(() => alert.remove(), 500);
    }, 4500);
  });
});

function confirmAction(message) {
  return window.confirm(message || "Are you sure you want to proceed?");
}
