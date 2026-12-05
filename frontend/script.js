const API_URL = "";

// HTML Elements
const scrapeButton = document.getElementById("scrapeBtn");
const runScraperButton = document.getElementById("runScraperBtn");
const urlInput = document.getElementById("websiteUrl");
const status = document.getElementById("status");
const results = document.getElementById("results");

let barChart = null;
let pieChart = null;


// LOAD DASHBOARD
async function loadDashboard() {
    try {
        const response = await fetch(`${API_URL}/api/sentiment`);

        if (!response.ok) {
            throw new Error("Unable to load sentiment data");
        }

        const data = await response.json();

        document.getElementById("totalCount").textContent =
            data.total_articles ?? 0;

        document.getElementById("positiveCount").textContent =
            data.positive ?? 0;

        document.getElementById("negativeCount").textContent =
            data.negative ?? 0;

        document.getElementById("neutralCount").textContent =
            data.neutral ?? 0;

        updateCharts(data);

    } catch (error) {
        console.error("Dashboard Error:", error);
    }
}


// BAR CHART AND PIE CHART
function updateCharts(data) {

    if (typeof Chart === "undefined") {
        console.error("Chart.js is not loaded. Check index.html.");
        return;
    }

    const positive = Number(data.positive || 0);
    const negative = Number(data.negative || 0);
    const neutral = Number(data.neutral || 0);

    const labels = ["Positive", "Negative", "Neutral"];
    const values = [positive, negative, neutral];

    const barCanvas =
        document.getElementById("sentimentBarChart") ||
        document.getElementById("barChart");

    const pieCanvas =
        document.getElementById("sentimentPieChart") ||
        document.getElementById("pieChart");

    // BAR CHART
    if (barCanvas) {

        if (barChart) {
            barChart.destroy();
        }

        barChart = new Chart(barCanvas, {
            type: "bar",

            data: {
                labels: labels,

                datasets: [{
                    label: "Number of Articles",
                    data: values,
                    backgroundColor: [
                        "#22c55e",
                        "#ef4444",
                        "#3b82f6"
                    ],
                    borderRadius: 8
                }]
            },

            options: {
                responsive: true,
                maintainAspectRatio: false,

                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            precision: 0
                        }
                    }
                },

                plugins: {
                    legend: {
                        display: false
                    },

                    title: {
                        display: true,
                        text: "Sentiment Analysis - Bar Chart"
                    }
                }
            }
        });
    }

    // PIE CHART
    if (pieCanvas) {

        if (pieChart) {
            pieChart.destroy();
        }

        pieChart = new Chart(pieCanvas, {
            type: "pie",

            data: {
                labels: labels,

                datasets: [{
                    data: values,

                    backgroundColor: [
                        "#22c55e",
                        "#ef4444",
                        "#3b82f6"
                    ],

                    borderWidth: 2,
                    borderColor: "#ffffff"
                }]
            },

            options: {
                responsive: true,
                maintainAspectRatio: false,

                plugins: {
                    title: {
                        display: true,
                        text: "Sentiment Distribution - Pie Chart"
                    },

                    legend: {
                        position: "bottom"
                    }
                }
            }
        });
    }
}


// LOAD METRICS
async function loadMetrics() {

    try {

        const response = await fetch(`${API_URL}/api/metrics`);

        if (!response.ok) {
            throw new Error("Unable to load scraper metrics");
        }

        const data = await response.json();

        document.getElementById("lastRun").textContent =
            data.last_run === "Not yet run"
                ? "Not yet run"
                : new Date(data.last_run).toLocaleString();

        document.getElementById("yieldRate").textContent =
            data.yield_rate + "%";

        document.getElementById("errorAlerts").textContent =
            data.error_alerts;

        document.getElementById("activeScrapers").textContent =
            data.active ? "Active" : "Inactive";

    } catch (error) {

        console.error("Metrics Error:", error);

    }
}


