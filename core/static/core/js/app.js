async function sendRequest(url, values) {
    const token = document.querySelector('#csrf-form input').value;
    const response = await fetch(url, {
        method: 'POST',
        headers: {'X-CSRFToken': token, 'Accept': 'application/json'},
        body: new URLSearchParams(values)
    });
    if (!response.headers.get('content-type')?.includes('application/json')) {
        throw new Error('Не удалось выполнить запрос. Обновите страницу и попробуйте снова.');
    }
    const data = await response.json();
    if (!response.ok) {
        throw new Error(data.error || 'Не удалось сохранить изменения.');
    }
    return data;
}

for (const vote of document.querySelectorAll('.vote')) {
    const buttons = vote.querySelectorAll('button');
    const error = vote.nextElementSibling;
    for (const button of buttons) {
        button.addEventListener('click', async function () {
            error.textContent = '';
            for (const current of buttons) current.disabled = true;
            try {
                const data = await sendRequest(vote.dataset.url, {value: button.dataset.vote});
                vote.querySelector('output').value = data.rating;
                for (const current of buttons) {
                    current.setAttribute('aria-pressed', Number(current.dataset.vote) === data.selected);
                }
            } catch (problem) {
                error.textContent = problem.message;
            } finally {
                for (const current of buttons) current.disabled = false;
            }
        });
    }
}

const answerBoxes = document.querySelectorAll('.correct input');
for (const checkbox of answerBoxes) {
    checkbox.addEventListener('change', async function () {
        const previous = !checkbox.checked;
        for (const current of answerBoxes) current.disabled = true;
        try {
            const data = await sendRequest(checkbox.dataset.url, {
                question_id: checkbox.dataset.question,
                answer_id: checkbox.dataset.answer
            });
            for (const current of answerBoxes) {
                current.checked = Number(current.dataset.answer) === data.answer_id;
            }
        } catch (problem) {
            checkbox.checked = previous;
            alert(problem.message);
        } finally {
            for (const current of answerBoxes) current.disabled = false;
        }
    });
}


const searchForm = document.querySelector('.search');
const searchInput = searchForm.querySelector('input');
const suggestions = document.querySelector('#suggestions');
let searchTimer;
let searchRequest;
searchInput.addEventListener('input', function () {
    clearTimeout(searchTimer);
    searchRequest?.abort();
    suggestions.replaceChildren();
    suggestions.hidden = true;
    if (!searchInput.value.trim()) return;
    searchTimer = setTimeout(async function () {
        searchRequest = new AbortController();
        try {
            const response = await fetch(searchForm.dataset.url + '?q=' + encodeURIComponent(searchInput.value), {signal: searchRequest.signal});
            if (!response.ok) return;
            const data = await response.json();
            for (const result of data.results) {
                const link = document.createElement('a');
                link.href = result.url;
                link.textContent = result.title;
                suggestions.append(link);
            }
            suggestions.hidden = data.results.length === 0;
        } catch (problem) {
            if (problem.name !== 'AbortError') suggestions.hidden = true;
        }
    }, 300);
});
document.addEventListener('click', function (event) {
    if (!searchForm.contains(event.target)) suggestions.hidden = true;
});
