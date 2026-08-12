async function loadStats() {
  const res = await fetch("/api/dashboard/stats");
  const data = await res.json();

  document.getElementById("stat-documents").textContent = data.document_count;
  document.getElementById("stat-chunks").textContent = data.chunk_count;
  document.getElementById("stat-questions").textContent = data.total_questions;
  document.getElementById("stat-latency").textContent = data.avg_latency_ms;
  document.getElementById("stat-fallback").textContent = data.fallback_rate_pct + "%";

  const labels = data.daily_questions.map((d) => d.day);
  const counts = data.daily_questions.map((d) => d.count);

  new Chart(document.getElementById("trendChart"), {
    type: "bar",
    data: {
      labels: labels.length ? labels : ["No data yet"],
      datasets: [{
        label: "Questions",
        data: counts.length ? counts : [0],
        backgroundColor: "#4f46e5",
        borderRadius: 6,
      }],
    },
    options: {
      responsive: true,
      plugins: { legend: { display: false } },
      scales: { y: { beginAtZero: true, ticks: { precision: 0 } } },
    },
  });
}

loadStats();
