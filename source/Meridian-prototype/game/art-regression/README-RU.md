# Изолированный визуальный регресс «Поляриса»
Файл `check_v2.py` читает только локальные архивы; не запускает установщик, не пишет в сборку, мир или чистый арт. Движок не подменяется собственным геймплеем. Нужны Python 3, Pillow и NumPy. 

```sh
python3 check_v2.py --baseline /path/v1/Kordon-Precision-Client.zip --sibling-baseline /path/v1/Kordon-Precision-Server.zip --bundle /path/v2/Kordon-Precision-Client.zip --out qa-v2
python3 self_test.py /path/v1/Kordon-Precision-Client.zip
```
До упаковки можно вместо `--bundle` указать `--game` (изолированные definitions), `--art` (полный новый art/pack, не дифф), `--contracts` (упакованный Kordon-Contracts.zip) и `--sidecar` (скомпилированный оригинальный JAR). `--self-check` используется только при сравнении v1 с самой собой; обычный прогон намеренно отвергает копию v1.

Результаты: `independent-v2-qa.json`, отдельные SHA каждого игрового/серверного файла, три попиксельных сравнения силуэта из **реальных** геометрий в одинаковых проекциях, а не из рендера художника. В `silhouette-deltas.png` серый = обе версии; синий = только v1; янтарный = только v2. Небольшие геометрические изменения не доказывают художественное качество; финальная приёмка включает просмотр. Для рук проверяется физическое присутствие нативных костей, их исходные трансформы во всех LOD и каналы в семи клипах; это не доказывает отсутствие пересечения руки в кадре реального клиента.

Дополнительная проверка клиента `native_probe.py` (Java 17, реальный SRG-клиент Minecraft/Forge 1.20.1, настоящий JAR TaCZ и ECJ). Возьми четыре сетки **из вложенного дистрибутивного** `payload/tacz/Kordon-Precision.zip`: `assets/kordon_precision/geo_models/{gun/polaris_geo,gun/lod/polaris,attachment/sever24_geo,attachment/lod/sever24}.json`. Передай корень `assets/kordon_precision` в `--art`, например:

```sh
python3 native_probe.py --server /path/forge-server --client /path/forge-client --client-srg /path/to/remapped-client.jar --art /path/to/unpacked/assets/kordon_precision --java /path/to/java17/bin/java --ecj /path/to/ecj.jar --tmp /path/to/local-scratch
```

`--client`/`--server`: соответствующие обычные локальные корни с `libraries` и серверным `mods/tacz-forge-…jar`; на PATH нужен Java для запуска ECJ. Зависимости не распространяются вместе с тестом. Тест создаёт только временную локальную директорию, не запускает сам игровой клиент и не требует авторизации.
