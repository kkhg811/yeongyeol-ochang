// Keep the visitor's selection entirely in the current document.
(() => {
  const group = document.querySelector('.acc-check');
  if (!group) return;
  const inputs = [...group.querySelectorAll('input[type="checkbox"]')];
  const output = group.querySelector('.acc-output');
  const message = output.querySelector('p');
  const clear = group.querySelector('.acc-clear');

  function update() {
    const topics = inputs.filter(item => item.checked).map(item => item.value);
    clear.disabled = !topics.length;
    message.textContent = topics.length
      ? [topics.length + '개 선택', ...topics].join(' · ')
      : '위에서 항목을 선택하면 이곳에 진료 메모가 나타납니다.';
  }

  function reset() {
    inputs.forEach(item => { item.checked = false; });
    update();
  }

  group.addEventListener('change', update);
  clear.addEventListener('click', () => {
    reset();
    inputs[0].focus();
  });
  window.addEventListener('pageshow', reset);
  reset();
  output.hidden = false;
})();
