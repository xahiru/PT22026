const toolbar = document.querySelector('.filters');
if (toolbar) {
    const rows = [...document.querySelectorAll('tbody tr')];
    const query = document.querySelector('#query');
    const program = document.querySelector('#filter');
    const reset = document.querySelector('#reset');
    const count = document.querySelector('#count');

    function update() {
        const term = query.value.trim().toLowerCase();
        let shown = 0;
        for (const row of rows) {
            const fields = row.cells[0].innerText + ' ' + row.cells[1].innerText;
            row.hidden = !fields.toLowerCase().includes(term)
                || (program.value !== '' && row.dataset.program !== program.value);
            if (!row.hidden) shown++;
        }
        count.textContent = shown ? 'Showing ' + shown + ' of ' + rows.length : 'No matching students.';
        reset.hidden = !(term || program.value);
    }

    if (rows.length) {
        toolbar.hidden = false;
        query.addEventListener('input', update);
        program.addEventListener('change', update);
        reset.addEventListener('click', () => {
            query.value = program.value = '';
            update();
            query.focus();
        });
        update();
    }
}
