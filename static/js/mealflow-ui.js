/* MealFlow UI Interactions - Subtle Ripple & Staggered Row Entrance */
(function () {
    function attachRipple(el) {
        if (el.dataset.mfRippleBound) return;
        el.dataset.mfRippleBound = "1";
        el.classList.add("mf-ripple-host");

        el.addEventListener("pointerdown", function (e) {
            const rect = el.getBoundingClientRect();
            const size = Math.max(rect.width, rect.height);
            const ripple = document.createElement("span");
            ripple.className = "mf-ripple";
            ripple.style.width = ripple.style.height = size + "px";
            ripple.style.left = (e.clientX - rect.left - size / 2) + "px";
            ripple.style.top = (e.clientY - rect.top - size / 2) + "px";
            el.appendChild(ripple);
            ripple.addEventListener("animationend", () => ripple.remove());
        });
    }

    function bindInteractiveElements() {
        document.querySelectorAll(
            ".nav-sidebar .nav-link, .filter-pill, .filter-btn, .btn-mealflow, .logout-btn, .nav-tabs .nav-link"
        ).forEach(attachRipple);
    }

    // Smooth exit transition when clicking sidebar category links
    document.addEventListener("click", function (e) {
        const link = e.target.closest(".nav-sidebar .nav-link");
        if (!link) return;
        const href = link.getAttribute("href");
        if (!href || href === "#" || href.startsWith("javascript:") || e.ctrlKey || e.metaKey) return;

        // Highlight clicked item immediately before page navigation
        document.querySelectorAll(".nav-sidebar .nav-link").forEach(n => n.classList.remove("active"));
        link.classList.add("active");

        const wrapper = document.querySelector(".content-wrapper");
        if (wrapper) {
            e.preventDefault();
            wrapper.style.transition = "opacity 0.16s ease, transform 0.16s ease";
            wrapper.style.opacity = "0.35";
            wrapper.style.transform = "translateY(4px)";
            setTimeout(() => { window.location.href = href; }, 130);
        }
    });

    // Stagger table rows lightly when tables populate via fetch()
    const observer = new MutationObserver(function (mutations) {
        mutations.forEach(m => {
            if (m.target && m.target.tagName === "TBODY") {
                const rows = m.target.querySelectorAll("tr");
                rows.forEach((tr, idx) => {
                    if (idx < 15) {
                        tr.style.opacity = "0";
                        tr.style.transform = "translateY(4px)";
                        requestAnimationFrame(() => {
                            tr.style.transition = `opacity 0.22s ease ${idx * 22}ms, transform 0.22s ease ${idx * 22}ms`;
                            tr.style.opacity = "1";
                            tr.style.transform = "translateY(0)";
                        });
                    }
                });
            }
        });
        bindInteractiveElements();
    });

    document.addEventListener("DOMContentLoaded", function () {
        bindInteractiveElements();
        observer.observe(document.body, { childList: true, subtree: true });
    });
})();


(function () {
    const STORAGE_KEY = "mealflow_dark_mode";

    function applyDarkMode(enabled) {
        const btn = document.getElementById("mf-dark-toggle");
        if (btn) {
            btn.style.opacity = "0.4";
        }
        setTimeout(() => {
            document.body.classList.toggle("mf-dark", enabled);
            if (btn) {
                btn.innerHTML = enabled
                    ? '<i class="fas fa-sun"></i><span>Light Mode</span>'
                    : '<i class="fas fa-moon"></i><span>Dark Mode</span>';
                btn.style.opacity = "1";
            }
        }, 90);
    }

    document.addEventListener("DOMContentLoaded", function () {
        const saved = localStorage.getItem(STORAGE_KEY) === "true";
        document.body.classList.toggle("mf-dark", saved);

        if (!document.getElementById("mf-dark-toggle")) {
            const btn = document.createElement("button");
            btn.type = "button";
            btn.id = "mf-dark-toggle";
            btn.className = "mf-dark-toggle";
            btn.setAttribute("aria-label", "Toggle dark mode");
            btn.innerHTML = saved
                ? '<i class="fas fa-sun"></i><span>Light Mode</span>'
                : '<i class="fas fa-moon"></i><span>Dark Mode</span>';
            btn.addEventListener("click", function () {
                const next = !document.body.classList.contains("mf-dark");
                localStorage.setItem(STORAGE_KEY, String(next));
                applyDarkMode(next);
            });
            document.body.appendChild(btn);
        }
    });
})();
