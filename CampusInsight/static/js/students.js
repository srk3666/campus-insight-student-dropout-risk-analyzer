// ==========================================================
// Campus Insight - Student Table
// Handles: search / filter, column sorting, and pagination.
// Pure vanilla JavaScript (no extra libraries), as required
// by the project's technology constraints.
// ==========================================================

document.addEventListener("DOMContentLoaded", function () {
    const table = document.getElementById("studentTable");
    if (!table) return; // only run this script on the Students page

    const tbody = table.querySelector("tbody");
    const searchInput = document.getElementById("studentSearch");
    const paginationInfo = document.getElementById("paginationInfo");
    const paginationControls = document.getElementById("paginationControls");
    const headers = table.querySelectorAll("th.sortable");

    const ROWS_PER_PAGE = 10;

    // Keep the master list of all <tr> rows (unfiltered).
    let allRows = Array.from(tbody.querySelectorAll("tr"));
    let filteredRows = allRows.slice();
    let currentPage = 1;
    let sortState = { columnIndex: null, ascending: true };

    // ---------------------------------------------------
    // Render the current page of rows into the table body
    // ---------------------------------------------------
    function renderPage() {
        tbody.innerHTML = "";

        const totalRows = filteredRows.length;
        const totalPages = Math.max(1, Math.ceil(totalRows / ROWS_PER_PAGE));
        currentPage = Math.min(currentPage, totalPages);

        const start = (currentPage - 1) * ROWS_PER_PAGE;
        const end = Math.min(start + ROWS_PER_PAGE, totalRows);

        filteredRows.slice(start, end).forEach(row => tbody.appendChild(row));

        paginationInfo.textContent = totalRows === 0
            ? "No matching students found"
            : `Showing ${start + 1}-${end} of ${totalRows}`;

        renderPaginationControls(totalPages);
    }

    // ---------------------------------------------------
    // Build the Bootstrap pagination buttons
    // ---------------------------------------------------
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

    // ---------------------------------------------------
    // Search / filter across all visible text columns
    // ---------------------------------------------------
    searchInput.addEventListener("input", function () {
        const query = searchInput.value.trim().toLowerCase();

        filteredRows = allRows.filter(row =>
            row.textContent.toLowerCase().includes(query)
        );

        currentPage = 1;
        renderPage();
    });

    // ---------------------------------------------------
    // Column sorting (click a header to sort asc/desc)
    // ---------------------------------------------------
    headers.forEach((header, columnIndex) => {
        header.style.cursor = "pointer";
        header.addEventListener("click", function () {
            const isSameColumn = sortState.columnIndex === columnIndex;
            sortState.ascending = isSameColumn ? !sortState.ascending : true;
            sortState.columnIndex = columnIndex;

            const dataType = header.getAttribute("data-type");

            filteredRows.sort((rowA, rowB) => {
                let valA = rowA.children[columnIndex].textContent.trim();
                let valB = rowB.children[columnIndex].textContent.trim();

                if (dataType === "num") {
                    valA = parseFloat(valA) || 0;
                    valB = parseFloat(valB) || 0;
                } else {
                    valA = valA.toLowerCase();
                    valB = valB.toLowerCase();
                }

                if (valA < valB) return sortState.ascending ? -1 : 1;
                if (valA > valB) return sortState.ascending ? 1 : -1;
                return 0;
            });

            currentPage = 1;
            renderPage();
        });
    });

    // Initial render
    renderPage();
});
