const tg = window.Telegram.WebApp;
tg.expand();

// 1. Берем ID из URL (бот передает его в ссылке)
const urlParams = new URLSearchParams(window.location.search);
let userId = urlParams.get('user_id');

// 2. Если в URL нет, пробуем взять из Telegram
if (!userId && tg.initDataUnsafe?.user?.id) {
    userId = tg.initDataUnsafe.user.id;
}

console.log("ID пользователя:", userId);

if (userId) {
    document.getElementById('user-name').textContent = `ID: ${userId}`;
    
    // 3. Стучимся на Render
    fetch(`https://ckp2p.onrender.com/api/user?user_id=${userId}`)
        .then(res => res.json())
        .then(data => {
            if (data.status === 'not_found') {
                document.getElementById('user-status').textContent = "Нажми /start в боте";
                return;
            }
            
            const statusText = document.getElementById('user-status');
            if (data.status === 'active') {
                statusText.textContent = `Тариф: ${data.tariff.toUpperCase()}`;
                statusText.style.color = "var(--success)";
                
                document.getElementById('progress-fill').style.width = `${data.progress}%`;
                document.getElementById('progress-percent').textContent = `${data.progress}%`;
                
                document.querySelectorAll('#tab-lessons .glass-card').forEach((card, i) => {
                    if (i < 2) {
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
            document.getElementById('user-status').textContent = "Сервер спит, подожди 30 сек";
        });
} else {
    document.getElementById('user-name').textContent = "Гость";
    document.getElementById('user-status').textContent = "Открой через бота";
}

function openTab(tabName, btn) {
    document.querySelectorAll('.tab-content').forEach(el => el.classList.remove('active'));
    document.querySelectorAll('.tab').forEach(el => el.classList.remove('active'));
    document.getElementById(`tab-${tabName}`).classList.add('active');
    btn.classList.add('active');
}

function contactCurator() {
    tg.showAlert("Тут будет чат с куратором");
}
