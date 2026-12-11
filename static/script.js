const form = document.getElementById("shorten-form");
const urlInput = document.getElementById("url-input");
const errorBox = document.getElementById("error-box");
const resultBox = document.getElementById("result-box");
const shortLink = document.getElementById("short-link");
const copyBtn = document.getElementById("copy-btn");
const emptyState = document.getElementById("empty-state");
const linksTable = document.getElementById("links-table");
const linksBody = document.getElementById("links-body");

async function loadLinks() {
  const res = await fetch("/api/links");
  const { links = [] } = await res.json();

  linksBody.replaceChildren();
  emptyState.classList.toggle("hidden", links.length > 0);
  linksTable.classList.toggle("hidden", links.length === 0);

  for (const item of links) {
    const tr = document.createElement("tr");

    const codeTd = document.createElement("td");
    const link = document.createElement("a");
    link.href = `/${item.short_code}`;
    link.textContent = item.short_code;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    link.addEventListener("click", () => setTimeout(loadLinks, 400));
    codeTd.appendChild(link);

    const urlTd = document.createElement("td");
    const span = document.createElement("span");
    span.className = "orig-url";
    span.textContent = item.original_url;
    urlTd.appendChild(span);

    const clicksTd = document.createElement("td");
    clicksTd.className = "num";
    const pill = document.createElement("span");
    pill.className = "click-pill";
    pill.textContent = String(item.clicks);
    clicksTd.appendChild(pill);

    tr.append(codeTd, urlTd, clicksTd);
    linksBody.appendChild(tr);
  }
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  errorBox.classList.add("hidden");

  const res = await fetch("/api/shorten", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url: urlInput.value }),
  });

  const data = await res.json();
  if (!res.ok) {
    errorBox.textContent = data.error || "Something went wrong.";
    errorBox.classList.remove("hidden");
    return;
  }

  shortLink.href = `/${data.short_code}`;
  shortLink.textContent = data.short_code;
  resultBox.classList.remove("hidden");
  urlInput.value = "";
  loadLinks();
});

copyBtn.addEventListener("click", async () => {
  const code = shortLink.textContent;
  if (!code) return;
  await navigator.clipboard.writeText(`${window.location.origin}/${code}`);
  copyBtn.textContent = "Copied ✓";
  setTimeout(() => (copyBtn.textContent = "Copy"), 1200);
});

loadLinks();
