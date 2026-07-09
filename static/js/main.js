document.addEventListener("DOMContentLoaded", () => {
    const searchInput = document.getElementById("search-input");
    const facultyPills = document.querySelectorAll("#faculty-filters .pill");
    const typePills = document.querySelectorAll("#type-filters .pill");
    const cards = document.querySelectorAll(".result-card");

    // ==========================================
    // 1. ANALYTICS CALCULATION ENGINE
    // ==========================================
    
    function calculateAnalytics() {
        let counts = {
            Technology: 0,
            Science: 0,
            Commerce: 0,
            Arts: 0
        };

        // Tally up the data attributes from the rendered cards
        cards.forEach(card => {
            const faculty = card.getAttribute("data-faculty");
            if (counts[faculty] !== undefined) {
                counts[faculty]++;
            }
        });

        // Animate the numbers counting up for a premium feel
        animateValue("count-tech", 0, counts.Technology, 1000);
        animateValue("count-sci", 0, counts.Science, 1000);
        animateValue("count-comm", 0, counts.Commerce, 1000);
        animateValue("count-arts", 0, counts.Arts, 1000);
    }

    // Number Counter Animation Helper
    function animateValue(id, start, end, duration) {
        if (start === end) {
            document.getElementById(id).innerHTML = end;
            return;
        }
        let range = end - start;
        let current = start;
        let increment = end > start ? 1 : -1;
        let stepTime = Math.abs(Math.floor(duration / range));
        let obj = document.getElementById(id);
        
        if (!obj) return; // Failsafe if element isn't found

        let timer = setInterval(function() {
            current += increment;
            obj.innerHTML = current;
            if (current == end) {
                clearInterval(timer);
            }
        }, stepTime);
    }

    // Initialize the numbers on page load
    calculateAnalytics();


    // ==========================================
    // 2. FILTERING & SEARCH ENGINE
    // ==========================================

    // Filtering State Variables
    let currentFilters = {
        search: "",
        faculty: "all",
        type: "all"
    };

    function filterMatrix() {
        cards.forEach(card => {
            const cardTitle = card.getAttribute("data-title");
            const cardFaculty = card.getAttribute("data-faculty");
            const cardType = card.getAttribute("data-type");

            // Evaluate conditional intersection parameters
            const matchesSearch = cardTitle.includes(currentFilters.search.toLowerCase());
            const matchesFaculty = currentFilters.faculty === "all" || cardFaculty === currentFilters.faculty;
            const matchesType = currentFilters.type === "all" || cardType === currentFilters.type;

            if (matchesSearch && matchesFaculty && matchesType) {
                card.style.display = "flex";
                // Simple CSS entry animation restart trigger
                card.style.animation = "none";
                setTimeout(() => card.style.animation = "", 10);
            } else {
                card.style.display = "none";
            }
        });
    }

    // Input Handling Engine
    if (searchInput) {
        searchInput.addEventListener("input", (e) => {
            currentFilters.search = e.target.value.trim();
            filterMatrix();
        });
    }

    // Faculty Node Selection
    facultyPills.forEach(pill => {
        pill.addEventListener("click", () => {
            document.querySelector("#faculty-filters .pill.active").classList.remove("active");
            pill.classList.add("active");
            currentFilters.faculty = pill.getAttribute("data-filter");
            filterMatrix();
        });
    });

    // Exam Type Selection
    typePills.forEach(pill => {
        pill.addEventListener("click", () => {
            document.querySelector("#type-filters .pill.active").classList.remove("active");
            pill.classList.add("active");
            currentFilters.type = pill.getAttribute("data-filter");
            filterMatrix();
        });
    });
});