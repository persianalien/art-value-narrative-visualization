const FEATURED_IMAGES = [
  {
    src: "Cabbage Encompassing Earth  Philip Read.jpeg",
    title: "Cabbage Encompassing Earth",
    artist: "Philip Read"
  },
  {
    src: "Breeze Through the Grass  Julia Noffsinger Rogers.png",
    title: "Breeze Through the Grass",
    artist: "Julia Noffsinger Rogers"
  },
  {
    src: "Horizon Series, Wind Series  Frances Ashforth.jpg",
    title: "Horizon Series, Wind Series",
    artist: "Frances Ashforth"
  },
  {
    src: "T L Solien Fragments of Hope.jpeg",
    title: "Fragments of Hope",
    artist: "T. L. Solien"
  }
];

const ARTWORK_IMAGE_MAP = new Map([
  ["carl christian edvard otto carlsen|a forest walk in autumn", "A Forest Walk in Autumn.jpeg"],
  ["barbara morgan|martha graham, ekstasis", "Barbara Morgan Martha Graham Ekstasis.jpeg"],
  ["richard haas|bayard-condict building", "Bayard-Condict Building – Richard Haas.jpeg"],
  ["julia noffsinger rogers|breeze through the grass", "Breeze Through the Grass  Julia Noffsinger Rogers.png"],
  ["philip read|cabbage encompassing earth", "Cabbage Encompassing Earth  Philip Read.jpeg"],
  ["mariann loveland-miller|day box", "Day Box – Mariann Loveland-Miller.jpeg"],
  ["konrad cramer|gas station with tree", "Gas Station With Tree – Konrad Cramer.jpeg"],
  ["frances ashforth|horizon series, wind series 1", "Horizon Series, Wind Series  Frances Ashforth.jpg"],
  ["frances ashforth|horizon series, wind series 4", "Horizon Series, Wind Series  Frances Ashforth.jpg"],
  ["frances ashforth|horizon series, wind series", "Horizon Series, Wind Series  Frances Ashforth.jpg"],
  ["carl roters|indian horses", "Indian Horses – Carl Roters.jpeg"],
  ["ivan albright|follow me", "Ivan Albright Follow Me.jpeg"],
  ["paul henry ramirez|juicy little passion #6", "Juicy Little Passion #6 (Paul Henry Ramirez).jpg"],
  ["george platt lynes|kate lawson", "Kate Lawson – George Platt Lynes.webp"],
  ["fred mitchell|killyan kill, afternoon", "Killyan Kill, Afternoon – Fred Mitchell.jpeg"],
  ["cesar|l'empreinte digitale (blue)", "L'Empreinte Digitale (Blue) – César.jpeg"],
  ["george platt lynes|laurie douglas horbach", "Laurie Douglas Horbach – George Platt Lynes.webp"],
  ["linda besse|lion cubs", "Linda Besse Lion Cubs.jpeg"],
  ["susan hall|solitary oak", "Solitary Oak (Susan Hall).webp"],
  ["steven sorman|unheard of ii", "Steven Sorman Unheard of II.jpeg"],
  ["t.l. solien|fragments of hope", "T L Solien Fragments of Hope.jpeg"],
  ["t. l. solien|fragments of hope", "T L Solien Fragments of Hope.jpeg"],
  ["hiram reynolds bloomer|yosemite valley with native american encampment", "Yosemite Valley with Native American Encampment.jpg"]
]);

