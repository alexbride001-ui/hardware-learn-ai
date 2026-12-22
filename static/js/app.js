document.querySelectorAll('.option').forEach(option => {
  option.addEventListener('click', () => {
    const group = option.closest('.option-list');
    group.querySelectorAll('.option').forEach(item => item.classList.remove('selected'));
    option.classList.add('selected');
  });
});
