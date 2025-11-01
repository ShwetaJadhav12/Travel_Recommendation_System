// Navbar active link on scroll
const sections = document.querySelectorAll('.section');
const navLinks = document.querySelectorAll('.nav-link');
window.addEventListener('scroll', ()=>{
    let current = '';
    sections.forEach(sec => {
        const top = sec.offsetTop - 80;
        const height = sec.clientHeight;
        if(pageYOffset >= top && pageYOffset < top + height) current = sec.getAttribute('id');
    });
    navLinks.forEach(link => link.classList.remove('active'));
    document.querySelector('.nav-link[href="#'+current+'"]')?.classList.add('active');
});

// Modal functions
function openModal(id){ document.getElementById(id).style.display='block'; }
function closeModal(id){ document.getElementById(id).style.display='none'; }
window.onclick = function(e){ if(e.target.className === 'modal') e.target.style.display='none'; }

// Load dropdowns
async function loadDropdowns(){
    const natRes = await fetch('http://localhost:5000/nationalities');
    const natData = await natRes.json();
    const destRes = await fetch('http://localhost:5000/destinations');
    const destData = await destRes.json();

    ['nationality','cost_nationality','dur_nationality','choice_nationality'].forEach(id=>{
        const sel=document.getElementById(id);
        sel.innerHTML='<option value="">Select</option>';
        natData.nationalities.forEach(n=> sel.add(new Option(n,n)));
    });
    ['cost_destination','dur_destination','choice_destination'].forEach(id=>{
        const sel=document.getElementById(id);
        sel.innerHTML='<option value="">Select</option>';
        destData.destinations.forEach(d=> sel.add(new Option(d,d)));
    });
}
window.addEventListener('DOMContentLoaded', loadDropdowns);

// Form submissions for all models

// 1. Destination Recommendation
document.getElementById('recommendForm')?.addEventListener('submit', async e=>{
    e.preventDefault();
    const data={ age: parseInt(document.getElementById('age').value), gender: document.getElementById('gender').value,
        nationality: document.getElementById('nationality').value, duration: parseInt(document.getElementById('duration').value),
        budget: parseInt(document.getElementById('budget').value)
    };
    const res = await fetch('http://localhost:5000/recommend',{
        method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(data)
    });
    const result = await res.json();
    const ul = document.getElementById('destList'); ul.innerHTML='';
    result.recommended_destinations.forEach(d=> { const li=document.createElement('li'); li.textContent=d; ul.appendChild(li); });
    document.getElementById('destListContainer').style.display='block';
});

// 2. Trip Cost Prediction
document.getElementById('costForm')?.addEventListener('submit', async e=>{
    e.preventDefault();
    const data={
        destination: document.getElementById('cost_destination').value,
        duration: parseInt(document.getElementById('cost_duration').value),
        age: parseInt(document.getElementById('cost_age').value),
        gender: document.getElementById('cost_gender').value,
        nationality: document.getElementById('cost_nationality').value,
        accommodation_type: document.getElementById('accommodation_type').value,
        transportation_type: document.getElementById('transportation_type').value
    };
    const res = await fetch('http://localhost:5000/predict_cost',{
        method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(data)
    });
    const result = await res.json();
    document.getElementById('predicted_cost').textContent=`$ ${result.predicted_cost_usd}`;
    document.getElementById('cost_result').style.display='block';
});

// 3. Trip Duration Prediction
document.getElementById('durationForm')?.addEventListener('submit', async e=>{
    e.preventDefault();
    const data={
        destination: document.getElementById('dur_destination').value,
        age: parseInt(document.getElementById('dur_age').value),
        gender: document.getElementById('dur_gender').value,
        nationality: document.getElementById('dur_nationality').value,
        accommodation_type: document.getElementById('dur_accom_type').value,
        transportation_type: document.getElementById('dur_trans_type').value,
        budget: parseInt(document.getElementById('dur_budget').value)
    };
    const res = await fetch('http://localhost:5000/predict_duration',{
        method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(data)
    });
    const result = await res.json();
    document.getElementById('predicted_duration').textContent = result.predicted_duration_days + ' Days';
    document.getElementById('duration_result').style.display='block';
});

// 4. Accommodation & Transport
document.getElementById('choiceForm')?.addEventListener('submit', async e=>{
    e.preventDefault();
    const data={
        age: parseInt(document.getElementById('choice_age').value),
        gender: document.getElementById('choice_gender').value,
        nationality: document.getElementById('choice_nationality').value,
        destination: document.getElementById('choice_destination').value,
        duration: parseInt(document.getElementById('choice_duration').value),
        budget: parseInt(document.getElementById('choice_budget').value)
    };
    const res = await fetch('http://localhost:5000/predict_choice',{
        method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(data)
    });
    const result = await res.json();
    document.getElementById('predicted_choice').textContent = 
        `Accommodation: ${result.predicted_accommodation}, Transport: ${result.predicted_transport}`;
    document.getElementById('choice_result').style.display='block';
});