const TIME_WALK_BUCKETS = [
  {
    bucket: "<25 years",
    metricLabel: "Highest observed sale",
    metric: "$800",
    note: "Young works can still reach the top tier.",
    insight: "Freshness, visibility, and market attention can outrun age.",
    highlight: true,
    artworks: [
      { src: "Linda Besse Lion Cubs.jpeg", title: "Lion Cubs", artist: "Linda Besse", age: "24 years old", price: "$800" },
      { src: "Steven Sorman Unheard of II.jpeg", title: "Unheard of II", artist: "Steven Sorman", age: "24 years old", price: "$800" },
      { src: "Horizon Series, Wind Series  Frances Ashforth.jpg", title: "Horizon Series, Wind Series", artist: "Frances Ashforth", age: "15 years old", price: "$800" }
    ]
  },
  {
    bucket: "25-50 years",
    metricLabel: "Highest observed sale",
    metric: "$995",
    insight: "Here the expensive works start to gather around recognizable movements and names, not simply the passing of time.",
    artworks: [
      { src: "Cabbage Encompassing Earth  Philip Read.jpeg", title: "Cabbage Encompassing Earth", artist: "Philip Read", age: "36 years old", price: "$900" },
      { src: "Day Box – Mariann Loveland-Miller.jpeg", title: "Day Box", artist: "Mariann Loveland-Miller", age: "43 years old", price: "$995" },
      { src: "Killyan Kill, Afternoon – Fred Mitchell.jpeg", title: "Killyan Kill, Afternoon", artist: "Fred Mitchell", age: "41 years old", price: "$995" }
    ]
  },
  {
    bucket: "50-75 years",
    metricLabel: "Highest observed sale",
    metric: "$800",
    insight: "Mid-century works can reach high prices, but the pattern still depends on attention, artist, and context.",
    artworks: [
      { src: "Bayard-Condict Building – Richard Haas.jpeg", title: "Bayard-Condict Building", artist: "Richard Haas", age: "56 years old", price: "$800" },
      { src: "Indian Horses – Carl Roters.jpeg", title: "Indian Horses", artist: "Carl Roters", age: "55 years old", price: "$800" }
    ]
  },
  {
    bucket: "75-100 years",
    metricLabel: "Highest observed sale",
    metric: "$800",
    insight: "Even with historic distance, the room splits: some names rise, while other old works remain modestly priced.",
    artworks: [
      { src: "Gas Station With Tree – Konrad Cramer.jpeg", title: "Gas Station With Tree", artist: "Konrad Cramer", age: "95 years old", price: "$800" },
      { src: "Kate Lawson – George Platt Lynes.webp", title: "Kate Lawson", artist: "George Platt Lynes", age: "91 years old", price: "$600" },
      { src: "Barbara Morgan Martha Graham Ekstasis.jpeg", title: "Martha Graham, Ekstasis", artist: "Barbara Morgan", age: "91 years old", price: "$1" }
    ]
  },
  {
    bucket: ">100 years",
    metricLabel: "Highest observed sale",
    metric: "$20",
    note: "The oldest room is not the richest.",
    insight: "This is the emotional contradiction: the rarest age bucket is quiet, beautiful, and still not the most valuable.",
    climax: true,
    artworks: [
      { src: "Yosemite Valley with Native American Encampment.jpg", title: "Yosemite Valley with Native American Encampment", artist: "Hiram Reynolds Bloomer", age: "149 years old", price: "$20" },
      { src: "A Forest Walk in Autumn.jpeg", title: "A Forest Walk in Autumn", artist: "Carl Carlsen", age: "134 years old", price: "$19.20" }
    ]
  }
];

const AGE_BUCKETS = ["All ages", "<25 years", "25-50", "50-75", "75-100", ">100"];
const PRICE_TIERS = ["All tiers", "Bottom 50%", "50-80%", "80-95%", "Top 5%"];
let archiveState = {
  all: [],
  filtered: []
};
let curatorState = {
  all: [],
  analyzeBy: "period",
  metric: "top20_share",
  minGroupSize: 10,
  hiddenGroupCount: 0
};

function getStoryData() {
  if (window.ART_STORY_DATA && window.ART_STORY_DATA.summary) {
    return window.ART_STORY_DATA;
  }

  document.body.insertAdjacentHTML(
    "afterbegin",
    '<div style="padding:18px;background:#111;color:#f5f1e8;font-family:system-ui">Run <strong>python data_processing.py</strong> first, then reload this page.</div>'
  );
  return null;
}

