// GrowthOS — Main JS

// Auto-dismiss flash messages after 5s
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.flash').forEach(el => {
    setTimeout(() => {
      el.style.transition = 'opacity 0.4s ease';
      el.style.opacity = '0';
      setTimeout(() => el.remove(), 400);
    }, 5000);
  });

  // Set all date inputs to today if empty
  document.querySelectorAll('input[type="date"]').forEach(input => {
    if (!input.value) {
      input.value = new Date().toISOString().split('T')[0];
    }
  });
});

// Toggle add-mission form
function toggleAddMission() {
  const form = document.getElementById('add-mission-form');
  if (form) form.classList.toggle('hidden');
}
