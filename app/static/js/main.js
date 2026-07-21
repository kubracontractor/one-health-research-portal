// main.js
// javascript for ULan One Health
// copy DOI to clipboard
function copyDOI(doi) {
    navigator.clipboard.writeText(doi).then(function() {
        const btns = document.querySelectorAll('[id^="copy-doi-btn"]');
        btns.forEach(function(btn) {
            btn.innerHTML = '<i class="ti ti-check"></i> Copied!';
        });
        setTimeout(function() {
            btns.forEach(function(btn) {
                btn.innerHTML = '<i class="ti ti-copy"></i> Copy DOI';
            });
        }, 2000);
    });
}

function toggleSummary() {

    const content = document.getElementById("summary-content");
    const icon = document.getElementById("summary-icon");

    if (content.style.display === "none") {
        content.style.display = "block";
        icon.innerHTML = "▸";
    } else {
        content.style.display = "none";
        icon.innerHTML = "▾";
    }
}