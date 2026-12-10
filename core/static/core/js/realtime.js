const answerList = document.querySelector('#answer-list');
const connection = new Centrifuge(answerList.dataset.websocket, {
    getToken: async function () {
        const response = await fetch(answerList.dataset.tokenUrl);
        if (!response.ok) throw new Error('Не удалось подключиться к обновлениям.');
        return (await response.json()).token;
    }
});
const subscription = connection.newSubscription(answerList.dataset.channel);
subscription.on('publication', function (event) {
    const answer = event.data;
    if (document.getElementById('answer-' + answer.id)) return;
    document.querySelector('#answers h2').textContent = 'Ответов: ' + answer.count;
    if (answerList.dataset.page !== '1') {
        document.querySelector('#new-answer-notice').hidden = false;
        return;
    }
    document.querySelector('#no-answers')?.remove();
    const card = document.createElement('article');
    card.id = 'answer-' + answer.id;
    card.className = 'question-card answer';
    const avatar = document.createElement('img');
    avatar.className = 'avatar';
    avatar.src = answer.avatar;
    avatar.alt = answer.author;
    avatar.width = 56;
    avatar.height = 56;
    const content = document.createElement('div');
    const text = document.createElement('p');
    text.textContent = answer.text;
    const author = document.createElement('p');
    author.className = 'meta';
    author.textContent = answer.author + ' · ' + new Date(answer.created_at).toLocaleString('ru-RU');
    content.append(text, author);
    card.append(avatar, content);
    answerList.prepend(card);
});
subscription.subscribe();
connection.connect();
