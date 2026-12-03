'use strict';
(() => {
  const source = document.getElementById('analytics-data');
  if (!source) return;
  const data = JSON.parse(source.textContent);
  const colors = ['#6a74df', '#65b79b', '#d496a7', '#ac91dd', '#79b5cf', '#d1ba7b'];
  document.querySelectorAll('canvas[data-chart]').forEach(canvas => {
    const key = canvas.dataset.chart;
    let labels, values;
    if (key === 'requests') { labels = ['Pending', 'Accepted', 'Rejected']; values = [data.pending, data.accepted, data.rejected]; }
    else if (key === 'accounts') { labels = ['Active students', 'Inactive students', 'Active alumni', 'Inactive alumni']; values = [data.student_active, data.student_inactive, data.alumni_active, data.alumni_inactive]; }
    else { labels = data[key].map(row => key === 'batches' && row.label !== 'Unspecified' ? `Batch of ${row.label}` : row.label); values = data[key].map(row => row.count); }
    if (!window.Chart || !values.some(value => value > 0)) {
      const fallback = document.createElement('p'); fallback.className = 'chart-fallback';
      fallback.textContent = !values.some(value => value > 0) ? 'Participation data will appear here.' : 'Chart unavailable. Participation totals are shown alongside.';
      canvas.replaceWith(fallback); return;
    }
    const doughnut = key === 'requests' || key === 'accounts';
    new Chart(canvas, {
      type: doughnut ? 'doughnut' : 'bar',
      data: { labels, datasets: [{ data: values, backgroundColor: key === 'requests' ? ['#d9b968','#65b79b','#d496a7'] : colors, borderWidth: 0, borderRadius: doughnut ? 3 : 5, spacing: doughnut ? 5 : 0 }] },
      options: { responsive: true, maintainAspectRatio: false, cutout: '76%',
        animation: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? false : { duration: 500 },
        plugins: { legend: { display: false } },
        ...(doughnut ? {} : { scales: { y: { beginAtZero: true, ticks: { precision: 0, color: '#929db0' }, grid: { color: '#f0f2f7' } }, x: { ticks: { color: '#929db0', font: { size: 10 } }, grid: { display: false } } } }) }
    });
  });
})();
