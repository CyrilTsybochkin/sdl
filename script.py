import getpass
import json
import sys
import psycopg2


def load_config(config_path):
    """Загрузка конфигурации из файла"""
    try:
        with open(config_path, 'r') as f:
            config = json.load(f)
        return config
    except FileNotFoundError:
        print(f"Ошибка: Файл конфигурации {config_path} не найден.")
        sys.exit(1)
    except json.JSONDecodeError:
        print(f"Ошибка: Файл конфигурации {config_path} содержит некорректный JSON.")
        sys.exit(1)


def get_db_credentials():
    """Получение логина и пароля"""
    print("=== Введите данные для подключения к БД ===")
    username = input("Логин: ")
    password = getpass.getpass("Пароль: ")
    return username, password


def create_connection(config, username, password):
    """Создание подключения к БД"""
    try:
        # Безопасное формирование строки подключения
        connection = psycopg2.connect(
            host=config['host'],
            database=config['database'],
            user=username,
            password=password,
            port=config['port'],
            options=config.get('options', '')
        )
        return connection
    except psycopg2.OperationalError as e:
        print(f"Ошибка подключения к БД: {e}")
        return None
    except KeyError as e:
        print(f"В конфигурационном файле отсутствует обязательный параметр: {e}")
        return None


def execute_version_query(connection):
    """Выполнение запроса SELECT VERSION()"""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT version();")
            version = cursor.fetchone()
            print(f"Версия PostgreSQL: {version[0]}")
    except psycopg2.Error as e:
        print(f"Ошибка выполнения запроса: {e}")


def main():
    # Загрузка конфигурации
    config = load_config('config.json')

    # Получение учетных данных
    username, password = get_db_credentials()

    # Подключение к БД
    connection = create_connection(config, username, password)
    if connection is None:
        print("Не удалось подключиться к БД. Проверьте параметры подключения.")
        sys.exit(1)

    try:
        execute_version_query(connection)
    finally:
        connection.close()
        print("Подключение закрыто.")


if __name__ == "__main__":
    main()
