console.log("Bristol Dashboard initialized");

function initCharts() {
    const chartColors = {
        primary: "#0d6efd",
        success: "#198754",
        info: "#0dcaf0",
        warning: "#ffc107",
        danger: "#dc3545"
    };
    window.chartColors = chartColors;
}

document.addEventListener("DOMContentLoaded", initCharts);