function normalizeText(value) {
  return String(value || "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/&amp;/g, "&")
    .replace(/\s+/g, " ")
    .trim()
    .toLowerCase();
}

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function assetPath(src) {
  if (!src) return null;
  return src.startsWith("assets/") ? src : `assets/${src}`;
}

function artworkImage(item) {
  const key = `${normalizeText(item.artist)}|${normalizeText(item.title)}`;
  if (ARTWORK_IMAGE_MAP.has(key)) {
    return assetPath(ARTWORK_IMAGE_MAP.get(key));
  }

  const title = normalizeText(item.title);
  for (const [mappedKey, src] of ARTWORK_IMAGE_MAP.entries()) {
    const [, mappedTitle] = mappedKey.split("|");
    if (title && (title.includes(mappedTitle) || mappedTitle.includes(title))) {
      return assetPath(src);
    }
  }
  return null;
}

function ageBucket(age) {
  if (age == null || Number.isNaN(Number(age))) return "Unknown age";
  if (age < 25) return "<25 years";
  if (age <= 50) return "25-50";
  if (age <= 75) return "50-75";
  if (age <= 100) return "75-100";
  return ">100";
}

function enrichArchiveData(artworks) {
  const sorted = [...artworks].sort((a, b) => a.price_numeric - b.price_numeric);
  const q50 = sorted[Math.floor(sorted.length * 0.5)]?.price_numeric || 0;
  const q80 = sorted[Math.floor(sorted.length * 0.8)]?.price_numeric || 0;
  const q95 = sorted[Math.floor(sorted.length * 0.95)]?.price_numeric || 0;

  return artworks.map(item => {
    let priceTier = "Bottom 50%";
    if (item.price_numeric >= q95) {
      priceTier = "Top 5%";
    } else if (item.price_numeric >= q80) {
      priceTier = "80-95%";
    } else if (item.price_numeric >= q50) {
      priceTier = "50-80%";
    }

    return {
      ...item,
      image_src: artworkImage(item),
      age_bucket: ageBucket(item.artwork_age),
      price_tier: priceTier
    };
  });
}

function money(value) {
  return `$${Number(value).toLocaleString(undefined, {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2
  })}`;
}

function median(values) {
  if (!values.length) return 0;
  const sorted = [...values].sort((a, b) => a - b);
  const mid = Math.floor(sorted.length / 2);
  if (sorted.length % 2) return sorted[mid];
  return (sorted[mid - 1] + sorted[mid]) / 2;
}

function average(values) {
  if (!values.length) return 0;
  return values.reduce((sum, value) => sum + value, 0) / values.length;
}

function revealOnScroll() {
  const observer = new IntersectionObserver(
    entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
        }
      });
    },
    { threshold: 0.16 }
  );

  document.querySelectorAll(".reveal").forEach(element => observer.observe(element));
}

function updateParallax() {
  const viewportMid = window.innerHeight / 2;
  document.querySelectorAll(".parallax-art").forEach(element => {
    const rect = element.getBoundingClientRect();
    const speed = Number(element.dataset.speed || 0.05);
    const offset = (rect.top + rect.height / 2 - viewportMid) * speed;
    element.style.setProperty("--parallax", offset.toFixed(2));
  });
}

function ensureTooltip() {
  let tooltip = document.querySelector(".tooltip");
  if (!tooltip) {
    tooltip = document.createElement("div");
    tooltip.className = "tooltip";
    document.body.appendChild(tooltip);
  }
  return tooltip;
}

