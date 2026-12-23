# Windows
Python 3.9+. Закрыть игру, распаковать клиентский ZIP, запустить в CMD/PowerShell из его корня (заменить путь на реальный):
```cmd
INSTALL-POLARIS.cmd --profile "D:\Minecraft\home\Forge 1.20.1" --apply
```
При однозначном обнаружении профиля можно не указывать --profile. Для отката: --rollback вместо --apply. Не требуются права администратора.
