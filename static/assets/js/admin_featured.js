document.addEventListener('DOMContentLoaded', function() {
    const isFeaturedCheckbox = document.querySelector('#id_is_featured');
    const featuredSummaryRow = document.querySelector('.field-featured_summary');

    if (!isFeaturedCheckbox || !featuredSummaryRow) return;

    function toggleSummary() {
        if (isFeaturedCheckbox.checked) {
            featuredSummaryRow.style.display = 'flex';
        } else {
            featuredSummaryRow.style.display = 'none';
        }
    }

    // Initial state
    toggleSummary();

    // Change event
    isFeaturedCheckbox.addEventListener('change', toggleSummary);
});
