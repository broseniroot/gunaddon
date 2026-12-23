# Kordon Precision 047 — протокол 1.0.0-RC1
Дата: 22 декабря 2026. Две Astra 6.2 Max; разработка, интеграция, звук и QA под управлением Дота. 
**Не выдаётся за прошедший графическую/многопользовательскую приёмку релиз 1.0.** Статусы: PASS = реально проверено, FAIL = обнаружена проблема, PARTIAL = частично, NOT TESTED = отсутствует среда/не проведено. Тесты на FakePlayer, моделях и исходниках не эквивалентны человеческому клиенту.
## Среда
Проверенный live private-host: 99 JAR, Forge 47.4.23 Java 17, TaCZ 1.2.0-hotfix2, GeckoLib 4.8.4, RC2 datapack. Рабочая сборка и сеть не изменены, только read-only проверка. Испытания выполнены на отдельной RC2 копии локального облачного ПК, loopback. Distant Horizons не включён, пользовательские настройки и saves не входят в архив.
## Модель и ресурсы
- 2× оригинальных изображения с точной SHA256; 3 геометрических состояния, 5 оформлений, 2 редактируемых Blockbench-исходника, Blender Studio, 5 слоистых OpenRaster.
- 5494 near triangles, 1398 LOD; 67 клипов/алиасов, 45 наблюдаемых именованных состояний, 3798 ключей. Фактические рендеры по стадиям, реальные sampled poses. 
- 162 native resolved checks всех 12 full/LOD моделей (gun/optic × 3 режима × near/LOD) и реальных функциональных anchors рук и 18 display anchors. Рендер нативного клиента не проводился.
- 94 OGG, 74 оригинальных эффектов + 20 aliases, все декодированы 44.1kHz mono, максимальный WAV peak −2.05 dBFS. Слуховая оценка/реальная синхронизация клиента не проверены.
- Автономное HTML-представление фактической модели протестировано в Chrome headless/ANGLE SwiftShader: 15 desktop комбинаций дают 15 уникальных canvas, 30 переключений desktop/mobile viewport, 0 errors/requests. Не физический Android и не Minecraft.
## История тестирования
- Начальная Java сборка прошла компиляцию, но обнаружена ранняя регистрация класса TaCZ (Registry frozen). Исправление в независимом кандидате проверено реальным Forge. Отдельный сбой harness anonymous listeners исправлен после того, как 43 проверки уже прошли; новый harness завершился 61/61 PASS.
- Независимая повторная Java17 сборка из исходников в пустой рабочей папке дала побайтно идентичный JAR (59968 B, d3c22d23...). Pure Java: 229 проверок, включая 105 игровых действий автомата. Реальный Forge: 73 PASS и 105 добавленных сущностей Minecraft/TaCZ (100 действий при ускоренных тестовых часах, не ручная игровая стрельба). Проверены отмены, два игровых запаса, rejeсt replay, NBT круговой перенос, 5 окрасок, безопасная проверка отдельных блоков, 8 функций глав, 4 зарегистрированных рецепта, фактическое выполнение 3 reward functions с игровыми тегами.
- Расширенный тест движения HP сначала дал FAIL (объект теста появился до активации игровой секции). На неизменённом JAR после исправления стенда подтверждены активная секция, выбор именно тестового моба нативным TaCZ, реальные 17 HP в Игле и 50 игровых HP после одобренного блока в Затмении; при неизвестной защите HP не менялись, граница незагруженного чанка остановила событие без загрузки соседа, сохранение одиночного экземпляра в сундуке. Итого последняя серия 73 native PASS; предыдущий отрицательный тест сохранён в журнале как ошибка стенда, а не скрыт.
## Замороженный серверный кандидат
На свежей замороженной копии прежнего игрового мира (21 декабря, без playerdata/stats/advancements), точные три компонента установлены штатным Linux-установщиком; все SHA256 совпали. Forge достиг Done 7.192s, полный запуск 50.71s; 123 датапака активны; TaCZ зарегистрировал 047 pack; консоль распознала QA функцию. 0 человек онлайн. Чистое сохранение всех измерений и выход 0. NBT seed/spawn/dimensions не изменились, 10002/10002 terrain slots, 0 потерянных terrain files и corrupt headers. 1 entity slot уменьшился во время обычного тикающего мира (не доказательство изменения конкретного постоянного объекта). Реальный прогресс игроков у проверенной анонимизированной копии отсутствует; production не затронут.
## Повторная загрузка и окончательные байты
- На том же точном JAR и данных отдельный нативный cold reopen подтвердил 3/3 проверки сохранённого экземпляра из Minecraft сундука: GunId/UUID, игровой остаток, допуски, окраска и счётчик сохранены.
- 3 реальные TCP-loopback профиля с искусственной задержкой 200/350/800 мс подтвердили порядок ранней отмены/повторных игровых вводов; это транспортно-логический тест, не сетевая сессия графического Forge.
- После последней косметической правки задней линзы поменялись только 3 full-size optic JSON, остальные 23 art-файла и JAR/игровые данные byte-identical. Финальный gunpack SHA 1758f41d209355dcd1c5e5987949ac3ff847430dc745d38546217bfee0b6bd16; repeat native rig 162/162. Предыдущий замороженный exact JAR/данные+визуальная ревизия успешно переоткрыли существующий мир (Done 7.689s), clean stop.
- **Финальная r2, точные байты:** пакет 1758f41d..., JAR d3c22d23..., datapack 7d68b98e... установлены штатным updater. Dedicated Done 8.258s / wall 61.39s; 123 active packs, early 20.554 MSPT и 20 TPS при 0 игроков; чистое сохранение, exit0. Скан исходной и конечной копии: 10002 terrain slots неизменны, 45 nonempty MCA, 0 corrupt headers, NBT seed/spawn/dimensions одинаковы, нет уменьшения entity region slots. В обоих логах пять одинаковых ошибок исходной сборки (3 DistCleaner опциональных классов, Yggdrasil network, SmallShips update). Новых ERROR-signatures нет.
## Производительность
| Контрольная копия | TPS | начальный MSPT | поздний MSPT | spark median/p95 за 10s |
|---|---:|---:|---:|---|
| RC2 без нового аддона | 20 | 14.461 | 27.186 | 20.8 / 43.8 |
| замороженная 047 | 20 | 21.370 | 23.793 | 17.8 / 36.3 |
Разная системная нагрузка, короткий период, 0 реальных игроков. Нельзя заявить, что производительность стала лучше или что Vega 8 не потеряет FPS. Xorg dummy отказал из-за недоступных local/UNIX sockets; нет физического клиентского/Windows устройства. F01–F05 и полноценные игровые E/D тесты не подтверждены.
## Установка
Linux exact candidate ZIP: verify-only, apply, reapply, rollback, миграция настоящего 0.1 ZIP и откат, проверка хеша, запрет изменения чужого файла, имитация прерванного transaction journal: PASS. options.txt, servers.dat, saves fixtures не менялись. Native Windows execution NOT TESTED.
## Дополнительные native проверки 09:26
Exact JAR d3c22d23... не менялся. 73/73 PASS, 105 entities, actual игровая броня: 17.0 HP без нагрудника, 15.912003 HP в настоящем diamond chestplate. В нативных TaCZ event объектах отдельно проверены игровые PvP limits 24/14 и boss cap 32; не человеческий PvP и не реальный бой с боссом. 3/3 persist/reopen в настоящем сундуке, 229 pure state machine checks, 3 реальные TCP loopback profile, 9 реальных LuaJ state/dispatch и timer tests с инструментированным контекстом. 