// DISPLAY SCRAPING RESULTS
function displayResults(data) {

    if (!results) return;

    results.replaceChildren();

    const heading = document.createElement("h2");
    heading.textContent = "Analysis Results";
    results.appendChild(heading);

    const urlText = document.createElement("p");
    urlText.textContent = "Website URL: " + (data.url || "");
    results.appendChild(urlText);

    const headingTitle = document.createElement("h3");
    headingTitle.textContent = "Website Headings";
    results.appendChild(headingTitle);

    if (data.headings && data.headings.length > 0) {

        data.headings.forEach(item => {

            const p = document.createElement("p");
            p.textContent = item;
            results.appendChild(p);

        });

    } else {

        const p = document.createElement("p");
        p.textContent = "No headings found.";
        results.appendChild(p);

    }

    const paragraphTitle = document.createElement("h3");
    paragraphTitle.textContent = "Website Paragraphs";
    results.appendChild(paragraphTitle);

    if (data.paragraphs && data.paragraphs.length > 0) {

        data.paragraphs.forEach(item => {

            const p = document.createElement("p");
            p.textContent = item;
            results.appendChild(p);

        });

    } else {

        const p = document.createElement("p");
        p.textContent = "No paragraphs found.";
        results.appendChild(p);

    }
}


// START SCRAPING
async function startScraping(event) {

    if (event) {
        event.preventDefault();
    }

    if (!urlInput || !status || !scrapeButton) {
        console.error("Required HTML elements are missing.");
        return;
    }

    const url = urlInput.value.trim();

    if (!url) {

        status.textContent = "Please enter a website URL!";
        status.style.color = "red";
        return;

    }

    if (!url.startsWith("http://") &&
        !url.startsWith("https://")) {

        status.textContent = "Please enter a valid URL!";
        status.style.color = "red";
        return;

    }

    scrapeButton.disabled = true;

    status.textContent = "Scraping website... Please wait.";
    status.style.color = "blue";

    try {

        const response = await fetch(`${API_URL}/api/scrape`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                url: url
            })

        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.message || "Scraping failed");
        }

        if (!result.data) {
            throw new Error("No scraping data received");
        }

        status.textContent =
            result.message || "Scraping completed successfully!";

        status.style.color = "green";

        displayResults(result.data);

        // Update dashboard and charts
        await loadDashboard();

        // Update monitoring
        await loadMetrics();

    } catch (error) {

        status.textContent = "Error: " + error.message;
        status.style.color = "red";

        console.error("Scraping Error:", error);

        await loadMetrics();

    } finally {

        scrapeButton.disabled = false;

    }
}


// SETTINGS
async function loadSettings() {

    try {

        const response = await fetch(`${API_URL}/api/settings`);

        if (!response.ok) return;

        const settings = await response.json();

        const website = document.getElementById("settingsWebsiteUrl");
        const interval = document.getElementById("scrapingInterval");
        const auto = document.getElementById("autoScraping");
        const notifications = document.getElementById("errorNotifications");

        if (website) website.value = settings.website_url || "";
        if (interval) interval.value = settings.scraping_interval || 10;
        if (auto) auto.checked = settings.auto_scraping || false;
        if (notifications) {
            notifications.checked = settings.error_notifications ?? true;
        }

    } catch (error) {

        console.error("Settings Error:", error);

    }
}


async function saveSettings() {

    const website = document.getElementById("settingsWebsiteUrl");
    const interval = document.getElementById("scrapingInterval");
    const auto = document.getElementById("autoScraping");
    const notifications = document.getElementById("errorNotifications");

    if (!website || !interval) return;

    const settings = {

        website_url: website.value.trim(),
        scraping_interval: Number(interval.value),
        auto_scraping: auto ? auto.checked : false,
        error_notifications: notifications
            ? notifications.checked
            : true

    };

    try {

        const response = await fetch(`${API_URL}/api/settings`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(settings)

        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.message || "Settings save failed");
        }

        alert(result.message);

    } catch (error) {

        alert("Error: " + error.message);

    }
}


// EVENT LISTENERS
if (scrapeButton) {
    scrapeButton.addEventListener("click", startScraping);
}

if (runScraperButton) {

    runScraperButton.addEventListener("click", function () {

        const scraperSection = document.getElementById("scraper");

        if (scraperSection) {
            scraperSection.scrollIntoView({
                behavior: "smooth"
            });
        }

        startScraping();

    });

}


document.addEventListener("DOMContentLoaded", function () {

    loadDashboard();
    loadMetrics();
    loadSettings();

    const saveButton = document.getElementById("saveSettingsBtn");

    if (saveButton) {
        saveButton.addEventListener("click", saveSettings);
    }

});