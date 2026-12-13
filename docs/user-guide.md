# Kroy user guide

[English](#english) · [Українська](#українська)

## English

Kroy cuts Inkscape drawings on a Silhouette Portrait 3 or Portrait 4 cutter.

### Install

1. Install Inkscape 1.x first.
2. Run `Kroy-Setup-<version>.exe` (or the `.msi`). No administrator rights are needed.
3. Restart Inkscape. Kroy is under **Extensions > Kroy > Send to Cutter**.

If the cutter is not found, see [troubleshooting](troubleshooting.md).

### Cut a drawing

1. Close Silhouette Studio. Only one program can talk to the cutter at a time.
2. Put the material on the mat, push the mat gently against the rollers and press
   the cutter's load button.
3. In Inkscape, open **Extensions > Kroy > Send to Cutter**.
4. On the **Cut** tab, choose the material. Kroy cuts every visible object that has
   an outline (stroke). Fill is ignored. Convert text to paths first
   (Path > Object to Path).
5. Click **Apply**. A preview shows what will be cut. Confirm it to cut.
6. Press the cutter's unload button to take the mat out.

**Manual blade:** after the cut, Kroy says which number to turn the blade to (for
example "turn it to 5"). Turn the blade's dial before you cut. An AutoBlade is
set automatically.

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

### Test square

On the **Cutter** tab, choose **Cut a test square** and click Apply. Kroy cuts a
20 mm square with a triangle inside, with the material chosen on the Cut tab.
Peel the triangle: if it comes out cleanly and the backing is not cut, the
settings are right.

### Force test: find the right force for a material

Use it when the test square cuts badly: the material doesn't come out, or the
backing is cut too.

1. On the **Cut** tab, choose the closest material. The squares are cut at the
   mat position set there (Move right / Move down), so you can put several tests
   side by side on one sheet.
2. On the **Cutter** tab, choose **Test the force** and click Apply. Kroy cuts
   5 small squares in a row, about 5 x 1 cm in all, each a bit stronger than the
   one before (force +2 each).
3. The result message lists each square's force, plus the speed and blade used.
4. Peel each square. Pick the **weakest** one that cuts the material cleanly
   without marking the backing.
5. On the **Advanced** tab, tick **Use these settings instead of the material
   preset** and enter that square's force, and the speed and blade from the
   message. Inkscape remembers these values for next time.

If even square 5 is too weak, enter a higher force on the Advanced tab, tick
"Use these settings" and run the test again: it then starts around your value.
If square 1 already cuts the backing, do the same with a lower force.

---

## Українська

Kroy вирізає малюнки з Inkscape на плотерах Silhouette Portrait 3 і Portrait 4.

### Встановлення

1. Спершу встановіть Inkscape 1.x.
2. Запустіть `Kroy-Setup-<версія>.exe` (або `.msi`). Права адміністратора не потрібні.
3. Перезапустіть Inkscape. Kroy знаходиться в меню **Розширення > Kroy > Надіслати на плотер**.

Якщо плотер не знайдено, див. [усунення несправностей](troubleshooting.md).

### Вирізати малюнок

1. Закрийте Silhouette Studio. З плотером може працювати лише одна програма.
2. Покладіть матеріал на килимок, легенько притисніть килимок до роликів і
   натисніть кнопку завантаження на плотері.
3. В Inkscape відкрийте **Розширення > Kroy > Надіслати на плотер**.
4. На вкладці **Різання** виберіть матеріал. Kroy вирізає кожен видимий об'єкт
   із контуром (обведенням). Заливка не враховується. Текст спершу перетворіть
   на контури (Контур > Об'єкт у контур).
5. Натисніть **Застосувати**. Попередній перегляд покаже, що буде вирізано.
   Підтвердьте, щоб вирізати.
6. Натисніть кнопку вивантаження на плотері, щоб вийняти килимок.

**Ручне лезо:** після різання Kroy підкаже, на яке число повернути лезо
(наприклад «поверніть його на 5»). Повертайте коліщатко леза перед різанням.
AutoBlade налаштовується автоматично.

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

### Тестовий квадрат

На вкладці **Плотер** виберіть **Вирізати тестовий квадрат** і натисніть
«Застосувати». Kroy виріже квадрат 20 мм із трикутником усередині, з
матеріалом, вибраним на вкладці «Різання». Відділіть трикутник: якщо він
виходить чисто, а підкладка не прорізана, параметри правильні.

### Підбір тиску для матеріалу

Користуйтеся ним, якщо тестовий квадрат ріжеться погано: матеріал не
відділяється або прорізається й підкладка.

1. На вкладці **Різання** виберіть найближчий матеріал. Квадрати вирізаються в
   місці килимка, заданому там (Зсунути праворуч / Зсунути вниз), тож можна
   розмістити кілька тестів поруч на одному аркуші.
2. На вкладці **Плотер** виберіть **Підібрати тиск** і натисніть
   «Застосувати». Kroy виріже 5 маленьких квадратів у ряд, разом приблизно
   5 x 1 см, кожен трохи сильніше за попередній (тиск +2).
3. У повідомленні буде тиск кожного квадрата, а також швидкість і лезо.
4. Відділіть кожен квадрат. Виберіть **найслабший**, що чисто прорізає матеріал
   і не залишає слідів на підкладці.
5. На вкладці **Додатково** позначте **Використовувати ці параметри замість
   налаштувань матеріалу** і введіть тиск цього квадрата, а також швидкість і
   лезо з повідомлення. Inkscape запам'ятає ці значення.

Якщо навіть квадрат 5 заслабкий, введіть більший тиск на вкладці «Додатково»,
позначте «Використовувати ці параметри» і повторіть тест: він почнеться біля
вашого значення. Якщо вже квадрат 1 прорізає підкладку, зробіть те саме з
меншим тиском.
