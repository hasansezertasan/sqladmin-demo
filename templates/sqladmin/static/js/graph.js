const PALETTE = ['#7c6af7', '#f76a6a', '#4dd9ac', '#f7c26a', '#a78bfa', '#fb923c', '#34d399', '#60a5fa'];
const GRID_COLOR = 'rgba(0,0,0,0.06)';
const LABEL_COLOR = '#8888a0';

const baseOpts = (extra = {}) => ({
    responsive: true,
    plugins: {
        legend: { labels: { color: LABEL_COLOR, font: { family: 'DM Mono', size: 11 }, boxWidth: 10, padding: 14 } },
        tooltip: { backgroundColor: '#1e1e2a', titleColor: '#e8e8f0', bodyColor: '#9999b0', borderColor: '#2d2d3d', borderWidth: 1 }
    },
    ...extra
});

const scaleOpts = {
    x: { grid: { color: GRID_COLOR }, ticks: { color: LABEL_COLOR, font: { family: 'DM Mono', size: 10 } } },
    y: { grid: { color: GRID_COLOR }, ticks: { color: LABEL_COLOR, font: { family: 'DM Mono', size: 10 } } }
};

async function load() {
    const res = await fetch('/admin/report/all_features_stats');
    const d = await res.json();

    // KPIs
    document.getElementById('kpi-total').textContent = d.total;
    document.getElementById('kpi-active').textContent = d.active_count;
    document.getElementById('kpi-float').textContent = parseFloat(d.avg_float_value).toFixed(2);
    document.getElementById('kpi-int').textContent = parseFloat(d.avg_int_value).toFixed(1);

    // Bar: by type
    new Chart(document.getElementById('barType'), {
        type: 'bar',
        data: {
            labels: d.by_type.map(r => r.type),
            datasets: [{
                label: 'Count', data: d.by_type.map(r => r.count),
                backgroundColor: PALETTE, borderRadius: 4, borderSkipped: false
            }]
        },
        options: { ...baseOpts(), scales: scaleOpts }
    });

    // Pie: enum_type
    new Chart(document.getElementById('pieEnum'), {
        type: 'pie',
        data: {
            labels: d.by_enum.map(r => r.enum_type),
            datasets: [{ data: d.by_enum.map(r => r.count), backgroundColor: PALETTE, borderWidth: 0 }]
        },
        options: baseOpts()
    });

    // Doughnut: active
    new Chart(document.getElementById('doughnutActive'), {
        type: 'doughnut',
        data: {
            labels: ['Active', 'Inactive'],
            datasets: [{
                data: [d.active_count, d.total - d.active_count],
                backgroundColor: ['#4dd9ac', '#f76a6a'], borderWidth: 0, cutout: '68%'
            }]
        },
        options: baseOpts()
    });

    // Bar: float distribution buckets
    new Chart(document.getElementById('barFloat'), {
        type: 'bar',
        data: {
            labels: d.float_buckets.map(b => b.bucket),
            datasets: [{
                label: 'Count', data: d.float_buckets.map(b => b.count),
                backgroundColor: '#f7c26a', borderRadius: 4, borderSkipped: false
            }]
        },
        options: { ...baseOpts(), scales: scaleOpts }
    });

    // Line: records over time
    new Chart(document.getElementById('lineCreated'), {
        type: 'line',
        data: {
            labels: d.over_time.map(r => r.date),
            datasets: [{
                label: 'Records', data: d.over_time.map(r => r.count),
                borderColor: '#7c6af7', backgroundColor: 'rgba(124,106,247,0.12)',
                fill: true, tension: 0.4, pointRadius: 3, pointBackgroundColor: '#7c6af7'
            }]
        },
        options: { ...baseOpts(), scales: scaleOpts }
    });

    document.getElementById('loading').style.opacity = '0';
    setTimeout(() => document.getElementById('loading').remove(), 400);
}

load().catch(err => {
    document.getElementById('loading').textContent = 'Failed to load data.';
    console.error(err);
});