function renderScatterWithD3(summary) {
  const points = summary.scatter.filter(d => d.artwork_age != null);
  const container = document.getElementById("scatterplot");
  const tooltip = ensureTooltip();
  container.innerHTML = "";

  const width = container.clientWidth || 1080;
  const height = Math.max(520, Math.min(650, width * 0.54));
  const margin = { top: 34, right: 36, bottom: 64, left: 76 };

  const svg = d3
    .select(container)
    .append("svg")
    .attr("viewBox", `0 0 ${width} ${height}`)
    .attr("aria-hidden", "true");

  const x = d3
    .scaleLinear()
    .domain([0, d3.max(points, d => d.artwork_age) || 150])
    .nice()
    .range([margin.left, width - margin.right]);

  const y = d3
    .scaleLinear()
    .domain([0, d3.max(points, d => d.price_numeric) || 1000])
    .nice()
    .range([height - margin.bottom, margin.top]);

  const topCutoff = summary.top_5_cutoff;

  svg
    .append("g")
    .attr("transform", `translate(0,${height - margin.bottom})`)
    .call(d3.axisBottom(x).ticks(6).tickSizeOuter(0))
    .call(g => g.selectAll("path,line").attr("stroke", "rgba(245,241,232,0.18)"))
    .call(g => g.selectAll("text").attr("class", "axis-label"));

  svg
    .append("g")
    .attr("transform", `translate(${margin.left},0)`)
    .call(d3.axisLeft(y).ticks(5).tickFormat(d => `$${d}`))
    .call(g => g.selectAll("path,line").attr("stroke", "rgba(245,241,232,0.18)"))
    .call(g => g.selectAll("text").attr("class", "axis-label"));

  svg
    .append("line")
    .attr("x1", margin.left)
    .attr("x2", width - margin.right)
    .attr("y1", y(topCutoff))
    .attr("y2", y(topCutoff))
    .attr("stroke", "#b89146")
    .attr("stroke-dasharray", "5 9")
    .attr("stroke-width", 1.4);

  svg
    .append("text")
    .attr("x", width - margin.right)
    .attr("y", y(topCutoff) - 12)
    .attr("text-anchor", "end")
    .attr("fill", "#d3ba7a")
    .attr("font-size", 13)
    .attr("font-weight", 700)
    .text(`Top 5% begins near ${summary.top_5_cutoff_label}`);

  svg
    .selectAll("circle")
    .data(points)
    .enter()
    .append("circle")
    .attr("class", d => (d.price_numeric >= topCutoff ? "point is-top" : "point"))
    .attr("cx", d => x(d.artwork_age))
    .attr("cy", d => y(d.price_numeric))
    .attr("r", d => (d.price_numeric >= topCutoff ? 5.7 : 3.2))
    .style("animation-delay", (_, index) => `${Math.min(index * 4, 1100)}ms`)
    .on("mouseenter", (event, d) => {
      tooltip.innerHTML = `<strong>${d.title}</strong><br>${d.artist}<br>${d.price_label} · ${d.artwork_age} years old`;
      tooltip.classList.add("is-visible");
      tooltip.style.left = `${event.clientX + 16}px`;
      tooltip.style.top = `${event.clientY + 16}px`;
    })
    .on("mousemove", event => {
      tooltip.style.left = `${event.clientX + 16}px`;
      tooltip.style.top = `${event.clientY + 16}px`;
    })
    .on("mouseleave", () => {
      tooltip.classList.remove("is-visible");
    });
}

function renderScatterFallback(summary) {
  const container = document.getElementById("scatterplot");
  const points = summary.scatter.filter(d => d.artwork_age != null);
  const width = container.clientWidth || 1080;
  const height = Math.max(520, Math.min(650, width * 0.54));
  const margin = { top: 34, right: 36, bottom: 64, left: 76 };
  const maxAge = Math.max(...points.map(d => d.artwork_age), 150);
  const maxPrice = Math.max(...points.map(d => d.price_numeric), 1000);
  const x = value => margin.left + (value / maxAge) * (width - margin.left - margin.right);
  const y = value => height - margin.bottom - (value / maxPrice) * (height - margin.top - margin.bottom);
  const circles = points
    .map((point, index) => {
      const isTop = point.price_numeric >= summary.top_5_cutoff;
      return `
        <circle class="point ${isTop ? "is-top" : ""}"
          cx="${x(point.artwork_age)}"
          cy="${y(point.price_numeric)}"
          r="${isTop ? 5.7 : 3.2}"
          style="animation-delay:${Math.min(index * 4, 1100)}ms">
          <title>${point.title} · ${point.artist} · ${point.price_label}</title>
        </circle>
      `;
    })
    .join("");

  container.innerHTML = `
    <svg viewBox="0 0 ${width} ${height}" aria-hidden="true">
      <line x1="${margin.left}" x2="${width - margin.right}" y1="${height - margin.bottom}" y2="${height - margin.bottom}" stroke="rgba(245,241,232,0.18)"/>
      <line x1="${margin.left}" x2="${margin.left}" y1="${margin.top}" y2="${height - margin.bottom}" stroke="rgba(245,241,232,0.18)"/>
      <line x1="${margin.left}" x2="${width - margin.right}" y1="${y(summary.top_5_cutoff)}" y2="${y(summary.top_5_cutoff)}" stroke="#b89146" stroke-dasharray="5 9"/>
      ${circles}
      <text x="${width - margin.right}" y="${y(summary.top_5_cutoff) - 12}" text-anchor="end" fill="#d3ba7a" font-size="13" font-weight="700">Top 5% begins near ${summary.top_5_cutoff_label}</text>
      <text class="axis-label" x="${width / 2}" y="${height - 18}" text-anchor="middle">Artwork age</text>
      <text class="axis-label" transform="translate(22 ${height / 2}) rotate(-90)" text-anchor="middle">Price</text>
    </svg>
  `;
}

