# RizaCut user guide

[English](#english) · [Українська](#українська)

## English

RizaCut cuts Inkscape drawings on a Silhouette Portrait 3 cutter. A Portrait 4
profile is included but not yet tested on a real machine.

### Install

1. Install Inkscape 1.2 or newer first, with its normal installer.
2. Download `RizaCut-Setup-<version>.msi` (or the `.exe`) from the
   [Releases](https://github.com/sveyko-software/rizacut-plugin/releases) page and run
   it. No administrator rights are needed. If Inkscape isn't found, the
   installer says so and installs nothing.
3. Restart Inkscape. RizaCut is under **Extensions > RizaCut > Send to Cutter**.

To update, run the newer installer. To remove RizaCut, open Windows **Settings >
Apps**, find "RizaCut" and choose Uninstall.

If the cutter is not found, see [troubleshooting](troubleshooting.md).

### Cut a drawing

1. Close Silhouette Studio. Only one program can talk to the cutter at a time.
2. Put the material on the mat, push the mat gently against the rollers and press
   the cutter's load button.
3. In Inkscape, open **Extensions > RizaCut > Send to Cutter**.
4. On the **Cut** tab, choose the material. RizaCut cuts every visible object that has
   an outline (stroke). Fill is ignored. Convert text to paths first
   (Path > Object to Path).
5. Click **Apply**. A preview shows what will be cut. Confirm it to cut.
6. Press the cutter's unload button to take the mat out.

**Manual blade:** turn the blade's dial to the material's blade number *before*
you click Apply (see the [Materials](#materials) table, for example 5 for copy
paper). The preview window shows the number too ("turn it to 5"). An AutoBlade
is set automatically.

### What is cut, and where

- The top-left corner of the Inkscape page is the top-left corner of the mat.
  **Move right** and **Move down** on the Cut tab shift the whole cut.
- Only objects with an outline (stroke) are cut, along the middle of the
  outline. Hidden objects are skipped. The message after the cut lists what was
  skipped and why.
- Text must be converted to paths, and clones unlinked (Edit > Clone > Unlink
  Clone), or they are skipped.
- Holes and inner shapes are cut before the shapes around them, so the piece
  stays in place.
- If part of the drawing is outside the cutting area, nothing is cut and RizaCut
  says which point is outside.

### Options on the Cut tab

- **Cut only the selection (if any):** with nothing selected, the whole drawing
  is cut.
- **Show a preview before cutting:** opens a window with the mat, the cut lines
  in order and the moves. Click **Cut now** or **Cancel**.
- **Preview only, do not cut:** shows the preview and sends nothing.
- **Pen (draw)** material: draws with a Silhouette pen in the tool holder
  instead of cutting.

The **Advanced** tab sets your own force, speed, blade and passes (tick "Use
these settings"), the overcut for closed shapes and the curve accuracy. The
**Cutter** tab shows the cutter's model, firmware and status, and runs the test
cut below.

### Materials

| Material | Blade | Force | Speed | Source |
|---|---|---|---|---|
| Copy paper 80 g/m² | 5 | 6 | 8 | tested |
| Oracal/Oramask 810 stencil film | 5 | 6 | 3 | tested |
| Cardstock 200-250 g/m² | 3 | 20 | 4 | Silhouette Studio |
| Sticker paper | 2 | 14 | 8 | Silhouette Studio |
| Oracal 651 / 641 vinyl | 1 | 10 | 5 | Silhouette Studio |

A deeper blade needs less force. Films and stickers are "kiss cut": the top layer
is cut, the backing is not.

### Test cut: check or tune a material

Do a test cut before using a new material, or when a cut goes wrong (the
material doesn't come out, or the backing is cut too).

1. On the **Cut** tab, choose the material. The squares are cut at the mat
   position set there (Move right / Move down), so several tests fit side by
   side on one sheet. With a manual blade, turn it to the material's blade
   number first (see the table above).
2. On the **Cutter** tab, choose **Test cut** and click **Apply**. RizaCut cuts
   5 small squares in a row, about 5 x 1 cm in all. The middle square (3) uses
   the material's settings. Squares 1 and 2 are weaker, 4 and 5 stronger
   (force -4, -2, +2, +4). Near the lowest or highest force the row shifts, so
   another square has the current settings; the message after the test says
   which.
3. Peel the squares. The best one is the **weakest** square that cuts the
   material cleanly without marking the backing.
4. If that is the square with the current settings, the material's settings are right. Otherwise, on the
   **Advanced** tab tick **Use these settings instead of the material preset**
   and enter that square's force, and the speed and blade from the message.

Inkscape remembers every setting you change in the dialog, so you set them
only once. If all squares are too weak (or all cut the backing), enter a higher
(or lower) force on the Advanced tab and run the test again: it is centred on
that value.

### Curio (experimental)

RizaCut can draw and cut on the first Silhouette Curio (not the Curio 2), but we
have not been able to verify it on a real machine yet. It uses the **left** tool
holder only. Embossing and the right holder are not supported.

- On the **Cutter** tab, choose your mat under **Mat (Curio only)**: 8.5 x 6 inches
  (the default) or 8.5 x 12 inches.
- Start with a pen and the **Pen (draw)** material. If the head hits something,
  switch the cutter off.
- The materials' settings were made for the Portrait. Do a test cut first. The
  speed is limited to 10, and you set the blade by hand.
- Every job is written to a log file; the message at the end shows where it is.
  It holds the commands sent (including the drawing's coordinates), the cutter's
  replies and your Windows version. RizaCut does not send it anywhere. If
  something goes wrong, please attach it to a
  [GitHub issue](https://github.com/sveyko-software/rizacut-plugin/issues).

---

## Українська

RizaCut вирізає малюнки з Inkscape на плотері Silhouette Portrait 3. Профіль
для Portrait 4 є, але ще не перевірений на справжньому плотері.

### Встановлення

1. Спершу встановіть Inkscape 1.2 або новіший звичайним інсталятором.
2. Завантажте `RizaCut-Setup-<версія>.msi` (або `.exe`) зі сторінки
   [Releases](https://github.com/sveyko-software/rizacut-plugin/releases) і запустіть.
   Права адміністратора не потрібні. Якщо Inkscape не знайдено, інсталятор
   про це скаже і нічого не встановить.
3. Перезапустіть Inkscape. RizaCut знаходиться в меню **Додатки > RizaCut > Надіслати на плотер**.

Щоб оновити, запустіть новіший інсталятор. Щоб видалити RizaCut, відкрийте
**Параметри > Програми** Windows, знайдіть «RizaCut» і виберіть «Видалити».

Якщо плотер не знайдено, див. [усунення несправностей](troubleshooting.md).

### Вирізати малюнок

1. Закрийте Silhouette Studio. З плотером може працювати лише одна програма.
2. Покладіть матеріал на килимок, легенько притисніть килимок до роликів і
   натисніть кнопку завантаження на плотері.
3. В Inkscape відкрийте **Додатки > RizaCut > Надіслати на плотер**.
4. На вкладці **Різання** виберіть матеріал. RizaCut вирізає кожен видимий об'єкт
   із контуром (обведенням). Заливка не враховується. Текст спершу перетворіть
   на контури (Контур > Об'єкт у контур).
5. Натисніть **Застосувати**. Попередній перегляд покаже, що буде вирізано.
   Підтвердьте, щоб вирізати.
6. Натисніть кнопку вивантаження на плотері, щоб вийняти килимок.

**Ручне лезо:** *перед* натисканням «Застосувати» поверніть коліщатко леза на
число для цього матеріалу (див. таблицю матеріалів нижче, наприклад 5 для
офісного паперу). Вікно попереднього перегляду теж показує це число
(«поверніть його на 5»). AutoBlade налаштовується автоматично.

### Що і де вирізається

- Верхній лівий кут сторінки Inkscape — це верхній лівий кут килимка.
  **Зсунути праворуч** і **Зсунути вниз** на вкладці «Різання» зсувають усе
  різання.
- Вирізаються лише об'єкти з контуром (обведенням), посередині обведення.
  Приховані об'єкти пропускаються. Повідомлення після різання показує, що
  пропущено і чому.
- Текст треба перетворити на контури, а клони від'єднати (Зміни > Клонування >
  Від'єднати клон), інакше їх буде пропущено.
- Отвори і внутрішні фігури вирізаються раніше за фігури навколо них, щоб
  деталь не зсувалася.
- Якщо частина малюнка виходить за зону різання, нічого не вирізається, а RizaCut
  показує, яка точка поза зоною.

### Параметри на вкладці «Різання»

- **Вирізати лише виділене (якщо є):** якщо нічого не виділено, вирізається
  весь малюнок.
- **Показати попередній перегляд перед різанням:** вікно з килимком, лініями
  різання в порядку виконання і переміщеннями. Натисніть **Різати** або
  **Скасувати**.
- **Лише перегляд, не різати:** показує перегляд і нічого не надсилає.
- Матеріал **Ручка (малювання)**: малює ручкою Silhouette у тримачі замість
  різання.

На вкладці **Додатково** можна задати власні тиск, швидкість, лезо і кількість
проходів (позначте «Використовувати ці параметри»), перехід різу для замкнених
фігур і точність кривих. Вкладка **Плотер** показує модель, прошивку і стан
плотера та запускає тестове різання, описане нижче.

### Матеріали

| Матеріал | Лезо | Тиск | Швидкість | Джерело |
|---|---|---|---|---|
| Офісний папір 80 г/м² | 5 | 6 | 8 | перевірено |
| Трафаретна плівка Oracal/Oramask 810 | 5 | 6 | 3 | перевірено |
| Картон 200-250 г/м² | 3 | 20 | 4 | Silhouette Studio |
| Папір для наліпок | 2 | 14 | 8 | Silhouette Studio |
| Вініл Oracal 651 / 641 | 1 | 10 | 5 | Silhouette Studio |

Глибше лезо потребує меншого тиску. Плівки й наліпки ріжуться «без підкладки»:
верхній шар прорізається, підкладка ні.

### Тестове різання: перевірити або підібрати матеріал

Робіть тестове різання перед новим матеріалом або коли різання не вдалося
(матеріал не відділяється або прорізається й підкладка).

1. На вкладці **Різання** виберіть матеріал. Квадрати вирізаються в місці
   килимка, заданому там (Зсунути праворуч / Зсунути вниз), тож на одному
   аркуші поміститься кілька тестів. Ручне лезо спершу поверніть на число
   леза для цього матеріалу (див. таблицю вище).
2. На вкладці **Плотер** виберіть **Тестове різання** і натисніть
   **Застосувати**. RizaCut виріже в ряд 5 маленьких квадратів, разом приблизно
   5 x 1 см. Середній квадрат (3) — з параметрами матеріалу. Квадрати 1 і 2
   слабше, 4 і 5 сильніше (тиск -4, -2, +2, +4). Біля найменшого чи найбільшого
   тиску ряд зсувається, і поточні параметри має інший квадрат: повідомлення
   після тесту скаже, який.
3. Відділіть квадрати. Найкращий — **найслабший**, що чисто прорізає матеріал
   і не залишає слідів на підкладці.
4. Якщо це квадрат з поточними параметрами, параметри матеріалу правильні. Інакше на вкладці
   **Додатково** позначте **Використовувати ці параметри замість налаштувань
   матеріалу** і введіть тиск цього квадрата, а також швидкість і лезо з
   повідомлення.

Inkscape запам'ятовує всі змінені в діалозі параметри, тож задавати їх треба
лише раз. Якщо всі квадрати заслабкі (або всі прорізають підкладку), введіть
більший (або менший) тиск на вкладці «Додатково» і повторіть тест: він
будується навколо цього значення.

### Curio (експериментально)

RizaCut може малювати й різати на першому Silhouette Curio (не Curio 2), але ми
ще не змогли перевірити це на справжньому плотері. Використовується лише **лівий**
тримач. Тиснення і правий тримач не підтримуються.

- На вкладці **Плотер** виберіть свій килимок у полі **Килимок (лише для Curio)**:
  8,5 x 6 дюймів (типово) або 8,5 x 12 дюймів.
- Почніть з ручки й матеріалу для малювання. Якщо головка у щось впирається,
  вимкніть плотер.
- Параметри матеріалів підібрано для Portrait. Спершу зробіть тестове різання.
  Швидкість обмежено до 10, а лезо ви налаштовуєте вручну.
- Кожне завдання записується у файл журналу; повідомлення наприкінці показує, де
  він. У ньому надіслані команди (зокрема координати малюнка), відповіді плотера
  та версія Windows. RizaCut нікуди його не надсилає. Якщо щось пішло не так,
  додайте його до [GitHub issue](https://github.com/sveyko-software/rizacut-plugin/issues).
