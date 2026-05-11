const data = window.VOW_DATA;
const fmt = new Intl.NumberFormat("en-US");
const weekdays = ["SU", "MO", "TU", "WE", "TH", "FR", "SA"];
const weekdayNames = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function applyModuleVisibility() {
  document.querySelectorAll("[data-module]").forEach((node) => {
    const key = node.dataset.module;
    if (data.modules && data.modules[key] === false) node.remove();
  });
}

function renderFrame() {
  document.querySelector("#siteLabel").textContent = data.meta.label;
  document.querySelector("#siteTitle").textContent = data.meta.title;
  document.querySelector("#heroHeadline").textContent = `${data.totals.activePct}% of days had a message.`;
  document.querySelector("#allMessages").textContent = fmt.format(data.totals.messages);
}

function renderStats() {
  const stats = [
    [fmt.format(data.totals.messages), "messages"],
    [fmt.format(data.totals.activeDays), "active days"],
    [fmt.format(data.totals.yearsCovered), "years covered"],
    [fmt.format(data.totals.photosShared), "photos shared"],
    [fmt.format(data.totals.emojisUsed), "emojis"],
    [fmt.format(data.totals.loveYouMentions), "\"love you\" mentions"]
  ];
  const grid = document.querySelector("#statsGrid");
  stats.forEach(([number, label]) => {
    const card = el("div", "stat");
    card.innerHTML = `<div><strong>${number}</strong><span>${label}</span></div>`;
    grid.appendChild(card);
  });

  renderBreakdown(
    data.totals.senderBreakdown,
    document.querySelector("#senderBreakdownBar"),
    document.querySelector("#senderLeftLabel"),
    document.querySelector("#senderRightLabel"),
    document.querySelector("#senderBreakdownCounts")
  );
  renderBreakdown(
    data.totals.sourceBreakdown,
    document.querySelector("#sourceBreakdownBar"),
    document.querySelector("#sourceLeftLabel"),
    document.querySelector("#sourceRightLabel"),
    document.querySelector("#sourceBreakdownCounts")
  );
}

function renderBreakdown(entries, barNode, leftLabelNode, rightLabelNode, countNode) {
  const [[leftName, leftValue], [rightName, rightValue]] = entries;
  const total = leftValue + rightValue;
  const leftPct = total === 0 ? 50 : Math.round((leftValue / total) * 100);
  leftLabelNode.textContent = `${leftName} ${leftPct}%`;
  rightLabelNode.textContent = `${rightName} ${100 - leftPct}%`;
  barNode.style.setProperty("--left-width", `${leftPct}%`);
  barNode.innerHTML = `
    <div class="preview-breakdown-fill left"></div>
    <div class="preview-breakdown-fill right"></div>
  `;
  countNode.innerHTML = `<span>${fmt.format(leftValue)}</span><span>${fmt.format(rightValue)}</span>`;
}

function renderMessageChart() {
  const max = Math.max(...data.months.map((month) => month.messages));
  const chart = document.querySelector("#yearChart");
  data.months.forEach((item) => {
    const isPeak = item.messages === max;
    const bar = el("div", `bar ${isPeak ? "highlight" : ""}`);
    bar.style.height = `${Math.max(22, (item.messages / max) * 260)}px`;
    bar.title = `${item.month} - ${fmt.format(item.messages)} messages`;
    bar.innerHTML = `<span>${item.month}<br>${fmt.format(item.messages)}</span>`;
    chart.appendChild(bar);
  });

  const busiest = data.months.find((month) => month.messages === max);
  document.querySelector("#busiestMonth").innerHTML = `
    <p class="eyebrow">Busiest sample chapter</p>
    <strong>${busiest.month}</strong>
    <span>${fmt.format(busiest.messages)} messages - ${busiest.activeDays} active days</span>
  `;
}

function heatLevel(count) {
  if (count === 0) return 0;
  if (count < 50) return 1;
  if (count < 90) return 2;
  if (count < 120) return 3;
  if (count < 150) return 4;
  return 5;
}