function renderScatter(summary) {
  const label = document.getElementById("correlation-label");
  label.textContent = summary.age_price_correlation;
  if (window.d3) {
    renderScatterWithD3(summary);
  } else {
    renderScatterFallback(summary);
  }
}

function renderAgeSculptures(summary) {
  const target = document.getElementById("age-buckets");
  target.innerHTML = TIME_WALK_BUCKETS.map(bucket => {
    const artworks = bucket.artworks
      .map(
        artwork => `
          <figure class="time-art-frame">
            <img src="${escapeHtml(assetPath(artwork.src))}" alt="${escapeHtml(artwork.title)} by ${escapeHtml(artwork.artist)}" loading="lazy">
            <figcaption>
              <strong>${escapeHtml(artwork.title)}</strong>
              <span>${escapeHtml(artwork.artist)}</span>
              <span>${escapeHtml(artwork.age)}</span>
              <b>Sold for ${escapeHtml(artwork.price)}</b>
            </figcaption>
          </figure>
        `
      )
      .join("");

    return `
      <article class="time-room ${bucket.highlight ? "is-highlighted" : ""} ${bucket.climax ? "is-climax" : ""}">
        <div class="time-room-copy">
          <p class="eyebrow">${bucket.climax ? "Final time room" : "Age room"}</p>
          <h3>${escapeHtml(bucket.bucket)}</h3>
          <div class="median-note">
            <span>${escapeHtml(bucket.metricLabel)}</span>
            <strong>${escapeHtml(bucket.metric)}</strong>
          </div>
          ${bucket.climax ? '<div class="climax-annotation"><strong>149 years old.</strong><span>Sold for only $20.</span></div>' : ""}
          <p>${escapeHtml(bucket.insight)}</p>
          ${bucket.note ? `<em>${escapeHtml(bucket.note)}</em>` : ""}
        </div>
        <div class="time-artworks">${artworks}</div>
      </article>
    `;
  }).join("");
}

function populateSelect(id, values, allLabel) {
  const select = document.getElementById(id);
  select.innerHTML = [allLabel, ...values]
    .map(value => `<option value="${escapeHtml(value)}">${escapeHtml(value)}</option>`)
    .join("");
}

function archiveCard(item) {
  const image = item.image_src
    ? `<img src="${escapeHtml(item.image_src)}" alt="${escapeHtml(item.title)} by ${escapeHtml(item.artist)}" loading="lazy">`
    : `<div class="archive-placeholder"><span>${escapeHtml(item.title)}</span></div>`;
  const year = item.year_numeric || item.yearCreation || "Unknown year";
  const age = item.artwork_age == null ? "Unknown age" : `${item.artwork_age} years`;

  return `
    <article class="archive-card">
      <figure class="archive-art">${image}</figure>
      <div class="archive-label">
        <strong>${escapeHtml(item.title)}</strong>
        <span>${escapeHtml(item.artist)}</span>
        <span>${escapeHtml(year)} · ${escapeHtml(age)}</span>
        <span>${money(item.price_numeric)}</span>
        <span>${escapeHtml(item.movement)} · ${escapeHtml(item.period)}</span>
      </div>
    </article>
  `;
}

