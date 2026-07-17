// ==========================================================
// Campus Insight - Custom JavaScript
// ==========================================================

console.log("Campus Insight app loaded.");

// Toggle the sidebar open/closed on small screens (mobile).
document.addEventListener("DOMContentLoaded", function () {
    const toggleBtn = document.getElementById("sidebarToggle");
    const sidebar = document.getElementById("sidebar");

    if (toggleBtn && sidebar) {
        toggleBtn.addEventListener("click", function () {
            sidebar.classList.toggle("show");
        });
    }
});
