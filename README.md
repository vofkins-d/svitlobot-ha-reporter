# SvitloBot Reporter

![SvitloBot Reporter — Grid power monitoring for Home Assistant](docs/svitlobot-banner.jpg)

[![Latest release](https://img.shields.io/github/v/release/vofkins-d/svitlobot-ha-reporter?label=release)](https://github.com/vofkins-d/svitlobot-ha-reporter/releases/latest)
[![License MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Home Assistant integration](https://img.shields.io/badge/Home_Assistant-Integration-41BDF5)](https://www.home-assistant.io/)

[Українська](#українська) · [English](#english)

## Українська

SvitloBot Reporter — це застосунок для Home Assistant, який визначає стан електропостачання за доступністю пристроїв і передає його у [СвітлоБот](https://svitlobot.in.ua/). Для моніторингу достатньо одного пристрою, наприклад смарт-розетки.

Це незалежна неофіційна інтеграція. Команда СвітлоБота не бере участі в її розробці. Перед підключенням ознайомтеся з [правилами для власників каналів](https://svitlobot.in.ua/rules).

> [!IMPORTANT]
> **Не імітуйте відключення в каналі з підписниками.** Якщо всі вибрані пристрої стануть недоступними, Reporter може одразу надіслати сигнал про відключення. Для перевірки без реальних повідомлень скористайтеся локальними тестами нижче.

### Як вибрати пристрої

Виберіть від 1 до 5 пристроїв на одній лінії живлення, по одній сутності від кожного. Кожна сутність має переходити в `unavailable`, коли зникає напруга. Перевірте її історію за час реального відключення та поточний стан у **Інструменти розробника → Стани**.

- **Підійде** смарт-розетка без резервного живлення. Стан `off` означає, що реле вимкнене, але сама розетка доступна. Reporter вважає, що світло є.
- **Уникайте** ламп із настінним вимикачем, пристроїв, які залишаються онлайн завдяки акумулятору чи ДБЖ, і сутностей, які зберігають останнє значення після втрати зв’язку.
- **Для Zigbee2MQTT** перевірте, чи ввімкнено перевірку доступності пристроїв. Від її налаштувань залежить, коли Home Assistant помітить втрату зв’язку. Збій спільного шлюзу може виглядати як відключення світла.

Щоб Reporter міг повідомити про зникнення світла, Home Assistant, роутер, термінал провайдера й потрібні шлюзи мають продовжувати працювати від резервного живлення. Контрольовані пристрої підключайте безпосередньо до мережі, яку перевіряєте.

### Встановлення та налаштування

1. У **Налаштування → Marketplace → Add from link** введіть `vofkins-d/svitlobot-ha-reporter`. Якщо з’явиться запит, підключіть GitHub.
2. Додайте репозиторій, відкрийте **SvitloBot Reporter** і натисніть **Install**. Якщо форма не відкрилася автоматично, знайдіть інтеграцію в **Налаштування → Пристрої та служби → Додати інтеграцію**.
3. Відкрийте [@SvitloUkraineBot](https://telegram.me/SvitloUkraineBot) у Telegram. Для нового каналу натисніть **🔑 Створити свого СвітлоБота** й завершіть реєстрацію. Для наявного каналу відкрийте **📊 Статус розгорнутий** і скопіюйте **Ключ каналу**.
4. Введіть ключ і виберіть пристрої. Надсилання починається автоматично. Якщо переходите з телефона, призупиніть надсилання на ньому, щоб уникнути суперечливих сигналів і зайвих запитів.
5. Перевірте, чи з’явився **Home Assistant** у розгорнутому статусі каналу після першого успішного `channelPing`.

Щоб змінити ключ або пристрої, виберіть **Переналаштувати** в меню інтеграції. Іконка ока показує збережений ключ. Якщо залишити поле порожнім, попередній ключ збережеться.

**Тримайте ключ у таємниці.** Він зберігається в конфігурації Home Assistant. Приховуйте його на скриншотах, у журналах і посиланнях. Не публікуйте конфігурацію або резервні копії. Якщо ключ став відомий стороннім, зверніться до [@SvitloBotAdmin](https://t.me/SvitloBotAdmin).

Після оновлення інтеграції через Marketplace перезапустіть Home Assistant Core. Попереднє налаштування затримки більше не використовується.

### Як визначається статус

| Стан вибраних сутностей | Grid power | Дія за ввімкненого надсилання |
| --- | --- | --- |
| Хоча б одна має відомий стан, зокрема `on`, `off`, `idle` або `docked` | `on` | `channelPing` при відновленні й далі приблизно щохвилини |
| Усі мають стан `unavailable` | `off` | Одразу ініціюється `channelPingOff`. Після прийняття сигналу повторні запити припиняються |
| Немає доступних сутностей, а хоча б одна має стан `unknown`, відсутня або відновлена з кешу | `unknown` | Reporter чекає на достовірний стан і призупиняє запити |

Локальний статус змінюється одразу за подіями Home Assistant. Reporter надсилає запити по черзі, з інтервалом щонайменше 60 секунд між запитами одного типу, і враховує `Retry-After` у секундах. Кожні 5 секунд він перевіряє, чи вже можна передати актуальний стан. Перезапуск інтеграції скидає локальні таймери.

### Як призупинити надсилання

У розділі **Керування** вимкніть **Надсилання статусу**. Обидва типи запитів зупиняться, а локальний моніторинг продовжиться. Перемикач за замовчуванням увімкнений і зберігає стан після перезапуску. Після ввімкнення Reporter передасть актуальний стан, щойно дозволять ліміти API.

Якщо жоден пристрій не надсилає пінгів через паузу, втрату інтернету чи зупинку Home Assistant, СвітлоБот може оголосити відключення приблизно через 4–5 хвилин після останнього успішного пінгу.

### Сутності для автоматизацій

| Початковий Entity ID | Призначення |
| --- | --- |
| `switch.svitlobot_reporter_status_reporting` | Надсилання статусу. `on` — увімкнено, `off` — на паузі |
| `binary_sensor.svitlobot_reporter_grid_power` | Локальний стан живлення для автоматизацій, незалежний від відповіді сервера |
| `sensor.svitlobot_reporter_available_devices` | Кількість доступних пристроїв. Атрибут `total_devices` містить загальну кількість вибраних пристроїв |
| `sensor.svitlobot_reporter_last_successful_ping` | Час останньої відповіді HTTP 200 або 202 від запуску інтеграції. Атрибути `action` і `http_status` містять тип запиту й код відповіді |

### Перевірка й журнал

1. У **Налаштування → Пристрої та служби → SvitloBot Reporter** увімкніть журнал налагодження (**Enable debug logging**).
2. У **Налаштування → Система → Журнали** виберіть **Home Assistant Core → Show raw logs**. Знайдіть `svitlobot_reporter`.
3. `Sending channelPing` означає спробу запиту. HTTP 200 означає успіх, HTTP 202 — запит прийнято в чергу. Якщо бачите HTTP 429, перевірте в розгорнутому статусі каналу, чи той самий ключ використовують інші пристрої.
4. Під час реального відключення звірте **Grid power**, запис `channelPingOff` і статус каналу. Після перевірки вимкніть журнал налагодження.

### Для розробників

Запустіть тести з кореня репозиторію. Вони моделюють зміни станів локально, без установленого Home Assistant і без запитів до СвітлоБота.

```sh
python3 -m unittest discover -s tests
```

[Офіційний опис API](https://svitlobot.in.ua/faq#faq-20) · [ESPHome-проєкт, що надихнув на інтеграцію](https://github.com/andrewjswan/svitlobot)

---

## English

SvitloBot Reporter is a Home Assistant app that uses device availability to determine whether grid power is on and reports the status to [SvitloBot](https://svitlobot.in.ua/). You only need one device, such as a smart plug, to monitor grid power.

This is an independent, unofficial integration developed separately from the SvitloBot team. Before connecting a channel, read the [rules for channel owners](https://svitlobot.in.ua/rules) (in Ukrainian).

> [!IMPORTANT]
> **Do not simulate outages on a channel with subscribers.** If all monitored devices become unavailable, Reporter may immediately send an outage signal. Use the local tests below to check the logic without sending real notifications.

### Choosing devices

Select 1–5 devices on the same power circuit, one entity per device. Each entity must become `unavailable` when grid power fails. Check its history during a real outage and its current state in **Developer Tools → States**.

- **A good choice** is a smart plug without backup power. An `off` state means the relay is off but the plug is still reachable. Reporter treats this as grid power being available.
- **Avoid** bulbs controlled by wall switches, devices that stay online on battery or UPS power, and entities that keep their last value after losing contact.
- **For Zigbee2MQTT**, check that device availability checks are enabled. Their settings affect how quickly Home Assistant detects a lost connection. A shared gateway failure can look like a power outage.

To send an outage signal, Home Assistant, your router, the ISP terminal and any required gateways need backup power. Connect the monitored devices directly to the grid supply you want to check.

### Installation and setup

1. Go to **Settings → Marketplace → Add from link** and enter `vofkins-d/svitlobot-ha-reporter`. Connect GitHub if prompted.
2. Add the repository, open **SvitloBot Reporter** and select **Install**. If setup does not open automatically, find the integration under **Settings → Devices & services → Add integration**.
3. Open [@SvitloUkraineBot](https://telegram.me/SvitloUkraineBot) in Telegram. For a new channel, select **🔑 Створити свого СвітлоБота** (Create your own SvitloBot) and complete registration. For an existing channel, open **📊 Статус розгорнутий** (Detailed status) and copy **Ключ каналу** (Channel key).
4. Enter the key and select your devices. Reporting starts automatically. If you are switching from a phone, pause reporting on the phone to avoid conflicting signals and extra requests.
5. After the first successful `channelPing`, check that **Home Assistant** appears in the channel’s detailed status.

To change the key or devices, select **Reconfigure** from the integration menu. Select the eye icon to view the saved key. Leaving the field blank keeps the existing key.

**Keep your key private.** Home Assistant stores it in its configuration. Hide it in screenshots, logs and links. Do not publish configuration files or backups. If someone else obtains your key, contact [@SvitloBotAdmin](https://t.me/SvitloBotAdmin).

After updating the integration through Marketplace, restart Home Assistant Core. The previous outage delay setting is ignored.

### How reporting works

| Selected entity states | Grid power | Action when reporting is enabled |
| --- | --- | --- |
| At least one has a known state, including `on`, `off`, `idle` or `docked` | `on` | Send `channelPing` when power returns and about once a minute thereafter |
| All are `unavailable` | `off` | Trigger `channelPingOff` immediately. Stop repeating the request once accepted |
| None are available and at least one is `unknown`, missing or restored from cache | `unknown` | Pause requests until a reliable state is available |

Local status updates immediately when Home Assistant reports a change. Reporter sends one request at a time, waits at least 60 seconds between requests of the same type and respects `Retry-After` values in seconds. Every 5 seconds it checks whether it can send the current state. Restarting the integration resets the local timers.

### Pausing reports

Under **Controls**, turn off **Status reporting**. Both types of requests stop while local monitoring continues. The switch is on by default and keeps its state across restarts. When you turn it back on, Reporter sends the current state as soon as the API limits allow.

If no device sends pings because reporting is paused, the internet connection drops or Home Assistant stops, SvitloBot may report an outage about 4–5 minutes after the last successful ping.

### Entities for automations

| Default entity ID | Purpose |
| --- | --- |
| `switch.svitlobot_reporter_status_reporting` | Status reporting. `on` enables reporting and `off` pauses it |
| `binary_sensor.svitlobot_reporter_grid_power` | Local grid power status for automations, independent of the server response |
| `sensor.svitlobot_reporter_available_devices` | Number of available devices. The `total_devices` attribute gives the total number selected |
| `sensor.svitlobot_reporter_last_successful_ping` | Time of the last HTTP 200 or 202 response since the integration started. The `action` and `http_status` attributes show the request type and response code |

### Verification and logs

1. Go to **Settings → Devices & services → SvitloBot Reporter** and select **Enable debug logging**.
2. Open **Settings → System → Logs**, select **Home Assistant Core → Show raw logs** and search for `svitlobot_reporter`.
3. `Sending channelPing` indicates an attempt. HTTP 200 means success and HTTP 202 means the request was queued. If you see HTTP 429, check the channel’s detailed status for other devices using the same key.
4. During a real outage, compare **Grid power**, the `channelPingOff` log entry and the channel status. Disable debug logging when finished.

### For developers

Run the tests from the repository root. They simulate state changes locally without installing Home Assistant or sending requests to SvitloBot.

```sh
python3 -m unittest discover -s tests
```

[Official API documentation](https://svitlobot.in.ua/faq#faq-20) · [ESPHome project that inspired this integration](https://github.com/andrewjswan/svitlobot)
