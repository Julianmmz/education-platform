const trigger = document.getElementById('userMenuTrigger');
const dropdown = document.getElementById('userDropdown');

if (trigger && dropdown) {
  trigger.addEventListener('click', (e) => {
    e.stopPropagation();
    dropdown.classList.toggle('open');
  });

  document.addEventListener('click', () => dropdown.classList.remove('open'));
}
