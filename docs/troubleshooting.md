# Troubleshooting / Усунення проблем

[English](#english) · [Українська](#українська)

## English

### "No Silhouette cutter found"

1. Switch the cutter on and connect it by USB, directly if you can. Avoid USB
   hubs.
2. Close Silhouette Studio and any other cutting program. Only one program
   can talk to the cutter at a time.
3. Wait a few seconds after switching on, then try again.
4. If it still isn't found, check the driver (next section).

### The cutter uses the wrong driver (Zadig, libusb, WinUSB)

RizaCut talks to the cutter through the standard Windows driver **USB Printing
Support**. It needs no extra software and no administrator rights. Some other
cutting programs ask you to install a different driver with **Zadig**
(libusb0, libusbK or WinUSB). With such a driver, RizaCut can't see the cutter.
The installer and RizaCut warn you when they detect this.

To switch back (this needs administrator rights once):

1. Connect the cutter and switch it on.
2. Open **Device Manager**: right-click the Start button > Device Manager.
3. Find the cutter. It may be under "libusb-win32 devices", "libusbK USB
   Devices" or "Universal Serial Bus devices", often called "Silhouette
   Portrait" or "USB Printing Support".
4. Right-click it > **Update driver** > **Browse my computer for drivers** >
   **Let me pick from a list of available drivers on my computer**.
5. Choose **USB Printing Support** and click Next. On a German Windows it is
   called "USB-Druckerunterstützung", on a Russian one "Поддержка USB принтера".
6. Unplug the cutter and plug it back in. It should now appear under "Universal
   Serial Bus controllers" or "Printers" as USB Printing Support.

Silhouette Studio works with this driver too. Only programs that needed Zadig
stop working, and you can switch back with Zadig if you need them.

### "The cutter is busy"

Close Silhouette Studio (including its tray icon) and other cutting programs,
then try again.

### "No mat is loaded"

Put the material on the mat, push the mat gently against the rollers and press
the cutter's load button, then click Apply again. RizaCut stops at once instead
of waiting, because Inkscape shows messages only after the extension ends.

### "Point ... is outside the cutting area"

Part of the drawing is beyond the cutting width (Portrait 3: 203 mm) or the
mat length. Move the drawing onto the page, make it smaller, or change Move
right / Move down on the Cut tab. Turn on the preview to see where it lands.

### "Nothing to cut"

RizaCut cuts only objects with an outline (stroke). Give the shapes a stroke, or
convert text to paths (Path > Object to Path). If "Cut only the selection" is
on, check what is selected.

### The cut is in the wrong place

The top-left corner of the Inkscape page is the top-left corner of the mat.
Check Move right / Move down on the Cut tab (Inkscape remembers them), and use
the preview. Load the mat so its top-left corner lines up with the cutter's
left guide.

### The material is not cut through, or the backing is cut too

Do a test cut (see the [user guide](user-guide.md#test-cut-check-or-tune-a-material)).
With a manual blade, check that its dial is at the number RizaCut shows.

### Windows warns about an unknown publisher

The installers are not code-signed yet. In the SmartScreen window choose
**More info > Run anyway**.

### RizaCut is not in the Extensions menu

Restart Inkscape after installing. If RizaCut is not listed in Windows
Settings > Apps, the installer did not find Inkscape and installed nothing. It
finds Inkscape installed with its own installer from
[inkscape.org](https://inkscape.org/release/), on any drive; the Microsoft
Store and portable versions are not found.

### The mat does not come out

Press the cutter's own unload button. RizaCut can't eject the mat: the cutter
has no command for it.

## Українська

### «Плотер Silhouette не знайдено»

1. Увімкніть плотер і підключіть його через USB, бажано напряму, без
   USB-концентратора.
2. Закрийте Silhouette Studio та інші програми для різання. Працювати з
   плотером одночасно може лише одна програма.
3. Після увімкнення зачекайте кілька секунд і спробуйте ще раз.
4. Якщо плотер так і не знайдено, перевірте драйвер (наступний розділ).

### Плотер використовує не той драйвер (Zadig, libusb, WinUSB)

RizaCut працює з плотером через стандартний драйвер Windows **Підтримка
USB-принтера** (USB Printing Support). Для нього не потрібні ні додаткові
програми, ні права адміністратора. Деякі інші програми для різання просять
встановити інший драйвер через **Zadig** (libusb0, libusbK або WinUSB). З таким
драйвером RizaCut плотера не бачить. Інсталятор і RizaCut попереджають, коли
виявляють таку ситуацію.

Як повернути стандартний драйвер (один раз знадобляться права адміністратора):

1. Підключіть і увімкніть плотер.
2. Відкрийте **Диспетчер пристроїв**: клацніть правою кнопкою меню «Пуск» >
   Диспетчер пристроїв.
3. Знайдіть плотер. Він може бути в розділі «libusb-win32 devices», «libusbK
   USB Devices» або «Пристрої USB» і часто називається «Silhouette Portrait»
   або «USB Printing Support».
4. Клацніть його правою кнопкою > **Оновити драйвер** > **Знайти драйвери на
   цьому комп'ютері** > **Вибрати драйвер зі списку доступних драйверів на
   комп'ютері**.
5. Виберіть **Підтримка USB-принтера** (USB Printing Support) і натисніть
   «Далі».
6. Від'єднайте плотер і підключіть знову. Тепер він має бути показаний як
   «Підтримка USB-принтера».

Silhouette Studio з цим драйвером теж працює. Перестануть працювати лише
програми, яким був потрібен Zadig. За потреби драйвер для них можна повернути
через Zadig.

### «Плотер зайнятий»

Закрийте Silhouette Studio (разом зі значком біля годинника) та інші програми
для різання і спробуйте ще раз.

### «Килимок не завантажено»

Покладіть матеріал на килимок, легенько притисніть килимок до роликів,
натисніть кнопку завантаження на плотері й знову натисніть «Застосувати». RizaCut
зупиняється одразу, а не чекає, бо Inkscape показує повідомлення лише після
завершення розширення.

### «Точка ... поза зоною різання»

Частина малюнка виходить за ширину різання (Portrait 3: 203 мм) або за довжину
килимка. Перемістіть малюнок на сторінку, зменште його або змініть «Зсунути
праворуч» / «Зсунути вниз» на вкладці «Різання». Увімкніть попередній перегляд,
щоб побачити, де він опиниться.

### «Нема чого різати»

RizaCut вирізає лише об'єкти з контуром (обведенням). Додайте фігурам обведення
або перетворіть текст на контури (Контур > Об'єкт у контур). Якщо увімкнено
«Вирізати лише виділене», перевірте, що виділено.

### Різ не в тому місці

Верхній лівий кут сторінки Inkscape — це верхній лівий кут килимка. Перевірте
«Зсунути праворуч» / «Зсунути вниз» на вкладці «Різання» (Inkscape їх
запам'ятовує) і скористайтеся попереднім переглядом. Вкладайте килимок так,
щоб його верхній лівий кут був біля лівої напрямної плотера.

### Матеріал не прорізається або прорізається й підкладка

Зробіть тестове різання (див. [посібник користувача](user-guide.md#тестове-різання-перевірити-або-підібрати-матеріал)).
Для ручного леза перевірте, що коліщатко стоїть на числі, яке показує RizaCut.

### Windows попереджає про невідомого видавця

Інсталятори ще не мають цифрового підпису. У вікні SmartScreen виберіть
**Докладніше > Виконати все одно**.

### RizaCut немає в меню «Додатки»

Після встановлення перезапустіть Inkscape. Якщо RizaCut немає в «Параметри >
Програми», інсталятор не знайшов Inkscape і нічого не встановив. Він знаходить
Inkscape, встановлений власним інсталятором з
[inkscape.org](https://inkscape.org/release/), на будь-якому диску; версії з
Microsoft Store і портативні не знаходяться.

### Килимок не виходить

Натисніть кнопку вивантаження на самому плотері. RizaCut не може вивести килимок,
бо в плотера немає для цього команди.