function applyArchiveFilters() {
  const search = normalizeText(document.getElementById("archive-search").value);
  const period = document.getElementById("filter-period").value;
  const movement = document.getElementById("filter-movement").value;
  const signed = document.getElementById("filter-signed").value;
  const age = document.getElementById("filter-age").value;
  const tier = document.getElementById("filter-tier").value;
  const sort = document.getElementById("archive-sort").value;

  let filtered = archiveState.all.filter(item => {
    const searchText = normalizeText(`${item.artist} ${item.title}`);
    return (
      (!search || searchText.includes(search)) &&
      (period === "All periods" || item.period === period) &&
      (movement === "All movements" || item.movement === movement) &&
      (signed === "All signatures" || item.signed_flag === signed) &&
      (age === "All ages" || item.age_bucket === age) &&
      (tier === "All tiers" || item.price_tier === tier)
    );
  });

  filtered = filtered.sort((a, b) => {
    if (sort === "lowest") return a.price_numeric - b.price_numeric;
    if (sort === "oldest") return (b.artwork_age || -1) - (a.artwork_age || -1);
    if (sort === "newest") return (a.artwork_age ?? 9999) - (b.artwork_age ?? 9999);
    return b.price_numeric - a.price_numeric;
  });

  archiveState.filtered = filtered;
  renderAuctionWall();
}

function renderAuctionWall() {
  const wall = document.getElementById("auction-wall");
  const visible = archiveState.filtered;
  wall.innerHTML = visible.map(archiveCard).join("");
  document.getElementById("archive-count").textContent =
    `${archiveState.filtered.length.toLocaleString()} artworks visible`;
}

function initArchive(artworks) {
  archiveState.all = enrichArchiveData(artworks);
  archiveState.filtered = [...archiveState.all].sort((a, b) => b.price_numeric - a.price_numeric);

  const periods = [...new Set(archiveState.all.map(item => item.period))].sort();
  const movements = [...new Set(archiveState.all.map(item => item.movement))].sort();
  const signatures = [...new Set(archiveState.all.map(item => item.signed_flag))].sort();

  populateSelect("filter-period", periods, "All periods");
  populateSelect("filter-movement", movements, "All movements");
  populateSelect("filter-signed", signatures, "All signatures");
  populateSelect("filter-age", AGE_BUCKETS.slice(1), "All ages");
  populateSelect("filter-tier", PRICE_TIERS.slice(1), "All tiers");

  [
    "archive-search",
    "filter-period",
    "filter-movement",
    "filter-signed",
    "filter-age",
    "filter-tier",
    "archive-sort"
  ].forEach(id => {
    document.getElementById(id).addEventListener("input", applyArchiveFilters);
    document.getElementById(id).addEventListener("change", applyArchiveFilters);
  });

  renderAuctionWall();
}

function getActiveSegment(id) {
  return document.querySelector(`#${id} .is-active`)?.dataset.value;
}

function setSegmentValue(groupId, value) {
  document.querySelectorAll(`#${groupId} button`).forEach(button => {
    button.classList.toggle("is-active", button.dataset.value === value);
  });
}

function curatorFilteredData() {
  const search = normalizeText(document.getElementById("curator-search").value);
  const period = document.getElementById("curator-period").value;
  const movement = document.getElementById("curator-movement").value;
  const age = document.getElementById("curator-age").value;
  const signed = document.getElementById("curator-signed").value;

  return curatorState.all.filter(item => {
    const searchText = normalizeText(`${item.artist} ${item.title}`);
    return (
      (!search || searchText.includes(search)) &&
      (period === "All periods" || item.period === period) &&
      (movement === "All movements" || item.movement === movement) &&
      (age === "All ages" || item.age_bucket === age) &&
      (signed === "All signatures" || item.signed_flag === signed)
    );
  });
}

