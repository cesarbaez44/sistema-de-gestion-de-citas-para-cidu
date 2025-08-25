const monthNames = [
  "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
  "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"
];

const dayNames = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"];

const calendarHeader = document.querySelector(".calendar-header");
const calendarGrid = document.querySelector(".calendar-grid");

let currentDate = new Date();
let currentMonth = currentDate.getMonth();
let currentYear = currentDate.getFullYear();

function renderCalendar(month, year) {
  calendarHeader.innerHTML = `<span>${monthNames[month]}</span><span>${year}</span>`;
  calendarGrid.innerHTML = "";

  // Encabezados de días
  dayNames.forEach((day, index) => {
    const dayTitle = document.createElement("div");
    dayTitle.classList.add("day-title");
    if (index === 5 || index === 6) dayTitle.classList.add("pink");
    dayTitle.textContent = day;
    calendarGrid.appendChild(dayTitle);
  });

  const firstDay = new Date(year, month, 1).getDay();
  const offset = firstDay === 0 ? 6 : firstDay - 1;
  const daysInMonth = new Date(year, month + 1, 0).getDate();

  // Celdas vacías antes del primer día
  for (let i = 0; i < offset; i++) {
    const empty = document.createElement("div");
    empty.classList.add("day");
    calendarGrid.appendChild(empty);
  }

  // Días del mes
  for (let day = 1; day <= daysInMonth; day++) {
    const dayElement = document.createElement("div");
    dayElement.classList.add("day");

    // Fecha actual del día
    const fechaStr = `${year}-${String(month + 1).padStart(2, "0")}-${String(day).padStart(2, "0")}`;
    const numCitas = citasPorDia[fechaStr] || 0;

    // Calcular día de la semana (0 = Lunes ... 6 = Domingo)
    const weekday = (offset + day - 1) % 7;

    if (weekday === 5 || weekday === 6) {
      // Sábado o domingo → color rosa/rojo y sin link
      dayElement.style.backgroundColor = "#ff8f8f";
      const span = document.createElement("span");
      span.textContent = day;
      span.style.color = "red"; // gris para que se note que no es clickeable
      dayElement.appendChild(span);
    } else {
      // Colores de semáforo SOLO si no es fin de semana
      if (numCitas >= 0 && numCitas <= 2) {
        dayElement.style.backgroundColor = "#b4eeabff"; // Verde
      } else if (numCitas >= 3 && numCitas <= 5) {
        dayElement.style.backgroundColor = "#fff386ff"; // Amarillo
      } else if (numCitas >= 6) {
        dayElement.style.backgroundColor = "#ff4a4aff"; // Rojo
      }

      // Enlace para ir a la página de citas del día
      const link = document.createElement("a");
      link.href = `/consultarcitas?fecha=${fechaStr}`;
      link.textContent = day;
      link.style.textDecoration = "none";
      link.style.color = "inherit";

      // Marcar día especial (ejemplo 25)
      if (day === 25) {
        dayElement.style.backgroundColor = "#ff9100ff"; // Naranja
      }

      dayElement.appendChild(link);
    }

    calendarGrid.appendChild(dayElement);
  }
}

document.addEventListener("DOMContentLoaded", () => {
  renderCalendar(currentMonth, currentYear);

  const nav = document.createElement("div");
  nav.style.display = "flex";
  nav.style.justifyContent = "center";
  nav.style.gap = "2rem";
  nav.style.marginTop = "1rem";

  const prevBtn = document.createElement("button");
  prevBtn.textContent = "◀ Mes anterior";
  prevBtn.onclick = () => {
    currentMonth--;
    if (currentMonth < 0) {
      currentMonth = 11;
      currentYear--;
    }
    renderCalendar(currentMonth, currentYear);
  };

  const nextBtn = document.createElement("button");
  nextBtn.textContent = "Mes siguiente ▶";
  nextBtn.onclick = () => {
    currentMonth++;
    if (currentMonth > 11) {
      currentMonth = 0;
      currentYear++;
    }
    renderCalendar(currentMonth, currentYear);
  };

  nav.appendChild(prevBtn);
  nav.appendChild(nextBtn);

  const calendarSection = document.querySelector(".calendar-section");
  calendarSection.appendChild(nav);
});
