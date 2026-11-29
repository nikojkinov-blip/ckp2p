const tg = window.Telegram.WebApp;
tg.expand();

// Получаем данные пользователя из Телеграма
const user = tg.initDataUnsafe?.user;

if (user) {
    document.getElementById('user-name').textContent = `${user.first_name}`;
    
    // Запрашиваем данные у бота на Render
    fetch(`https://ckp2p.onrender.com/api/user?user_id=${user.id}`)
        .then(res => res.json())
        .then(data => {
            if (data.status === 'not_found') {
                document.getElementById('user-status').textContent = "Нет в базе";
                return;
            }
            
            // Обновляем статус
            const statusText = document.getElementById('user-status');
            if (data.status === 'active') {
                statusText.textContent = `Тариф: ${data.tariff.toUpperCase()}`;
                statusText.style.color = "var(--success)";
                
                // Заполняем прогресс
                document.getElementById('progress-fill').style.width = `${data.progress}%`;
                document.getElementById('progress-percent').textContent = `${data.progress}%`;
                
                // Открываем модули
                document.querySelectorAll('#tab-lessons .glass-card').forEach((card, i) => {
                    if (i < 2) { // Пока открываем только 2 модуля
                        card.classList.remove('locked');
                        card.querySelector('.icon').textContent = '📖';
                    }
                });
            } else {
                statusText.textContent = "Ожидает оплаты";
                statusText.style.color = "var(--danger)";
            }
        })
        .catch(err => {
            console.error("Ошибка API:", err);
            document.getElementById('user-status').textContent = "Ошибка сервера (API выключен)";
        });
} else {
    document.getElementById('user-name').textContent = "Гость";
    document.getElementById('user-status').textContent = "Нет данных";
}

// Логика переключения вкладок
function openTab(tabName, btn) {
    document.querySelectorAll('.tab-content').forEach(el => el.classList.remove('active'));
    document.querySelectorAll('.tab').forEach(el => el.classList.remove('active'));
    document.getElementById(`tab-${tabName}`).classList.add('active');
    btn.classList.add('active');
}

// Связь с куратором (пока заглушка)
function contactCurator() {
    tg.showAlert("Тут будет чат с куратором");
}