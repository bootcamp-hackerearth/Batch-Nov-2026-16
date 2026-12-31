
// ========================================
// BOOTSTRAP TOOLTIP INITIALIZATION
// ========================================

// Select all elements having data-bs-toggle="tooltip"
const tooltipElements = document.querySelectorAll(
    '[data-bs-toggle="tooltip"]'
);

// Initialize tooltip on each selected element
tooltipElements.forEach(function (element) {
    new bootstrap.Tooltip(element);
});

// ========================================
// ASSIGNMENT 2 VERIFICATION
// ========================================

// Test performed:
// 1. Removed the app.js script from HTML and reloaded the page.
// 2. Hovered over the tooltip elements.
// 3. Confirmed that no tooltip appeared.
// 4. Restored the app.js script and reloaded the page.
// 5. Confirmed that the tooltips appeared on hover.