Матрица итоговых статусов: PASS=28, PARTIAL=48, FAIL=0, NOT TESTED=20. Исторические ошибки fixture и ранней регистрации описаны выше.

## Матрица 96 проверок
| ID | Проверка | Статус | Факт |
|---|---|---|---|
| A01 | Валидность JSON | PASS | Final frozen 1758f41d... gunpack: 77 JSON, all valid. |
| A02 | Ресурсные ссылки | PASS | Exact 190 resources; 0 missing IDs/links. |
| A03 | Регистр путей Linux | PASS | Case-fold path validation, Linux zip. |
| A04 | Уникальные ID | PASS | One GunId, two ammo IDs, 15 optic variants accepted by native registry. |
| A05 | Текстуры | PASS | Exact frozen gunpack 18 PNG decoded. |
| A06 | UV | PASS | Art stage static UV checks in 25 grouped PASS, native models render; in-game clipping is E16. |
| A07 | Кости | PASS | 162/162 on final art r2, including live display and native hand locators. |
| A08 | Анимационные события | PARTIAL | 67 clips, 45 named states; real LuaJ instrumental context exercised 9 states/event dispatch/ejection; actual graphical animation not tested. |
| A09 | Звуковые файлы | PASS | 94/94 mono 44100Hz OGG decoded, peak below clipping. |
| A10 | Рецепты | PASS | Four recipes found in real RecipeManager; crafting UI not tested. |
| A11 | Зависимости | PASS | Real Forge RC2 launches with 99 base mods + add-on. |
| A12 | Локализация | PARTIAL | Russian text and item definitions included; graphical layout not tested. |
| B01 | Сборка Java17 | PASS | Java17 exact compile, Gradle network build separately not tested. |
| B02 | Forge Dedicated | PASS | Dedicated Forge Done + loopback listener. |
| B03 | Загрузка TaCZ | PASS | Native TaCZ 1.2.0-hotfix2 loaded. |
| B04 | Регистрация пака | PASS | Forge logs 047 gunpack, actual native IDs. |
| B05 | Тестовый мир | PASS | Native fixture on test world reached Done, clean save. |
| B06 | Копия существующего мира | PARTIAL | Frozen existing world copy loads and saves; terrain 10002/10002, seed/spawn unchanged. Playerdata omitted. |
| B07 | Повторный запуск | PASS | Cold reopen on same JAR/game data and first visual freeze Done + clean save; final visual freeze dedicated startup checked separately. |
| B08 | Новые ошибки против базовой версии | PASS | Baseline and final exact run each have the same 5 ERROR signatures; no novel errors in final. |
| C01 | Получение предмета | PARTIAL | Native registry/FakePlayer seeded item; full human survival playthrough not tested. |
| C02 | Два типа игровых патронов | PASS | Real registry both types; rare item transfer from native inventory. |
| C03 | Полный магазин | PARTIAL | Native game events with accelerated test-clock; no human full-magazine sequence. |
| C04 | Два магазина | PARTIAL | Native scaled-clock ammo bank and 105 entities; no real-time manual loop. |
| C05 | 100 последовательных игровых действий | PARTIAL | 105 native world entities; 100 accelerated test actions, not 100 human shots. |
| C06 | Серии Эхо | PARTIAL | Native two-event echo and cancellation; real mouse not tested. |
| C07 | Отмена второго действия | PASS | Native FakePlayer cancelled 2nd echo; debit conserved. |
| C08 | Один оставшийся патрон | PARTIAL | Pure Java logical checks; native UI/one-round action not confirmed separately. |
| C09 | Подготовка Затмения | PARTIAL | Native state machine READY test; visual prep not tested. |
| C10 | Отмена подготовки | PASS | Native state cancel no debit. |
| C11 | Действие после готовности | PASS | Native state READY then one real game entity. |
| C12 | Нет патронов | PARTIAL | Unit-level no ammo behavior; exact real UI not confirmed. |
| C13 | Полная перезарядка | PARTIAL | Native inventory refill and state machine; no visual empty reload. |
| C14 | Частичная | PARTIAL | Pure state and native bank tests; animation not confirmed. |
| C15 | Прерывание | PARTIAL | Unit state cancel/replay tests, no human interrupt. |
| C16 | Смена режима без патронов | PARTIAL | Unit-level mode switch; exact empty fixture not separately confirmed. |
| C17 | Смена с остатком | PARTIAL | Native same-item mode switch with reserve. |
| C18 | Сохранение патронов | PASS | Both banks retained by native NBT/transition tests. |
| C19 | Перегрев | PARTIAL | Pure Java heat/overheat, dedicated idle tests; real-time human firing untested. |
| C20 | Охлаждение | PARTIAL | Pure Java cooling; in-world timed visual not tested. |
| C21 | Все кратности | PARTIAL | 15 optics registered and native anchor resolved; all zooms in graphical client not tested. |
| C22 | Дальномер | PARTIAL | Code + studio UI only; actual range display untested. |
| C23 | Сошки | PARTIAL | Art rig and client/server state exist; actual support placement untested. |
| C24 | Дыхание | PARTIAL | Contextual existing-key logic, real client integration untested. |
| C25 | Игровые материалы | PARTIAL | Native actual living-entity HP changed through approved Minecraft glass; no changes to block itself; materials beyond tested glass/chest not fully checked. |
| C26 | Защищённые блоки | PASS | Unverified permission rejected, chest blocked/preserved, destination denied had unchanged HP. |
| C27 | Незагруженные чанки | PASS | Native test for unloaded neighbour: projectile stopped, chunk not loaded. |
| C28 | Броня | PASS | Native run: actual in-game diamond chestplate reduces health decrement 17.0→15.912003; user/client armor visuals untested. |
| C29 | Боссы | PARTIAL | Actual TaCZ damage event cap 32 validated; no actual boss fight. |
| C30 | Техника | NOT TESTED |  |
| C31 | 5 скинов | PASS | Native five skin states preserve UUID/ammo; visual appearance separately E08. |
| C32 | Статистика | PASS | Native NBT roundtrip identity/ammo/mode/stats. |
| C33 | Смерть/возрождение | NOT TESTED |  |
| C34 | Поднятие/выбрасывание | PARTIAL | Native serialization/identity preserves item state; drop pickup not fully exercised. |
| C35 | Сундук/рюкзак | PARTIAL | Actual chest transfer and persistent NBT read across cold restart 3/3; backpack not tested. |
| C36 | Передача игроку | PARTIAL | NBT stable through clone/deserialize, no actual two users. |
| D01 | Реальное подключение клиента | NOT TESTED |  |
| D02 | Другие игроки видят модель | NOT TESTED |  |
| D03 | Синхронизация режимов | PARTIAL | Native NBT state; no connected graphics/multiplayer. |
| D04 | Магазины | PARTIAL | Native ammo state; no human client packet delay. |
| D05 | Звук | NOT TESTED |  |
| D06 | VFX | NOT TESTED |  |
| D07 | Проверка сервером | PASS | Native game entity hitbox selected exactly test mob; 17 actual HP, approved through glass 50; real PvP/multiplayer not tested. |
| D08 | Повторный вход | NOT TESTED |  |
| D09 | 200мс | PARTIAL | Real TCP loopback RTT 200ms, logic/no duplicate, not actual Forge client. |
| D10 | 350мс | PARTIAL | Real TCP loopback RTT 350ms, logic/no duplicate, not actual Forge client. |
| D11 | Нестабильная сеть | PARTIAL | Real TCP loopback 800ms profile; not actual Forge packets or loss. |
| D12 | Несколько экземпляров | PARTIAL | Logical multiple states only; human simultaneous usage untested. |
| D13 | Отсутствие дюпов | PARTIAL | Replay/duplicate event rejected on native single-player fake fixture; multi-user not proven. |
| D14 | Перезапуск | PARTIAL | Native chest/persistent item across restart 3/3; not human multiplayer. |
| E01 | Первое лицо | PARTIAL | Actual rig preview with stylized studio sleeves, no real graphical client. |
| E02 | Третье лицо | PARTIAL | Actual full/LOD model, no real third-person screenshot. |
| E03 | Инвентарь | PARTIAL | Actual model-rendered icon, no game GUI. |
| E04 | На земле | PARTIAL | Native ground locator resolved, no game screenshot. |
| E05 | Другие игроки | NOT TESTED |  |
| E06 | 3 режима | PARTIAL | Three actual geometry variants rendered, no runtime client. |
| E07 | Трансформации | PARTIAL | Actual animated sampled poses, no runtime client. |
| E08 | 5 скинов | PARTIAL | Five rendered actual textures; Chrome viewer 15 unique canvases / 30 combinations, not actual Minecraft. |
| E09 | Все анимации | PARTIAL | Actual keyed poses and 67 clips; not fully exercised in game. |
| E10 | FOV | NOT TESTED |  |
| E11 | Разрешение | NOT TESTED |  |
| E12 | GUI Scale | NOT TESTED |  |
| E13 | День | NOT TESTED |  |
| E14 | Ночь | NOT TESTED |  |
| E15 | Без шейдеров | PARTIAL | Software rendered actual mesh without shaders; real MC not run. |
| E16 | Пересечения рук | PARTIAL | Hand locators resolved, sampled poses inspected and corrected, exact collision in game not tested. |
| F01 | FPS без аддона | NOT TESTED |  |
| F02 | FPS штатная TaCZ | NOT TESTED |  |
| F03 | FPS 047 | NOT TESTED |  |
| F04 | Макс кратность | NOT TESTED |  |
| F05 | FPS с эффектами | NOT TESTED |  |
| F06 | MSPT | PARTIAL | Early integrated frozen world 21.404 MSPT; baseline 27.186, 0 players, mismatched machine load. |
| F07 | TPS | PARTIAL | 20 TPS in actual QA server at idle, not loaded multiplayer. |
| F08 | Память | PARTIAL | Memory observed at environment level only, no controlled per-process comparison. |
| F09 | Несколько игроков | NOT TESTED |  |
| F10 | Долгосрочные визуальные объекты | NOT TESTED |  |
