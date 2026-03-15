document.addEventListener("DOMContentLoaded", function () {
    // Live search with debounce
    const searchInput = document.getElementById("search-input");
    if (searchInput) {
        let debounceTimer;
        searchInput.addEventListener("input", function () {
            clearTimeout(debounceTimer);
            debounceTimer = setTimeout(() => {
                searchInput.closest("form").submit();
            }, 500);
        });
    }

    // Inline status update via fetch
    const statusSelect = document.getElementById("status-select");
    if (statusSelect) {
        statusSelect.addEventListener("change", function () {
            const leadId = this.dataset.leadId;
            const newStatus = this.value;
            fetch(`/api/leads/${leadId}/status`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ status: newStatus }),
            })
                .then((r) => r.json())
                .then((data) => {
                    if (data.ok) {
                        const badge = document.querySelector(".lead-header .badge-new, .lead-header .badge-contacted, .lead-header .badge-interested, .lead-header .badge-converted, .lead-header .badge-not_interested");
                        if (badge) {
                            badge.className = `badge badge-${newStatus}`;
                            badge.textContent = newStatus;
                        }
                    }
                });
        });
    }

    // Priority toggle buttons
    const priorityToggle = document.querySelector(".priority-toggle");
    if (priorityToggle) {
        const leadId = priorityToggle.dataset.leadId;
        priorityToggle.querySelectorAll(".priority-btn").forEach((btn) => {
            btn.addEventListener("click", function () {
                const priority = this.dataset.priority;
                fetch(`/api/leads/${leadId}/priority`, {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ priority }),
                })
                    .then((r) => r.json())
                    .then((data) => {
                        if (data.ok) {
                            priorityToggle.querySelectorAll(".priority-btn").forEach((b) => b.classList.remove("active"));
                            btn.classList.add("active");
                            // Update header badge
                            const headerBadges = document.querySelectorAll(".lead-header-badges .badge");
                            headerBadges.forEach((b) => {
                                if (b.classList.contains("badge-hot") || b.classList.contains("badge-warm") || b.classList.contains("badge-cold")) {
                                    b.className = `badge badge-${priority}`;
                                    b.textContent = priority;
                                }
                            });
                        }
                    });
            });
        });
    }

    // View toggle (table/card)
    const viewToggle = document.getElementById("view-toggle");
    const tableView = document.getElementById("table-view");
    const cardView = document.getElementById("card-view");
    if (viewToggle && tableView && cardView) {
        const saved = localStorage.getItem("leadView") || "table";
        if (saved === "card") {
            tableView.style.display = "none";
            cardView.style.display = "grid";
            viewToggle.innerHTML = '<i class="fas fa-list"></i>';
        }

        viewToggle.addEventListener("click", function () {
            if (tableView.style.display === "none") {
                tableView.style.display = "";
                cardView.style.display = "none";
                viewToggle.innerHTML = '<i class="fas fa-th-large"></i>';
                localStorage.setItem("leadView", "table");
            } else {
                tableView.style.display = "none";
                cardView.style.display = "grid";
                viewToggle.innerHTML = '<i class="fas fa-list"></i>';
                localStorage.setItem("leadView", "card");
            }
        });
    }

    // Lightbox
    const lightbox = document.getElementById("lightbox");
    const lightboxImg = document.getElementById("lightbox-img");
    if (lightbox) {
        document.querySelectorAll(".lightbox-trigger").forEach((img) => {
            img.addEventListener("click", function () {
                lightboxImg.src = this.src;
                lightbox.style.display = "flex";
            });
        });
        lightbox.querySelector(".lightbox-overlay").addEventListener("click", () => {
            lightbox.style.display = "none";
        });
        lightbox.querySelector(".lightbox-close").addEventListener("click", () => {
            lightbox.style.display = "none";
        });
    }

    // File input label update
    document.querySelectorAll(".file-input").forEach((input) => {
        input.addEventListener("change", function () {
            const label = this.closest(".file-label");
            if (this.files.length > 0) {
                label.style.borderColor = "var(--green-700)";
                label.style.color = "var(--green-700)";
            }
        });
    });
});
