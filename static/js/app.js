document.querySelectorAll("form[data-konfirmasi]").forEach((form) => {
  form.addEventListener("submit", (e) => {
    if (!confirm(form.dataset.konfirmasi)) e.preventDefault();
  });
});

const kanvas = document.getElementById("grafik");
if (kanvas && window.Chart) {
  const g = JSON.parse(kanvas.dataset.isi);
  Chart.defaults.color = "#e6eef2";
  new Chart(kanvas, {
    type: "bar",
    data: {
      labels: g.label,
      datasets: [
        { label: "Pemasukan", data: g.masuk, backgroundColor: "#5fd3a6" },
        { label: "Pengeluaran", data: g.keluar, backgroundColor: "#ff8b7b" },
      ],
    },
    options: { maintainAspectRatio: false },
  });
}