// 5. Traveler Cluster
document.getElementById('clusterForm')?.addEventListener('submit', async e=>{
    e.preventDefault();
    const data={
        age: parseInt(document.getElementById('cluster_age').value),
        duration: parseInt(document.getElementById('cluster_duration').value),
        budget: parseInt(document.getElementById('cluster_budget').value)
    };
    const res = await fetch('http://localhost:5000/predict_cluster',{
        method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(data)
    });
    const result = await res.json();
    document.getElementById('predicted_cluster').textContent = `Cluster: ${result.cluster} (${result.label})`;
    document.getElementById('cluster_result').style.display='block';
});
// ==============================
// ✅ METRICS TAB FUNCTIONALITY
// ==============================
document.addEventListener("DOMContentLoaded", () => {
    if (window.location.hash === "#metrics") loadMetrics();
});

function loadMetrics() {
    fetch("http://127.0.0.1:5000/metrics")
        .then(res => res.json())
        .then(data => {
            const container = document.getElementById("metricsCards");
            container.innerHTML = "";

            Object.entries(data).forEach(([model, metrics]) => {
                const card = document.createElement("div");
                card.className = "card";
                card.innerHTML = `
                    <h3>${model}</h3>
                    <p><strong>Accuracy:</strong> ${metrics.Accuracy ? metrics.Accuracy.toFixed(3) : "N/A"}</p>
                    <p><strong>R²:</strong> ${metrics.R2 ? metrics.R2.toFixed(3) : "N/A"}</p>
                    <p><strong>RMSE:</strong> ${metrics.RMSE ? metrics.RMSE.toFixed(3) : "N/A"}</p>
                `;
                card.onclick = () => showMetricsModal(model, metrics);
                container.appendChild(card);
            });
        })
        .catch(err => console.error("Error fetching metrics:", err));
}

// ==============================
// ✅ METRICS TAB FUNCTIONALITY
// ==============================
document.addEventListener("DOMContentLoaded", () => {
  if (window.location.hash === "#metrics") loadMetrics();
});

function loadMetrics() {
  fetch("http://127.0.0.1:5000/metrics")
    .then(res => res.json())
    .then(data => {
      const container = document.getElementById("metricsCards");
      container.innerHTML = "";

      Object.entries(data).forEach(([model, metrics]) => {
        const card = document.createElement("div");
        card.className = "card metrics-card";
        card.innerHTML = `<h3>${model}</h3>`;
        // When clicked, open the modal
        card.addEventListener("click", () => openMetricsModal(model, metrics));
        container.appendChild(card);
      });
    })
    .catch(err => console.error("Error fetching metrics:", err));
}

// -----------------------------
// Metrics Modal Logic (fixed)
// -----------------------------
let metricsChartInstance = null;

