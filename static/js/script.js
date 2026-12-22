const form = document.querySelector('form[action="/compare"]');

if (form) {
    form.addEventListener("submit", function () {
        const button = form.querySelector("button");

        button.textContent = "Analyzing source code...";
        button.disabled = true;
        button.style.opacity = "0.7";
    });
}
document.querySelectorAll(".progress-fill").forEach(bar => {
    bar.style.width = bar.dataset.score + "%";
});
document.querySelectorAll(".score-circle").forEach(circle => {

    const score = Number(circle.dataset.score);

    const color = score >= 80 ? "#f87171" :
                  score >= 50 ? "#fbbf24" :
                  "#34d399";

    circle.style.background =
        `conic-gradient(${color} ${score}%,
        #243044 ${score}%)`;

});
// Drag and Drop Upload

document.querySelectorAll(".drop-zone").forEach(zone => {

    const input = zone.querySelector("input");
    const fileName = zone.querySelector(".file-name");

    function updateFile() {
        if (input.files.length > 0) {
            fileName.textContent = input.files[0].name;
            zone.classList.add("file-selected");
        }
    }

    input.addEventListener("change", updateFile);

    zone.addEventListener("dragover", event => {
        event.preventDefault();
        zone.classList.add("drag-over");
    });

    zone.addEventListener("dragleave", () => {
        zone.classList.remove("drag-over");
    });

    zone.addEventListener("drop", event => {
        event.preventDefault();
        zone.classList.remove("drag-over");

        if (event.dataTransfer.files.length > 0) {
            const transfer = new DataTransfer();
            transfer.items.add(event.dataTransfer.files[0]);
            input.files = transfer.files;
            updateFile();
        }
    });

});
document.querySelectorAll(".drop-zone").forEach(zone => {
    const input = zone.querySelector('input[type="file"]');
    const fileName = zone.querySelector(".file-name");

    if (!input || !fileName) return;

    input.addEventListener("change", function () {
        if (input.files.length > 0) {
            fileName.textContent = input.files[0].name;
            zone.classList.add("file-selected");
        } else {
            fileName.textContent = "No file selected";
            zone.classList.remove("file-selected");
        }
    });
});