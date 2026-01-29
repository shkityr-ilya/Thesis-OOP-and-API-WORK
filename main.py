import os
import sys
import requests
import json
from tqdm import tqdm

class YandexDiskUploader:
    # авторизация на яндексе для получения токена
    def __init__(self):
        self.ya_token = self.get_token()
        self.headers = {'Authorization': f'OAuth {self.ya_token}'}

    def get_token(self):
        # получаем токен
        try:
            from my_token import ya_token
            return ya_token
        except ModuleNotFoundError:
            print('❗ Файл my_token.py не найден.')
            ya_token = input('👉 Введите ваш токен от Яндекс.Диска: ').strip()
            return ya_token

    # содаем папку на яндекс диск
    def create_folder(self, name_group):
        url_create_folder = 'https://cloud-api.yandex.net/v1/disk/resources'
        params = {
            'path': name_group
        }
        try:
            response = requests.put(url_create_folder, headers=self.headers, params=params)
        except requests.ConnectionError:
            print('❗ Ошибка интернет-соединения')
            sys.exit(1)
        if response.status_code == 401:
            print('❗ Неверный токен')
            sys.exit(1)
        if response.status_code == 507:
            print('❗ На Яндекс.Диске не хватает места')
            sys.exit(1)
        if response.status_code == 409:
            print('❗ Такая папка уже существует')
            return False
        return True

    # получаем картинку
    def get_cat_image(self, user_input):
        url = f'https://cataas.com/cat/cute/says/{user_input}'
        try:
            response = requests.get(url)
        except requests.ConnectionError:
            print('❗ Ошибка интернет-соединения')
            sys.exit(1)
        if response.status_code == 404:
            print('❌ Такая картинка не найдена')
            sys.exit(1)
        # создаем папку
        if not os.path.exists('images'):
            os.mkdir('images')
        # сохраняем картинку
        filename = f'images/{user_input}.jpg'
        with open(filename, 'wb') as file:
            file.write(response.content)
        return filename

    # получаем ссылку
    def get_upload_link(self, name_group, user_input):
        params = {
            'path': f'{name_group}/{user_input}.jpg'
        }
        try:
            response_upload = requests.get(
                'https://cloud-api.yandex.net/v1/disk/resources/upload',
                headers=self.headers, params=params)
        except requests.ConnectionError:
            print('❗ Ошибка интернет-соединения')
            sys.exit(1)
        if response_upload.status_code == 401:
            print('❗ Неверный токен')
            sys.exit(1)
        if response_upload.status_code == 507:
            print('❗ На Яндекс.Диске не хватает места')
            sys.exit(1)
        return response_upload.json()['href']

    # загрузить картинку на ЯндексДиск
    def upload_to_disk(self, filename, upload_link, user_input):
        # узнаем размер файла
        size_file = os.path.getsize(filename)
        try:
            with open(filename, 'rb') as file:
                with tqdm.wrapattr(
                        file,
                        "read",
                        total=size_file,
                        desc=f'\033[32m🚀Загрузка {user_input}.jpg\033[0m',
                        bar_format='{l_bar}{bar:2}{r_bar}{bar:-2b}'
                ) as file_new:
                    response = requests.put(upload_link, data=file_new.read())
            print(f'✅ Картинка "{user_input}.jpg" загружена на ЯндексДиск')
        except requests.ConnectionError:
            print('❗ Ошибка интернет-соединения')
            sys.exit(1)
        return size_file

    def save_json(self, user_input, name_group, size_file, upload_link):
        # создание json-файла
        result_json = 'result.json'
        info = {
            'filename': f'{user_input}.jpg',
            'name_group': f'{name_group}',
            'size': f'{size_file}',
            'link': upload_link,
            'path': f'{name_group}/{user_input}.jpg'
        }
        if os.path.exists(result_json):
            with open(result_json, 'r', encoding='UTF-8') as file:
                data = json.load(file)
            data.append(info)
        else:
            data = [info]
        with open(result_json, 'w', encoding='UTF-8') as file:
            json.dump(data, file, ensure_ascii=False, indent=4)
        print(f'Информация добавлена в {result_json}')

    def run(self):
        # создание папки на яндекс диске
        while True:
            name_group = input('👉 Введите название папки: ')
            folder_created = self.create_folder(name_group)
            if not folder_created:
                continue
            break

        # получаем картинку с надписью
        user_input = input('👉 Введите надпись для картинки: ').strip().lower()
        filename = self.get_cat_image(user_input)

        # получаем ссылку
        upload_link = self.get_upload_link(name_group, user_input)
        size_file = self.upload_to_disk(filename, upload_link, user_input)

        # сохраняем в json
        self.save_json(user_input, name_group, size_file, upload_link)

if __name__ == "__main__":
    uploader = YandexDiskUploader()
    uploader.run()