document.getElementById('year').textContent = new Date().getFullYear();
document.getElementById('form').addEventListener('submit', (e) => {
  e.preventDefault();
  const name = document.getElementById('name').value;
  document.getElementById('status').textContent = `Thank you, ${name}! (Demo form: nothing is sent.)`;
  e.target.reset();
});
