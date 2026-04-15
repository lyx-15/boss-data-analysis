import pymysql

# 强制伪装版本，绕过 Django 检查
pymysql.version_info = (10, 6, 0, 'final', 0)
pymysql.ServerVersion = (10, 6, 0)

pymysql.install_as_MySQLdb()