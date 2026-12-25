const filterForm = document.querySelector("#filters");
const productGrid = document.querySelector("#product-grid");
const statusLine = document.querySelector("#status");
const categorySelect = document.querySelector("#category");
const sortSelect = document.querySelector("#sort");
const dialog = document.querySelector("#price-dialog");

function addTextElement(parent, tagName, text, className = "") {
  const element = document.createElement(tagName);
  element.textContent = text;
  if (className) element.className = className;
  parent.append(element);
  return element;
}

function makeProductCard(product) {
  const card = document.createElement("article");
  card.className = "product-card";
  addTextElement(card, "p", product.category, "product-category");
  addTextElement(card, "h3", product.name);
  addTextElement(card, "p", `${product.seller_name} · ${product.variant}`);
  addTextElement(card, "p", `৳${product.price_bdt.toLocaleString()} BDT`, "product-price");
  addTextElement(card, "p", product.description);

  const meta = document.createElement("div");
  meta.className = "product-meta";
  addTextElement(meta, "span", `★ ${Number(product.rating).toFixed(1)}`);
  addTextElement(meta, "span", product.stock_quantity > 0 ? `${product.stock_quantity} in stock` : "Out of stock");
  card.append(meta);

  const historyButton = document.createElement("button");
  historyButton.type = "button";
  historyButton.className = "history-button";
  historyButton.textContent = "See FairPrice history";
  historyButton.addEventListener("click", () => showPriceHistory(product.id));
  card.append(historyButton);
  return card;
}

async function loadProducts(event) {
  event?.preventDefault();
  const values = new FormData(filterForm);
  const params = new URLSearchParams();
  for (const key of ["search", "category", "min_price", "max_price", "min_rating"]) {
    const value = String(values.get(key) ?? "").trim();
    if (value) params.set(key, value);
  }
  if (document.querySelector("#in-stock").checked) params.set("in_stock_only", "true");
  params.set("sort", sortSelect.value);

  statusLine.textContent = "Loading catalog…";
  productGrid.replaceChildren();
  try {
    const response = await fetch(`/api/products?${params.toString()}`);
    if (!response.ok) throw new Error("Catalog request failed.");
    const products = await response.json();
    const categories = [...new Set(products.map((product) => product.category))].sort();
    const selectedCategory = categorySelect.value;
    categorySelect.replaceChildren(new Option("All categories", ""));
    for (const category of categories) categorySelect.add(new Option(category, category));
    if ([...categorySelect.options].some((option) => option.value === selectedCategory)) categorySelect.value = selectedCategory;

    if (products.length === 0) {
      statusLine.textContent = "No listings match these filters.";
      return;
    }
    statusLine.textContent = `${products.length} listing${products.length === 1 ? "" : "s"} found`;
    productGrid.append(...products.map(makeProductCard));
  } catch (error) {
    statusLine.textContent = "The catalog could not be loaded. Start the NeedWise server and try again.";
  }
}

async function showPriceHistory(productId) {
  document.querySelector("#dialog-title").textContent = "FairPrice history";
  document.querySelector("#dialog-note").textContent = "Loading illustrative sample history…";
  document.querySelector("#price-summary").textContent = "";
  document.querySelector("#history-rows").replaceChildren();
  dialog.showModal();
  try {
    const response = await fetch(`/api/products/${productId}/price-history`);
    if (!response.ok) throw new Error("Price history request failed.");
    const history = await response.json();
    document.querySelector("#dialog-title").textContent = `${history.product_name} · ${history.variant}`;
    document.querySelector("#dialog-note").textContent = `${history.data_label}. Same seller and product variant. ${history.observation_count} recorded observation${history.observation_count === 1 ? "" : "s"} in the last 30 days.`;
    const medianText = history.median_30_day_bdt === null
      ? "No matching history is available."
      : `Current price: ৳${history.current_price_bdt.toLocaleString()} BDT · 30-day median: ৳${history.median_30_day_bdt.toLocaleString()} BDT`;
    document.querySelector("#price-summary").textContent = medianText;
    const rows = document.querySelector("#history-rows");
    for (const observation of history.observations) {
      const row = document.createElement("tr");
      addTextElement(row, "td", observation.observed_on);
      addTextElement(row, "td", `৳${observation.price_bdt.toLocaleString()} BDT`);
      rows.append(row);
    }
  } catch (error) {
    document.querySelector("#dialog-note").textContent = "Price history could not be loaded. Please try again.";
  }
}

filterForm.addEventListener("submit", loadProducts);
categorySelect.addEventListener("change", loadProducts);
sortSelect.addEventListener("change", loadProducts);
document.querySelector("#clear-filters").addEventListener("click", () => {
  filterForm.reset();
  sortSelect.value = "price_asc";
  loadProducts();
});
document.querySelector("#close-dialog").addEventListener("click", () => dialog.close());

loadProducts();
