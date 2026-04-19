// ===== TOAST AUTO-DISMISS =====
setTimeout(() => {
  document.querySelectorAll('.toast').forEach(t => t.remove());
}, 3500);

// ===== SIDEBAR TOGGLE =====
function toggleSidebar() {
  document.getElementById('sidebar')?.classList.toggle('open');
}

document.addEventListener('click', function(e) {
  const sidebar = document.getElementById('sidebar');
  const btn = document.querySelector('.menu-btn');
  if (sidebar && sidebar.classList.contains('open') &&
      !sidebar.contains(e.target) && btn && !btn.contains(e.target)) {
    sidebar.classList.remove('open');
  }
});