// This function opens the popup and displays metrics
function openMetricsModal(modelName, metricsData) {
  // Modal title
  document.getElementById("metricsTitle").innerText = modelName;

  // Build metric details
  const details = document.getElementById("metricsDetails");
  details.innerHTML = "";
  const numericLabels = [];
  const numericValues = [];

  for (const [key, val] of Object.entries(metricsData)) {
    let display = val;
    if (typeof val === "number") {
      display = val.toFixed(3);
      numericLabels.push(key);
      numericValues.push(val);
    }
    details.innerHTML += `<p><strong>${key}:</strong> ${display}</p>`;
  }

  // Prepare chart
  const ctx = document.getElementById("metricsChart").getContext("2d");
  if (metricsChartInstance) metricsChartInstance.destroy();

  if (numericValues.length > 0) {
    metricsChartInstance = new Chart(ctx, {
      type: "bar",
      data: {
        labels: numericLabels,
        datasets: [
          {
            label: "Metric Value",
            data: numericValues,
            backgroundColor: "rgba(37,117,252,0.7)",
            borderColor: "rgba(37,117,252,1)",
            borderWidth: 1
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: { y: { beginAtZero: true } }
      }
    });
  } else {
    metricsChartInstance = new Chart(ctx, {
      type: "bar",
      data: {
        labels: ["No numeric data"],
        datasets: [
          { label: "N/A", data: [1], backgroundColor: "gray" }
        ]
      },
      options: {
        plugins: { legend: { display: false } },
        scales: { y: { display: false } },
        responsive: true,
        maintainAspectRatio: false
      }
    });
  }

  // Finally, open modal
  openModal("metricsModal");
}


async function loadAnalyticsData() {
  try {
    const response = await fetch("http://127.0.0.1:5000/analytics_data");
    const data = await response.json();

    if (data.error) throw new Error(data.error);

    // ================= SUMMARY CARDS =================
    const s = data.summary;
    document.getElementById("totalTrips").textContent = s.total_trips;
    document.getElementById("avgBudget").textContent = `$${s.avg_budget}`;
    document.getElementById("avgDuration").textContent = `${s.avg_duration} days`;
    document.getElementById("totalDestinations").textContent = s.unique_destinations;
    document.getElementById("popularDestination").textContent = s.most_popular_destination;

    // ================= CHART CONFIG =================
    const charts = data.charts;

    const createBarChart = (id, labels, values, label, color = 'rgba(75, 192, 192, 0.6)') => {
      new Chart(document.getElementById(id), {
        type: 'bar',
        data: {
          labels: labels,
          datasets: [{ label, data: values, backgroundColor: color, borderWidth: 1 }]
        },
        options: { responsive: true, scales: { y: { beginAtZero: true } } }
      });
    };

    const createPieChart = (id, labels, values, type = 'pie') => {
      new Chart(document.getElementById(id), {
        type,
        data: {
          labels: labels,
          datasets: [{ data: values, backgroundColor: ['#36A2EB', '#FF6384', '#FFCE56', '#4BC0C0', '#9966FF'] }]
        },
        options: { responsive: true }
      });
    };

    const createScatterChart = (id, dataPoints) => {
      new Chart(document.getElementById(id), {
        type: 'scatter',
        data: {
          datasets: [{
            label: 'Budget vs Duration',
            data: dataPoints.map(d => ({ x: d["Duration (Days)"], y: d["Total_Budget"] })),
            backgroundColor: 'rgba(153, 102, 255, 0.6)'
          }]
        },
        options: {
          scales: {
            x: { title: { display: true, text: 'Duration (Days)' } },
            y: { title: { display: true, text: 'Total Budget (USD)' } }
          }
        }
      });
    };

    // ================= DRAW CHARTS =================
    createBarChart(
      "budgetDestinationChart",
      charts.destination_vs_budget.map(d => d.Destination).slice(0, 10),
      charts.destination_vs_budget.map(d => d.Total_Budget).slice(0, 10),
      "Avg Budget (USD)"
    );

    createBarChart(
      "budgetGenderChart",
      charts.gender_vs_duration.map(d => d["Traveler Gender"]),
      charts.gender_vs_duration.map(d => d["Duration (Days)"]),
      "Avg Duration (Days)",
      "rgba(255, 99, 132, 0.6)"
    );
    

    createBarChart(
      "budgetTransportChart",
      charts.transport_usage.map(d => d["Transportation Type"]),
      charts.transport_usage.map(d => d.Count),
      "Usage Count",
      "rgba(255, 206, 86, 0.6)"
    );

    createBarChart(
      "budgetNationalityChart",
      charts.nationality_distribution.map(d => d["Traveler Nationality"]).slice(0, 10),
      charts.nationality_distribution.map(d => d.Count).slice(0, 10),
      "Traveler Count",
      "rgba(54, 162, 235, 0.6)"
    );

    createPieChart(
      "transportShareChart",
      charts.transport_usage.map(d => d["Transportation Type"]),
      charts.transport_usage.map(d => d.Count),
      "pie"
    );

    createPieChart(
      "accommodationShareChart",
      charts.accommodation_usage.map(d => d["Accommodation Type"]),
      charts.accommodation_usage.map(d => d.Count),
      "doughnut"
    );

    createScatterChart("budgetDurationChart", charts.duration_vs_budget);

    // Budget Distribution Histogram
    const budgetValues = charts.duration_vs_budget.map(d => d["Total_Budget"]);
    const bins = 10;
    const maxBudget = Math.max(...budgetValues);
    const minBudget = Math.min(...budgetValues);
    const step = (maxBudget - minBudget) / bins;
    const histogram = Array(bins).fill(0);
    budgetValues.forEach(v => {
      const index = Math.min(Math.floor((v - minBudget) / step), bins - 1);
      histogram[index]++;
    });
    const labels = Array.from({ length: bins }, (_, i) =>
      `$${Math.round(minBudget + i * step)} - $${Math.round(minBudget + (i + 1) * step)}`
    );
    createBarChart("budgetDistributionChart", labels, histogram, "Frequency", "rgba(153, 102, 255, 0.6)");

  } catch (err) {
    console.error("Analytics data load error:", err);
  }
}

// Load data on page load
document.addEventListener("DOMContentLoaded", loadAnalyticsData);