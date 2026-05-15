const form = document.querySelector("#planner-form");
const sampleButton = document.querySelector("#sample-button");
const statusPill = document.querySelector("#status-pill");
const statusIndicator = document.querySelector(".status-indicator");
const summaryTitle = document.querySelector("#summary-title");
const budgetGrid = document.querySelector("#budget-grid");
const timelineList = document.querySelector("#timeline-list");
const checklistList = document.querySelector("#checklist-list");
const nextStepsList = document.querySelector("#next-steps-list");
const vendorTable = document.querySelector("#vendor-table");
const knowledgeContext = document.querySelector("#knowledge-context");
const timelineCount = document.querySelector("#timeline-count");
const checklistCount = document.querySelector("#checklist-count");
const vendorCount = document.querySelector("#vendor-count");

let budgetChartInstance = null;

const samples = [
  "Wedding in Bangalore, budget 10L with premium food, floral decor, and cinematic photography",
  "Corporate event in Mumbai, budget 6L with strong A/V, speakers, and dinner",
  "Birthday in Pune, budget 1.5L with games, cake, decor, and photography",
  "Anniversary in Delhi, budget 3L with intimate setting, live band, and gourmet catering"
];

const money = new Intl.NumberFormat("en-IN", {
  style: "currency",
  currency: "INR",
  maximumFractionDigits: 0,
});

// Chart.js global defaults for dark theme
Chart.defaults.color = '#A0ABC0';
Chart.defaults.font.family = "'Outfit', sans-serif";

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  await generatePlan();
});

sampleButton.addEventListener("click", () => {
  const current = document.querySelector("#description").value;
  const nextIndex = Math.max(0, samples.findIndex((sample) => sample === current) + 1) % samples.length;
  document.querySelector("#description").value = samples[nextIndex];
  
  // Add a quick pulse effect to the textarea
  const ta = document.querySelector("#description");
  ta.style.transform = "scale(0.98)";
  setTimeout(() => ta.style.transform = "scale(1)", 150);
});

async function generatePlan() {
  setStatus("Synthesizing Architecture", "active");

  const payload = buildPayload();
  try {
    const response = await fetch("/plan", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || "Unable to generate plan");
    }

    const data = await response.json();
    renderPlan(data);
    setStatus("System Ready", "success");
  } catch (error) {
    summaryTitle.textContent = error.message;
    setStatus("Input Required", "");
  }
}

function buildPayload() {
  const budgetValue = document.querySelector("#budget").value;
  return {
    description: document.querySelector("#description").value.trim(),
    event_type: document.querySelector("#event-type").value || null,
    city: document.querySelector("#city").value || null,
    budget: budgetValue ? Number(budgetValue) : null,
    preferences: document.querySelector("#preferences").value.trim() || null,
  };
}

function renderPlan(data) {
  // Animate summary title
  summaryTitle.style.opacity = 0;
  setTimeout(() => {
    summaryTitle.textContent = data.plan_summary;
    summaryTitle.style.opacity = 1;
    summaryTitle.style.transition = "opacity 0.5s ease";
  }, 200);

  renderBudget(data.budget_breakdown);
  renderList(timelineList, data.timeline, timelineCount);
  renderList(checklistList, data.checklist, checklistCount);
  renderList(nextStepsList, data.next_steps);
  renderVendors(data.vendor_recommendations);
  
  knowledgeContext.style.opacity = 0;
  setTimeout(() => {
    knowledgeContext.textContent = data.knowledge_context || "No context retrieved.";
    knowledgeContext.style.opacity = 1;
    knowledgeContext.style.transition = "opacity 0.5s";
  }, 300);
}

function renderBudget(breakdown) {
  const entries = Object.entries(breakdown || {});
  const total = entries.reduce((sum, [, value]) => sum + Number(value || 0), 0) || 1;

  // Chart setup
  const labels = entries.map(([key]) => key.replace("_cost", "").replaceAll("_", " ").toUpperCase());
  const values = entries.map(([, val]) => val);
  
  const ctx = document.getElementById('budgetChart').getContext('2d');
  
  if (budgetChartInstance) {
    budgetChartInstance.destroy();
  }

  const colors = [
    '#6366F1', '#EC4899', '#10B981', '#F59E0B', '#8B5CF6', '#14B8A6'
  ];

  budgetChartInstance = new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: labels,
      datasets: [{
        data: values,
        backgroundColor: colors,
        borderWidth: 0,
        hoverOffset: 4
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          display: false
        },
        tooltip: {
          callbacks: {
            label: function(context) {
              return ' ' + money.format(context.raw);
            }
          },
          backgroundColor: 'rgba(0,0,0,0.8)',
          padding: 12,
          titleFont: { size: 14, family: "'Outfit', sans-serif" },
          bodyFont: { size: 14, family: "'Outfit', sans-serif" }
        }
      },
      cutout: '75%'
    }
  });

  // Render Metric Cards
  budgetGrid.innerHTML = entries
    .map(([key, value], idx) => {
      const label = key.replace("_cost", "").replaceAll("_", " ");
      const pct = Math.round((Number(value || 0) / total) * 100);
      const color = colors[idx % colors.length];
      
      return `
        <article class="metric-card">
          <span class="metric-label">${escapeHtml(label)}</span>
          <span class="metric-value" style="color: ${color}">${money.format(value)}</span>
          <div class="metric-bar-bg">
             <div class="metric-bar-fill" style="width: ${pct}%; background: ${color}"></div>
          </div>
        </article>
      `;
    })
    .join("");
}

function renderList(target, items, countTarget) {
  const safeItems = items || [];
  target.innerHTML = safeItems.length
    ? safeItems.map((item, idx) => {
        const delay = idx * 0.05;
        return `<li style="animation-delay: ${delay}s">${escapeHtml(item)}</li>`;
      }).join("")
    : `<li class="empty-state">Awaiting parameters.</li>`;

  if (countTarget) {
    countTarget.textContent = `${safeItems.length} items`;
  }
}

function renderVendors(recommendations) {
  const rows = [];
  Object.entries(recommendations || {}).forEach(([category, vendors]) => {
    vendors.forEach((vendor) => rows.push({ category, ...vendor }));
  });

  vendorCount.textContent = `${rows.length} curated matches`;
  
  if (rows.length === 0) {
     vendorTable.innerHTML = `<tr><td class="empty-state text-center" colspan="6">No vendor matches found. Adjust parameters.</td></tr>`;
     return;
  }

  vendorTable.innerHTML = rows.map((vendor, idx) => {
    const score = Math.round(vendor.match_score);
    const scoreClass = score >= 80 ? 'score-high' : 'score-med';
    const delay = idx * 0.05;

    return `
      <tr style="animation: slideUp 0.4s forwards; opacity: 0; animation-delay: ${delay}s">
        <td>${escapeHtml(vendor.category)}</td>
        <td>${escapeHtml(vendor.vendor_id)}</td>
        <td>${escapeHtml(vendor.city)}</td>
        <td>${money.format(vendor.estimated_cost)}</td>
        <td>⭐ ${Number(vendor.rating).toFixed(1)}</td>
        <td><span class="match-score ${scoreClass}">${score}% Match</span></td>
      </tr>
    `;
  }).join("");
}

function setStatus(text, type) {
  statusPill.textContent = text;
  statusIndicator.className = "status-indicator";
  if (type) {
    statusIndicator.classList.add(type);
  }
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

// Initial state
setStatus("System Idle", "");