function renderHeatmap() {
  const values = new Map(data.heatmap.map(([day, hour, count]) => [`${day}-${hour}`, count]));
  const heatmap = document.querySelector("#heatmap");
  const selection = document.querySelector("#heatSelection");
  heatmap.appendChild(el("div", "hm-label", ""));
  for (let hour = 0; hour < 24; hour += 1) {
    heatmap.appendChild(el("div", "hm-label", hour % 3 === 0 ? `${hour}` : ""));
  }
  for (let day = 0; day < 7; day += 1) {
    heatmap.appendChild(el("div", "hm-label", weekdays[day]));
    for (let hour = 0; hour < 24; hour += 1) {
      const count = values.get(`${day}-${hour}`) || 0;
      const cell = el("button", `cell level-${heatLevel(count)}`);
      cell.type = "button";
      cell.title = `${weekdayNames[day]} ${hour}:00 - ${count} sample messages`;
      cell.addEventListener("click", () => {
        document.querySelectorAll(".cell.selected").forEach((node) => node.classList.remove("selected"));
        cell.classList.add("selected");
        const average = data.weekdayAverages?.[day];
        const averageText = average ? ` - ${average} messages per ${weekdayNames[day]} on average` : "";
        selection.textContent = `${weekdayNames[day]} ${hour}:00 - ${fmt.format(count)} sample messages${averageText}`;
      });
      heatmap.appendChild(cell);
    }
  }
}

function renderTerms() {
  const [term, count, note, unit = "messages"] = data.terms[0];
  document.querySelector("#featureTerm").innerHTML = `
    <p>"${term}" appears</p>
    <strong>${fmt.format(count)}</strong>
    <span>${unit} - ${note}</span>
  `;

  const grid = document.querySelector("#termsGrid");
  data.terms.forEach(([label, value, itemNote, itemUnit = "messages"]) => {
    const card = el("div", "term-card");
    card.innerHTML = `<strong>${label}</strong><span>${fmt.format(value)} ${itemUnit} - ${itemNote}</span>`;
    grid.appendChild(card);
  });
}

function renderEmojis() {
  const grid = document.querySelector("#emojiGrid");
  data.emojis.forEach(([emoji, count, note], index) => {
    const card = el("div", `emoji-card ${emoji === "❤" ? "heart-card" : ""}`);
    card.style.borderStyle = index < 3 ? "solid" : "dashed";
    const noteHtml = note ? `<small>${note}</small>` : "";
    card.innerHTML = `<span class="emoji">${emoji}</span><strong>${fmt.format(count)}</strong><span>uses</span>${noteHtml}`;
    grid.appendChild(card);
  });
}

function renderOrigins() {
  const list = document.querySelector("#originList");
  data.origins.forEach((origin) => {
    const item = el("div", "origin");
    item.innerHTML = `<strong>${origin.topic}</strong><span>${origin.date} - ${origin.sender}</span><p>${origin.text}</p>`;
    list.appendChild(item);
  });
}

function renderCategories() {
  const list = document.querySelector("#categoryBars");
  const donut = document.querySelector("#categoryDonut");
  const total = data.categories.reduce((sum, item) => sum + item[1], 0);
  const colors = ["#5c765f", "#d8b277", "#bd735f", "#989991", "#7b917d", "#6f7f9a"];
  let offset = 0;
  const stops = data.categories.map(([, count], index) => {
    const start = offset;
    offset += (count / total) * 100;
    return `${colors[index % colors.length]} ${start}% ${offset}%`;
  });
  donut.style.background = `conic-gradient(${stops.join(", ")})`;
  donut.innerHTML = `<span>${fmt.format(total)}<small>classified hits</small></span>`;

  data.categories.forEach(([name, count], index) => {
    const pct = Math.round((count / total) * 100);
    const row = el("div", "category");
    row.innerHTML = `<i style="background:${colors[index % colors.length]}"></i><strong>${name}</strong><span>${pct}%</span><em>${fmt.format(count)}</em>`;
    list.appendChild(row);
  });
}

function renderEras() {
  const list = document.querySelector("#eraList");
  data.eras.forEach(([label, range, evidence]) => {
    const item = el("div", "era");
    item.innerHTML = `<strong>${label}</strong><span>${range}</span><p>${evidence}</p>`;
    list.appendChild(item);
  });
}

applyModuleVisibility();
renderFrame();
renderStats();
renderMessageChart();
renderHeatmap();
renderTerms();
renderEmojis();
renderOrigins();
renderCategories();
renderEras();
