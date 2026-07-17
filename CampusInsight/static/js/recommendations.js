// ==========================================================
// Campus Insight - Recommendations Page
// Handles: risk-level filter buttons, search, and pagination
// over the student recommendation cards.
// ==========================================================

document.addEventListener("DOMContentLoaded", function () {
    const list = document.getElementById("recommendationList");
    if (!list) return; // only run on the Recommendations page

    const allItems = Array.from(list.querySelectorAll(".rec-item"));
    const searchInput = document.getElementById("recSearch");
    const filterButtons = document.querySelectorAll("#riskFilterGroup button");
    const paginationInfo = document.getElementById("recPaginationInfo");
    const paginationControls = document.getElementById("recPaginationControls");
    const noResults = document.getElementById("recNoResults");

    const ITEMS_PER_PAGE = 12;
    let currentFilter = "all";
    let currentPage = 1;

    function getFilteredItems() {
        const query = searchInput.value.trim().toLowerCase();

        return allItems.filter(item => {
            const matchesRisk = currentFilter === "all" || item.dataset.risk === currentFilter;
            const matchesSearch = query === "" || item.textContent.toLowerCase().includes(query);
            return matchesRisk && matchesSearch;
        });
    }

    function renderPage() {
        // Hide every item first.
        allItems.forEach(item => item.classList.add("d-none"));

        const filtered = getFilteredItems();
        const totalItems = filtered.length;
        const totalPages = Math.max(1, Math.ceil(totalItems / ITEMS_PER_PAGE));
        currentPage = Math.min(currentPage, totalPages);

        const start = (currentPage - 1) * ITEMS_PER_PAGE;
        const end = Math.min(start + ITEMS_PER_PAGE, totalItems);

        filtered.slice(start, end).forEach(item => item.classList.remove("d-none"));

        noResults.classList.toggle("d-none", totalItems !== 0);
        paginationInfo.textContent = totalItems === 0
            ? "No matching students found"
            : `Showing ${start + 1}-${end} of ${totalItems}`;

        renderPaginationControls(totalPages);
    }

    function renderPaginationControls(totalPages) {
        paginationControls.innerHTML = "";

        function addPageItem(label, page, disabled, active) {
            const li = document.createElement("li");
            li.className = "page-item" + (disabled ? " disabled" : "") + (active ? " active" : "");
            const a = document.createElement("a");
            a.className = "page-link";
            a.href = "#";
            a.textContent = label;
            a.addEventListener("click", function (e) {
                e.preventDefault();
                if (!disabled) {
                    currentPage = page;
                    renderPage();
                }
            });
            li.appendChild(a);
            paginationControls.appendChild(li);
        }

        addPageItem("Previous", currentPage - 1, currentPage === 1, false);
        for (let p = 1; p <= totalPages; p++) {
            addPageItem(p, p, false, p === currentPage);
        }
        addPageItem("Next", currentPage + 1, currentPage === totalPages, false);
    }

    // Search box
    searchInput.addEventListener("input", function () {
        currentPage = 1;
        renderPage();
    });

    // Risk filter buttons
    filterButtons.forEach(btn => {
        btn.addEventListener("click", function () {
            filterButtons.forEach(b => b.classList.remove("active"));
            btn.classList.add("active");
            currentFilter = btn.dataset.filter;
            currentPage = 1;
            renderPage();
        });
    });

    renderPage();
});
