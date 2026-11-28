function stepQuantity(inputId, delta, maxStock) {
  const el = document.getElementById(inputId);
  if (!el) return;
  let val = parseInt(el.value || "1", 10) + delta;
  if (val < 1) val = 1;
  if (maxStock && val > maxStock) val = maxStock;
  el.value = val;
}