function curatorCategoryLabel(key) {
  if (key === "period") return "Period";
  if (key === "movement") return "Movement";
  return "Age Bucket";
}

function curatorMetricLabel(metric) {
  if (metric === "median") return "median auction price";
  if (metric === "average") return "average auction price";
  return "share in top 20%";
}

function curatorInsight(rows) {
  const analyzeBy = curatorState.analyzeBy;
  const metric = curatorState.metric;
  const leader = rows[0];
  const hiddenNote = curatorState.hiddenGroupCount
    ? ` Small categories are hidden at ${curatorState.minGroupSize}+ to avoid misleading rankings.`
    : "";
  if (!leader) return `No categories match the current filters and sample-size rule.${hiddenNote}`;

  if (analyzeBy === "period" && metric === "top20_share") {
    return `${leader.label} works are disproportionately represented: ${leader.top20Count} of ${leader.count} works appear in the top 20%.${hiddenNote}`;
  }
  if (analyzeBy === "movement" && metric === "top20_share") {
    return `${leader.label} is overrepresented in the expensive tier: ${leader.top20Count} of ${leader.count} works appear in the top 20%.${hiddenNote}`;
  }
  if (analyzeBy === "age_bucket") {
    return `Age buckets do not create a clean value ladder.${hiddenNote}`;
  }
  return `${leader.label} leads by ${curatorMetricLabel(metric)} in the current view, across ${leader.count} works.${hiddenNote}`;
}

function renderCuratorChart() {
  curatorState.analyzeBy = getActiveSegment("curator-analyze");
  curatorState.metric = getActiveSegment("curator-metric");
  curatorState.minGroupSize = Number(getActiveSegment("curator-min-size") || 10);

  const data = curatorFilteredData();
  const groups = new Map();
  data.forEach(item => {
    const key = item[curatorState.analyzeBy] || "[unknown]";
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(item);
  });

  const allRows = [...groups.entries()].map(([label, items]) => {
    const prices = items.map(item => Number(item.price_numeric));
    const top20Count = items.filter(item => item.top20_flag).length;
    let value = top20Count / items.length;
    if (curatorState.metric === "median") value = median(prices);
    if (curatorState.metric === "average") value = average(prices);
    return {
      label,
      count: items.length,
      value,
      top20Count
    };
  });

  curatorState.hiddenGroupCount = allRows.filter(row => row.count < curatorState.minGroupSize).length;
  const rows = allRows
    .filter(row => row.count >= curatorState.minGroupSize)
    .sort((a, b) => b.value - a.value || b.count - a.count)
    .slice(0, 10);

  const maxValue = Math.max(...rows.map(row => row.value), 0);
  const chart = document.getElementById("curator-chart");
  document.getElementById("curator-sample-note").textContent =
    `Showing categories with at least ${curatorState.minGroupSize} artworks.`;
  chart.innerHTML = `
    <div class="curator-chart-head">
      <span>${curatorCategoryLabel(curatorState.analyzeBy)}</span>
      <span>${curatorMetricLabel(curatorState.metric)}</span>
      <span>Count</span>
    </div>
    ${rows.length ? rows.map(row => {
      const width = maxValue ? Math.max(3, (row.value / maxValue) * 100) : 0;
      const valueLabel = curatorState.metric === "top20_share"
        ? `${(row.value * 100).toFixed(1)}%`
        : money(row.value);
      const countLabel = curatorState.metric === "top20_share"
        ? `${row.top20Count} of ${row.count} works`
        : `${row.count} works`;
      return `
        <div class="curator-bar-row">
          <div class="curator-bar-label">${escapeHtml(row.label)}</div>
          <div class="curator-bar-track">
            <div class="curator-bar-fill" style="--value:${width}%"></div>
          </div>
          <div class="curator-bar-value">${valueLabel} / ${countLabel}</div>
        </div>
      `;
    }).join("") : '<div class="curator-empty">No category has enough artworks under the current filters.</div>'}
  `;
  document.getElementById("curator-insight").textContent = curatorInsight(rows);
}

function initCuratorDesk(artworks) {
  const enriched = enrichArchiveData(artworks).map((item, index) => ({
    ...item,
    row_id: index
  }));
  const top20Count = Math.max(1, Math.floor(enriched.length * 0.20));
  const top20Ids = new Set(
    [...enriched]
      .sort((a, b) => b.price_numeric - a.price_numeric)
      .slice(0, top20Count)
      .map(item => item.row_id)
  );
  curatorState.all = enriched.map(item => ({
    ...item,
    top20_flag: top20Ids.has(item.row_id)
  }));

  populateSelect("curator-period", [...new Set(curatorState.all.map(item => item.period))].sort(), "All periods");
  populateSelect("curator-movement", [...new Set(curatorState.all.map(item => item.movement))].sort(), "All movements");
  populateSelect("curator-age", AGE_BUCKETS.slice(1), "All ages");
  populateSelect("curator-signed", [...new Set(curatorState.all.map(item => item.signed_flag))].sort(), "All signatures");

  document.querySelectorAll("#curator-analyze button").forEach(button => {
    button.addEventListener("click", () => {
      setSegmentValue("curator-analyze", button.dataset.value);
      renderCuratorChart();
    });
  });
  document.querySelectorAll("#curator-metric button").forEach(button => {
    button.addEventListener("click", () => {
      setSegmentValue("curator-metric", button.dataset.value);
      renderCuratorChart();
    });
  });
  document.querySelectorAll("#curator-min-size button").forEach(button => {
    button.addEventListener("click", () => {
      setSegmentValue("curator-min-size", button.dataset.value);
      renderCuratorChart();
    });
  });
  [
    "curator-period",
    "curator-movement",
    "curator-age",
    "curator-signed",
    "curator-search"
  ].forEach(id => {
    document.getElementById(id).addEventListener("input", renderCuratorChart);
    document.getElementById(id).addEventListener("change", renderCuratorChart);
  });

  renderCuratorChart();
}

function renderConcentration(summary) {
  const target = document.getElementById("concentration-visual");
  const top20 = summary.price_concentration.find(item => item.group === "Top 20%");
  const topShare = top20.share;
  const remainingShare = 100 - topShare;

  target.innerHTML = `
    <div class="value-bars" aria-label="Top 20 percent artworks hold 80.7 percent of value">
      <div class="value-bar-row">
        <div class="value-bar-label">Top 20% artworks</div>
        <div class="value-bar-track">
          <div class="value-bar-fill value-bar-fill--gold" style="--value:${topShare}%">
            <span>${topShare.toFixed(1)}%</span>
          </div>
        </div>
        <div class="value-bar-detail">
          <strong>Top 20%</strong>
          <span>150 artworks</span>
          <span>$680-$995</span>
        </div>
      </div>
      <div class="value-bar-row">
        <div class="value-bar-label">Remaining 80%</div>
        <div class="value-bar-track">
          <div class="value-bar-fill value-bar-fill--gray" style="--value:${remainingShare}%">
            <span>${remainingShare.toFixed(1)}%</span>
          </div>
        </div>
        <div class="value-bar-detail">
          <strong>Bottom 80%</strong>
          <span>600 artworks</span>
          <span>$1-$679</span>
        </div>
      </div>
    </div>
    <div class="attention-statement">
      <div class="attention-number">${top20.share.toFixed(1)}%</div>
      <p class="attention-copy">of all auction value is held by just 150 artworks.</p>
      <p class="attention-copy attention-line">Most artworks exist.<br>A few artworks dominate.</p>
    </div>
  `;
}

function init() {
  const storyData = getStoryData();
  if (!storyData) return;

  const { summary } = storyData;
  renderScatter(summary);
  renderAgeSculptures(summary);
  initCuratorDesk(storyData.artworks || []);
  initArchive(storyData.artworks || []);
  renderConcentration(summary);
  revealOnScroll();
  updateParallax();

  window.addEventListener("scroll", updateParallax, { passive: true });
  window.addEventListener("resize", () => {
    renderScatter(summary);
    updateParallax();
  });
}

document.addEventListener("DOMContentLoaded", init);
